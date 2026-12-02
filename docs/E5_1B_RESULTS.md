# E5.1b — historical two-epoch pilot (executed)
Code head 350a0dc9aeff78a0ae2294d1c4d39325a75394fc, run https://github.com/yudocyudoc/systemic-structure/actions/runs/46970877273. All six jobs successful. Downloaded and verified six ZIP SHA256 against API:
- two-domain global 15655745442 be29f94925d5b32cf150fe472698f6783d5cd85134e51e1bdcb6254287e0c6a2
- two-domain global_metric 15653809557 b91beb3b4e2c14f87a9a363f42fdbd27e778608418fbd38d5ebd53e17ada0a6b
- two-domain span 15652964636 3e1bc2ab1cf563d852560f9607cb4bef0bb130a3d605b1cfeffffe1576de124a
- template global 15654847972 c83b5d1cf95e526e1ebab6ef32a7a25cd1ffe2adba0b24feeb40c48a7f5e8039
- template global_metric 15654694825 4be5de69b93b9883c29548af95ad1580f4f7eaae1fc93fb57e4faf55d21a393a
- template span 15655362376 5611faafbdcde79c6f620d4939eef4597e255df1ae83897c52986ef5478b1b15

|Regime|Arm|Train CE epoch1/2|Test signed-edge F1|L1/L2 macro F1|Anchored exact|Raw cosine delta|Predicted graph delta|
|---|---|---|---:|---|---:|---:|---:|
|two domains|global|1.0452/1.0123|0|0/0|0|-.010390|0|
|two domains|global_metric|1.0436/1.0118|0|0/0|0|-.005807|0|
|two domains|span|.7749/.4972|.54232|.34543/.11550|.17105|-.026142|.43421|
|conditional|global|1.0357/1.0050|0|0/0|0|-.010097|0|
|conditional|global_metric|1.0386/1.0073|0|0/0|0|-.006762|0|
|conditional|span|.6786/.2839|.22420|.33877/.02483|.02632|-.030595|.23355|

All 4 global arms predict zero edges in every test graph (456 or 304). Accuracy including absent = .54386; edge-present recall=0, roster consistency=1 trivially. Cosine contrastive loss not sufficient at this budget. Cannot tell whether train also collapses: no final train predictions or checkpoints saved in #6; losses not a substitute. No convergence or architecture verdict. Span anchored exact 78/456 and 8/304. L1/L2 isomorphism accuracy .42325/.17325 and .31579/.02632. Roster consistency .81798/.77632.

Posthoc audit of saved predictions (actual true present edges, not oracle forced sign):
|Regime span|True sign|pred absent|pred +|pred -|
|---|---|---:|---:|---:|
|two domains|+|161|372|91|
|two domains|-|180|206|238|
|conditional|+|41|14|361|
|conditional|-|115|62|239|

Presence recall .72676/.81250; sign correct end-to-end .48878/.30409; sign correct among detected true edges .67255/.37426 (selection bias, not forced sign task). Conditional 416 each sign; 14/416 true positive recovered correctly, 239/416 true negative. No probabilities saved, so cannot compute forced sign given true presence for this historical run. Edge-count subgroup L1/L2 macro F1: two-domain 2 edges .6757/.3190 (n120), 3 edges .3334/.0961 (n336); conditional 2 edges .4626/.0400 (n80), 3 edges .2971/.0242 (n224). These are subgroup scores of unconstrained decoder, not separately trained count-controlled probes. All global subgroup scores zero. Predicted graph delta is not graph accuracy; can be positive even for systematically incorrect graphs.

PR #7 instruments same fixed training protocol, adds passive holdout and frozen regularization/count/LOTO diagnostics. No architecture ranking, no E4.3, no Buffalo change. Same data and checkpoint, but global slot binding and direct span access differ. A stronger test requires train convergence, matched binding, multiple seeds, and independently checked text; domain heldout span results are not invalid but the local X/Y TFIDF 100% result shows why grammar holdout matters. No paid infrastructure.