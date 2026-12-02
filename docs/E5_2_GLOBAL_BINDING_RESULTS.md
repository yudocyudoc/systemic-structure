# E5.2 global fit — verified closure, 2026-12-02

Historical code 82c3bba48f2c4d686dfe76aabacdf3b006ce2406; run https://github.com/yudocyudoc/systemic-structure/actions/runs/46974753538. Both jobs success. ZIP hashes independently verified from downloaded files: fixed 15655808141 d430462a1d5fdd9ce4110f6d296e1f873af165fccbed54a1d343930ed9eae63c; rotating 15658076928 e0226cdd2d2de2dbf6f711abdb1538922964fb940932aa9b4e773ee58e7a9030. Same sample of 48 train-only docs and 38 signed families, 24 epochs, 144 updates. No OOD inference.

|Binding|Final train F1|Exact|CE|Alternate F1|Alternate exact|
|---|---:|---:|---:|---:|---:|
|fixed|.996|47/48|.016561|.388588|12/48|
|rotating|.522715|0/48|.907334|.519231|0/48|

Posthoc join of final_fit.predictions and alternate_binding.predictions by document id. Alternative order sometimes identical to original; stratify by actual change.

|Binding|Roster actually changed?|N|Final exact|Alternate exact|Final signed-edge F1|Alternate signed-edge F1|
|---|---|---:|---:|---:|---:|---:|
|fixed|no|10|10|10|1|1|
|fixed|yes|38|37|2|.995238|.232213|
|rotating|no|9|0|0|.589248|.589248|
|rotating|yes|39|0|0|.508966|.504853|

The fixed branch passes the prespecified fit criterion but fails actual changed binding. Rotating fails even to fit its sample under this schedule. This is evidence of difficulty with binding/slot mapping for this particular readout, not proof that global vectors cannot encode abstract topology. The alternate intervention changes both roster input order and output slot assignment. One seed and training-only sample; no population claim. Suspend this readout, no ConGraT or attention pooling.

E5.3 protocol in docs/E5_3_HEADS_PROTOCOL.md. Local independent computational check against downloaded factorial packet 15657771615 (ZIP and all manifest hashes verified): explicit hand-coded four-grammar parser correctly returns 1536/1536 labels; both joint splits have 12 train and 12 heldout entity names, disjoint. This is a grammar-aware oracle, not independent linguistic review. PR #9 launched run https://github.com/yudocyudoc/systemic-structure/actions/runs/46985433002 for eight matched CPU jobs; no results asserted at this checkpoint. No Buffalo changes, no paid API, no merge.
