"""E5.1b: controlled full-weight adaptation smoke/pilot, not architecture verdict."""
import argparse,collections,hashlib,json,random,re,sys,time
from pathlib import Path
from itertools import permutations
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.metrics import f1_score,accuracy_score
from transformers import AutoTokenizer,AutoModel
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5"))
from baselines import load,render,MODELS,REGIMES,stats,digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e4"))
from corpus import graph_id,NODES
from eval_packet import triplets
REGIMES=tuple(REGIMES)+("passive",)

def selected_split(rows,packet,regime):
    if regime!="passive":return packet[regime]
    tr=[r["id"] for r in rows.values() if r["template"]!="passive"]
    te=[r["id"] for r in rows.values() if r["template"]=="passive"]
    return dict(train=tr,test=te,triplets=triplets([rows[i] for i in te])[0])
ARCS=list(permutations(NODES,2))
SLOTS=list(permutations(range(3),2))
LABEL={"0":0,"+":1,"-":2}
EPOCHS=2
BATCH=12
LR=2e-5

def prepared(row,seed,epoch,rotate=False):
    body=render(row,"shuffled")
    order=list(NODES)
    # Known identity roster in both arms, neutral slot order randomized.
    random.Random(seed+epoch*1000003+int(digest(body)[:16],16)).shuffle(order)
    if rotate:order=order[1:]+order[:1]
    prefix="Variable roster in slot order: "+" | ".join(row["variables"][v] for v in order)+". "
    text=prefix+body
    spans=[]
    for v in order:
        label=row["variables"][v]
        hits=[(len(prefix)+m.start(),len(prefix)+m.end()) for m in re.finditer(r"(?<!\w)"+re.escape(label)+r"(?!\w)",body,re.IGNORECASE)]
        if not hits:raise ValueError("missing roster entity in complete base")
        spans.append(hits)
    edges={(a,b):s for a,b,s in row["observed_edges"]}
    target=[LABEL[edges.get((order[i],order[j]),"0")] for i,j in SLOTS]
    return dict(id=row["id"],text=text,spans=spans,order=order,target=target)

def pack(tok,rows):
    x=tok([r["text"] for r in rows],padding=True,return_tensors="pt",return_offsets_mapping=True,truncation=False)
    off=x.pop("offset_mapping")
    if x["input_ids"].shape[1]>256:raise ValueError("length budget exceeded")
    masks=torch.zeros(len(rows),3,off.shape[1],dtype=torch.bool)
    for b,r in enumerate(rows):
        for j,hits in enumerate(r["spans"]):
            for a,c in hits:
                masks[b,j]|=(off[b,:,1]>a)&(off[b,:,0]<c)&(off[b,:,1]>off[b,:,0])
    if not masks.any(-1).all():raise ValueError("span token alignment")
    return x,masks,torch.tensor([r["target"] for r in rows],dtype=torch.long)

class Net(nn.Module):
    def __init__(self,arm):
        super().__init__()
        name,rev=MODELS["modernbert"]
        self.enc=AutoModel.from_pretrained(name,revision=rev,trust_remote_code=False,
            use_safetensors=True,attn_implementation="eager")
        self.arm=arm
        h=self.enc.config.hidden_size
        if arm=="span":
            self.head=nn.Sequential(nn.LayerNorm(2*h),nn.Linear(2*h,3))
        else:
            self.head=nn.Sequential(nn.LayerNorm(h),nn.Linear(h,18))
    def forward(self,x,masks):
        h=self.enc(**x).last_hidden_state
        am=x["attention_mask"].unsqueeze(-1)
        pooled=(h*am).sum(1)/am.sum(1)
        if self.arm=="span":
            w=masks.to(h.dtype)
            p=torch.bmm(w,h)/w.sum(-1,keepdim=True)
            features=torch.stack([torch.cat((p[:,i],p[:,j]),-1) for i,j in SLOTS],dim=1)
            logits=self.head(features)
        else:
            logits=self.head(pooled).reshape(-1,6,3)
        return logits,F.normalize(pooled,dim=1)

def batches(train,ts,seed,epoch):
    rng=random.Random(seed+epoch)
    by={r["id"]:r for r in train}
    candidates=list(ts);rng.shuffle(candidates)
    used=set();families=set();groups=[]
    for t in candidates:
        ids=[t[k] for k in ("anchor","positive","negative")]
        f=by[ids[0]]["parent_family"]
        if f in families or used.intersection(ids):continue
        families.add(f);used.update(ids);groups.append(ids)
    remaining=[r["id"] for r in train if r["id"] not in used];rng.shuffle(remaining)
    # Pack intact train-only triplets, then remaining records exactly once.
    out=[]
    for i in range(0,len(groups),BATCH//3):
        gs=groups[i:i+BATCH//3]
        ids=[v for g in gs for v in g]
        n=len(gs)
        while len(ids)<BATCH and remaining:ids.append(remaining.pop())
        out.append((ids,n))
    for i in range(0,len(remaining),BATCH):out.append((remaining[i:i+BATCH],0))
    rng.shuffle(out)
    flat=[i for ids,_ in out for i in ids]
    assert len(flat)==len(train) and set(flat)==set(by)
    return out

def decode(order,labels):
    return sorted((order[i],order[j],"+" if v==1 else "-") for (i,j),v in zip(SLOTS,labels) if v)

def evaluate(net,tok,test,s,seed,rotate=False):
    net.eval();records=[];vec={}
    with torch.inference_mode():
        for j in range(0,len(test),BATCH):
            rr=test[j:j+BATCH]
            p=[prepared(r,seed,0,rotate) for r in rr]
            x,m,y=pack(tok,p)
            logits,z=net(x,m)
            pred=logits.argmax(-1).tolist()
            signs=(logits[...,1:].argmax(-1)+1).tolist()
            for row,pr,pp,g,v,sp in zip(rr,p,pred,y.tolist(),z.cpu().numpy(),signs):
                e=decode(pr["order"],pp);truth=sorted(map(tuple,row["observed_edges"]))
                records.append(dict(id=row["id"],family=row["parent_family"],truth=truth,pred=e,
                    l1_true=graph_id(truth,False),l1_pred=graph_id(e,False),
                    l2_true=graph_id(truth),l2_pred=graph_id(e),
                    slot_truth=g,slot_pred=pp,slot_sign_pred=sp))
                vec[row["id"]]=v
    result={}
    for k in ("l1","l2"):
        y=[r[k+"_true"] for r in records];p=[r[k+"_pred"] for r in records]
        result[k]=dict(accuracy=float(accuracy_score(y,p)),macro_f1=float(f1_score(y,p,labels=sorted(set(y)),average="macro",zero_division=0)),
            outside_true_classes=sum(z not in set(y) for z in p))
    result["anchored_exact"]=sum(r["truth"]==r["pred"] for r in records)/len(records)
    y=np.ravel([r["slot_truth"] for r in records]);p=np.ravel([r["slot_pred"] for r in records])
    result["edge_macro_f1_signed"]=float(f1_score(y,p,labels=[1,2],average="macro",zero_division=0))
    result["edge_accuracy_including_absent"]=float(accuracy_score(y,p))
    from sklearn.metrics import confusion_matrix
    sp=np.ravel([r["slot_sign_pred"] for r in records]); present=y!=0
    result["present_edge_recall"]=float(np.mean(p[present]!=0))
    result["sign_end_to_end"]=float(np.mean(p[present]==y[present]))
    result["sign_forced_present"]=float(np.mean(sp[present]==y[present]))
    result["sign_confusion_end_to_end"]=confusion_matrix(y[present],p[present],labels=[0,1,2]).tolist()
    result["sign_confusion_forced"]=confusion_matrix(y[present],sp[present],labels=[1,2]).tolist()
    result["predicted_edge_count"]=dict(collections.Counter(len(r["pred"]) for r in records))
    result["by_edge_count"]={}
    for count in (2,3):
        subset=[r for r in records if len(r["truth"])==count]
        z={}
        for key in ("l1","l2"):
            yt=[r[key+"_true"] for r in subset];pt=[r[key+"_pred"] for r in subset]
            z[key]=dict(accuracy=float(accuracy_score(yt,pt)),macro_f1=float(f1_score(yt,pt,labels=sorted(set(yt)),average="macro",zero_division=0)))
        result["by_edge_count"][str(count)]=dict(n=len(subset),**z)
    by={r["id"]:r for r in records}
    deltas=[];graph_deltas=[];per=[]
    for t in s["triplets"]:
        a,b,c=[t[k] for k in ("anchor","positive","negative")]
        ap=float(vec[a]@vec[b]);an=float(vec[a]@vec[c])
        gp=int(by[a]["l2_pred"]==by[b]["l2_pred"]);gn=int(by[a]["l2_pred"]==by[c]["l2_pred"])
        f=by[a]["family"];deltas.append((ap-an,f));graph_deltas.append((gp-gn,f))
        per.append(dict(anchor=a,positive=b,negative=c,ap=ap,an=an,graph_ap=gp,graph_an=gn))
    result["pooled_delta"]=stats(deltas)
    result["predicted_graph_delta"]=stats(graph_deltas)
    return result,records,per

def run(regime,arm,seed):
    torch.set_num_threads(2);torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    rows,packet=load();s=selected_split(rows,packet,regime)
    train=[rows[i] for i in s["train"]];test=[rows[i] for i in s["test"]]
    assert not {r["text_sha256"] for r in train}&{r["text_sha256"] for r in test}
    train_ts=triplets(train)[0]
    assert train_ts and all({t[k] for k in ("anchor","positive","negative")}<=set(s["train"]) for t in train_ts)
    name,rev=MODELS["modernbert"]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    net=Net(arm);net.requires_grad_(True)
    params=sum(p.numel() for p in net.parameters() if p.requires_grad)
    opt=torch.optim.AdamW(net.parameters(),lr=LR,weight_decay=.01,foreach=False)
    train_by={r["id"]:r for r in train}
    history=[];start=time.perf_counter()
    for epoch in range(EPOCHS):
        net.train();losses=[];metrics=[];ntrip=0
        for ids,k in batches(train,train_ts,seed,epoch):
            x,m,y=pack(tok,[prepared(train_by[i],seed,epoch) for i in ids])
            opt.zero_grad(set_to_none=True)
            pred,z=net(x,m)
            ce=F.cross_entropy(pred.reshape(-1,3),y.reshape(-1))
            aux=ce.new_zeros(())
            if arm=="global_metric" and k:
                t=z[:k*3].reshape(k,3,-1)
                aux=F.relu(.1-(t[:,0]*t[:,1]).sum(1)+(t[:,0]*t[:,2]).sum(1)).mean()
            loss=ce+aux
            loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.0);opt.step()
            losses.append(float(ce.detach()));metrics.append(float(aux.detach()));ntrip+=k
        history.append(dict(epoch=epoch+1,steps=len(losses),train_ce=float(np.mean(losses)),train_metric_loss=float(np.mean(metrics)),matched_train_triplets=ntrip))
        print("TRAIN_EPOCH "+json.dumps(history[-1]),flush=True)
    elapsed=time.perf_counter()-start
    # Final train predictions under evaluation mode and fixed roster protocol.
    train_res,train_records,_=evaluate(net,tok,train,dict(triplets=train_ts),seed)
    res,records,per=evaluate(net,tok,test,s,seed)
    rotated,rr,_=evaluate(net,tok,test,s,seed,True)
    assert [r["id"] for r in records]==[r["id"] for r in rr]
    consistency=sum(a["pred"]==b["pred"] for a,b in zip(records,rr))/len(records)
    payload=dict(arm=arm,regime=regime,seed=seed,train=len(train),test=len(test),epochs=EPOCHS,lr=LR,
        batch=BATCH,trainable_parameters=params,model=name,revision=rev,seconds_training=elapsed,
        history=history,train_results=train_res,results=res,roster_rotated=rotated,anchored_roster_consistency=consistency,
        train_predictions=train_records,
        predictions=records,rotated_predictions=rr,triplets=per,
        scope="known entity roster and literal body spans, full context token states; no segmentation/linking claim; one fixed-budget seed")
    out=Path("artifacts/e5-audit/adapt");out.mkdir(parents=True,exist_ok=True)
    (out/"results.json").write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n")
    print("ADAPT_RESULT "+json.dumps({k:v for k,v in payload.items() if k not in ("predictions","train_predictions","rotated_predictions","triplets")},sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--regime",choices=REGIMES,required=True);p.add_argument("--arm",choices=("global","global_metric","span"),required=True);p.add_argument("--seed",type=int,default=20261202)
    a=p.parse_args();run(a.regime,a.arm,a.seed)
