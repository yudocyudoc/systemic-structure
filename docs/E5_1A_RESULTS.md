# E5.0c / E5.1a — executed diagnostic results, 2026-12-02

Code head 81261dadc1141d66752e510dfebc0dc750299c28. Run https://github.com/yudocyudoc/systemic-structure/actions/runs/46970246316. Both diagnostic artifacts downloaded and ZIP SHA256 independently verified:
- center: 15652859279 / 0a09c3a9e7935d89c34a2a020c999da174286f725885e42f18e067bb52cd3365
- local: 15655030779 / 31f1d695e0f0890216e3985c4071e7fce8414fde7ed711970c6b20fba80895fd
Artifact URLs append /artifacts/{id} to run URL. No encoder weight updates in this run.

## E5.0c, shuffled clauses
|Regime|Transform|Mean delta|Strict wins|Macro F1 L1/L2|Accuracy L1/L2|
|---|---|---:|---:|---|---|
|two domains|raw|-.024102|1/456|.15632/.04914|.30482/.08333|
|two domains|center|-.588952|0/456|.26853/.10587|.41667/.13377|
|two domains|whiten64|-.735065|0/456|.35043/.12386|.43421/.14693|
|template|raw|-.024370|0/304|.12619/.04869|.30592/.07895|
|template|center|-.527249|0/304|.30067/.04144|.44079/.07895|
|template|whiten64|-.257281|2/304|.34835/.05615|.48684/.09211|

Train-only norm of mean of unit vectors .984112/.984830, top PC variance fraction .32508/.22261, effective rank 9.746/14.325. Raw metrics reproduce E5.0 to float rounding. Original-order results also negative for retrieval, and L1 whitening F1 .43858/.42421. Exact model-token-length matched subset: zero wins under all transforms, both regimes. Center and PCA shrinkage whitening do not rescue cosine; L1 probes improve descriptively, so E5.0 cannot claim structural information absent. Whiten64 changes dimension, conditioning and effective regularization, not just anisotropy. No model-selection-on-test or causal attribution. Shared vocabulary/canonical-role shortcuts remain possible.

## E5.1a, supplied clause spans
Two-domain train/test each 312 queries, 156 unique clauses each; 12 heldout unordered entity pairs. Test asserted 288 queries, negated/association/uncertain eight queries each. Template train 432 queries (216 unique clauses), test 192 (96 unique), 48 excluded for identical train clause text; only asserted statuses have heldout support. No direction supplied by input: both ordered queries. 
|Regime|Arm|Macro F1|Accuracy|Direction accuracy asserted|Sign accuracy asserted|
|---|---|---:|---:|---:|---:|
|two domains|marked TFIDF13|1|1|1|1|
|two domains|span probe|.72497|.70192|.96528|.69792|
|template|marked TFIDF13|.10000|.25000|.50000|.50000|
|template|span probe|.30282|.44792|.91667|.48958|

Paired query audit directly from predictions: both directions correct on 139/144 asserted clauses (two domains), 88/96 (template). Both complete query labels correct 99/144, 43/96. Direction-reversal/sign-preservation consistency 140/144 and 95/96 (can be consistently wrong). Template sign confusion: among 96 true-positive sign queries, 94 predicted minus and 2 other, zero correct; among 96 true-negative queries 94 predicted minus and 2 plus. Failure is systematic polarity bias on heldout conditional grammar. On two-domain status classes, F1 negation 1, association .667, uncertain .615, only 4 clauses/status (8 ordered queries): weak evidence, not generalization to new language. Marked TFIDF receives neutral X/Y replacements unlike span arm; strong diagnostic, not identical-representation comparison. No claim of model superiority based solely on these metrics.

## Posthoc lexical audit
Local execution from pinned E4.2 ZIPs; fixed C=1 and shuffled texts. See lexical_audit.py (uses generated artifacts). All numbers macro F1 L1/L2; count of test text exact collisions in transformed training.
|Regime|Raw|Canonical slot labels|Random slot labels|One entity token|
|---|---|---|---|---|
|two domains|.10013/.03215, 0/456|.65995/.82993, 296/456|.14546/.15725, 75/456|.10731/.07176, 456/456|
|template|.28386/.01014, 0/304|.02721/.01061, 0/304|.02721/.00368, 0/304|.02721/.00135, 0/304|

Anonymization merges many two-domain train/test texts, so those scores are diagnostics only, not valid OOD estimates. The template L1 collapse after name removal shows dependency on original variable names/co-occurrence patterns under this ablation; does not uniquely identify why TFIDF outperformed raw ModernBERT. Neither global architecture nor span architecture ruled out.

## Disposition
E5.1b separate PR #6 uses full-weight adaptation on a common anchored graph prediction task, known randomized roster, global and span readouts plus metric-supervised global arm. One seed, 2 epochs, no definitive architecture decision. E4.3 still deferred. Segment relevance, entity alignment/alias resolution and composition in natural text not evaluated. ReCITE outside training; no Buffalo changes.
