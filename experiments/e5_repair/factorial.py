"""Minimal factorial language diagnostic. Four frames, two grammar families.
No changes to E4.2 or graph topology. New packet is exploratory development only."""
import collections,itertools,json,re,sys,hashlib
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5"))
from baselines import load,SEED,words
from local_probe import marked,metrics,span
FRAMES={
 "a_active":("A","cause_first"),
 "a_passive":("A","effect_first"),
 "b_active":("B","cause_first"),
 "b_passive":("B","effect_first"),
}
def clause(frame,x,y,u,v):
    # u, v are changes, not causal signs.
    n=lambda d:"rise" if d==1 else "fall"
    w=lambda d:"upward" if d==1 else "downward"
    a=lambda d:"up" if d==1 else "down"
    if frame=="a_active":return f"A {n(u)} in {x} causes a {n(v)} in {y}."
    if frame=="a_passive":return f"A {n(v)} in {y} is caused by a {n(u)} in {x}."
    if frame=="b_active":return f"When {x} moves {w(u)}, it drives {y} {a(v)}."
    if frame=="b_passive":return f"{y.capitalize()} is driven {a(v)} by {x} moving {w(u)}."
    raise ValueError(frame)
def generate(rows):
    vocab={}
    for r in rows.values():vocab[(r["domain"],r["lexicon"])]=list(r["variables"].values())
    out=[]
    for (d,l),names in sorted(vocab.items()):
        for x,y in itertools.permutations(names,2):
            for frame,(fam,order) in FRAMES.items():
                block=f"{d}:{l}:{x}:{y}:{frame}"
                for u,v in itertools.product((1,-1),repeat=2):
                    t=clause(frame,x,y,u,v);sx,sy=span(t,x),span(t,y)
                    assert (sx[0]<sy[0])==(order=="cause_first")
                    sign="+" if u*v==1 else "-"
                    for orientation,(a,b) in (("forward",(sx,sy)),("reverse",(sy,sx))):
                        out.append(dict(id=f"{block}:{u}:{v}:{orientation}",text=t,x=a,y=b,
                            label=orientation+sign,domain=d,lexicon=l,family=fam,frame=frame,order=order,
                            source_change=u,target_change=v,block=block,orientation=orientation,
                            status="asserted"))
    ids={r["id"] for r in out};assert len(ids)==len(out)
    groups=collections.defaultdict(list)
    for r in out:groups[r["block"]].append(r)
    for g in groups.values():
        assert len(g)==8
        assert collections.Counter(r["label"] for r in g)==dict.fromkeys(("forward+","forward-","reverse+","reverse-"),2)
        assert len({(r["source_change"],r["target_change"]) for r in g})==4
    return out
def named_query(r):
    # Preserve entity names but identify the same queried X/Y spans.
    t=r["text"]
    for (a,b),marker in sorted([(r["x"],"X"),(r["y"],"Y")],reverse=True):
        t=t[:a]+" "+marker+" "+t[a:b]+" "+t[b:]
    return t

def run():
    rows,_=load();records=generate(rows)
    specs={}
    for f in ("A","B"):
        specs[f"family_{f}"]=([r for r in records if r["family"]!=f],[r for r in records if r["family"]==f])
    # Separate family and domain effects; both held out together, unused rows explicit.
    train_domains={"commerce","ecology"};test_domains={"manufacturing","education"}
    specs["domains"]=([r for r in records if r["domain"] in train_domains],[r for r in records if r["domain"] in test_domains])
    for f in ("A","B"):
        specs[f"joint_{f}"]=([r for r in records if r["domain"] in train_domains and r["family"]!=f],[r for r in records if r["domain"] in test_domains and r["family"]==f])
    out={};splits={}
    for name,(tr,te) in specs.items():
        trhash={r["text"].casefold() for r in tr};assert not trhash&{r["text"].casefold() for r in te}
        assert not {r["block"] for r in tr}&{r["block"] for r in te}
        y=[r["label"] for r in tr];z=[r["label"] for r in te]
        # Train-only preprocessing. Count marked-string collision separately:
        # domain-only deliberately shares grammar after anonymization.
        a=[marked(r) for r in tr];b=[marked(r) for r in te]
        collisions=sum(" ".join(words(x)) in {" ".join(words(t)) for t in a} for x in b)
        if name!="domains":assert collisions==0
        ans=dict(train=len(tr),test=len(te),train_blocks=len({r["block"] for r in tr}),
                 test_blocks=len({r["block"] for r in te}),marked_train_collision=collisions,
                 train_labels=dict(collections.Counter(y)),test_labels=dict(collections.Counter(z)),arms={})
        for arm in ("named_query","marked"):
            aa=[named_query(r) for r in tr] if arm=="named_query" else a
            bb=[named_query(r) for r in te] if arm=="named_query" else b
            tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,ngram_range=(1,3))
            X=tf.fit_transform(aa);V=tf.transform(bb)
            m=LogisticRegression(C=10,max_iter=2000,class_weight="balanced",random_state=SEED).fit(X,y)
            p=m.predict(V);test=metrics(z,p)
            by_quad={}
            for u,v in itertools.product((1,-1),repeat=2):
                inds=[i for i,r in enumerate(te) if (r["source_change"],r["target_change"])==(u,v)]
                by_quad[f"{u},{v}"]=dict(n=len(inds),joint_accuracy=float(np.mean([z[i]==p[i] for i in inds])),sign_accuracy=float(np.mean([z[i][-1]==p[i][-1] for i in inds])))
            blocks=collections.defaultdict(list)
            for r,t,q in zip(te,z,p):blocks[r["block"]].append(t==q)
            ans["arms"][arm]=dict(train=metrics(y,m.predict(X)),test=test,quadrants=by_quad,
                all_8_correct_blocks=sum(all(g) for g in blocks.values()),blocks=len(blocks),
                predictions=[dict(id=r["id"],truth=t,prediction=str(q)) for r,t,q in zip(te,z,p)])
        out[name]=ans;splits[name]=dict(train=[r["id"] for r in tr],test=[r["id"] for r in te])
    dest=Path("artifacts/e5-repair");dest.mkdir(parents=True,exist_ok=True)
    files={"factorial_records.json":records,"factorial_splits.json":splits,"factorial_results.json":out}
    for k,v in files.items():(dest/k).write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
    (dest/"factorial_manifest.json").write_text(json.dumps({k:hashlib.sha256((dest/k).read_bytes()).hexdigest() for k in files},sort_keys=True)+"\n")
    compact={k:{**{a:b for a,b in v.items() if a!="arms"},"arms":{a:dict(train=x["train"]["macro_f1"],test=x["test"]["macro_f1"],direction=x["test"]["direction_accuracy"],sign=x["test"]["sign_accuracy"],all8=x["all_8_correct_blocks"],blocks=x["blocks"],quadrants=x["quadrants"]) for a,x in v["arms"].items()}} for k,v in out.items()}
    print("FACTORIAL_RESULT "+json.dumps(dict(records=len(records),clauses=len({r["text"] for r in records}),blocks=len({r["block"] for r in records}),results=compact),sort_keys=True))
if __name__=="__main__":run()
