"""E5.1a: probe frozen contextual entity spans. Gold clauses/entities supplied.
No clause-level cosine. No prediction of segmentation, identity, or natural-text graphs.
"""
import collections,json,re,sys,time
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,f1_score,classification_report
from sklearn.preprocessing import normalize
from baselines import load,REGIMES,MODELS,SEED,words
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e4"))
from corpus import make

LABELS=("forward+","forward-","reverse+","reverse-","negated","association","uncertain")
def span(text,name):
    m=list(re.finditer(r"(?<!\w)"+re.escape(name)+r"(?!\w)",text,re.IGNORECASE))
    if len(m)!=1:raise ValueError(f"expected unique mention {name}: {text}")
    return m[0].span()

def examples(base):
    # Re-render existing E4 grammar from train parents only. Noncausal training
    # clauses are newly derived on train side, never borrowed from heldout packet.
    unique={}
    for row in base:
        variants=[row]+[make(tuple(map(tuple,row["underlying_parent_edges"])),row["domain"],row["lexicon"],row["template"],k) for k in ("negated","association","uncertain")]
        for r in variants:
            for c in r["claims"]:
                t=c["quote"]
                s,d=[r["variables"][c[k]] for k in ("source","target")]
                ss,ds=span(t,s),span(t,d)
                for a,b,rev in ((ss,ds,False),(ds,ss,True)):
                    label=("reverse" if rev else "forward")+c["sign"] if c["status"]=="asserted" else c["status"]
                    key=(t,a,b)
                    if key in unique and unique[key]["label"]!=label:raise ValueError("inconsistent duplicate")
                    unique[key]=dict(text=t,x=a,y=b,label=label,domain=r["domain"],template=r["template"],
                                    pair=tuple(sorted((s,d))),status=c["status"])
    return list(unique.values())

def split_data(rows,packet,regime):
    s=packet[regime];train=examples([rows[i] for i in s["train"]]);test0=examples([rows[i] for i in s["test"]])
    # Entire clause text excluded, not just same ordered query.
    seen={r["text"] for r in train}
    test=[r for r in test0 if r["text"] not in seen]
    assert not seen&{r["text"] for r in test}
    return train,test,dict(train=len(train),test=len(test),excluded=len(test0)-len(test),
        train_unique_clauses=len(seen),test_unique_clauses=len({r["text"] for r in test}),
        train_labels=dict(collections.Counter(r["label"] for r in train)),
        test_labels=dict(collections.Counter(r["label"] for r in test)),
        test_entity_pairs=len({r["pair"] for r in test}))

def marked(r):
    t=r["text"]; spans=sorted([(r["x"]," X "), (r["y"]," Y ")],reverse=True)
    for (a,b),m in spans:t=t[:a]+m+t[b:]
    return t

def encode_spans(model,tok,records):
    import torch
    unique={r["text"] for r in records};cache={}
    by=collections.defaultdict(list)
    for r in records:by[r["text"]].append(r)
    seq=sorted(unique)
    with torch.inference_mode():
        for i in range(0,len(seq),32):
            ts=seq[i:i+32]
            x=tok(ts,padding=True,return_tensors="pt",return_offsets_mapping=True,truncation=False)
            offsets=x.pop("offset_mapping").numpy()
            h=model(**x).last_hidden_state.cpu().numpy()
            for j,t in enumerate(ts):
                for r in by[t]:
                    key=(t,tuple(r["x"]),tuple(r["y"]))
                    pools=[]
                    for a,b in (r["x"],r["y"]):
                        off=offsets[j];mask=(off[:,1]>a)&(off[:,0]<b)&(off[:,1]>off[:,0])
                        if not mask.any():raise ValueError("missing span tokens")
                        pools.append(h[j][mask].mean(0))
                    cache[key]=np.concatenate(pools)
    return cache

def metrics(y,p):
    support=sorted(set(y))
    asserted=np.array([v.startswith(("forward","reverse")) for v in y])
    ya=np.array(y);pa=np.array(p)
    # On asserted rows, any noncausal prediction counts as error.
    def axis(v,kind):
        if not v.startswith(("forward","reverse")):return "other"
        return v[:-1] if kind=="direction" else v[-1]
    res=dict(n=len(y),accuracy=float(accuracy_score(y,p)),macro_f1=float(f1_score(y,p,labels=support,average="macro",zero_division=0)),
             report=classification_report(y,p,labels=support,output_dict=True,zero_division=0))
    if asserted.any():
        res["asserted_accuracy"]=float(np.mean(ya[asserted]==pa[asserted]))
        for kind in ("direction","sign"):
            res[kind+"_accuracy"]=float(np.mean([axis(a,kind)==axis(b,kind) for a,b in zip(ya[asserted],pa[asserted])]))
    return res

def run():
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(2);torch.manual_seed(SEED)
    rows,packet=load();splits={r:split_data(rows,packet,r) for r in REGIMES}
    name,rev=MODELS["modernbert"]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    model=AutoModel.from_pretrained(name,revision=rev,use_safetensors=True,trust_remote_code=False,attn_implementation="eager").eval()
    model.requires_grad_(False)
    cache=encode_spans(model,tok,[x for tr,te,_ in splits.values() for x in tr+te])
    results={}
    for reg,(tr,te,counts) in splits.items():
        if not te:raise ValueError("empty test")
        y=[r["label"] for r in tr];truth=[r["label"] for r in te]
        feats=lambda r:cache[r["text"],tuple(r["x"]),tuple(r["y"])]
        X=normalize(np.stack([feats(r) for r in tr]));V=normalize(np.stack([feats(r) for r in te]))
        preds={}
        for arm in ("span_probe","marked_tfidf13"):
            if arm=="span_probe":a,b=X,V
            else:
                tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,ngram_range=(1,3))
                a=tf.fit_transform([marked(r) for r in tr]);b=tf.transform([marked(r) for r in te])
            clf=LogisticRegression(C=10,max_iter=2000,random_state=SEED,class_weight="balanced").fit(a,y)
            p=clf.predict(b)
            preds[arm]=dict(metrics=metrics(truth,p),predictions=[dict(**r,prediction=str(z)) for r,z in zip(te,p)])
        results[reg]=dict(counts=counts,arms=preds)
    out=Path("artifacts/e5-diagnostics");out.mkdir(parents=True,exist_ok=True)
    (out/"local.json").write_text(json.dumps(results,indent=2,sort_keys=True)+"\n")
    print("LOCAL_RESULT "+json.dumps({k:dict(counts=v["counts"],arms={a:b["metrics"] for a,b in v["arms"].items()}) for k,v in results.items()},sort_keys=True))
if __name__=="__main__":run()
