# M2d results — 2026-12-02
User completed Colab. Retrieved six JSON result files, three CSVs and ingestion/manifest audits from private Drive. All retrieval and topology CSV metrics recomputed from individual JSON rows agree. All four arms/seeds 1280 updates, 128 epochs, 8/32/128 milestones. Same initial checkpoint, query/contrast/source/script hashes; 128 batch schedule hashes match between arms within each seed. Source hash b40627cc197cb12c9400dcfba9567584b96cc396f1742a027a8102f646368723. Ingestion 830 records, 857 fixed views as protocol. No source corpus or weights published. Final saved weight SHA values recorded by Colab, not independently byte-verified in this turn.
## New queries (24, 8 known concepts, 3 queries each; repeated across seeds)
Mean R5 by view:
|View|Frozen|M2a mixed corrected gallery|Ref8|Ref32|Ref128|Rich8|Rich32|Rich128|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|full|.5833|.7083|.7083|.7500|.6667|.6250|.7083|.8125|
|names|.5833|.7083|.7083|.7917|.6875|.6458|.6458|.8542|
|rhs|.5417|.7083|.7083|.7083|.6250|.5625|.7917|.7917|
|masked|.0833|.2917|.3125|.5000|.5417|.1458|.2083|.5417|
|new_mask|.0833|.3333|.3333|.5417|.5625|.1458|.2292|.5417|
|description|.5833|.7083|.5833|.6667|.6458|.5417|.6458|.7292|
Final R1 / MRR for frozen, Reference, Rich respectively: full .2917/.4394, .2708/.4544, .1458/.3988; names .3333/.4633, .2500/.4573, .2708/.4986; RHS .2083/.3858, .3750/.4969, .2917/.5055; masked .0000/.0601, .2917/.4164, .1250/.3097; new_mask .0000/.0621, .2292/.3878, .1875/.3531; description .2917/.4145, .3125/.4608, .2292/.4440. Rich full R5 .8333/.7917 per seed, new_mask .5417/.5417; reference full .7083/.6250, new_mask .5000/.6250. Rich improves breadth, not consistently rank1/MRR; no single best arm overall. Historical manual queries used in rich training, final full/description R5 1.0 both seeds, not independent evaluation. Reference historical full R5 .8333, new_mask .7222; Rich new_mask .9643. 
Final new_mask R5 by concept (mean over 3 queries x2 seeds, not six independent mechanisms): Aging chain Ref .1667 Rich 1; capacity utilization 1/.3333; coflow .1667/0; fatigue 1/.3333; first-order stock adjustment .6667/.3333; material delay 1/1; first-order smooth .1667/.6667; split flow .3333/.6667. Heterogeneity; don't tune on these queries. 
## M2c unchanged matched topology diagnostic
Mean accuracy across 3 views x2 seeds at 8/32/128: Reference .502604/.500000/.500000; Rich .502604/.492188/.492188; frozen .5. Complete strict pairs at epoch128 Reference 1/192, Rich 0/192. No improvement from exposure or rich views on these four synthetic topology contrasts. Not independent graph samples. No new equation-to-equation test here. 
## Learning and budget
Final losses Ref .006298/.000992; Rich .166318/.167959 (different training pairs, not directly comparable). Recorded seconds per run Ref 201.727/205.941 Rich 182.289/182.913; total 772.866 s (~12.9 min) excluding setup and other notebook overhead. Same 19712 text selections per run, reference 2.629M/2.630M tokens, rich 1.865M/1.866M; not token-matched. Rich also changes mask schedule, so no isolation of individual information types. Two seeds only, 24 coder-authored queries from 8 known mechanisms; labels not independently adjudicated. 
## Decision
Exposure improves known-catalogue retrieval on new wording and changed identifier maps. Rich favors top-k candidate retrieval but not exact identification. M2c remains at chance; more training of identical views alone has not solved topology discrimination. Next prioritize diversity of valid manifestations and compositions, independent review/held-out domain and mechanism groups, open-set/ambiguity cases and lexical/structural baselines, preserving current loss/architecture until controlled evidence. Compare equal update/token budgets, consider separate semantic and structural tasks if needed. No automatic promotion to SD-AI. 
## Raw result SHA256
reference_20261202 a2bd97c2b4a05be05a6da806198e91036652a6a141003e631714ace04e4063eb
reference_20261203 ccca1dc77263b8efc3112170af068ad1455e28f947e4dc12b4224a7b2571e16b
rich_20261202 88274f894c6f38d3b478ac7b9902a0ad7892e44d6f07ad6c76f5e2b553b14c08
rich_20261203 e8708cbeaa8175854bf2384a856a5c617c8c23b5f42c453374eb783228614f94
frozen_20261202 36e18aa11ab44f0d03d08092cddaf46650a356ef2bd21236c3d3a97cfc42cf74
M2a_mixed_corrected_gallery 2e90fbdc39b8e65f685117376fe7a33a6996d9212b20417b6f7d0a84f989c239
aggregate_new_queries da06fbd5d5d5d82b130825bfd16e5dab6536a4ce30742c9e8cc446ab2d585f2e
aggregate_m2c d164e265a87f40a491df825ab487b0cb31db214b1210e63a64bfe7fc205681e0
training_history 18a6446d38718bfdf7b98c6a243e5950dfbc6288dfcebb4078fd73f81b5a434f
ingestion_audit 8fe34acbf0b77cc174d2cc71ed92bf47e2ec8161d868aaffc96f0c7d25406728
No retraining, E5/Buffalo changes, or merge in this review.
