"""Training-only controlled fit of original global readout. Fixed small sample.
No test inference or architecture selection; 24 epochs, weighted CE, separate LR."""
import argparse,collections,json,random,sys,time
from pathlib import Path
import numpy as np,torch
from sklearn.metrics import f1_score
from transformers import AutoTokenizer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5_audit"))
from instrumented import Net,prepared,pack,decode
from baselines import load,MODELS,SEED,digest
EPOCHS=24
BATCH=8
def run(binding):
    torch.set_num_threads(2);torch.manual_seed(SEED);random.seed(SEED);np.random.seed(SEED)
    rows,packet=load();s=packet["retrieval_two_domains"]
    # 38 families, one row per family then stable fill to 48. No test rows.
    pool=[rows[i] for i in s["train"]];groups=collections.defaultdict(list)
    for r in pool:groups[r["parent_family"]].append(r)
    rank=lambda r:digest(str(SEED)+r["id"])
    sample=[min(v,key=rank) for _,v in sorted(groups.items())]
    used={r["id"] for r in sample}
    sample+=sorted((r for r in pool if r["id"] not in used),key=rank)[:48-len(sample)]
    assert len(sample)==48 and len({r["id"] for r in sample})==48 and not {r["id"] for r in sample}&set(s["test"])
    name,rev=MODELS["modernbert"]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    net=Net("global");net.requires_grad_(True)
    opt=torch.optim.AdamW([{"params":net.enc.parameters(),"lr":2e-5},{"params":net.head.parameters(),"lr":5e-4}],weight_decay=.01,foreach=False)
    labels=[v for r in sample for v in prepared(r,SEED,0)["target"]]
    counts=np.bincount(labels,minlength=3);weight=torch.tensor(len(labels)/(3*counts),dtype=torch.float32)
    def evaluate(epoch):
        net.eval();truth=[];pred=[];exact=0;loss=[];ps=[]
        with torch.inference_mode():
            for i in range(0,len(sample),BATCH):
                rr=sample[i:i+BATCH];pr=[prepared(r,SEED,epoch) for r in rr]
                x,m,y=pack(tok,pr);logits,_=net(x,m);p=logits.argmax(-1)
                loss.append(float(torch.nn.functional.cross_entropy(logits.reshape(-1,3),y.reshape(-1),weight=weight)))
                truth.extend(y.flatten().tolist());pred.extend(p.flatten().tolist());exact+=int((p==y).all(1).sum())
                ps.extend(dict(id=r["id"],order=q["order"],truth=t,pred=v) for r,q,t,v in zip(rr,pr,y.tolist(),p.tolist()))
        return dict(edge_f1=float(f1_score(truth,pred,labels=[1,2],average="macro",zero_division=0)),exact=exact/len(sample),
            weighted_ce=float(np.mean(loss)),pred_counts=dict(collections.Counter(pred)),predictions=ps)
    history=[];start=time.perf_counter()
    for epoch in range(EPOCHS):
        net.train();rr=sample.copy();random.Random(SEED+epoch).shuffle(rr)
        losses=[]
        for i in range(0,len(rr),BATCH):
            pr=[prepared(r,SEED,0 if binding=="fixed" else epoch) for r in rr[i:i+BATCH]]
            x,m,y=pack(tok,pr);opt.zero_grad(set_to_none=True);logits,_=net(x,m)
            loss=torch.nn.functional.cross_entropy(logits.reshape(-1,3),y.reshape(-1),weight=weight)
            loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step();losses.append(float(loss.detach()))
        if epoch in (0,1,3,7,11,15,19,23):
            fit=evaluate(0 if binding=="fixed" else epoch)
            row=dict(epoch=epoch+1,optimization_loss=float(np.mean(losses)),**{k:v for k,v in fit.items() if k!="predictions"})
            history.append(row);print("OVERFIT_EPOCH "+json.dumps(row),flush=True)
    final=evaluate(0 if binding=="fixed" else EPOCHS-1)
    other=evaluate(EPOCHS+1)
    payload=dict(binding=binding,seed=SEED,n=len(sample),families=len(groups),epochs=EPOCHS,steps=EPOCHS*len(sample)//BATCH,
         class_counts=counts.tolist(),class_weights=weight.tolist(),history=history,
         final_fit=final,alternate_binding=other,seconds=time.perf_counter()-start,ids=[r["id"] for r in sample],
         criterion="final train signed-edge F1 >= .99 and anchored exact >= .95 (not capacity proof)",
         scope="training-only memorization/optimization control, not OOD")
    out=Path("artifacts/e5-repair");out.mkdir(parents=True,exist_ok=True)
    (out/"overfit.json").write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n")
    print("OVERFIT_RESULT "+json.dumps({**{k:v for k,v in payload.items() if k not in ("final_fit","alternate_binding","ids")},"final_fit":{k:v for k,v in final.items() if k!="predictions"},"alternate_binding":{k:v for k,v in other.items() if k!="predictions"}},sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--binding",choices=("fixed","rotating"),required=True);run(p.parse_args().binding)
