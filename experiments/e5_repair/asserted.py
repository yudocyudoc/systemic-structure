"""Repair the assertion-only local diagnostic; inspect actual TFIDF features.
No neural adaptation, no claims about natural text."""
import json,sys,collections
from pathlib import Path
import numpy as np
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5"))
from baselines import load,MODELS,SEED,words
from local_probe import split_data,marked,encode_spans,metrics
def run(arm):
    rows,packet=load()
    splits={}
    for t in ("active","passive","conditional"):
        packet[t]=dict(train=[r["id"] for r in rows.values() if r["template"]!=t],test=[r["id"] for r in rows.values() if r["template"]==t])
        tr,te,_=split_data(rows,packet,t)
        splits[t]=([r for r in tr if r["status"]=="asserted"],[r for r in te if r["status"]=="asserted"])
    if arm=="span":
        import torch
        from transformers import AutoModel,AutoTokenizer
        torch.set_num_threads(2);torch.manual_seed(SEED)
        name,rev=MODELS["modernbert"]
        tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
        model=AutoModel.from_pretrained(name,revision=rev,use_safetensors=True,trust_remote_code=False,attn_implementation="eager").eval()
        model.requires_grad_(False)
        cache=encode_spans(model,tok,[r for tr,te in splits.values() for r in tr+te])
    out={}
    for t,(tr,te) in splits.items():
        y=[r["label"] for r in tr];z=[r["label"] for r in te]
        assert len(set(y))==len(set(z))==4 and not {r["text"] for r in tr}&{r["text"] for r in te}
        if arm=="span":
            feat=lambda r:cache[r["text"],tuple(r["x"]),tuple(r["y"])]
            X=normalize(np.stack([feat(r) for r in tr]));V=normalize(np.stack([feat(r) for r in te]))
        else:
            tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,ngram_range=(1,3))
            X=tf.fit_transform([marked(r) for r in tr]);V=tf.transform([marked(r) for r in te])
        m=LogisticRegression(C=10,max_iter=2000,random_state=SEED,class_weight="balanced").fit(X,y)
        p=m.predict(V)
        res=dict(train=metrics(y,m.predict(X)),test=metrics(z,p))
        if arm=="lexical":
            # Difference of class-averaged logits, descriptive feature contribution.
            w=m.coef_[[i for i,c in enumerate(m.classes_) if c.startswith("forward")]].mean(0)-m.coef_[[i for i,c in enumerate(m.classes_) if c.startswith("reverse")]].mean(0)
            terms=tf.get_feature_names_out()
            examples={}
            for j,r in enumerate(te):
                s=marked(r)
                if s in examples:continue
                c=V[j].toarray()[0]*w
                examples[s]=dict(truth=z[j],prediction=str(p[j]),contributions=[(str(terms[i]),float(c[i])) for i in np.argsort(abs(c))[::-1][:6] if abs(c[i])>1e-10])
            res["direction_logit_weights"]=[(str(terms[i]),float(w[i])) for i in np.argsort(abs(w))[::-1][:24]]
            res["unique_marked_examples"]=examples
        out[t]=res
    dest=Path("artifacts/e5-repair");dest.mkdir(parents=True,exist_ok=True)
    (dest/f"asserted-{arm}.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print("ASSERTED_RESULT "+json.dumps({k:{a:{m:v[a][m] for m in ("n","macro_f1","accuracy","direction_accuracy","sign_accuracy")} for a in ("train","test")} for k,v in out.items()},sort_keys=True))
    if arm=="lexical":print("PASSIVE_FEATURES "+json.dumps(out["passive"]["unique_marked_examples"],sort_keys=True))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--arm",choices=("lexical","span"),required=True);run(p.parse_args().arm)
