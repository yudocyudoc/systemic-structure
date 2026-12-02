# E5.0 closure and E5.1 preregistration (exploratory)

Gemini review accepted: E5.0 falsifies adequacy of two fixed global representations under the specific pooling, similarity and probes. It does NOT prove information absent, nor refute a trainable global architecture. Uniform random accuracy 1/7 and 1/38 is not macro-F1 and L1 is imbalanced (majority 21.05%). E5.0 linear heads have no regularization search; the ngram gap is consistent with shared vocab/lexical-role shortcuts but not causal proof. OOV fractions differ. Test mechanism without tuning on the old test. No E4.3 expansion.

## Executed archival stratification (read directly from all four verified E5.0 ZIPs; shuffled)
| Arm | equal word lengths two domains n=228 delta / wins | equal word lengths template n=236 delta / wins | equal tokenizer lengths two domains | equal tokenizer lengths template |
|---|---|---|---|---|
| TFIDF1 | -.007737 / 1 | -.877164 / 0 | regex words as above | same |
| TFIDF13 | -.037190 / 51 | -.858324 / 0 | regex words as above | same |
| MiniLM | -.392388 / 0 | -.405373 / 0 | 228: -.392388 / 0 | 102: -.346238 / 0 |
| ModernBERT | -.021503 / 1 | -.024705 / 0 | 354: -.025624 / 0 | 120: -.020676 / 0 |

| Control cosine, two domains | MiniLM | ModernBERT |
|---|---:|---:|
| reverse | .994667 | .998223 |
| flip | .993678 | .999032 |
| omit | .974748 | .991208 |
| negated | .963644 | .993625 |
| association | .941478 | .988662 |
| uncertain | .972622 | .994091 |
| delay | .968048 | .995143 |
| role permutation | .987396 | .997536 |

## E5.0c
Same pinned E4.2, ModernBERT original and shuffled document embeddings, raw vs train-only mean centering vs fixed 64-dimensional PCA whitening with 0.1 mean-eigenvalue ridge. No test fit or tuning. Compare retrieval and fixed C=1 probes; report PCA variance and mean norms. Whitening changes dimensionality and metric simultaneously; no claim of uniquely identified anisotropy.

## E5.1a
Frozen ModernBERT last-layer token means over each supplied entity span, concatenate in queried order. BOTH query orientations per clause; labels forward+/forward-/reverse+/reverse-/negated/association/uncertain (direction/sign separate on asserted rows). Association, negation, uncertainty are distinct from negative sign; no 'invertida' as a standalone sign. Clause and entity identities supplied: oracle conditional task. Use original E4.2 train/test parents, regenerate the existing grammar status variants on each side separately, dedup at clause+query level and exclude any identical clause appearing in train. No original evaluation record reused for training; this is a local diagnostic with its own split. For template holdout, shared noncausal clause templates may be excluded completely: report counts and no OOD status claim when missing. TF-IDF 1–3 on same clause with neutral X/Y replacements (removes names; deliberately strong grammar control) and frozen span probe C=10 fixed, balanced classes. No test-tuned C. Report support, direction and sign accuracy, classification report. Not a real segmentation or entity resolution benchmark.

## E5.1b planned controlled adaptation
Do not infer global architecture failure from frozen or gold-local results. Compare full-weight adaptation of same ModernBERT initialization with (i) one document vector and supervised signed graph output/metric objective and (ii) conditional clause/span classifier + exact graph assembly, on same heldout documents and base graphs. Use common graph-level L1/L2 exact match and macro F1; keep raw global cosine retrieval separate. Same training data groups and fixed compute/hyperparameter budget; report unequal supervision/known spans. Train-only validation for model selection or fixed schedule, multiple seeds before any architectural verdict. Even successful global fine-tuning would not uniquely prove frozen weights were the only confound; objective/pooling/data may also change. Even successful local conditional probe does not establish full pipeline performance. Before actual real-text composition require explicit segmentation/distractor rejection and entity linking (aliases, coreference, ambiguity), with an abstention state. E1.3 actual income vs greater income illustrates mention alignment, not guaranteed distinct nodes. No ReCITE training; no Buffalo change.
