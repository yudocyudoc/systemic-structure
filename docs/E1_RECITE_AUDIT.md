# E1 — ReCITE audit, first increment
Status: implementation, not yet a completed scientific audit.
Source: Saklad et al., ACL 2026, https://doi.org/10.18653/v1/2026.acl-long.1003; https://huggingface.co/datasets/RyanSaklad/ReCITE ; https://github.com/Ryan-Saklad/ReCITE .
Dataset card reports 292 samples, English, PLOS/MDPI, CC BY 4.0, directed source/target edges without sign. Node explicitness is not edge evidence. The pinned parquet revision and expected SHA-256 are in data/recite_source.json. The 264 cyclic figure is a prior report, not an executed result here. Article/figure-level permissions still need checking before redistribution.
Local environment DNS prevented downloading the bytes; Actions is the intended execution environment.
Run: python -m pip install -r requirements.txt ; python -m unittest discover -s tests ; python experiments/e1_recite/audit.py --download .
Outputs: manifest, per-graph CSV, summary, exact full-graph isomorphism pairs, and graph-only induced triad triplets. Cycle lengths <=5, cap 2000 per graph; counts for truncated graphs are lower bounds, not total cycles. Triad census ignores self-loops; SCC and cycle counts do not. Triplets use exact triad types, match edge count and domain overlap as a first filter; no text matching or proof of edge support yet. Literal node mentions are only screening, not evidence.
Next: inspect output and select a small article-level audit sample, check actual relation spans, source licenses and sign availability; add text-based controls and distinct evaluation partition. No ReCITE training or blind-test claims on inspected examples.

## First execution and revised screening
See [E1.1 historical result](E1_1_FIRST_RUN.md). Universal labels are removed only for secondary-label candidate screening; the strict whole-graph comparison remains separate. Candidate triplets still require text evidence, and strict domain independence is not established.
