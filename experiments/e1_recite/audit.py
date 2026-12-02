"""Deterministic descriptive audit of the pinned, unsigned ReCITE benchmark."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations, islice
import json
from pathlib import Path
import platform
import re
import statistics
import unicodedata
import urllib.request

import networkx as nx
import pyarrow
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
CYCLE_LENGTH = 5
CYCLE_CAP = 2000
MOTIF_SAMPLE_CAP = 3


def digest(data):
    return hashlib.sha256(data).hexdigest()


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def graph_from(row):
    nodes = row["nodes"]
    edges = [(e["source"], e["target"]) for e in row["edges"]]
    if any(not isinstance(n, str) or not n.strip() for n in nodes):
        raise ValueError("invalid node")
    if any(a not in nodes or b not in nodes for a, b in edges):
        raise ValueError("edge endpoint not declared")
    g = nx.DiGraph()
    g.add_nodes_from(sorted(set(nodes)))
    g.add_edges_from(sorted(set(edges)))
    return g, len(nodes)-len(set(nodes)), len(edges)-len(set(edges))


def cycle_counts(g, cap=CYCLE_CAP):
    cycles = list(islice(nx.simple_cycles(g, length_bound=CYCLE_LENGTH), cap+1))
    return dict(Counter(map(len, cycles[:cap]))), len(cycles)>cap


def invariant(g):
    return (len(g), g.number_of_edges(), tuple(sorted(g.in_degree(n) for n in g)),
            tuple(sorted(g.out_degree(n) for n in g)),
            tuple(sorted(map(len, nx.strongly_connected_components(g)))))


def full_iso_pairs(graphs):
    buckets = defaultdict(list)
    for key,g in graphs.items():
        buckets[invariant(g)].append(key)
    return [(a,b) for bucket in buckets.values() for a,b in combinations(bucket,2)
            if nx.is_isomorphic(graphs[a],graphs[b])]


def motif_examples(g):
    # Connected induced triads; exact triad census counts are separate.
    # Enumerate triples connected through at least one center in undirected projection.
    # Bound retained witnesses per graph/type, not the census.
    u = g.to_undirected()
    seen = set()
    result = defaultdict(list)
    for center in sorted(u):
        for a,b in combinations(sorted(set(u[center])-{center}), 2):
            triple = tuple(sorted((center,a,b)))
            if triple in seen:
                continue
            seen.add(triple)
            h = g.subgraph(triple).copy()
            h.remove_edges_from(list(nx.selfloop_edges(h)))
            typ = nx.triad_type(h)
            if len(result[typ]) < MOTIF_SAMPLE_CAP:
                result[typ].append(triple)
    return result


def domain_sets(rows):
    labels=[set(row["domains"]) for row in rows]
    universal=set.intersection(*labels) if labels else set()
    return universal, {row["id"]: set(row["domains"])-universal for row in rows}


def domain_disjoint(a,b):
    return bool(a and b) and not a & b


def summarize(xs):
    return {"min":min(xs), "median":statistics.median(xs), "max":max(xs),
            "mean":statistics.mean(xs)}


def write_json(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")


def write_csv(path, rows):
    if not rows:
        path.write_text("",encoding="utf8")
        return
    with path.open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def run(path, out, source):
    raw=path.read_bytes()
    if len(raw)!=source["bytes"] or digest(raw)!=source["sha256"]:
        raise ValueError("source bytes/hash mismatch")
    table=pq.read_table(path)
    rows=sorted(table.to_pylist(),key=lambda r:r["id"])
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("duplicate IDs")
    graphs,meta,witnesses={}, {}, {}
    records=[]
    triads=Counter()
    for row in rows:
        key=row["id"]
        g,dn,de=graph_from(row)
        graphs[key]=g
        meta[key]=row
        scc=list(nx.strongly_connected_components(g))
        cc,truncated=cycle_counts(g)
        h=g.copy()
        h.remove_edges_from(list(nx.selfloop_edges(h)))
        census=nx.triadic_census(h)
        triads.update(census)
        witnesses[key]=motif_examples(g)
        explicit=json.loads(row["node_explicitness"])
        labels=Counter(explicit.values())
        text=norm(row["input_text"] or "")
        names=Counter(norm(n) for n in g)
        literal=sum(bool(re.search(r"(?<!\w)"+re.escape(norm(n))+r"(?!\w)",text)) for n in g)
        records.append(dict(id=key,url=row["url"],source=row["source"],domains=json.dumps(row["domains"]),
            nodes=len(g),edges=g.number_of_edges(),reported_nodes=row["num_nodes"],reported_edges=row["num_edges"],
            duplicate_nodes=dn,duplicate_edges=de,normalized_name_collisions=sum(v-1 for v in names.values()),
            self_loops=nx.number_of_selfloops(g),density=nx.density(g),max_indegree=max(dict(g.in_degree()).values(),default=0),
            max_outdegree=max(dict(g.out_degree()).values(),default=0),scc=len(scc),largest_scc=max(map(len,scc),default=0),
            cyclic=not nx.is_directed_acyclic_graph(g),bounded_cycle_counts=json.dumps(cc,sort_keys=True),
            cycle_cap_hit=truncated,triad_census=json.dumps(census,sort_keys=True),text_chars=len(row["input_text"] or ""),
            text_sha256=digest((row["input_text"] or "").encode()),literal_node_mentions=literal,
            node_explicitness_1=labels[1],node_explicitness_2=labels[2],node_explicitness_3=labels[3],
            explicitness_keys_match=set(explicit)==set(g)))
    universal, residual=domain_sets(rows)
    def strict_disjoint(a,b):
        return domain_disjoint(set(meta[a]["domains"]),set(meta[b]["domains"]))
    def disjoint(a,b):
        return domain_disjoint(residual[a],residual[b])
    def independent(a,b):
        return meta[a]["url"]!=meta[b]["url"] and norm(meta[a]["title"])!=norm(meta[b]["title"])
    full=[dict(a=a,b=b,disjoint_domains=strict_disjoint(a,b),disjoint_secondary_labels=disjoint(a,b),different_articles=independent(a,b)) for a,b in full_iso_pairs(graphs)]
    # Candidate triplets matched on induced triad edge count, distinct article.
    # The negative motif is different, not a claim of absent causal influence.
    candidates=[]
    for a in graphs:
        for typ, triples in sorted(witnesses[a].items()):
            pos=next((b for b in graphs if b!=a and independent(a,b) and disjoint(a,b) and typ in witnesses[b]),None)
            if pos is None:
                continue
            anchor=triples[0]
            count=lambda k,t: sum(1 for x,y in graphs[k].subgraph(t).edges if x!=y)
            m=count(a,anchor)
            negative=next(((b,t,ts[0]) for b in graphs if b not in (a,pos) and independent(a,b) and independent(pos,b)
                and residual[a] & residual[b]
                for t,ts in sorted(witnesses[b].items()) if t!=typ and count(b,ts[0])==m),None)
            if negative is None:
                continue
            b,t,triple=negative
            def witness(k,nodes,kind):
                return dict(id=k,url=meta[k]["url"],domains=meta[k]["domains"],triad_type=kind,
                    nodes=list(nodes),edges=sorted((x,y) for x,y in graphs[k].subgraph(nodes).edges if x!=y))
            candidates.append(dict(anchor=witness(a,anchor,typ),positive=witness(pos,witnesses[pos][typ][0],typ),
                negative=witness(b,triple,t),status="GRAPH_ONLY_UNVERIFIED_TEXT",
                matching="3 nodes; equal edge count; positive disjoint non-universal domain labels; negative overlapping non-universal label; not independent domains"))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/"graphs.csv",records)
    write_json(out/"full_isomorphism.json",full)
    write_json(out/"motif_triplets.json",candidates)
    duplicate_groups={}
    for field in ("url","text_sha256"):
        groups=defaultdict(list)
        for r in records: groups[r[field]].append(r["id"])
        duplicate_groups[field]=[v for v in groups.values() if len(v)>1]
    summary=dict(graphs=len(rows),cyclic=sum(r["cyclic"] for r in records),
        nodes=summarize([r["nodes"] for r in records]),edges=summarize([r["edges"] for r in records]),
        density=summarize([r["density"] for r in records]),text_chars=summarize([r["text_chars"] for r in records]),
        sources=dict(Counter(r["source"] for r in rows)),
        domains=dict(Counter(d for r in rows for d in r["domains"])),
        graph_count_mismatches=sum(r["nodes"]!=r["reported_nodes"] or r["edges"]!=r["reported_edges"] for r in records),
        self_loop_graphs=sum(bool(r["self_loops"]) for r in records),
        duplicate_node_graphs=sum(bool(r["duplicate_nodes"]) for r in records),
        duplicate_edge_graphs=sum(bool(r["duplicate_edges"]) for r in records),
        normalized_collision_graphs=sum(bool(r["normalized_name_collisions"]) for r in records),
        empty_text_graphs=sum(not r["text_chars"] for r in records),
        explicitness_key_mismatches=sum(not r["explicitness_keys_match"] for r in records),
        duplicate_groups=duplicate_groups,cycle_length_bound=CYCLE_LENGTH,cycle_cap=CYCLE_CAP,
        cycle_cap_graphs=sum(r["cycle_cap_hit"] for r in records),triad_counts=dict(triads),
        full_iso_pairs=len(full),full_iso_disjoint_domain_pairs=sum(p["disjoint_domains"] and p["different_articles"] for p in full),
        universal_domain_labels=sorted(universal),no_secondary_label_graphs=sum(not x for x in residual.values()),
        full_iso_disjoint_secondary_label_pairs=sum(p["disjoint_secondary_labels"] and p["different_articles"] for p in full),
        connected_triad_graph_prevalence=dict(Counter(t for w in witnesses.values() for t in w)),
        graph_only_triplets=len(candidates),triplet_anchor_graphs=len({c["anchor"]["id"] for c in candidates}),
        text_verified_triplets=0,scope="unsigned annotated directed topology; not empirical causality or text-supported labels")
    write_json(out/"summary.json",summary)
    write_json(out/"manifest.json",dict(source=source,observed_sha256=digest(raw),observed_bytes=len(raw),
        schema=str(table.schema),python=platform.python_version(),networkx=nx.__version__,pyarrow=pyarrow.__version__,
        audit_sha256=digest(Path(__file__).read_bytes()),artifacts={p.name:digest(p.read_bytes()) for p in sorted(out.iterdir()) if p.name!="manifest.json" and p.is_file()}))
    print(json.dumps(summary,indent=2,sort_keys=True))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,default=ROOT/"data/raw/test.parquet")
    p.add_argument("--out",type=Path,default=ROOT/"artifacts/e1")
    p.add_argument("--download",action="store_true")
    args=p.parse_args()
    source=json.loads((ROOT/"data/recite_source.json").read_text())
    if args.download and not args.input.exists():
        url=f'https://huggingface.co/datasets/{source["dataset"]}/resolve/{source["revision"]}/{source["file"]}'
        args.input.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(url,timeout=60) as response:
            raw=response.read(source["bytes"]+1)
        if len(raw)!=source["bytes"] or digest(raw)!=source["sha256"]:
            raise ValueError("download failed integrity check")
        args.input.write_bytes(raw)
    run(args.input,args.out,source)


if __name__=="__main__":
    main()
