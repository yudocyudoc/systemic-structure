"""LOTO over all three E4 grammars, plus fixed positional heuristic."""
import sys,json
from pathlib import Path
import numpy as np
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5"))
from baselines import load,MODELS,SEED,words
from local_probe import split_data,marked,encode_spans,metrics

def run():
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(2);torch.manual_seed(SEED)
    rows,packet=load()
    for t in ("active","passive","conditional"):
        packet[t]=dict(train=[r["id"] for r in rows.values() if r["template"]!=t],
                       test=[r["id"] for r in rows.values() if r["template"]==t])
    splits={t:split_data(rows,packet,t) for t in ("active","passive","conditional")}
    name,rev=MODELS["modernbert"]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    model=AutoModel.from_pretrained(name,revision=rev,use_safetensors=True,trust_remote_code=False,attn_implementation="eager").eval()
    model.requires_grad_(False)
    cache=encode_spans(model,tok,[x for tr,te,_ in splits.values() for x in tr+te])
    result={}
    for t,(tr,te,counts) in splits.items():
        y=[r["label"] for r in tr];z=[r["label"] for r in te]
        f=lambda r:cache[r["text"],tuple(r["x"]),tuple(r["y"])]
        X=normalize(np.stack([f(r) for r in tr]));V=normalize(np.stack([f(r) for r in te]))
        tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,ngram_range=(1,3))
        A=tf.fit_transform([marked(r) for r in tr]);B=tf.transform([marked(r) for r in te])
        result[t]=dict(counts=counts,arms={})
        for arm,a,b in (("span",X,V),("marked_tfidf13",A,B)):
            m=LogisticRegression(C=10,max_iter=2000,random_state=SEED,class_weight="balanced").fit(a,y)
            p=m.predict(b)
            result[t]["arms"][arm]=dict(train=metrics(y,m.predict(a)),test=metrics(z,p),
                predictions=[dict(**r,prediction=str(v)) for r,v in zip(te,p)])
        # Fixed heuristic independent of sign and model scores; test only.
        asserted=[r for r in te if r["label"].startswith(("forward","reverse"))]
        result[t]["position_baseline"]=dict(n=len(asserted),direction_accuracy=float(np.mean([("forward" if r["x"][0]<r["y"][0] else "reverse")==r["label"][:-1] for r in asserted])),
            constant_negative_accuracy=float(np.mean([r["label"][-1]=="-" for r in asserted])))
    out=Path("artifacts/e5-audit");out.mkdir(parents=True,exist_ok=True)
    (out/"loto.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("LOTO_RESULT "+json.dumps({t:dict(counts=v["counts"],position=v["position_baseline"],arms={a:{k:x[k] for k in ("train","test")} for a,x in v["arms"].items()}) for t,v in result.items()},sort_keys=True))
if __name__=="__main__":run()
