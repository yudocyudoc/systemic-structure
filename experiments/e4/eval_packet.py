"""E4.2: evaluation-only controls and within-split triplets; no training."""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import hashlib,json,re
from corpus import make, graph, equivalent, sha, encode, NODES

KINDS=("flip","reverse","omit","negated","uncertain","association","delay")
BASE=Path("artifacts/e4")
OUT=Path("artifacts/e4-eval")

def bag(text):
    return Counter(re.findall(r"\b\w+\b",text.lower()))

def topology_negative(a,b):
    return (a["domain"],a["lexicon"],a["template"])==(b["domain"],b["lexicon"],b["template"]) and a["observed_topology_id"]!=b["observed_topology_id"] and len(a["observed_edges"])==len(b["observed_edges"]) and Counter(x[2] for x in a["observed_edges"])==Counter(x[2] for x in b["observed_edges"])

def choose(pool,a,counts):
    # Prefer identical unigram bags, then lower reuse, then stable hash.
    return min(pool,key=lambda b:(bag(a["text"])!=bag(b["text"]),counts[b["id"]],sha(a["id"]+"|"+b["id"])))

def triplets(rows):
    counts=Counter(); poscounts=Counter(); out=[]
    for a in sorted(rows,key=lambda r:r["id"]):
        p=[b for b in rows if a["parent_family"]==b["parent_family"] and a["domain"]!=b["domain"] and a["template"]==b["template"] and a["lexicon"]==b["lexicon"]]
        n=[b for b in rows if topology_negative(a,b)]
        if not p or not n: continue
        b=min(p,key=lambda b:(poscounts[b["id"]],sha(a["id"]+"|"+b["id"])))
        c=choose(n,a,counts)
        assert equivalent(graph(a["observed_edges"]),graph(b["observed_edges"]),"signed")=="equivalent"
        assert equivalent(graph(a["observed_edges"]),graph(c["observed_edges"]),"directed")=="different"
        counts[c["id"]]+=1;poscounts[b["id"]]+=1
        out.append(dict(anchor=a["id"],positive=b["id"],negative=c["id"],negative_exact_unigram_bag=bag(a["text"])==bag(c["text"])))
    return out,counts,poscounts

def permuted(a):
    edges=a["underlying_parent_edges"]
    for p in permutations(NODES):
        m=dict(zip(NODES,p))
        e=sorted((m[x],m[y],s) for x,y,s in edges)
        if e==[tuple(v) for v in edges]:continue
        r=make(e,a["domain"],a["lexicon"],a["template"])
        if r["text"]==a["text"]:continue
        assert equivalent(graph(a["observed_edges"]),graph(r["observed_edges"]),"signed")=="equivalent"
        r["id"]=a["id"]+":role_permutation"
        r["variant"]="role_permutation"
        return r
    return None

def run():
    manifest=json.loads((BASE/"manifest.json").read_text())
    for name,h in manifest["files"].items():
        if hashlib.sha256((BASE/name).read_bytes()).hexdigest()!=h:raise ValueError("source artifact mismatch")
    rows=json.loads((BASE/"base.json").read_text())
    index={r["id"]:r for r in rows}
    splits=json.loads((BASE/"splits.json").read_text())
    splits["retrieval_two_domains"]={"train":[r["id"] for r in rows if r["domain"] in ("commerce","ecology")],
        "test":[r["id"] for r in rows if r["domain"] in ("manufacturing","education")]}
    packet={};summary={}
    for name,s in splits.items():
        train=[index[i] for i in s["train"]];test=[index[i] for i in s["test"]]
        th={r["text_sha256"] for r in train}
        assert not th & {r["text_sha256"] for r in test}
        ts,neg,pos=triplets(test)
        controls=[]; excluded=0
        for a in test:
            for k in KINDS+("role_permutation",):
                r=permuted(a) if k=="role_permutation" else make(tuple(map(tuple,a["underlying_parent_edges"])),a["domain"],a["lexicon"],a["template"],k)
                if r is None:continue
                if r["text_sha256"] in th:
                    excluded+=1;continue
                eq=equivalent(graph(a["observed_edges"]),graph(r["observed_edges"]),"signed")
                controls.append(dict(anchor=a["id"],kind=k,contrast=r,signed_equivalence=eq,
                    aligned_equal=a["observed_edges"]==[list(x) for x in r["observed_edges"]],
                    exact_unigram_bag=bag(a["text"])==bag(r["text"])))
        assert all({p["anchor"],p["positive"],p["negative"]}<=set(s["test"]) for p in ts)
        assert all(p["anchor"] in s["test"] and p["contrast"]["text_sha256"] not in th for p in controls)
        packet[name]=dict(train=s["train"],test=s["test"],triplets=ts,controls=controls)
        summary[name]=dict(train=len(train),test=len(test),test_domains=sorted({r["domain"] for r in test}),
            triplets=len(ts),negative_exact_unigram_bag=sum(x["negative_exact_unigram_bag"] for x in ts),
            distinct_negatives=len(neg),max_negative_reuse=max(neg.values(),default=0),
            distinct_positives=len(pos),max_positive_reuse=max(pos.values(),default=0),
            controls=len(controls),distinct_control_texts=len({x["contrast"]["text_sha256"] for x in controls}),
            control_types=dict(Counter(x["kind"] for x in controls)),
            role_permutation_exact_bag=sum(x["kind"]=="role_permutation" and x["exact_unigram_bag"] for x in controls),
            excluded_training_text_collisions=excluded)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"packet.json").write_text(encode(packet)+"\n")
    (OUT/"summary.json").write_text(encode(summary)+"\n")
    (OUT/"manifest.json").write_text(encode(dict(source_manifest=manifest,script_sha256=sha(Path(__file__).read_text()),
         files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.name!="manifest.json"}))+"\n")
    print(json.dumps(summary,indent=2,sort_keys=True))
if __name__=="__main__":run()
