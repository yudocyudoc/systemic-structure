"""E1.3: select a graph-only development sample before inspecting text.

Literal retrieval is NOT an edge classifier. Missing mentions are not absent causality.
Only short review windows from licensed sampled articles are published, never figures or full text.
"""
import argparse
from collections import Counter
from itertools import product
import json
import re
from pathlib import Path

import pyarrow.parquet as pq
from audit import ROOT, digest, write_json, write_csv, norm

TRIPLET_SHA = "54b8b45572004aa480c18dbca08999522878af0df7cb23779c347670037e0504"
TYPES = ("021C", "021D", "021U", "030C", "030T")
SOURCES = ("PLOS", "MDPI")
EXPECTED = [5,7,12,6,1,64,98,149,259,136]
MAX_WINDOWS = 3
MAX_WINDOW = 500


def select_sample(triplets, meta):
    picked, used = [], set()
    for source, typ in product(SOURCES, TYPES):
        pool = [t["anchor"] for t in triplets
                if t["anchor"]["triad_type"] == typ
                and meta[t["anchor"]["id"]]["source"] == source
                and t["anchor"]["id"] not in used]
        pool.sort(key=lambda a: digest(f'E1.3-v1|{source}|{typ}|{a["id"]}'.encode()))
        if pool:
            picked.append(pool[0])
            used.add(pool[0]["id"])
    return picked


def concentration(triplets):
    result = {}
    for role in ("anchor", "positive", "negative"):
        c = Counter(t[role]["id"] for t in triplets)
        n = len(triplets)
        result[role] = dict(distinct_articles=len(c),top5=c.most_common(5),
                            top1_share=max(c.values(),default=0)/n,
                            top5_share=sum(v for _,v in c.most_common(5))/n)
    return result


def mentions(text, label):
    # Whitespace-flexible literal lookup, no synonym or causal inference.
    pat = r"(?<!\w)" + r"\s+".join(re.escape(x) for x in label.split()) + r"(?!\w)"
    return [m.span() for m in re.finditer(pat,text,re.IGNORECASE)]


def sentence_spans(text):
    start=0
    for m in re.finditer(r"(?<=[.!?])\s+|\n{2,}", text):
        if m.start()>start:
            yield start,m.start()
        start=m.end()
    if start<len(text):
        yield start,len(text)


def retrieve(text,a,b):
    x,y=mentions(text,a),mentions(text,b)
    windows=[]
    for l,r in sentence_spans(text):
        xx=[s for s in x if l<=s[0] and s[1]<=r]
        yy=[s for s in y if l<=s[0] and s[1]<=r]
        if xx and yy:
            pairs=[(u,v) for u,v in product(xx,yy) if u!=v]
            if pairs:
                u,v=min(pairs,key=lambda p:max(p[0][1],p[1][1])-min(p[0][0],p[1][0]))
                windows.append((l,r,u,v))
    # Prioritize jointly mentioned short spans; no inference of direction.
    ordered=sorted(windows,key=lambda w:(w[1]-w[0],w[0]))
    spans=[]
    for l,r,u,v in ordered[:MAX_WINDOWS]:
        lo,hi=min(u[0],v[0]),max(u[1],v[1])
        if hi-lo>MAX_WINDOW:
            continue
        start=max(l,lo-(MAX_WINDOW-(hi-lo))//2)
        end=min(r,start+MAX_WINDOW)
        start=max(l,end-MAX_WINDOW)
        spans.append(dict(start=start,end=end,text=text[start:end],kind="joint_sentence"))
    # If no usable joint sentence, show first literal contexts separately.
    if not spans:
        for kind,ms in (("source_only_context",x),("target_only_context",y)):
            if ms:
                l,r=ms[0]
                start=max(0,l-140); end=min(len(text),r+140,start+MAX_WINDOW)
                spans.append(dict(start=start,end=end,text=text[start:end],kind=kind))
    return dict(source_mentions=len(x),target_mentions=len(y),joint_sentences=len(windows),
                nearest_distance=min((max(0,max(u[0],v[0])-min(u[1],v[1]))
                                      for u,v in product(x,y) if u!=v),default=None),
                windows=spans,claim_status="UNREVIEWED",influence_sign="UNKNOWN")


def run(path,topology,out):
    source=json.loads((ROOT/"data/recite_source.json").read_text())
    raw=path.read_bytes()
    if digest(raw)!=source["sha256"] or len(raw)!=source["bytes"]:
        raise ValueError("source mismatch")
    tbytes=(topology/"motif_triplets.json").read_bytes()
    if digest(tbytes)!=TRIPLET_SHA:
        raise ValueError("E1.2 triplet artifact mismatch; do not silently resample")
    triplets=json.loads(tbytes)
    # No input_text column is loaded at selection time.
    meta={r["id"]:r for r in pq.read_table(path,columns=["id","source","url","title"]).to_pylist()}
    selected=select_sample(triplets,meta)
    ids=[r["id"] for r in selected]
    if ids!=EXPECTED or len(set(ids))!=len(ids):
        raise ValueError("selection mismatch")
    licenses=json.loads((ROOT/"data/e1_3_article_licenses.json").read_text())
    if {int(k) for k in licenses}!=set(ids):
        raise ValueError("article license manifest mismatch")
    out.mkdir(parents=True,exist_ok=True)
    reserve=sorted(set(meta)-set(ids))
    partition=dict(selection="E1.3-v1 graph-only hash rank; source x motif; distinct article",
                   source_sha256=source["sha256"],triplet_sha256=TRIPLET_SHA,
                   development_ids=ids,reserved_ids=reserve,
                   reserve_status="not manually inspected in E1.3; earlier aggregate lexical/topological scan; not blind benchmark",
                   no_training="all ReCITE")
    write_json(out/"partition.json",partition)
    # Only read selected texts for review, no semantic inspection of reserve.
    texts={r["id"]:r["input_text"] for r in pq.read_table(path,columns=["id","input_text"],
                      filters=[("id","in",ids)]).to_pylist()}
    edges=[]
    diagnostics=[]
    graph_rows={r["id"]:r for r in pq.read_table(path,columns=["id","nodes","edges","node_explicitness"],
                         filters=[("id","in",ids)]).to_pylist()}
    for a in selected:
        k=a["id"]; text=texts[k]; row=graph_rows[k]; lic=licenses[str(k)]
        if lic["url"]!=meta[k]["url"]:
            raise ValueError("article URL mismatch")
        exp=json.loads(row["node_explicitness"])
        ns=set(row["nodes"])
        ee=Counter((e["source"],e["target"]) for e in row["edges"])
        diagnostics.append(dict(id=k,missing_explicitness_keys=sorted(ns-set(exp)),
                      extra_explicitness_keys=sorted(set(exp)-ns),
                      repeated_edges=[dict(source=x,target=y,count=n) for (x,y),n in ee.items() if n>1]))
        for s,t in a["edges"]:
            result=retrieve(text,s,t)
            edges.append(dict(id=k,source_name=meta[k]["source"],title=meta[k]["title"],
                              url=meta[k]["url"],license=lic["license"],triad=a["triad_type"],
                              source=s,target=t,text_sha256=digest(text.encode()),
                              **result))
    write_json(out/"sample.json",selected)
    write_json(out/"review_windows.json",edges)
    write_json(out/"sample_quality.json",diagnostics)
    stats=dict(development_articles=len(ids),reserved_articles=len(reserve),edges=len(edges),
               both_literal=sum(bool(e["source_mentions"] and e["target_mentions"]) for e in edges),
               one_or_neither_literal=sum(not(e["source_mentions"] and e["target_mentions"]) for e in edges),
               joint_sentence_edges=sum(bool(e["joint_sentences"]) for e in edges),
               no_joint_sentence_edges=sum(not e["joint_sentences"] for e in edges),
               full_motifs_with_all_edges_joint=sum(all(e["joint_sentences"] for e in edges if e["id"]==k) for k in ids),
               reviewed_edges=0, verified_edges=0, verified_triplets=0,
               concentration=concentration(triplets),
               license_notices_checked=len(licenses),figure_licenses_checked=0)
    write_json(out/"summary.json",stats)
    write_json(out/"manifest.json",dict(source_sha256=source["sha256"],triplet_sha256=TRIPLET_SHA,
               script_sha256=digest(Path(__file__).read_bytes()),
               artifacts={p.name:digest(p.read_bytes()) for p in sorted(out.iterdir()) if p.name!="manifest.json" and p.is_file()}))
    print(json.dumps(stats,indent=2,sort_keys=True))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,default=ROOT/"data/raw/test.parquet")
    p.add_argument("--topology",type=Path,default=ROOT/"artifacts/e1")
    p.add_argument("--out",type=Path,default=ROOT/"artifacts/e1_3")
    a=p.parse_args()
    run(a.input,a.topology,a.out)
