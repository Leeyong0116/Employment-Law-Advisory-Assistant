# Devlog 2026-12-05: glossary held-out evaluation (read-only)

**A newly authored development evaluation, not an independent benchmark.** Claude wrote the 30 questions (20 in scope, 10 out of scope) after designing the glossary, so they are not externally sourced and may be biased towards its wording. Nothing in production changed; nothing committed; gold v2 and noisy v1 untouched.

- Dataset: `data/eval/glossary_heldout_v1.jsonl` (labels checked against `data/processed/chunks.jsonl`; no near-copy of gold v2, noisy v1, the frontend 15 or the earlier five: highest text similarity 0.56).
- Results: `data/eval/runs/2026-12-05_glossary_heldout_results.json`; script `2026-12-05_glossary_heldout_script.py`.
- Setup: frozen index `043b2e106d76`, `hybrid_rerank`, gate 0.0325, query understanding on (one resolver call per question, reused by both arms). Glossary v0 safe entries, format F1, byte-identical to the draft. A = off, B = on; A_raw / B_raw = the same without the resolver.

## Results

| | A off | B on | A_raw | B_raw |
|---|---|---|---|---|
| In scope passing the gate | 15/20 | 19/20 | 13/20 | 19/20 |
| Out of scope passing (false passes) | **0/10** | **7/10** | 0/10 | 7/10 |
| Hit@5 (relevant provision) | 17/20 | 17/20 | 17/20 | 17/20 |
| MRR | 0.597 | 0.689 | 0.560 | 0.689 |

- In scope, A declined and B passed: GH-IS-04 (rank 1), IS-07 (rest day, rank 3 to 1), IS-19 (rank 5, unrelated top 1), IS-09 (passes but s.20 only rank 13 to 6; top 1 is s.21(1), the wrong scenario).
- Push-downs: GH-IS-16 IRA s.20(1A) rank 2 to out of the 20 ("sacked" terms); IS-05 s.60A(1) 7 to 10.
- False passes: EPF deduction (OS-01, top s.24(2)), SOCSO (OS-02), income tax (OS-03), EPF withdrawal after resigning (OS-04, 0.0014 to 0.58), car loan after retrenchment (OS-05), tenancy notice period (OS-06), tax on final salary (OS-09).
- Mechanism: appended terms inject the legal topic the gate judges. The resolver's own in-sentence rewrites of out-of-scope questions (OS-03, 04, 06, 07) were all declined at baseline.
- Trigger recall gaps: "took ... out of my pay", "walk out tomorrow without giving notice", "fire me" not matched; "notice period" fires on a tenancy.

## Conclusion

Append-only glossary v0 is not safe with the reranker gate: 7/10 false passes. Do not implement it. Entries that name a legal topic (salary, deduct, final pay, resign, notice period, retrench, fired) caused every false pass; narrow synonyms (MC, maid, off day, after office hours) helped and caused none here, but had no out-of-scope test. Next step for the author: improve the resolver (in-sentence normalisation), optionally with a deterministic in-place substitution for narrow synonyms, tested on a fresh, externally sourced set. This set is now seen.
