"""E3 v0.1: exact oracles for *annotated* local causal claims, not text inference."""
from dataclasses import dataclass
from collections import defaultdict
from itertools import combinations
import hashlib
import networkx as nx

STATUSES = {"asserted","negated","uncertain","association","unresolved"}
SIGNS = {"+","-","unknown"}
ROLES = {"stock","rate","auxiliary","unknown"}
DELAYS = {"explicit","explicit_none","unknown"}

@dataclass(frozen=True)
class Evidence:
    document: str
    sha256: str
    start: int
    end: int
    quote: str

    def check(self, text):
        if not self.document or hashlib.sha256(text.encode()).hexdigest()!=self.sha256:
            raise ValueError("document identity mismatch")
        if not (0<=self.start<self.end<=len(text)) or text[self.start:self.end]!=self.quote:
            raise ValueError("invalid evidence span")

@dataclass(frozen=True)
class Claim:
    source: str
    target: str
    status: str
    sign: str
    context: str
    attribution: str
    evidence: Evidence
    delay: str = "unknown"

def project(nodes, claims, documents, *, context, attribution):
    """One specified model/context and speaker only. Keep rejected claims outside graph.
    A graph describes supported assertions, not all edges in the world.
    Contradictory statuses/signs are unresolved and never silently reconciled.
    """
    if not context or not attribution:
        raise ValueError("context/attribution required")
    g=nx.DiGraph()
    for n,role in nodes.items():
        if not n or role not in ROLES:
            raise ValueError("invalid node")
        g.add_node(n,role=role)
    grouped=defaultdict(list)
    for c in claims:
        if c.source not in nodes or c.target not in nodes or c.status not in STATUSES or c.sign not in SIGNS or c.delay not in DELAYS:
            raise ValueError("invalid claim")
        if not c.context or not c.attribution:
            raise ValueError("missing context/attribution")
        c.evidence.check(documents[c.evidence.document])
        if c.status!="asserted" and (c.sign!="unknown" or c.delay!="unknown"):
            raise ValueError("unaccepted claim cannot establish sign/delay")
        if (c.context,c.attribution)==(context,attribution):
            grouped[c.source,c.target].append(c)
    unresolved={}
    for (u,v),cs in sorted(grouped.items()):
        asserted=[c for c in cs if c.status=="asserted"]
        statuses={c.status for c in cs}
        if not asserted or "negated" in statuses:
            unresolved[u,v]=sorted(statuses)
            continue
        signs={c.sign for c in asserted}-{ "unknown" }
        delays={c.delay for c in asserted}-{ "unknown" }
        g.add_edge(u,v,sign=next(iter(signs)) if len(signs)==1 else "unknown",
                   delay=next(iter(delays)) if len(delays)==1 else "unknown",
                   sign_conflict=len(signs)>1,delay_conflict=len(delays)>1)
    return g,unresolved

def equivalent(a,b,level="directed"):
    """Exact whole-graph match; partial signed/typed labels give three-valued result.
    'different' means no compatible bijection, not proven difference of real systems.
    """
    if level not in {"directed","signed","typed"}:
        raise ValueError("unsupported level")
    if level=="directed":
        return "equivalent" if nx.is_isomorphic(a,b) else "different"
    def compatible(x,y,key):
        return x.get(key,"unknown")=="unknown" or y.get(key,"unknown")=="unknown" or x[key]==y[key]
    keys=("sign",) if level=="signed" else ("sign","delay")
    edge=lambda x,y: all(compatible(x,y,k) for k in keys)
    node=None if level=="signed" else lambda x,y: compatible(x,y,"role")
    if not nx.is_isomorphic(a,b,edge_match=edge,node_match=node):
        return "different"
    incomplete=any(d.get(k,"unknown")=="unknown" for g in (a,b) for _,_,d in g.edges(data=True) for k in keys)
    if level=="typed":
        incomplete|=any(d.get("role","unknown")=="unknown" for g in (a,b) for _,d in g.nodes(data=True))
    return "unresolved" if incomplete else "equivalent"

def motifs(g,*,max_cycle_length=5,cycle_cap=1000):
    """Induced triads exclude self-loops; cycles include self-loops and chords.
    Cap is a bound on enumerated cycles, not proof of their absence.
    """
    if max_cycle_length<1 or cycle_cap<1:
        raise ValueError("positive bounds required")
    h=g.copy()
    h.remove_edges_from(list(nx.selfloop_edges(h)))
    triads=[]
    names={"021C":"chain","021D":"fork","021U":"join","030T":"transitive","030C":"directed_triangle"}
    for ns in combinations(sorted(h),3):
        t=nx.triad_type(h.subgraph(ns).copy())
        if t in names:
            triads.append({"nodes":list(ns),"kind":names[t]})
    cycles=[]
    truncated=False
    for i,cycle in enumerate(nx.simple_cycles(g,length_bound=max_cycle_length)):
        if i>=cycle_cap:
            truncated=True
            break
        edges=list(zip(cycle,cycle[1:]+cycle[:1]))
        signs=[g[u][v].get("sign","unknown") for u,v in edges]
        polarity="unknown" if "unknown" in signs else ("B" if signs.count("-")%2 else "R")
        # canonical rotation, not reversal
        cycle=min(cycle[i:]+cycle[:i] for i in range(len(cycle)))
        cycles.append({"nodes":cycle,"polarity":polarity})
    return {"triads":triads,"cycles":sorted(cycles,key=lambda c:c["nodes"]),
            "cycle_exists":not nx.is_directed_acyclic_graph(g),
            "cycle_length_bound":max_cycle_length,"cycle_cap":cycle_cap,"truncated":truncated}
