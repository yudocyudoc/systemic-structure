# E1.3a — lexical retrieval and first bounded semantic review

Executed at bdb43ff8c78bfefc7490bdafbfe9146804dff81c: https://github.com/yudocyudoc/systemic-structure/actions/runs/46958428868. 10 unit tests; exact E1.2 candidate SHA reproduced. Text artifact 15647387858 downloaded; ZIP digest c6f46190403bf4d9337a6d947c898954e39b57d741fc8fe8f7af320df7d9bb2e and all five payload hashes independently checked. Review windows SHA 304f4a211494afd78710d6548f08d0b4df600bdfb2a7b6d22ae1d291a754c617.

10 development articles, 282 reserved from manual review; 24 directed edges. 5 both literal labels present anywhere, 2 co-mentioned in one heuristic sentence, 0 of 10 motifs with all edges co-mentioned. Lexical lookup is not an oracle. Sample quality: IDs 7,6,136 have missing explicitness keys and repeated edges (ID7 repeats a selected edge). No added or repaired graph labels.

## First reviewer adjudication of retrieved windows
Single AI reviewer, not independent human gold, bounded retrieved windows only. Index is zero-based in review_windows.json. Offsets refer to unchanged input_text. A = asserted influence in text (not empirical causality), I = plausible but direct relation not established, U = not established in retrieved windows, N = no literal windows retrieved. Sign refers to direction of asserted influence only. No inference of missing graph links.

| Index | Article ID | Result | Sign | Evidence / reason |
|---:|---:|---|---|---|
|0|5|U|unknown|15282–15588 context describes violence response, not reporting effect|
|1|5|N|unknown|no windows|
|2|7|U|unknown|24784–25096 specialist care, not the specific source variable|
|3|7|N|unknown|no windows|
|4|12|A|+|41097–41391 fishers increase fishing effort to obtain more income; intended mechanism, actual income paraphrase|
|5|12|I|unknown|41308–41604 pollution impairs several activities and incomes; direct independent effect of seaweed farming not isolated|
|6|6|U|unknown|19052–19358 feasibility and support mentioned but no directed claim|
|7|6|U|unknown|307–621 and 19052–19358 do not establish adoption to feasibility|
|8|6|U|unknown|307–621 purpose of paper|
|9|1|N|unknown|no windows|
|10|1|U|unknown|2698–2992 generic description of turnover, not role clarity|
|11|1|U|unknown|2698–2992 generic description of turnover, not innovation|
|12|64|N|unknown|no windows|
|13|64|U|unknown|1332–1619 comfort discussion not GWP relation|
|14|98|N|unknown|no windows|
|15|98|N|unknown|no windows|
|16|149|U|unknown|8964–9259 cases and mandates; 12721–13023 isolation and anxiety; not direct cases to anxiety|
|17|149|U|unknown|12721–13023 isolation and anxiety, not death/disability|
|18|259|U|unknown|25225–25524 and 1021–1320 do not link engaged customers to engaged employees|
|19|259|A|+|25291–25385 satisfaction leads to customer engagement|
|20|259|A|+|23674–23812 positive influence of employee engagement on customer satisfaction|
|21|136|N|unknown|no windows|
|22|136|N|unknown|no windows|
|23|136|N|unknown|no windows|

Totals: 3 asserted positive, 1 implied/ambiguous, 11 not established in windows, 9 no literal windows. Zero complete motifs verified in this first retrieval. This is NOT a corpus-wide missing-evidence rate. Full article pages for IDs 259,1,6 were inspected after initial retrieval and revealed additional paraphrases; a separate targeted pass must locate those phrases in actual input_text before promoting those edges. Publisher article 259 Figure 2 caption explicitly describes +/− signs, but figure pixels/permissions not inspected and no signs transcribed from it.

Sources: https://www.mdpi.com/2071-1050/9/10/1759 (section 4.1, Figure 2 caption); https://doi.org/10.1371/journal.pone.0195141 (B1/R3); https://doi.org/10.1371/journal.pone.0245535 (R4–R6); https://doi.org/10.1371/journal.pone.0236149 (escalation archetype).
