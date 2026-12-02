"""E4.1 controlled L1/L2 diagnostic, not a natural or quantitative SD benchmark."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import hashlib
import json
from pathlib import Path
import sys

import networkx as nx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e3"))
from contract import Evidence, Claim, project, equivalent, motifs

VERSION="e4.1"
NODES=("a","b","c")
# Artificial local-model hypotheses; no claims about actual domain mechanisms.
LEX={
    "commerce":[("customer interest","service capacity","order volume"),("sales activity","staff availability","customer retention")],
    "ecology":[("plant cover","soil moisture","insect activity"),("algal biomass","nutrient availability","fish abundance")],
    "manufacturing":[("machine utilization","work in progress","production throughput"),("maintenance effort","equipment availability","defect rate")],
    "education":[("study effort","learner confidence","course participation"),("teacher availability","student engagement","assignment completion")]
}
TEMPLATES=("active","passive","conditional")
HEADER="In this hypothetical local model, other conditions are held fixed. "
PERMS=list(permutations(NODES))

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def encode(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"))

def canonical(edges, signed=True):
    def mapped(p):
        m=dict(zip(NODES,p))
        return tuple(sorted((m[a],m[b],s if signed else "?") for a,b,s in edges))
    return min(mapped(p) for p in PERMS)

def graph(edges):
    g=nx.DiGraph()
    g.add_nodes_from(NODES)
    for a,b,s in edges:
        g.add_edge(a,b,sign=s)
    return g

def families():
    # Enumerate all weakly connected, loop-free, simple 3-node digraphs
    # with 2 or 3 edges and all sign assignments; quotient by permutation.
    arcs=[(a,b) for a,b in product(NODES,repeat=2) if a!=b]
    unique=set()
    raw=0
    for n in (2,3):
        for links in combinations(arcs,n):
            g=nx.DiGraph()
            g.add_nodes_from(NODES)
            g.add_edges_from(links)
            if not nx.is_weakly_connected(g):
                continue
            for signs in product(("+","-"),repeat=n):
                raw+=1
                unique.add(canonical(tuple((a,b,s) for (a,b),s in zip(links,signs))))
    return raw,sorted(unique)

def graph_id(edges,signed=True):
    return sha(encode(canonical(edges,signed)))[:16]

def clause(a,b,s,t,status="asserted",delay="unknown"):
    if status=="negated":
        return f"A change in {a} has no effect on {b}."
    if status=="uncertain":
        return f"It is uncertain whether {a} affects {b}."
    if status=="association":
        return f"An association between {a} and {b} is reported, without a causal claim."
    if delay=="explicit":
        return f"An increase in {a} {'raises' if s=='+' else 'lowers'} {b} after a delay."
    if t=="active":
        return f"An increase in {a} {'raises' if s=='+' else 'lowers'} {b}."
    if t=="passive":
        return f"{b.capitalize()} is {'increased' if s=='+' else 'decreased'} by an increase in {a}."
    if t=="conditional":
        # Opposite movement of source gives opposite target movement (local sign).
        return f"If {a} decreases, {b} {'decreases' if s=='+' else 'increases'}."
    raise ValueError(t)

def make(edges,domain,lex,t,variant="base"):
    labels=dict(zip(NODES,LEX[domain][lex]))
    original=list(edges)
    specs=[(a,b,s,"asserted","unknown") for a,b,s in original]
    if variant!="base":
        a,b,s,_,_=specs[0]
        if variant=="flip":
            specs[0]=(a,b,"-" if s=="+" else "+","asserted","unknown")
        elif variant=="reverse":
            if any(x==b and y==a for x,y,_,_,_ in specs):
                return None
            specs[0]=(b,a,s,"asserted","unknown")
        elif variant=="omit":
            specs.pop(0)
        elif variant in ("negated","uncertain","association"):
            specs[0]=(a,b,"unknown",variant,"unknown")
        elif variant=="delay":
            specs[0]=(a,b,s,"asserted","explicit")
        else:
            raise ValueError(variant)
    # Parent identity independent of surface grammar. Order is reversed in passive.
    if t=="passive":
        specs=list(reversed(specs))
    text=HEADER
    annotations=[]
    for a,b,s,status,delay in specs:
        sentence=clause(labels[a],labels[b],s,t,status,delay)
        start=len(text)
        text+=sentence+" "
        annotations.append(dict(source=a,target=b,status=status,sign=s,delay=delay,
                                start=start,end=start+len(sentence),quote=sentence))
    text=text.rstrip()
    family=graph_id(edges)
    topology=graph_id(edges,False)
    group=f"{family}:{domain}:{lex}"
    rid=f"{group}:{t}:{variant}"
    h=sha(text)
    claims=[Claim(a["source"],a["target"],a["status"],a["sign"],"hypothesis","model",
                  Evidence(rid,h,a["start"],a["end"],a["quote"]),a["delay"]) for a in annotations]
    g,u=project(dict.fromkeys(NODES,"unknown"),claims,{rid:text},context="hypothesis",attribution="model")
    expected=sorted((a,b,s) for a,b,s,status,_ in specs if status=="asserted")
    observed=sorted((a,b,d["sign"]) for a,b,d in g.edges(data=True))
    if expected!=observed:
        raise AssertionError("oracle mismatch")
    m=motifs(g)
    return dict(id=rid,parent_family=family,parent_topology=topology,group=group,domain=domain,
                lexicon=lex,template=t,variant=variant,text=text,text_sha256=h,variables=labels,
                source="original synthetic hypothetical CLD",rights="original generated research material",
                claims=annotations,observed_edges=observed,observed_signed_id=graph_id(observed),
                observed_topology_id=graph_id(observed,False),motifs=m,
                scope="observed text assertions only; missing link is not falsified",
                underlying_parent_edges=original)

def make_pairs(bases,variants):
    by={r["id"]:r for r in bases}
    pairs=[]
    for a in bases:
        if a["template"]!="active" or a["lexicon"]!=0:
            continue
        other=list(LEX)[(list(LEX).index(a["domain"])+1)%len(LEX)]
        pos=by[f'{a["parent_family"]}:{other}:0:active:base']
        # Same lexical set, sign count and edge count, nonisomorphic directed topology.
        eligible=[b for b in bases if b["domain"]==a["domain"] and b["lexicon"]==0
                  and b["template"]=="active" and b["parent_topology"]!=a["parent_topology"]
                  and len(b["observed_edges"])==len(a["observed_edges"])
                  and Counter(e[2] for e in b["observed_edges"])==Counter(e[2] for e in a["observed_edges"])]
        if eligible:
            neg=min(eligible,key=lambda b:sha(a["id"]+"|"+b["id"]))
            if equivalent(graph(a["observed_edges"]),graph(pos["observed_edges"]),"signed")!="equivalent":
                raise AssertionError("positive mismatch")
            if equivalent(graph(a["observed_edges"]),graph(neg["observed_edges"]),"directed")!="different":
                raise AssertionError("negative mismatch")
            pairs.append(dict(anchor=a["id"],positive=pos["id"],negative=neg["id"],
                              kind="structural_triplet",scope="equal edge/sign counts and vocabulary domain for negative; no natural-domain claim"))
    controls=[]
    for v in variants:
        a=by[v["id"].rsplit(":",1)[0]+":base"]
        controls.append(dict(anchor=a["id"],contrast=v["id"],kind=v["variant"],
                             aligned_equal=a["observed_edges"]==v["observed_edges"],
                             signed_equivalence=equivalent(graph(a["observed_edges"]),graph(v["observed_edges"]),"signed"),
                             topology_equivalence=equivalent(graph(a["observed_edges"]),graph(v["observed_edges"]),"directed")))
    return pairs,controls

def partition(bases,variants):
    # Separate diagnostic regimes, not one aggregate split.
    # IID-like held-out lexical realization groups, same canonical families.
    # Domain/template generalization reuse families deliberately.
    # Joint heldout reserves rows outside train/test as unused, not validation.
    rows=bases+variants
    topologies=sorted({r["parent_topology"] for r in bases})
    reserved_topologies=set(topologies[::3])
    out={}
    rules={
        "lexicon_group":lambda r:"test" if r["lexicon"]==1 else "train",
        "domain":lambda r:"test" if r["domain"]=="education" else "train",
        "template":lambda r:"test" if r["template"]=="conditional" else "train",
        "joint_domain_template":lambda r:"test" if r["domain"]=="education" and r["template"]=="conditional" else ("train" if r["domain"]!="education" and r["template"]!="conditional" else "unused"),
        "unseen_topology":lambda r:"test" if r["parent_topology"] in reserved_topologies else "train",
    }
    for name,rule in rules.items():
        # Mutations are diagnostic pairs only, never training. If anchor train,
        # mutations cannot be evaluated as unseen test. Template/domain regimes
        # intentionally reuse family IDs; no topology generalization claimed.
        train=[r["id"] for r in bases if rule(r)=="train"]
        test=[r["id"] for r in bases if rule(r)=="test"]
        control=[r["id"] for r in variants if rule(r)=="test"]
        out[name]=dict(train=train,test=test,control_test=control,
                       unused=[r["id"] for r in rows if r["id"] not in set(train+test+control)])
    return out

def run(out):
    raw,fs=families()
    bases=[make(e,d,l,t) for e,d,l,t in product(fs,LEX,range(2),TEMPLATES)]
    # Active template controls across all lexicons/domains; all test-only.
    variants=[v for e,d,l,k in product(fs,LEX,range(2),("flip","reverse","omit","negated","uncertain","association","delay"))
              if (v:=make(e,d,l,"active",k)) is not None]
    pairs,controls=make_pairs(bases,variants)
    splits=partition(bases,variants)
    ids=[r["id"] for r in bases+variants]
    assert len(ids)==len(set(ids))
    # Exact text collision check: across full and altered forms record rather
    # than hide duplicates. Contradictory graph labels for same text are fatal.
    by_text=defaultdict(list)
    for r in bases+variants:by_text[r["text_sha256"]].append(r)
    collisions=[v for v in by_text.values() if len(v)>1]
    for v in collisions:
        assert len({encode(r["observed_edges"]) for r in v})==1
    index={r["id"]:r for r in bases+variants}
    checks={}
    for name,s in splits.items():
        train,test=({index[i]["text_sha256"] for i in s[k]} for k in ("train","test"))
        assert not train&test
        testcontrols={index[i]["text_sha256"] for i in s["control_test"]}
        # Mutations can coincide with a different training base graph.
        # Remove those exact-text collisions; keep explicit exclusion counts.
        excluded=[i for i in s["control_test"] if index[i]["text_sha256"] in train]
        s["control_test"]=[i for i in s["control_test"] if i not in set(excluded)]
        s["unused"]+=excluded
        # Topology holdout must not leak the observed topology through a mutation.
        # Report controls as parent-anchored only, not unseen-topology classification.
        checks[name]=dict(train=len(s["train"]),test=len(s["test"]),control_test=len(s["control_test"]),
            excluded_control_text_collision=len(excluded),unused=len(s["unused"]),
            train_families=len({index[i]["parent_family"] for i in s["train"]}),
            test_families=len({index[i]["parent_family"] for i in s["test"]}),
            shared_families=len({index[i]["parent_family"] for i in s["train"]}&{index[i]["parent_family"] for i in s["test"]}))
    out.mkdir(parents=True,exist_ok=True)
    def write(name,obj):
        (out/name).write_text(encode(obj)+"\n",encoding="utf8")
    write("base.json",bases);write("controls.json",variants)
    write("pairs.json",dict(triplets=pairs,contrasts=controls))
    write("splits.json",splits)
    partner=Counter(p["negative"] for p in pairs)
    summary=dict(version=VERSION,raw_labeled_graphs=raw,signed_families=len(fs),
        unsigned_topologies=len({graph_id(e,False) for e in fs}),
        domain_lexicons=sum(map(len,LEX.values())),domains=len(LEX),templates=len(TEMPLATES),
        base_instances=len({r["group"] for r in bases}),base_texts=len(bases),
        control_texts=len(variants),control_types=dict(Counter(r["variant"] for r in variants)),
        distinct_text_hashes=len(by_text),duplicate_text_groups=len(collisions),
        structural_triplets=len(pairs),distinct_negative_partners=len(partner),
        max_negative_reuse=max(partner.values(),default=0),
        splits=checks,scope="synthetic local graph claims; no quantitative SD model, no empirical causality, no independent language validation")
    write("summary.json",summary)
    write("manifest.json",dict(version=VERSION,script_sha256=sha(Path(__file__).read_text()),
        files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.name!="manifest.json" and p.is_file()}))
    print(json.dumps(summary,indent=2,sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("artifacts/e4"))
    run(p.parse_args().out)
