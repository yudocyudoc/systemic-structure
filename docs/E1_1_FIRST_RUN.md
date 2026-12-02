# E1.1 — first executed audit (historical result)

Run: https://github.com/yudocyudoc/systemic-structure/actions/runs/46957242110
Head: 5c2c61ece4b632a414134a0485c672762c08b1e2.
Artifact: https://github.com/yudocyudoc/systemic-structure/actions/runs/46957242110/artifacts/15647082331
Artifact ZIP SHA-256 reported by upload step: 56ba5cc560e72e54fba21d21759281a69507474daff54fead2f6ef8db00401d8.
4/4 tests passed. Actual pinned parquet passed size and hash checks. 292 graphs, 264 cyclic, 28 acyclic. No length<=5 cycle cap hit. Median 22 nodes, 32.5 unique directed edges, 38,603 text characters. 30 graphs contain repeated edges and count discrepancies after deduplication, 77 have mismatching explicitness keys, 9 normalized-name collisions, 5 self-loop graphs. No exact duplicate URL or input-text hash. 2 whole-graph isomorphic pairs, zero strictly disjoint-domain pairs. 338 induced directed 3-cycles (030C), 12,275 open directed chains (021C), 765 transitive triads (030T); counts are occurrences, not independent articles.

All 292 carry Economics & Public Policy. Engineering & Technology: 212; Environmental & Earth Sciences: 173; Agriculture & Food Systems: 49; Medicine: 34; Education: 12. Multi-label counts, not exclusive. The strict disjoint-domain filter returned zero triplets by construction; not evidence that structural analogies are absent. This was an exploratory design limitation. The next revision excludes universally shared tags for screening only, retains strict full-graph result, and uses nonempty secondary labels. This does not establish independent domains, textual support, causal truth or generalization. Do not promote candidates to benchmark labels. ReCITE remains excluded from training.
