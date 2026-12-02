"""Targeted development-only retrieval after first lexical audit; not a new random sample."""
import json
from pathlib import Path
import pyarrow.parquet as pq
from audit import ROOT,digest,write_json
from text_audit import mentions

# Human-selected anchors after inspecting publisher prose, not blind or automatic labels.
QUERIES = [
    (259,"Customer engagement","Employee engagement","Engaged customers will also lead to engaged employees"),
    (1,"Staff turnover","Innovation","Greater staff turnover limited opportunities for innovation"),
    (1,"Staff turnover","Clarity around project role","With greater staff turnover came even less clarity"),
    (6,"Implementation feasibility","Support for policy from decision-makers","increasing support for policy interventions from decision-makers"),
    (6,"Support for policy from decision-makers","Obesity prevention policy adoption","increasing support for policy interventions from decision-makers"),
]

def run():
    path=ROOT/"data/raw/test.parquet"
    source=json.loads((ROOT/"data/recite_source.json").read_text())
    if digest(path.read_bytes())!=source["sha256"]:
        raise ValueError("source mismatch")
    part=json.loads((ROOT/"artifacts/e1_3/partition.json").read_text())
    sample=json.loads((ROOT/"artifacts/e1_3/review_windows.json").read_text())
    eligible={(e["id"],e["source"],e["target"]):e for e in sample}
    ids=sorted({q[0] for q in QUERIES})
    if not set(ids)<=set(part["development_ids"]):
        raise ValueError("reserved article requested")
    rows={r["id"]:r["input_text"] for r in pq.read_table(path,columns=["id","input_text"],
          filters=[("id","in",ids)]).to_pylist()}
    out=ROOT/"artifacts/e1_3_targeted"
    out.mkdir(parents=True,exist_ok=True)
    records=[]
    for k,s,t,q in QUERIES:
        e=eligible[k,s,t]; text=rows[k]
        if digest(text.encode())!=e["text_sha256"]:
            raise ValueError("text mismatch")
        spans=[]
        for lo,hi in mentions(text,q)[:3]:
            a=max(0,lo-175); b=min(len(text),hi+175)
            spans.append(dict(start=a,end=b,text=text[a:b],anchor_start=lo,anchor_end=hi))
        records.append(dict(id=k,source=s,target=t,url=e["url"],title=e["title"],
            license=e["license"],text_sha256=e["text_sha256"],query=q,windows=spans,
            claim_status="UNREVIEWED_TARGETED"))
    write_json(out/"targeted_windows.json",records)
    write_json(out/"manifest.json",dict(source_sha256=source["sha256"],
         partition_sha256=digest((ROOT/"artifacts/e1_3/partition.json").read_bytes()),
         records_sha256=digest((out/"targeted_windows.json").read_bytes()),
         script_sha256=digest(Path(__file__).read_bytes())))
    print(json.dumps(dict(queries=len(records),hits=sum(bool(r["windows"]) for r in records),
                          reviewed_edges=0,scope="targeted retrieval on previously selected development sample"),indent=2))

if __name__=="__main__":
    run()
