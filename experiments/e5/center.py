"""Frozen ModernBERT centering: fit transforms exclusively on train rows."""
import json
from pathlib import Path
import numpy as np
from sklearn.preprocessing import normalize
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,accuracy_score
from baselines import load,render,neural,REGIMES,stats,SEED,select_controls

def run():
    rows,packet=load()
    orders=("original","shuffled")
    selected={k:select_controls(packet[k],rows) for k in REGIMES}
    texts=[render(r,o) for r in rows.values() for o in orders]
    texts += [render(c["contrast"],o) for k in REGIMES for c in selected[k] for o in orders]
    vec,lens,meta=neural("modernbert",texts)
    result={}
    for regime in REGIMES:
        s=packet[regime];result[regime]={}
        for order in orders:
            train=[rows[i] for i in s["train"]];test=[rows[i] for i in s["test"]]
            tx=[render(r,order) for r in train];vx=[render(r,order) for r in test]
            assert not set(tx)&set(vx)
            X=np.stack([vec[t] for t in tx]).astype("float64")
            mean=X.mean(0)
            # Mean centering after initial L2 normalization; no test fit.
            Xc=X-mean
            _,sv,Vt=np.linalg.svd(Xc,full_matrices=False)
            # Fixed rank and shrinkage, not selected on test.
            rank=min(64,len(sv))
            basis=Vt[:rank].T
            var=sv[:rank]**2/max(len(X)-1,1)
            ridge=.1*var.mean()
            denom=np.sqrt(var+ridge)
            result[regime][order]={"mean_norm":float(np.linalg.norm(mean)),
                "top_pc_variance_fraction":float(sv[0]**2/(sv**2).sum()),
                "effective_rank":float(np.exp(-np.sum((sv**2/(sv**2).sum())*np.log(np.maximum(sv**2/(sv**2).sum(),1e-300))))),"transforms":{}}
            for kind in ("raw","centered","whiten64"):
                def transform(x):
                    x=np.asarray(x,dtype="float64")
                    if kind=="raw":return normalize(x)
                    x=x-mean
                    if kind=="whiten64":x=(x@basis)/denom
                    return normalize(x)
                ids=s["test"]
                Z=transform(np.stack([vec[t] for t in vx]));by=dict(zip(ids,Z))
                Xt=transform(X)
                groups={k:[] for k in ("all","exact_bag","equal_model_token_length_all")}
                per=[]
                for t in s["triplets"]:
                    a,p,n=(t[k] for k in ("anchor","positive","negative"))
                    ap=float(by[a]@by[p]);an=float(by[a]@by[n]);v=(ap-an,rows[a]["parent_family"])
                    groups["all"].append(v)
                    if t["negative_exact_unigram_bag"]:groups["exact_bag"].append(v)
                    if len({lens[render(rows[i],order)] for i in (a,p,n)})==1:groups["equal_model_token_length_all"].append(v)
                    per.append(dict(anchor=a,positive=p,negative=n,ap=ap,an=an,delta=ap-an))
                classification={}
                for key in ("parent_topology","parent_family"):
                    clf=LogisticRegression(C=1.0,max_iter=2000,random_state=SEED).fit(Xt,[r[key] for r in train])
                    y=[r[key] for r in test];pred=clf.predict(Z)
                    classification[key]=dict(macro_f1=float(f1_score(y,pred,average="macro")),accuracy=float(accuracy_score(y,pred)))
                result[regime][order]["transforms"][kind]=dict(delta={k:stats(v) for k,v in groups.items()},
                    mean_ap=float(np.mean([p["ap"] for p in per])),mean_an=float(np.mean([p["an"] for p in per])),
                    classification=classification,triplets=per)
    out=Path("artifacts/e5-diagnostics");out.mkdir(parents=True,exist_ok=True)
    (out/"center.json").write_text(json.dumps(dict(metadata=meta,results=result),indent=2,sort_keys=True)+"\n")
    compact={k:{o:dict(mean_norm=r["mean_norm"],top_pc_variance_fraction=r["top_pc_variance_fraction"],effective_rank=r["effective_rank"],transforms={t:{a:b for a,b in x.items() if a!="triplets"} for t,x in r["transforms"].items()}) for o,r in v.items()} for k,v in result.items()}
    print("CENTER_RESULT "+json.dumps(compact,sort_keys=True))
if __name__=="__main__":run()
