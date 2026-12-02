# E1.2 — secondary-label screening (executed 2026-12-02)

Code head: 921622a78f3e55314ba933587d12a8c2fdb8a0de.
Run: https://github.com/yudocyudoc/systemic-structure/actions/runs/46957515503
Artifact: https://github.com/yudocyudoc/systemic-structure/actions/runs/46957515503/artifacts/15647490582
ZIP digest reported by upload: 2645391dc4059ae8d0e7960b65bf8f27327c0f04ec5078977b3afd1d7dcdd526.
5/5 tests passed. Pinned source hash and size checks passed; 292 graphs processed, 264 cyclic, 28 acyclic. Counts from E1.1 reproduced. PYTHONHASHSEED fixed in this run.

## Observed
- Universal label Economics & Public Policy; 4 graphs lack secondary labels.
- 2 whole-graph exact isomorphic pairs; 0 with strictly disjoint original domain labels; 1 with disjoint non-universal labels and distinct article.
- 1,599 graph-only candidate triplets from 287 distinct anchor graphs. 0 text-verified triplets. These are candidate records, not independent observations or training examples.
- Graph prevalence: open chains 285/292, 021D 283/292, 021U 286/292, directed induced 3-cycles 155/292, transitive triads 181/292. Prevalence is not occurrence count.

## Limits and next increment
The post-E1.1 screening change removes only universal labels for matching. It does not establish semantic domain separation. Negative controls match induced triad node/edge count, not text length, vocabulary or full-graph size/density. First-match selection can reuse a few partner articles; measure that concentration before interpreting sample sizes. Article-level partition not yet assigned; entire ReCITE remains excluded from training. No signs or dynamics inferred.

E1.3: select a small deterministic development sample by motif and source (reserve remaining articles before inspecting text); inspect actual text spans for each directed edge, distinguish asserted/implied/absent/ambiguous; audit node explicitness mismatches and repeated edges, check article and figure licenses and availability of explicit sign annotations. Graph annotations without textual support are not eligible text-structure labels. Freeze untouched test group before constructing or tuning any encoder benchmark. No encoder training, paid inference or Buffalo changes.

The local DNS limitation was bypassed by CI; artifact contents have not been independently downloaded and inspected in the local environment. Results above are from executed job logs. Artifacts expire after 30 days; the pinned source and executable audit remain in Git.
