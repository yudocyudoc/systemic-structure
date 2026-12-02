# Research rules
- Follow E1–E8 in the roadmap; do not modify Buffalo from this repository.
- Separate source metadata, executed results, hypotheses and interpretation. Report denominator, version, hashes, failure and limits.
- Graph oracles are deterministic; no LLM labels in E1. Unsigned edges are not positive edges. Absence of an edge in annotation is not refuted causality.
- Preserve ReCITE as external evaluation material; no training on it. Audit-only samples must not later be described as unseen test examples. No raw articles, credentials, model weights or paid inference in CI.
- Use small, reproducible increments; fixtures test software, not empirical results.
