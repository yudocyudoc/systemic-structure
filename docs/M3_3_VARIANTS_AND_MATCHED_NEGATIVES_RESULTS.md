# M3.3 — completed variant learning experiment (2026-12-02)
All six Colab runs completed: three arms, two seeds, 64 epochs, 1216 updates each, 7296 total. Recomputed 2034 aggregate rows against individual predictions (1548 variants, 216 systems, 108 Hines, 108 BSL, 54 M2c). Variant accuracy and strict pair recomputed from margins at tolerance 1e-7. Per-seed schedules and initial evaluations identical across arms; initial weights recorded match M3.2 Systems final. Same variant packet canonical digest a295a5f2fd336f46923c458a702119ac10b5dc1b4a61a1617b2b02c612bb8251 (sorted JSON keys, default separators), raw file hash as protocol. No independent readback of new weight bytes. 
## Held variant tasks
Pooled descriptive accuracy/strict pair across reserved splits and both seeds, weighting by pair counts, not treating seeds or parameter variants as independent mechanisms. 214 pairs for equations_alpha and text_named; 188 for text_alpha2 (balance omitted due unbound ports).
| Task | Initial | Replay16 | Dispersed16 | Matched16 | Replay64 | Dispersed64 | Matched64 |
|---|---|---|---|---|---|---|---|
| equations_alpha | .67173/.37383 | .67290/.36449 | .67523/.38785 | .70678/.43925 | .66589/.36449 | .74065/.49533 | .74416/.51402 |
| text_named | .50935/.07243 | .51636/.06075 | .53738/.10981 | .57827/.16589 | .51051/.05374 | .53972/.10981 | .57009/.14953 |
| text_alpha2 | .54654/.11968 | .57713/.18883 | .54122/.11702 | .56649/.16755 | .57447/.19149 | .59707/.22074 | .52128/.09309 |
Final equations_alpha per seed: replay .658879/.672897, dispersed .731308/.750000, matched .745327/.742991. Final text_alpha2 per seed replay .614362/.534574, dispersed .622340/.571809, matched .526596/.515957. Both variant arms beat replay on equations in both seeds; no consistent superiority of Matched over Dispersed. Matched vs Dispersed eq gain only .003505 accuracy, .01869 strict-pair. Matched improves named-text but worsens anonymous-text vs both controls. No independent linguistic evaluation. 
## Family diagnosis
Held equations_alpha final accuracy (Replay/Dispersed/Matched): balance .4615/.4808/.4712; gap .4904/.4808/.4808; factor .7308/1/1; growth .8077/1/1; transfer .5577/.6731/.7500; limit 1/1/1; cycles .5060/.5238/.5. Therefore most gains derive from factor/growth and transfer; min/max already at ceiling in replay, not a learned new ability. Named-text cycles .5774/.625/.75, anonymous-text cycles .4940/.5298/.4464, equation cycles .5060/.5238/.5. Not evidence of graph connectivity abstraction. Gap and balance remain unresolved even within trained families. Held family shifts min/max and cycles are not novel mechanisms globally (prior sources contain related material). 
## Retention
Hines new_mask R5 initial .541667, replay .541667, dispersed .6875, matched .666667; R1 .1875/.208333/.3125/.291667; MRR .3601/.3539/.4700/.4422. Per seed R5 replay .625/.458333, dispersed .625/.75, matched .625/.708333. Dispersed recovers M3.1 best .666667 and exceeds it by one decision pooled across two seeds, not a robust superiority claim. Hines full R5 .645833/.645833/.645833/.541667, names .625/.625/.666667/.625, RHS .625/.625/.666667/.583333, masked .541667/.604167/.666667/.645833, description .645833/.6875/.6875/.583333. BSL new_all R5 .75/.8/.775/.8, held family .583333/.583333/.416667/.583333. BSL explicit instances .6/.7/.6/.6, lexical baseline 1. M2c accuracy .502604/.497396/.502604/.5, strict pairs .015625 all. No topology gain. Seen system source-doc R1 1 all arms; functional source-doc R1 .833333 all arms; trace functional .933333 all; held system source-doc .75/.6875/.75/.625. 
## Budget and inference
Replay total tokens 3213096/3212289, dispersed and matched identical 3213406/3212402. Additional tokens replay 73168/73365, variant 73478/73478. Total text selections 16512 each. Relative replay differences ~0.00965% and .00352% in total tokens. Recorded total elapsed 1480.4358 s (~24.67 min) across six runs, including script evaluation, excluding setup. Equal update and token budget now strong, grouping changes in-batch negatives and stochastic gradient trajectories. Synthetic templates, seven families, two seeds, repeatedly inspected diagnostics; no independent claims or deployment threshold. Recommendation: keep all checkpoints, use Dispersed as provisional multi-task candidate, but do not select on current held results then claim confirmation. Freeze a fresh independent challenge before further fitting. Review Astra before M3.4; prioritize role binding, graph connectivity and compositional detection vs more catalog epochs. No additional architecture, training, Buffalo edits, merge or production integration.
## Readback SHA256
replay02 c3d0f7dda73722aa248642bb3c6a9005fa214a60f529c2daa5b1ee3d41349932
replay03 f2f2cda658353a39ca2a734902c113b7abf81d9bbfc5a1f8ba45e33a7bc36f2a
dispersed02 c09e6a1f60dc53cdd037c58a653c9b1a60026a8120cbb2ee8c1f81ffd4ae6a7d
dispersed03 ad8122608752399bae5136b98b2366b8f5a283d9474fe94f2c5448637f86c229
matched02 1a2690fb2569f82efc3e162359773e599223c3598ec8e03619b3bf9bb7b06428
matched03 5216231fcdfe02c073b4f99745d1e0595ba2c959d57aedb8c514102a950a97d0
aggregate_variants 274d4f72fbbfe817f2421c5d7ac8e84376de8eb03c17b09761aeb6f94f40538a
aggregate_hines fab46f41423f2e2b60f3356917feacc2dcdba3cbadd8138d5a7f42c1ea0b846f
aggregate_bsl 6f6855ae3a5ef7548b16d30b03fb68be91e386455cbe01431c5b5897b7b523e4
aggregate_systems 30cda8b14b6126001bc8b086426ecbd2cea60f4a90b95ab8c8245d8285e85cf2
aggregate_m2c 24f98cf43ee1864c66e79e9a4b0ce861121fab245123ea3fd22c7cbf394e772d
budget de2169ba409d54416093c27268040140d2e38094b9c6474787770d2883f0d38e
Recorded final weight SHA256:
replay02 b38e9117a8f66fd6cca9b315374d4e8fd535bc1092043a2758c4421f8bab387f
replay03 d5e3a5fe37a4cf723980b24eceff40eb46bb8097ea0968cb49abfb8eb872c5a5
dispersed02 3e3dff27d975b398576f2bfb7c27879f195a544b515568e3f9934e7055f386b5
dispersed03 cbac26fff9cb7bc2f55c246bcc5c45db5b877086577f90706c7bec4a910cd6d5
matched02 f5f94a1afb870d8cad798100b29d9daccd76e305b1a1fe3c4e6f7cea554248bc
matched03 6904ca06a415df86c8ac7eeeb753c2842db23933449dfaea950edb42ef7c865b
