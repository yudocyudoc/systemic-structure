# Programme E — roadmap v1.1 (2026-12-02)
Public research-only extract; Buffalo operational details deliberately omitted.

| Stage | Objective |
|---|---|
| E0 | Initial literature review complete; targeted verification only. |
| E1 | ReCITE graph/text audit: version, license, schema, size, SCCs, bounded cycles, motifs, exact isomorphism, text evidence and cross-domain candidates. |
| E2 | UniCausal, CCNC and PolitiCause: data and checkpoints; causal assertion vs influence sign. |
| E3 | Structural contract and deterministic oracles; graph, signed graph, stock/flow and dynamics distinct. |
| E4 | Formal SD corpus and inverse generation, verified text/graph pairs and contrastive controls. |
| E5 | Frozen encoder baselines: TF-IDF/logistic regression, MiniLM/MPNet, ModernBERT; grouped splits and critical controls. |
| E6 | Supervised adaptation only if justified by E5. |
| E7 | Structural retrieval and contrastive representation, frozen baselines first. |
| E8 | Independent evaluation, optional deployment/integration. |
| X1 | Generative extension deferred until demonstrated need. |

E1–E4 can proceed independently; E5 requires valid evidence-backed examples. E7 design can start now. Do not conflate graph topology with empirical causality, dynamics or loop dominance. Report negative outcomes. ReCITE is an originally published test benchmark; retain it outside training. E1 inspection is descriptive development, not blind evaluation.
