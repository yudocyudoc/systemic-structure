# M3.2 results — review 2026-12-02
Four Colab runs completed, 1024 updates each, 64 epochs, matching schedule within each seed and identical initial metrics. 324 CSV aggregate rows independently recomputed from individual JSON predictions (retrieval R1/R3/R5/MRR, M2c accuracy and strict pair rate). Each run 4352 Hines +576 extra +1280 BSL +1408 additional pairs. 
## Prior task retention (two-seed mean)
| R5 | M3.1 BSL initial | Replay64 | Systems64 |
|---|---:|---:|---:|
| Hines full | .75 | .666667 | .645833 |
| names | .75 | .708333 | .625 |
| RHS | .75 | .645833 | .625 |
| masked | .6875 | .5625 | .541667 |
| new_mask | .666667 | .5625 | .541667 |
| description | .708333 | .625 | .645833 |
| BSL new all | .8 | .8 | .75 |
| BSL held family | .416667 | .5 | .583333 |
| BSL examples | .6 | .7 | .6 |
Hines new_mask R1 .3125/.166667/.1875, MRR .4868/.3414/.3601. Both continuations lose Hines retrieval relative to start. M2c accuracy .50/.513021/.502604; strict pairs .020833/.036458/.015625. No topology gain.
## Added systems tasks
R1 (initial/replay64/systems64/TFIDF): source doc functional seen .2/.133333/.833333/.333333; source doc system seen .285714/.357143/1/.857143; trace functional seen .666667/.533333/.933333/.533333. Held system source doc .75/.625/.75/.625; held alternate code .875/.875/.875/1. Held trace system n=1, R1=1 all; seen trace system n=2, R1=1 all. Functional held doc and alternate code n=3, R1=1 all. Seen source views were fit data, names retained; strong source identity and ceiling effects. Not new evidence of mechanism localization or structural/dynamical reasoning.
## Budget, extraction
Replay total 5,586,286 tokens vs Systems 6,275,041 (+12.33%); additional 2,199,696 vs 2,888,451 (+31.31%). Equal updates and texts, imperfect length matching. Total recorded elapsed 830.2168 seconds across runs. 33 group manifest; 12 native XML extraction failures in five functional groups (unbound prefix), translated views retained. No independent review of model rights or new natural descriptions. 
## Decision
Execute already-predefined M3.3 from M3.2 Systems ep64 (both seeds) without selecting based on the inspected metrics. Keep M3.1 BSL checkpoints as stronger Hines reference, not overwritten. M3.3 baseline at epoch 0 and replay/dispersed/matched comparisons will assess new experience and interference; do not claim improvement in Hines or topology from M3.2. Confirm initial model bytes in Colab as implemented. Notebook SHA256 3bf6e39c92695bd647ac10458c5cf3bf129ace855929ab3dcc2f24e7e3be02e6 verified locally unchanged; full M3.3 execution not yet run. No weight bytes downloaded in this review.
## Readback SHA256
systems_20261202 37c22793cb343ef8a5fad87c03e6a13d89d0fe890cbaee53fe5b9a25e01ec715
systems_20261203 4d7cbd15a7b0130c8407e9b5f1b3c71b093baa9ccb90cef786853ead07c4c2f5
replay_20261202 e072fafd8000c329eed53012a872ca1d648502f0ee17445a399d00f4aa2cae99
replay_20261203 23adb47f7b877f87729367f39b0cbea4a906f5ad527683ddae4d90c56f2080f6
aggregate_systems 9bdb771b0416bad2890362cfbf6bd7b120eb898f8cd1798bd15a984debaa353f
aggregate_hines 71d2f888f07b2a4d8c6ed7a492c2c1e3dbb06377339b960bc40a4eb78d34bb48
aggregate_bsl 259857b9aab8ac7324086688410eb76715e3198f72aec03aa80d987ae9667a24
aggregate_m2c 94d2174595652a507f13d52ab8db5f814e675a08125d9582406a89633a6685d4
budget 42f5aa7cc5d80af292231be970f649c69f69b483d2e9bb352531720f9e4d8bf
manifest fcf4daa2f19d77eb3eb6f0beb9f30ff3e648219f792877133279ed6304716818
lexical 7d9f424b8090534c7fffefffdfcd931120c627b8fecd15e6e0aea2aece27f802
Recorded Systems final weights: 3c4b3d7870fc6a720cd3f56a2bd473b32d2650fdefd4d351625b2ce40a5bbc91 / e2dd913c14386bda21876e31574bdaab79b48729308120fb712d62284890dcb8. 
