# E1.3b — targeted paraphrase retrieval: observed results

Executed code head: 517d57b019ad69c824c153ebcdaa9a7c9956de7a.
Run: https://github.com/yudocyudoc/systemic-structure/actions/runs/46958890844 (job 143740928026, success).
Artifact: https://github.com/yudocyudoc/systemic-structure/actions/runs/46958890844/artifacts/15645284777
ZIP SHA-256 independently verified: dda240b7388c83302302a37fa9baf14c037e89aed68a1746e2bc61f8838a9433.
Targeted windows SHA-256 independently verified against manifest: ca3720089628e7df2db8e8fdae602602e76f2c13d3545211b3cdb328b450327c.
Partition SHA-256: fd2a82419489ca976da0f045cc98ac75214510e0c45bb385e6ee58d58bb82102.
Five reviewer-selected queries, three already-inspected development articles, no reserve accessed for targeted semantic review. This is a post-retrieval exploratory rescue, not a blind test.

## Results on exact corpus input_text
| Article | Relation | Query found | Judgment |
|---|---|---|---|
|259|Customer engagement → Employee engagement|yes|A, +; anchor offsets 25014–25067, window 24839–25242; engaged customers lead to engaged employees, with a positive relationship as explanation|
|1|Staff turnover → Innovation|no|U unchanged|
|1|Staff turnover → Clarity around project role|no|U unchanged|
|6|Implementation feasibility → Support for policy from decision-makers|no|U unchanged|
|6|Support for policy from decision-makers → Obesity prevention policy adoption|no|U unchanged|

Four misses do not establish absent evidence: exact query can fail through spelling, punctuation, paraphrase or source-text transformation. Published article content is not interchangeable with pinned input_text. No imputed signs from graph figures.

Combined E1.3a+b: 24 selected directed edges, 4 asserted (+), 1 implied/ambiguous, 10 not established in inspected windows, 9 with no literal windows. One of 10 selected motifs has all edges supported in the corpus text by one AI review (ID 259, 030C): Customer engagement → Employee engagement → Customer satisfaction → Customer engagement. Original evidence windows for latter two edges: 23674–23812 and 25291–25385. Sign is positive for each *asserted* influence; reinforcing polarity in this described CLD, not empirical proof of a reinforcing real-world mechanism. No complete contrastive triplet verified. These are exploratory single-reviewer findings; not a corpus-wide prevalence estimate or independent gold labels.

## E1 disposition
- Topological audit and limited text-availability pilot executed. ReCITE is suitable for exploring unsigned directed graph structure, but graph annotations and full-text labels cannot be treated as equivalent.
- Candidate concentration from E1.2 invalidates using first-match triplets as a diverse benchmark.
- Preserve entire ReCITE outside training. 282 remaining articles were excluded from E1.3 manual semantic review, not pristine blind data (earlier aggregate graph/lexical audit used them). Do not use development outcomes to score generalization.
- Publisher notices for 10 sampled articles verified; figures/third-party licenses not separately cleared. Sign recovery from figures not executed; four textual positive signs only.
- Next: E3 contract for evidence-backed local relations, lexical/semantic entity alignment, sign vs claim status, compositional motifs, uncertainty. E4 independent formal-model corpus for controlled contrasts; later return to natural evaluation only with better-matched spans and independent adjudication. No encoder training or paid inference occurred. No Buffalo changes.
- Infrastructure limitation: two workflow job metadata responses show stale step-level status even with successful job; actual downloaded artifacts verify execution of retrieval. CI tests are software checks, not scientific validation.
