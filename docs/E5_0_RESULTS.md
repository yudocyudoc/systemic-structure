# E5.0 — first frozen baseline experiment, executed 2026-12-02

Code head 1b1c27c79a34b7c2da2d8616c1df713e2b8099f0. PR #4: https://github.com/yudocyudoc/systemic-structure/pull/4. Run https://github.com/yudocyudoc/systemic-structure/actions/runs/46966629483; all four jobs completed successfully. Pinned E4.2 base and packet hash checks passed in all arms. Independently downloaded and checked all four ZIP digests, then inspected results.json:
- TFIDF1 15652756364 / 1b9cfb587de103ec7ab4c8b31b6aa2d119db5e9d18949cd1ea6d3ea2ae7d65a7
- TFIDF13 15654020654 / 53cd679982226b59e0e4e5fcb1b6b412c42acb183a604ab266ef44247ee8488f
- MiniLM 15652606470 / eadb47aa2d9ce5ec577854550cd4a3464ceac5af465d49f152d89d0130b4a45e
- ModernBERT 15652946442 / 1b77c4f11b205fc1bff8e28a45939660dbe1378ec91658718f18ccf45df09b09
Artifact URLs append /artifacts/{id} to run URL. MiniLM 22,713,216 parameters, ModernBERT 149,014,272, 2,383 distinct texts each, CPU inference 16.24/142.62 seconds (excludes download/setup; not production latency). No encoder weight updates. Fixed C=1 logistic heads, no hyperparameter tuning. No external ReCITE or SD-AI data. No Buffalo changes.

## Results: cosine margin and separate linear head
Positive means delta > 1e-6. All results below shuffled clauses (361/456 and 230/304 test texts changed); original-order margins likewise negative for every arm.
|Regime|Arm|Mean delta original|Mean delta shuffled|Positive shuffled|Macro F1 L1 / L2 shuffled|Accuracy L1 / L2 shuffled|
|---|---|---:|---:|---:|---|---|
|two domains|TFIDF1|-.01073|-.01073|4/456|.1723/.0251|.2939/.0702|
|two domains|TFIDF13|-.02631|-.02290|65/456|.1001/.0322|.1974/.0855|
|two domains|MiniLM|-.42401|-.42684|0/456|.0934/.0371|.2149/.0724|
|two domains|ModernBERT|-.02375|-.02410|1/456|.1563/.0491|.3048/.0833|
|template|TFIDF1|-.88766|-.88766|0/304|.1032/.0443|.2632/.1513|
|template|TFIDF13|-.86781|-.86781|0/304|.2839/.0101|.4276/.0526|
|template|MiniLM|-.39856|-.39939|0/304|.1357/.0175|.2829/.0526|
|template|ModernBERT|-.02435|-.02437|0/304|.1262/.0487|.3059/.0789|

All family-bootstrap descriptive mean intervals exclude zero on negative side. Example ModernBERT two domains [-.02481,-.02333]; MiniLM [-.43316,-.42088]. Not population CIs or independent model comparisons. Majority accuracy 21.05% L1, 2.63% L2; classes 7/38. Neither neural arm consistently outperforms lexical heads; ModernBERT L2 macro F1 is modestly highest, not useful operational accuracy. No paired uncertainty on classification saved; no significance claims. Cosine scales differ across models; smaller negative mean does not imply greater structural discrimination.

## Matched and subtype results
All 760 triplets equal A/P/N edge count and A/N sign counts. A/N exact bag 384/456 and 256/304. Equal A/P/N word length 228/456,236/304. Joint exact A/N bag + equal A/P/N word length: 192,197. On joint subset shuffled positive counts: TFIDF1 0/192 and 0/197; TFIDF13 47/192 and 0/197; MiniLM 0/192 and 0/197; ModernBERT 0/192 and 0/197. Equal model-token lengths MiniLM n=228/102, ModernBERT n=354/120: zero positives for both regimes. No truncation.
Two-domain shuffled cosine A/P and A/N: MiniLM .56515/.99200; ModernBERT .97411/.99822. ModernBERT high overall cosine is not evidence of near-equivalent structure.
One fixed selected anchor per family and subtype: 38 each for flip, omit, negated, association, uncertain; 21 reverse signed-different. Neural control margins all negative in two-domain scenario; zero wins each. Template ModernBERT association 3/38 wins, other subtypes zero; all MiniLM zero. Two-domain shuffled mean similarity to sign flip .99368 MiniLM/.99903 ModernBERT; reversal .99467/.99822; omission .97475/.99121; negation .96364/.99363. Compare within model; controls not paired across subtypes; delay/role-permutation are invariance controls, not negatives. Delay mean .96805/.99514; role permutation .98740/.99754. No delay classifier or claim-status supervised task. Individual main triplet margins saved, control aggregates only.
Train-only regex word vocabulary sizes 42/60, mean out-of-vocabulary token fractions .29908/.27753 in two-domain/template regimes (local audit of pinned corpus). This weakens direct lexical-vs-neural comparison. A separate exploratory local regex parser written from known grammar recovered exact source/target/status/sign for 912/912 bases and 2024/2024 initial E4.1 control records; this is a grammar-aware sanity check, not independent language validation, not an additional learned baseline, and script not versioned. Confirms explicit information is present under known grammar, not general text inference.

## Decision and limits
Negative result for raw document-level mean-pooled cosine and weak fixed linear heads under E4.2. No robust delta_inv>0. Do not advance E4.3 complexity or claim learned SD. Do not conclude encoders cannot learn relations: domain vocabulary, fixed canonical assignment, three grammars, few independent families, pooling and anisotropy confounded. One seeded clause order per text, same train/test order regime, not exhaustive robustness. E4.2 synthetic controls are not blind natural evaluation. Neural heads do not measure local edge extraction. Recommend a minimal E5.1 diagnostic before contrastive adaptation: separate sentence-level source/target/sign and epistemic status with independent group splits (status data must be trained separately); anonymized entities or aligned entity-pair inputs; compare transparent deterministic grammar oracle, n-grams and frozen token representations. Test within-domain role/lexically matched positives against negatives and cross-domain positives as distinct tasks; fix protocol before results. Only if local relation signal survives consider compositional representation/contrastive training (E6/E7) or E4.3. No new corpus expansion or fine-tuning in this run. All PRs remain unmerged.
