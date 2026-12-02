# E4.2 — executed evaluation packet (2026-12-02)

Code head 844ac0cc20a89e8d79d3b88486a0c0addbb3c7cd; run https://github.com/yudocyudoc/systemic-structure/actions/runs/46963725710 (job 143758658845, success; 5/5 tests).
E4.1 corpus regenerated unchanged. Artifact https://github.com/yudocyudoc/systemic-structure/actions/runs/46963725710/artifacts/15648403347 ; ZIP SHA256 82ba9ecb37477ceda6d75e3a4e17b09541c3e2ea7552fa79702836cb0a4c1c11 independently verified; packet.json SHA256 4a90dc3e4b481cc4460c1bd1169fddac348c50e78cbd0c6589320fb59866c4d2; summary.json SHA256 493f432ddce59fe0b0a40ca0d754fdb1148e5e2a637dd8ad1f2082b1c9f748e5. Independently checked all triplet members in test and no exact text hash overlap between train and test/controls in any regime. No training. Source model Teacup re-audited successfully.

| Regime | Train base | Test base | Within-test triplets | Negative exact unigram bag | Control records | Distinct control text hashes |
|---|---:|---:|---:|---:|---:|---:|
| lexicon_group |456|456|456|384|3492|2952|
| domain |684|228|0|0|1746|1476|
| template |608|304|304|256|2328|1968|
| joint_domain_template |456|76|0|0|582|492|
| unseen_topology |528|384|288|0|2928|2520|
| retrieval_two_domains |456|456|456|384|3492|2952|

These are overlapping diagnostic regimes, not independent corpora. Never sum as sample size. In two-domain retrieval (train commerce/ecology; test education/manufacturing) 456 distinct positive partners, 377 distinct negative partners, maximum reuse positive 1/negative 4. 384/456 negatives have exactly the same lowercase regex-word counts as anchor, while differing in directed topology; controls also match edge count, sign count, template, lexicon. Two single-domain regimes intentionally have zero cross-domain triplets. Unseen-topology test contains 16 signed families absent from train; no exact-bag negatives in that regime. Role-permutation tests retain signed isomorphism while changing anchored edge assignments. Controls remain test-only, can repeat text across parents; aggregate by independent graph families, use unique text for stand-alone scores and cluster pairwise contrasts. No learned claim-status classifier can be fairly trained on base-only asserted claims: train separately on appropriately split, audited claim-status data (E2/E4), or keep those tests zero-shot.

Example two-domain triplet: anchor study effort -> learner confidence (+), learner confidence -> study effort (-), course participation -> study effort (+). Positive machine utilization -> work in progress (+), work in progress -> machine utilization (-), production throughput -> machine utilization (+). Negative study effort -> learner confidence (+), study effort -> course participation (-), learner confidence -> study effort (+). Exact unigram bag negative; balancing versus reinforcing reciprocal loop in this example. These are hypothetical model statements, not real causal findings.

## Disposition
E4.1/E4.2 are a runnable synthetic diagnostic scaffold; not a validated natural-language dataset or full quantitative-model corpus. Three rigid grammars, 7 unsigned topologies and 38 signed families; canonical node assignment can still create role shortcuts during training, and role-permutation tests are only a diagnostic, not a remedy. Some negation/delay templates are shared between grammar regimes; those scores do not establish unseen natural paraphrase robustness. No distractor/compositional >3-node suite yet, no independently adjudicated text and no external stock-flow corpus beyond one audited example. Need additional original/external formally checked models and independent review; licensing of Simulation-Model-Discovery-M-S files unresolved. SD-AI and ReCITE stay outside training. No Buffalo edits.

Next minimal scientific increment: E4.3 improve role-balanced generation and add a small independently reviewed held-out set with multiple formal stock-flow mechanisms and longer compositions. A fixed TF-IDF cosine sanity control can be used now as a diagnostic of the matching design, not to claim encoder validity; E5 trained heads require train-only validation and predeclared task-specific metrics. Do not tune on these test rows or label these exploratory regimes a blind external benchmark. No paid APIs or GPU needed for this increment.
