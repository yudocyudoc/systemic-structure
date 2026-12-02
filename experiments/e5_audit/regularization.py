"""Train-only grouped regularization selection and count-conditioned frozen probes."""
import sys,json,collections
from pathlib import Path
import numpy as np
from sklearn.preprocessing import normalize
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,accuracy_score,confusion_matrix
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5"))
from baselines import load,render,neural,REGIMES,SEED

CS=(.01,1.,100.,10000.)
MODES=("raw","scalar","centered","whiten64")
def fit_transform(X,mode):
    mu=X.mean(0)
    if mode=="raw":return lambda z:normalize(z)
    if mode=="scalar":
        # Constant scale only, equivalent to a change in effective C.
        scale=max(np.sqrt(np.mean(np.sum((X-mu)**2,axis=1))),1e-12)
        return lambda z:z/scale
    if mode=="centered":return lambda z:normalize(z-mu)
    _,sv,vt=np.linalg.svd(X-mu,full_matrices=False)
    rank=min(64,len(sv));b=vt[:rank].T;var=sv[:rank]**2/max(1,len(X)-1)
    den=np.sqrt(var+.1*var.mean())
    return lambda z:normalize(((z-mu)@b)/den)

def scores(y,p):
    labels=sorted(set(y))
    return dict(n=len(y),classes=len(labels),accuracy=float(accuracy_score(y,p)),macro_f1=float(f1_score(y,p,labels=labels,average="macro",zero_division=0)),
                labels=labels,confusion=confusion_matrix(y,p,labels=sorted(set(y)|set(p))).tolist(),confusion_labels=sorted(set(y)|set(p)))

def fit(X,y,C):
    return LogisticRegression(C=C,max_iter=3000,random_state=SEED,tol=1e-4).fit(X,y)

def run():
    rows,packet=load()
    # Same text/order as E5.0c, no control texts needed.
    texts=[render(r,"shuffled") for r in rows.values()]
    vectors,_,meta=neural("modernbert",texts)
    result={}
    for reg in REGIMES:
        s=packet[reg];tr=[rows[i] for i in s["train"]];te=[rows[i] for i in s["test"]]
        x=np.stack([vectors[render(r,"shuffled")] for r in tr]).astype("float64")
        v=np.stack([vectors[render(r,"shuffled")] for r in te]).astype("float64")
        tc=np.array([len(r["observed_edges"]) for r in tr]);vc=np.array([len(r["observed_edges"]) for r in te])
        gr=np.array([r["domain"]+":"+str(r["lexicon"]) for r in tr])
        result[reg]={}
        for subset in ("all","2","3"):
            a=np.arange(len(tr)) if subset=="all" else np.where(tc==int(subset))[0]
            b=np.arange(len(te)) if subset=="all" else np.where(vc==int(subset))[0]
            g=gr[a];folds=list(GroupKFold(n_splits=min(4,len(set(g)))).split(x[a],groups=g))
            # Fit transform inside each fold. Fixed C grid; no test model selection.
            fold_features={}
            for mode in MODES:
                for i,(it,iv) in enumerate(folds):
                    fn=fit_transform(x[a[it]],mode)
                    fold_features[mode,i]=fn(x[a[it]]),fn(x[a[iv]])
            res={}
            for target in ("parent_topology","parent_family"):
                y=np.array([r[target] for r in tr])[a];z=np.array([r[target] for r in te])[b]
                maj=collections.Counter(y).most_common(1)[0][0]
                ans=dict(majority=scores(z,[maj]*len(z)),modes={})
                if subset=="all":
                    majority_by_count={int(c):collections.Counter(y[tc[a]==c]).most_common(1)[0][0] for c in (2,3)}
                    ans["oracle_count_only"]=scores(z,[majority_by_count[int(c)] for c in vc[b]])
                for mode in MODES:
                    cv={}
                    for C in CS:
                        sc=[]
                        for i,(it,iv) in enumerate(folds):
                            X,V=fold_features[mode,i]
                            p=fit(X,y[it],C).predict(V)
                            sc.append(float(f1_score(y[iv],p,labels=sorted(set(y[iv])),average="macro",zero_division=0)))
                        cv[C]=float(np.mean(sc))
                    C=max(CS,key=lambda k:(cv[k],-k))
                    fn=fit_transform(x[a],mode);X,V=fn(x[a]),fn(v[b])
                    m=fit(X,y,C);pred=m.predict(V)
                    fixed=fit(X,y,1.).predict(V)
                    ans["modes"][mode]=dict(selected_C=C,validation=cv,train=scores(y,m.predict(X)),test=scores(z,pred),fixed_C1=scores(z,fixed),
                        test_predictions=[dict(id=te[j]["id"],truth=str(t),pred=str(p),edges=int(vc[j])) for j,t,p in zip(b,z,pred)])
                res[target]=ans
            result[reg][subset]=res
    out=Path("artifacts/e5-audit");out.mkdir(parents=True,exist_ok=True)
    (out/"regularization.json").write_text(json.dumps(dict(metadata=meta,results=result),indent=2,sort_keys=True)+"\n")
    compact={}
    for r,sub in result.items():
        compact[r]={}
        for s,t in sub.items():
            compact[r][s]={k:dict(majority=v["majority"]["macro_f1"],count_only=v.get("oracle_count_only",{}).get("macro_f1"),
                modes={a:dict(C=b["selected_C"],validation=b["validation"],train=b["train"]["macro_f1"],test=b["test"]["macro_f1"],fixed=b["fixed_C1"]["macro_f1"],accuracy=b["test"]["accuracy"]) for a,b in v["modes"].items()}) for k,v in t.items()}
    print("REG_RESULT "+json.dumps(compact,sort_keys=True))
if __name__=="__main__":run()
