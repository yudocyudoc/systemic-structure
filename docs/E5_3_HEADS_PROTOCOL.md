# E5.3 — controlled head comparison, protocol before results (2026-12-02)

## Close global fit
PR #8 initial run https://github.com/yudocyudoc/systemic-structure/actions/runs/46974753538, all five jobs completed. The first factorial artifact remains invalidated. Global fit artifacts downloaded and SHA256 checked:
- fixed 15655808141 d430462a1d5fdd9ce4110f6d296e1f873af165fccbed54a1d343930ed9eae63c
- rotating 15658076928 e0226cdd2d2de2dbf6f711abdb1538922964fb940932aa9b4e773ee58e7a9030
48 train documents, 38 families, 24 epochs, 144 updates. No OOD.
|Binding|Final signed edge F1|Exact graph|Weighted CE|Alternate-binding F1|Alternate exact|
|---|---:|---:|---:|---:|---:|
|fixed|.996|47/48|.016561|.388588|12/48|
|rotating|.522715|0/48|.907334|.519231|0/48|
Fixed passes the predeclared fit criterion, rotating does not. Alternate binding changes both input roster order and output slot map, not underlying causal body. Supports difficulty of this readout under changing binding, does not uniquely identify mechanism or refute global architectures. Suspend further global adaptation/ConGraT for now, keep evidence.

## E5.3 pilot
Pinned corrected E5.2 factorial records and splits SHA256. No new graph topology, no new test grammar or independently authored evaluation. Reuse the already inspected synthetic joint_A and joint_B regimes only: both heldout domain and grammar family change, so failure cannot uniquely identify which; 384 train and 384 test ordered queries (192 unique clauses/48 complete blocks each), 4 classes; eight queries per block. This is exploratory, not confirmatory OOD.

- Same ModernBERT-base checkpoint, full weights trainable, two seeds 20261202/20261203. 16 epochs, 8 full blocks/batch (32 clauses/64 queries), 96 updates, AdamW encoder LR 2e-5, head LR 5e-4, weight decay .01, clip norm 1. No test-tuned hyperparameters, no early stopping. Report train curve and final train/test.
- Both arms receive identical gold spans, shared 32-dimensional left/right projections with tanh; affine classifier on concatenation versus same classifier plus class-specific asymmetric bilinear matrices. Additional 4096 trainable weights initialized zero. This is a matched projection-linear comparator, not exactly old raw concatenation probe; differences do not isolate bilinear structure from additional capacity. Same seeds and deterministic block order, verify schedule hashes across arms. No factorized sign/dir loss yet.
- Within each epoch randomly relabel half the complete training blocks in expectation by sampling distinct names from train-only vocabulary. Preserve all quadrants/query orders, never test names. This reuses existing train names, not new independent examples or an OOD entity generator. Identical schedule across arms. No extra training from ReCITE or SD-AI.
- Report macro F1, direction, sign, four quadrants, cause-first/effect-first, both-query consistency (not correctness), all-eight exact block score and descriptive block bootstrap. Do not sum two seeds as independent test items. Primary diagnostic all-eight accuracy and worst-quadrant sign, train/test comparison. A result robustly better than lexical baseline is a signal worth pursuing, not success on natural text. If train fit poor, do not interpret OOD as capacity failure. If train fit high but test poor, investigate grammar shift vs domain shift before more model changes. No architecture verdict.
- Explicit grammar parser control reads only the text with X/Y span substitutions, recovers direction and both movement signs via four hand-coded patterns, multiplies signs. Asserts 1536/1536 known grammar records and augmented clauses. Not a learned baseline or independent annotation. It checks that the controlled task is computationally solvable and not inconsistent.
- Next gate: assess both seeds and folds, independently author/adjudicate heldout grammar before confirmatory comparison; if failure persists, consider factorized semantic readout and matched decoder comparator; no inference from parameter counts alone. E4.3, natural segmentation, linking, UniCausal pretraining and Buffalo integration remain deferred. No paid API or GPU.
