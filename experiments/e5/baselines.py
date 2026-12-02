"""E5.0 frozen representation and fixed linear-head pilot on unchanged E4.2."""
import argparse, collections, hashlib, json, random, re, time
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, accuracy_score
from sklearn.preprocessing import normalize

BASE=Path("artifacts/e4/base.json")
PACK=Path("artifacts/e4-eval/packet.json")
HASHES=("127eb12ac130a6c2f4f8a7e8e16e16ee11f43dc06eff8f314071b4b3d6bedc00","4a90dc3e4b481cc4460c1bd1169fddac348c50e78cbd0c6589320fb59866c4d2")
REGIMES=("retrieval_two_domains","template")
MODELS={"minilm":("sentence-transformers/all-MiniLM-L6-v2","8b3219a92973c328a8e22fadcfa821b5dc75636a"),"modernbert":("answerdotai/ModernBERT-base","fa3113d09d6dacfe5528708803dd92a62240237a")}
SEED=20261202
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def words(s):return re.findall(r"\b\w+\b",s.lower())
def render(row,order):
    text=row["text"]
    if order=="original":return text
    clauses=sorted(row["claims"],key=lambda a:a["start"])
    if not clauses:return text
    start=clauses[0]["start"]
    parts=[text[c["start"]:c["end"]] for c in clauses]
    if any(p!=c["quote"] for p,c in zip(parts,clauses)):raise ValueError("span mismatch")
    # Independent of record ID and graph labels; deterministic for same text.
    rng=random.Random(SEED+int(digest(text)[:16],16));rng.shuffle(parts)
    return text[:start]+" ".join(parts)
def load():
    for f,h in zip((BASE,PACK),HASHES):
        if hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError(f"E4.2 hash drift: {f}")
    rows={r["id"]:r for r in json.loads(BASE.read_text())}
    return rows,json.loads(PACK.read_text())
def select_controls(s,rows):
    # One fixed anchor per signed parent family and subtype; no model-based selection.
    trip={t["anchor"]:t for t in s["triplets"]}
    groups=collections.defaultdict(list)
    for c in s["controls"]:
        a=rows[c["anchor"]]
        if a["id"] not in trip:continue
        kind=c["kind"]
        # distinguish abstract topology/sign from changes in anchored identity.
        if kind in ("flip","reverse") and c["signed_equivalence"]!="different":continue
        groups[(a["parent_family"],kind)].append(c)
    return [min(v,key=lambda c:digest(str(SEED)+c["anchor"]+c["kind"])) for _,v in sorted(groups.items())]
def cosine(a,b):
    z=a.multiply(b).sum() if hasattr(a,"multiply") else np.dot(a,b)
    return float(z)
def stats(vals):
    if not vals:return {"n":0}
    x=np.array([v[0] for v in vals]);group=collections.defaultdict(list)
    for v,f in vals:group[f].append(v)
    means=np.array([np.mean(v) for v in group.values()])
    wins=np.array([np.mean(np.array(v)>1e-6) for v in group.values()])
    rng=np.random.default_rng(SEED)
    idx=rng.integers(0,len(means),(2000,len(means)))
    return dict(n=len(x),families=len(group),mean=float(x.mean()),median=float(np.median(x)),
        positive=float(np.mean(x>1e-6)),ties=float(np.mean(abs(x)<=1e-6)),
        family_mean=float(means.mean()),family_positive=float(wins.mean()),
        family_mean_ci=np.quantile(means[idx].mean(axis=1),[.025,.975]).tolist(),
        family_positive_ci=np.quantile(wins[idx].mean(axis=1),[.025,.975]).tolist())
def neural(arm,texts):
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(2);torch.manual_seed(SEED)
    name,rev=MODELS[arm]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    model=AutoModel.from_pretrained(name,revision=rev,trust_remote_code=False,
        use_safetensors=True,attn_implementation="eager").eval()
    model.requires_grad_(False)
    unique=sorted(set(texts));vectors={};lens={}
    start=time.perf_counter()
    with torch.inference_mode():
        for i in range(0,len(unique),32):
            batch=unique[i:i+32];x=tok(batch,padding=True,return_tensors="pt",truncation=False)
            if x["input_ids"].shape[1]>256:raise ValueError("input exceeds shared length budget")
            out=model(**x).last_hidden_state
            mask=x["attention_mask"].unsqueeze(-1)
            em=torch.nn.functional.normalize((out*mask).sum(1)/mask.sum(1),dim=1).cpu().numpy()
            for t,v,n in zip(batch,em,x["attention_mask"].sum(1).tolist()):
                vectors[t]=v;lens[t]=n
    return vectors,lens,dict(model=name,revision=rev,parameters=sum(p.numel() for p in model.parameters()),encoded=len(unique),seconds=time.perf_counter()-start,pooling="attention-mask mean; L2; float32; frozen")
def run(arm):
    rows,packet=load()
    selected={k:select_controls(packet[k],rows) for k in REGIMES}
    texts=[render(r,o) for r in rows.values() for o in ("original","shuffled")]
    texts += [render(c["contrast"],o) for k in REGIMES for c in selected[k] for o in ("original","shuffled")]
    vectors,lens,meta=neural(arm,texts) if arm in MODELS else (None,{},dict(ngram_range=[1,1 if arm=="tfidf1" else 3],fit="train only"))
    results={}
    for regime in REGIMES:
        s=packet[regime];train=[rows[i] for i in s["train"]];test=[rows[i] for i in s["test"]]
        results[regime]={}
        for order in ("original","shuffled"):
            tx=[render(r,order) for r in train];vx=[render(r,order) for r in test]
            if set(tx)&set(vx):raise ValueError("base text leakage after rendering")
            byid={r["id"]:render(r,order) for r in test}
            ctrl=[c for c in selected[regime] if render(c["contrast"],order) not in set(tx)]
            needed=sorted(set(vx+[render(c["contrast"],order) for c in ctrl]))
            if vectors is None:
                # Identical regex tokenization for the word-frequency and ngram controls.
                vec=TfidfVectorizer(ngram_range=(1,1 if arm=="tfidf1" else 3),tokenizer=words,token_pattern=None,lowercase=False)
                X=vec.fit_transform(tx);V=vec.transform(needed);lookup={t:V[i] for i,t in enumerate(needed)}
                testX=vec.transform(vx)
            else:
                X=np.stack([vectors[t] for t in tx]);testX=np.stack([vectors[t] for t in vx]);lookup=vectors
            pred={}
            for target in ("parent_topology","parent_family"):
                y=[r[target] for r in train];truth=[r[target] for r in test]
                clf=LogisticRegression(C=1.0,max_iter=2000,random_state=SEED)
                clf.fit(X,y);p=clf.predict(testX)
                pred[target]=dict(accuracy=float(accuracy_score(truth,p)),macro_f1=float(f1_score(truth,p,average="macro")),classes=len(set(truth)))
            groups=collections.defaultdict(list);per=[];trip={}
            for t in s["triplets"]:
                a,p,n=[rows[t[k]] for k in ("anchor","positive","negative")]
                if not(len(a["observed_edges"])==len(p["observed_edges"])==len(n["observed_edges"])):raise ValueError("edge count mismatch")
                if collections.Counter(e[2] for e in a["observed_edges"])!=collections.Counter(e[2] for e in n["observed_edges"]):raise ValueError("sign count mismatch")
                at,pt,nt=[byid[r["id"]] for r in (a,p,n)]
                ap=cosine(lookup[at],lookup[pt]);an=cosine(lookup[at],lookup[nt]);d=ap-an
                lengths=list(map(lambda x:len(words(x)),(at,pt,nt)))
                same=collections.Counter(words(at))==collections.Counter(words(nt))
                v=(d,a["parent_family"])
                groups["all"].append(v)
                groups["exact_bag" if same else "nonexact_bag"].append(v)
                if lengths[0]==lengths[1]==lengths[2]:groups["equal_word_length_all"].append(v)
                if lengths[0]==lengths[2]:groups["equal_word_length_AN"].append(v)
                if lens and lens[at]==lens[pt]==lens[nt]:groups["equal_model_token_length_all"].append(v)
                groups["edges_"+str(len(a["observed_edges"]))].append(v)
                trip[a["id"]]=(ap,at)
                per.append(dict(anchor=a["id"],positive=p["id"],negative=n["id"],family=a["parent_family"],ap=ap,an=an,delta=d,word_lengths=lengths,model_token_lengths=[lens.get(x) for x in (at,pt,nt)],exact_bag=same))
            sub=collections.defaultdict(list);subsim=collections.defaultdict(list)
            for c in ctrl:
                a=rows[c["anchor"]];ap,at=trip[a["id"]];nt=render(c["contrast"],order)
                sim=cosine(lookup[at],lookup[nt])
                # Delay and role permutation preserve signed isomorphism:
                # report similarity only, not as structural negatives.
                subsim[c["kind"]].append((sim,a["parent_family"]))
                if c["kind"] not in ("delay","role_permutation"):
                    sub[c["kind"]].append((ap-sim,a["parent_family"]))
            results[regime][order]=dict(classification=pred,delta={k:stats(v) for k,v in sorted(groups.items())},
                controls_delta={k:stats(v) for k,v in sorted(sub.items())},controls_similarity={k:stats(v) for k,v in sorted(subsim.items())},
                controls_excluded=len(selected[regime])-len(ctrl),controls_evaluated=len(ctrl),
                changed_test_order=sum(a!=b["text"] for a,b in zip(vx,test)),triplets=per)
    out=Path("artifacts/e5")/arm;out.mkdir(parents=True,exist_ok=True)
    payload=dict(arm=arm,metadata=meta,seed=SEED,source_hashes=HASHES,results=results)
    (out/"results.json").write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n")
    compact={r:{o:dict(classification=x["classification"],delta={k:{m:v[m] for m in ("n","families","mean","positive","family_mean_ci")} for k,v in x["delta"].items()},controls_delta={k:{m:v[m] for m in ("n","mean","positive")} for k,v in x["controls_delta"].items()},controls_similarity={k:dict(n=v["n"],mean=v["mean"]) for k,v in x["controls_similarity"].items()},changed=x["changed_test_order"],excluded=x["controls_excluded"]) for o,x in v.items()} for r,v in results.items()}
    print("E5_RESULT "+json.dumps(dict(arm=arm,metadata=meta,results=compact),sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--arm",choices=("tfidf1","tfidf13","minilm","modernbert"),required=True);run(p.parse_args().arm)
