"""Posthoc lexical ablation; transformed train/test collisions are explicit."""
import collections,hashlib,re,random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,accuracy_score
from baselines import load,render,words,REGIMES,SEED

def transform(r,mode):
    t=render(r,"shuffled")
    if mode=="raw":return t
    ids=["entitya","entityb","entityc"]
    if mode=="random_slot":
        random.Random(SEED+int(hashlib.sha256(r["id"].encode()).hexdigest()[:16],16)).shuffle(ids)
    for (_,name),v in zip(sorted(r["variables"].items()),ids):
        t=re.sub(r"(?<!\w)"+re.escape(name)+r"(?!\w)","entity" if mode=="same_token" else v,t,flags=re.I)
    return t

def run():
    rows,packet=load()
    for k in REGIMES:
        tr=[rows[i] for i in packet[k]["train"]];te=[rows[i] for i in packet[k]["test"]]
        for mode in ("raw","canonical_slot","random_slot","same_token"):
            a=[transform(r,mode) for r in tr];b=[transform(r,mode) for r in te]
            tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,ngram_range=(1,3))
            X=tf.fit_transform(a);Y=tf.transform(b);out={}
            for target in ("parent_topology","parent_family"):
                c=LogisticRegression(C=1,max_iter=2000,random_state=SEED).fit(X,[r[target] for r in tr])
                p=c.predict(Y);y=[r[target] for r in te]
                out[target]=[round(float(f1_score(y,p,average="macro")),5),round(float(accuracy_score(y,p)),5)]
            print(k,mode,"exact_train_collision",sum(x in set(a) for x in b),"n",len(b),"macro_f1/accuracy",out)
if __name__=="__main__":run()
