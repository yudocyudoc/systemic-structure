"""E5.3: matched linear vs biaffine head pilot on pinned factorial E5.2.
Gold entity spans, complete eight-query blocks, two seeds; no architecture verdict.
"""
import argparse, collections, hashlib, itertools, json, random, re, sys, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from transformers import AutoModel, AutoTokenizer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e5_repair"))
from factorial import clause, span, marked, metrics
from baselines import MODELS, SEED
ROOT=Path("artifacts/e5-repair")
HASHES={"factorial_records.json":"680d36de1b4f68a6047e2227c50c750101ec3dfff9d231282dc322546892a580",
        "factorial_splits.json":"aad087196ea38f854e147f597c9c37183aa2b351d368e57e245a37121878c522"}
LABELS=("forward+","forward-","reverse+","reverse-")
EPOCHS=16
BLOCK_BATCH=8
DIM=32
ENC_LR=2e-5
HEAD_LR=5e-4
def load_packet():
    for name,h in HASHES.items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h:raise ValueError("factorial packet hash mismatch "+name)
    rows=json.loads((ROOT/"factorial_records.json").read_text())
    return {r["id"]:r for r in rows},json.loads((ROOT/"factorial_splits.json").read_text())

def grouped(rows):
    by=collections.defaultdict(list)
    for r in rows:by[r["block"]].append(r)
    for k,rs in by.items():
        assert len(rs)==8 and collections.Counter(r["label"] for r in rs)==dict.fromkeys(LABELS,2)
        assert len({r["text"] for r in rs})==4
        assert len({(r["source_change"],r["target_change"],r["orientation"]) for r in rs})==8
    return dict(sorted(by.items()))

def entity_names(row):
    return [row["text"][a:b].lower() for a,b in (row["x"],row["y"])]

def rename_block(rs,pool,rng):
    # All eight queries keep the same replacement identities; no test aliases.
    if rng.random()>=.5:return rs
    a,b=rng.sample(pool,2)
    out=[]
    for r in rs:
        t=clause(r["frame"],a,b,r["source_change"],r["target_change"])
        sx,sy=span(t,a),span(t,b)
        x,y=(sx,sy) if r["orientation"]=="forward" else (sy,sx)
        out.append(dict(r,text=t,x=x,y=y))
    return out

def pack(tok,rows):
    texts=sorted({r["text"] for r in rows})
    index={t:i for i,t in enumerate(texts)}
    x=tok(texts,padding=True,return_tensors="pt",return_offsets_mapping=True,truncation=False)
    off=x.pop("offset_mapping")
    if x["input_ids"].shape[1]>128:raise ValueError("length budget")
    ix=torch.tensor([index[r["text"]] for r in rows])
    qoff=off[ix]
    masks=[]
    for key in ("x","y"):
        a=torch.tensor([r[key][0] for r in rows])[:,None]
        b=torch.tensor([r[key][1] for r in rows])[:,None]
        m=(qoff[:,:,1]>a)&(qoff[:,:,0]<b)&(qoff[:,:,1]>qoff[:,:,0])
        if not m.any(1).all():raise ValueError("unaligned span")
        masks.append(m)
    labels=torch.tensor([LABELS.index(r["label"]) for r in rows])
    return x,ix,masks,labels

class Readout(nn.Module):
    def __init__(self,h,arm):
        super().__init__()
        self.left=nn.Linear(h,DIM)
        self.right=nn.Linear(h,DIM)
        self.linear=nn.Linear(2*DIM,4)
        self.arm=arm
        if arm=="biaffine":self.bilinear=nn.Parameter(torch.zeros(4,DIM,DIM))
    def forward(self,a,b):
        x=torch.tanh(self.left(a));y=torch.tanh(self.right(b))
        z=self.linear(torch.cat((x,y),dim=-1))
        if self.arm=="biaffine":z=z+torch.einsum("bi,kij,bj->bk",x,self.bilinear,y)
        return z

class Net(nn.Module):
    def __init__(self,arm):
        super().__init__()
        name,rev=MODELS["modernbert"]
        self.enc=AutoModel.from_pretrained(name,revision=rev,trust_remote_code=False,
            use_safetensors=True,attn_implementation="eager")
        self.head=Readout(self.enc.config.hidden_size,arm)
    def forward(self,x,ix,masks):
        h=self.enc(**x).last_hidden_state[ix]
        pools=[]
        for m in masks:
            w=m.unsqueeze(-1).to(h.dtype)
            pools.append((h*w).sum(1)/w.sum(1))
        return self.head(*pools)

def grammar_oracle(r):
    # Hand-coded grammar baseline; reads actual text and query spans only.
    # Knows all four grammars; not a learned OOD competitor.
    t=" ".join(marked(r).lower().split()).replace(" .",".")
    patterns=[
        (r"a (rise|fall) in ([xy]) causes a (rise|fall) in ([xy])\.",(0,1,2,3)),
        (r"a (rise|fall) in ([xy]) is caused by a (rise|fall) in ([xy])\.",(2,3,0,1)),
        (r"when ([xy]) moves (upward|downward), it drives ([xy]) (up|down)\.",(1,0,3,2)),
        (r"([xy]) is driven (up|down) by ([xy]) moving (upward|downward)\.",(3,2,1,0))
    ]
    for pattern,order in patterns:
        match=re.fullmatch(pattern,t)
        if match:
            u,x,v,y=[match.groups()[i] for i in order]
            assert x!=y
            sign=lambda w:1 if w in {"rise","up","upward"} else -1
            return ("forward" if x=="x" else "reverse")+("+" if sign(u)==sign(v) else "-")
    raise ValueError("oracle cannot parse: "+t)

def summarize(rows,pred):
    y=[r["label"] for r in rows]
    result=metrics(y,pred)
    by=collections.defaultdict(list);pairs=collections.defaultdict(list)
    for r,p in zip(rows,pred):
        by[r["block"]].append((r,p))
        pairs[r["block"],r["text"]].append((r,p))
    result["blocks"]=len(by)
    result["all8"]=sum(all(r["label"]==p for r,p in v) for v in by.values())
    result["all8_rate"]=result["all8"]/len(by)
    result["all_signs"]=sum(all(r["label"][-1]==p[-1] for r,p in v) for v in by.values())
    result["all_directions"]=sum(all(r["label"][:-1]==p[:-1] for r,p in v) for v in by.values())
    result["paired_orientation_consistency"]=sum(v[0][1][:-1]!=v[1][1][:-1] for v in pairs.values())/len(pairs)
    result["paired_sign_consistency"]=sum(v[0][1][-1]==v[1][1][-1] for v in pairs.values())/len(pairs)
    result["quadrants"]={}
    result["by_order"]={}
    for u,v in itertools.product((1,-1),repeat=2):
        idx=[i for i,r in enumerate(rows) if (r["source_change"],r["target_change"])==(u,v)]
        result["quadrants"][f"{u},{v}"]=dict(n=len(idx),sign=float(np.mean([y[i][-1]==pred[i][-1] for i in idx])),joint=float(np.mean([y[i]==pred[i] for i in idx])))
    for order in ("cause_first","effect_first"):
        idx=[i for i,r in enumerate(rows) if r["order"]==order]
        result["by_order"][order]=dict(n=len(idx),direction=float(np.mean([y[i][:-1]==pred[i][:-1] for i in idx])),sign=float(np.mean([y[i][-1]==pred[i][-1] for i in idx])))
    # Block uncertainty is descriptive: blocks share grammar and entity pools.
    vals=np.array([all(r["label"]==p for r,p in v) for v in by.values()],dtype=float)
    rng=np.random.default_rng(SEED)
    result["block_rate_bootstrap_descriptive"]=np.quantile(vals[rng.integers(0,len(vals),(2000,len(vals)))].mean(1),[.025,.975]).tolist()
    return result

def evaluate(net,tok,blocks):
    net.eval();rows=[];pred=[]
    keys=list(blocks)
    with torch.inference_mode():
        for i in range(0,len(keys),BLOCK_BATCH):
            r=[r for k in keys[i:i+BLOCK_BATCH] for r in blocks[k]]
            x,ix,m,y=pack(tok,r)
            p=net(x,ix,m).argmax(-1).tolist()
            rows+=r;pred += [LABELS[j] for j in p]
    return summarize(rows,pred),[dict(id=r["id"],block=r["block"],truth=r["label"],prediction=p) for r,p in zip(rows,pred)]

def run(arm,regime,seed):
    torch.set_num_threads(2);torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    torch.use_deterministic_algorithms(True)
    rows,splits=load_packet();s=splits[regime]
    train=[rows[i] for i in s["train"]];test=[rows[i] for i in s["test"]]
    assert not {r["text"].casefold() for r in train}&{r["text"].casefold() for r in test}
    assert not {r["block"] for r in train}&{r["block"] for r in test}
    pool=sorted({n for r in train for n in entity_names(r)})
    test_names={n for r in test for n in entity_names(r)}
    assert not set(pool)&test_names
    tr=grouped(train);te=grouped(test)
    # Verify annotation consistency with explicit grammar parser before training.
    assert all(grammar_oracle(r)==r["label"] for r in rows.values())
    name,rev=MODELS["modernbert"]
    tok=AutoTokenizer.from_pretrained(name,revision=rev,trust_remote_code=False)
    net=Net(arm);net.requires_grad_(True)
    opt=torch.optim.AdamW([{"params":net.enc.parameters(),"lr":ENC_LR},{"params":net.head.parameters(),"lr":HEAD_LR}],weight_decay=.01,foreach=False)
    start=time.perf_counter();history=[];schedule=[]
    for ep in range(EPOCHS):
        net.train()
        rng=random.Random(seed+ep*1000003)
        keys=list(tr);rng.shuffle(keys)
        losses=[];augmented=0;epoch_fingerprint=hashlib.sha256()
        for j in range(0,len(keys),BLOCK_BATCH):
            records=[]
            for k in keys[j:j+BLOCK_BATCH]:
                r=rename_block(tr[k],pool,rng)
                augmented+=int(r is not tr[k])
                assert all(grammar_oracle(x)==x["label"] for x in r)
                assert not any(n in test_names for x in r for n in entity_names(x))
                records+=r
            assert collections.Counter(r["label"] for r in records)==dict.fromkeys(LABELS,len(records)//4)
            epoch_fingerprint.update(json.dumps([(r["id"],r["text"],r["x"],r["y"]) for r in records],sort_keys=True).encode())
            x,ix,m,y=pack(tok,records);opt.zero_grad(set_to_none=True)
            loss=F.cross_entropy(net(x,ix,m),y)
            loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step()
            losses.append(float(loss.detach()))
        schedule.append(epoch_fingerprint.hexdigest())
        if ep in (0,3,7,11,15):
            met,_=evaluate(net,tok,tr)
            h=dict(epoch=ep+1,steps=len(losses),loss=float(np.mean(losses)),augmented_blocks=augmented,
                   train_f1=met["macro_f1"],train_direction=met["direction_accuracy"],train_sign=met["sign_accuracy"],train_all8=met["all8"])
            history.append(h);print("HEAD_EPOCH "+json.dumps(h),flush=True)
    trainm,trainp=evaluate(net,tok,tr)
    testm,testp=evaluate(net,tok,te)
    payload=dict(arm=arm,regime=regime,seed=seed,model=name,revision=rev,epochs=EPOCHS,blocks_per_batch=BLOCK_BATCH,
        encoder_lr=ENC_LR,head_lr=HEAD_LR,projection_dim=DIM,
        trainable_params=sum(p.numel() for p in net.parameters()),head_params=sum(p.numel() for p in net.head.parameters()),
        packet_hashes=HASHES,train_entities=pool,test_entities=sorted(test_names),schedule=schedule,history=history,
        seconds=time.perf_counter()-start,train=trainm,test=testm,train_predictions=trainp,test_predictions=testp,
        grammar_oracle=dict(correct=len(rows),n=len(rows),scope="all known grammars hand coded"),
        scope="asserted gold spans only; synthetic exploratory split reused; no claim of natural generalization")
    out=Path("artifacts/e5-heads");out.mkdir(parents=True,exist_ok=True)
    (out/"results.json").write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    print("HEAD_RESULT "+json.dumps({k:v for k,v in payload.items() if k not in ("train_predictions","test_predictions","schedule","train_entities","test_entities")},sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--arm",choices=("linear","biaffine"),required=True)
    p.add_argument("--regime",choices=("joint_A","joint_B"),required=True)
    p.add_argument("--seed",type=int,required=True)
    a=p.parse_args();run(a.arm,a.regime,a.seed)
