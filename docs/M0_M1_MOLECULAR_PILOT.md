# M0/M1: Molecular Structure Recognition — 2026-12-02
Independent research branch from main. User requests direct use of original domain-expert structures before synthetic variants. Rights for training/distribution unresolved. Original source, extracted prose, complete taxonomy, crosswalk, per-section predictions, and future experimental weights remain outside public GitHub and Actions. No source files or private Drive identifiers committed. Public record is aggregate methods/results only.

## Executed M0
83 files (936031 bytes), 80 model files plus two indices and one manual; both indices parsed and identical in entries/dependencies. 71 indexed models, 68 documented conceptual sections; three sections map to two equivalent-representation entries each, as documented by source (equivalence not independently checked for all variants). 92 declared dependency edges, 6 roots, longest path 5, no cycles or missing file references. All 80 model files: 684 mathematical records, 85 explicit INTEG, 42 lookups, 557 other equations. Indexed subset 611 (76/38/497). Counts not unique semantic variables or fully validated ASTs; two records lack units, two model files show normalization collisions (placeholder and punctuation-distinguished representations). Preserve original and flag, do not collapse. No dimensional or numerical validation yet. Nine non-indexed models reserved. PDF extracted 68 sections; field boundaries heuristic, diagrams may contaminate some fields; three sections lack usable problem field. No synthetic examples generated.

## Executed M1 smoke test
65 nonempty problem fields -> 68 conceptual candidate sections. Gallery concatenates original MDL names/RHS only, not filenames, index labels, comments, units, or simulation settings; three pairs grouped. Target is section identity, not unique mechanism justified by text. TFIDF fitted on gallery; expected rank/recall under uniform tie handling. Ridge LOO fits map from original description to MDL features on other sections, alpha=1, candidate target remains in gallery but excluded from fit. Matched word LOO shares fold vocabulary. Repeated components and same-source style remain; no independent validation.
| Arm | Recall@1 | Recall@3 | Recall@5 | MRR |
|---|---:|---:|---:|---:|
| Uniform random | .0147 | .0441 | .0735 | — |
| Word 1–2 grams | .4009 | .5118 | .5647 | .4884 |
| Character 3–5 grams | .4000 | .5538 | .6462 | .5030 |
| Word LOO matched | .4011 | .5432 | .6120 | .4998 |
| Ridge LOO | .0000 | .2000 | .3385 | .1646 |

Local private reproducibility ZIP delivered in chat (SHA256 1b5911f3a8e3d70068bf110aa8921cfed1c38ed51d8cc6b64cb3cef2f540634e); includes original-code ingestion/retrieval scripts, dependency versions, source byte manifest, diagnostics, not raw PDF/MDLs or extracted prose. Script hashes: ingest 6d42f19088842763b3e2c878aa7130dd30c46552dd26798ae27aceedf6d5abe2; retrieval 9a5a993c941c53a2a3c9f8c511984509aba8437b319f29a48be5906168f71f10. Python local libraries PyMuPDF1.26.7, nx3.6.1, numpy2.3.5, sklearn1.8.0. No transformer dependency/checkpoint installed; no neural training claimed. No paid inference. No new CI with source data.

## Next gate
M0.1 review field extraction and multi-view models, formal distinction between dependency, containment, equivalence and specialization. M1.1 frozen neural retrieval and name/variable-renaming controls privately. M2 matched supervised contrastive retrieval with documented original views, grouped representation/family splits, semantically close negatives verified, no false-negative ancestors, explicit incomplete/unknown candidates. Reserve real-domain examples independently; do not judge architecture on source-internal retrieval. M3 variants/interactions, M4 real text, M5 SD-AI utility conditional on prior evidence. E5 and Buffalo unchanged. No license conclusion, no public weights.
