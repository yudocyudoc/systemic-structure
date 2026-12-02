# E5.2 — first verified results (2026-12-02)

PR #8, initial code 82c3bba, corrected factorial code da14f85. PR #7 run 46972535104 completed all eleven jobs. See E5_2_REPAIR_PROTOCOL.md for full training/test and regularization closure based on actual job logs. No further architectural changes.

## 1. Four-class asserted-only LOTO
Run https://github.com/yudocyudoc/systemic-structure/actions/runs/46974753538; jobs 143798982986 and 143798983072 completed successfully. Both artifact ZIP SHA-256 independently verified:
- 15658215545 lexical: 499d36c0219159d10ebd15af1c26010962da624c185fd46f9ff209446d01219d
- 15657741497 span: 319ae9c28dd495926f2bb0d9048467e911e675f450344d41828e63fa779285e7

Each fold 384 train/192 test ordered queries, 192/96 unique clauses; both train/test four balanced asserted classes. No exact clause overlap. No epistemic-status generalization claim.
|Heldout|TFIDF train/test macro F1|TFIDF dir/sign|Span train/test macro F1|Span dir/sign|
|---|---|---|---|---|
|active|1/.333333|1/.5|.968747/.677048|.958333/.697917|
|conditional|1/.100000|.5/.5|.981771/.300699|.947917/.489583|
|passive|1/.333333|1/.5|.989583/.095238|.145833/.583333|

Passive feature contributions to mean forward-minus-reverse logits: 'increase in x' and 'in x' each +.871131; 'increase in y' and 'in y' each -.871131. Same phrase reused in active training. All passive surface patterns predicted negative sign by lexical classifier. This is shared grammatical evidence, not identical train/test records or proof of leakage. Raw direction performance not robust across templates. ModernBERT frozen span direction collapses further with matched class support.

## 2. Corrected factorial packet
Only corrected run https://github.com/yudocyudoc/systemic-structure/actions/runs/46975001035, job 143799879949. Artifact 15657771615, ZIP independently verified SHA256 92289ba4936a35dda88aef25e2b50dc65728481777e42fccf956a03595ee8c1c. Payload SHA256 verified against manifest:
- factorial_records.json 680d36de1b4f68a6047e2227c50c750101ec3dfff9d231282dc322546892a580
- factorial_results.json abfffa52661694a633aeca2a98b0d8670e25d163629bb57738ddac348d1f1921
- factorial_splits.json aad087196ea38f854e147f597c9c37183aa2b351d368e57e245a37121878c522

1536 ordered queries / 768 distinct clauses / 192 blocks, 48 blocks per frame, 4 frames, 2 grammar families, 8 lexicons, 4 domains; each block has all four movement quadrants and both query orientations. Both directions and signs balanced. Independent check of zero casefolded raw text and block overlap in all splits. Family and joint splits also zero normalized marked text overlap; domain-only marked collisions 768/768, so domain-only is not syntactic generalization. First draft factorial job invalidated by pre-result correction (article agreement and absent query identification); do not use its results.

|Regime|train/test queries|marked TFIDF train F1|test F1|direction/sign accuracy|complete blocks|
|---|---|---:|---:|---|---|
|domains|768/768|.733333|.733333|1/.75|48/96|
|family A excluded|768/768|.333333|.25|.75/.5|0/96|
|family B excluded|768/768|1|.25|.75/.5|0/96|
|joint A|384/384|.333333|.25|.75/.5|0/48|
|joint B|384/384|1|.25|.75/.5|0/48|

Named-query lexical arm F1 .43002 (domains), .16429/.16234 (family A/B), .1/.1 (joint). Both lexical arms receive query markers; marked removes names. Complete-block performance makes it possible to detect sign shortcuts masked by aggregate accuracy. Family A and B are synthetic, coder-authored, not independent natural examples; only two grammar families and 24 unordered pairs of names, not 1536 independent examples. Repeated grammatical templates intentionally stress compositional generalization. Domain-only lexical test does not pass a stricter marked-text split. No acceptance rule requiring TFIDF to fail: these observed limitations establish a diagnostic, not proof of a clean natural benchmark.

## 3. Global training-only fit
At this checkpoint, jobs 143798982945 (rotating) and 143798983138 (fixed), initial run 46974753538, still running. No results asserted. 48 fixed training records, 24 epochs, weighted CE and separate encoder/head LRs, same original readout. No test inference. This is a small memorization control, not full-training saturation. If these fail, may deprioritize the specific global readout/budget, not rule out all global representations.

## 4. Gate
No new span fine-tuning or biaffine comparison before review of the corrected packet and global fit. Next compare linear/biaffine on same data and balanced complete blocks, matched optimization and seeds; add independently written heldout grammar before claiming OOD, randomize names without crossing split boundaries. A decoder comparator would require actual matched evidence, not inference from parameter count. Natural distractors/coreference and E4.3 still deferred; UniCausal not priority; no Buffalo changes, no paid inference, no merge.
