# Devlog 2026-12-04: false abstention, Phase 0 diagnosis (read-only)

The author pasted a 5-phase plan to reduce false abstention. Phase 0 only: no code, prompt, threshold or index change. `main` stays frozen.

Run: the frozen pipeline (index `043b2e106d76`, `hybrid_rerank`, gate 0.0325, query understanding on, resolver DeepSeek thinking off) on gold v2 (77) and noisy v1 (40). Records: `data/eval/runs/2026-12-04_false_abstention_phase0_records.jsonl` (per question: resolver decision, understood text, gate on understood and raw text, the reranked pool of 20 with scores, where each expected chunk sits). Script: `data/eval/runs/2026-12-04_false_abstention_phase0_script.py` (run from the scratchpad with `-v <dir>:/scratch`).

## Plan hypotheses checked
- Gate on the RRF score: **wrong**. It is the top bge-reranker-large score (`src/retrieval/pipeline.py` `_rank`, line 199); value in `config/config.yaml` `retrieval.abstention_threshold.hybrid_rerank`. RRF is never gated.
- Rewrite: plain one-line reply (KEEP / REWRITE / CLARIFY / UNCLEAR), no JSON. Code checks: added numbers, dropped numbers, added Act or section, length. Negation: prompt rule 4 only. A failed rewrite of a first question searches the user's own text. Retrieval uses the understood text only (no RRF merge with the original).
- Awards: in scope since 2026-10-16 (CLAUDE.md); the lane runs after the gate and never decides abstention.
- API logs hold no query text (by design), so live rejections cannot be read from logs.

## Results
| Set | In scope not searched or declined | Out of scope declined at the gate |
|---|---|---|
| gold v2 | 7/60 (6 gate, 1 CLARIFY) | 10/14 |
| noisy v1, understood | 1/30 | 8/10 |
| noisy v1, raw text | 6/30 | 8/10 |

Gold v2 in-scope classes: B (right provision in the top 5, score below 0.0325) 4: JTKSM-26 (0.03247, rank 1), SWK-145 (rank 1), RDT-008, RDT-010; A (not in candidates) 2: SWK-089, JTKSM-45 (deleted Part VIII placeholders, excluded from dense by design); D 1: JTKSM-07 (CLARIFY; retrieval also misses the First Schedule). Noisy: NOISY-RDT-010 (B).

Conclusion: vocabulary mismatch was real on raw everyday wording (6/30) but query understanding already removes 5 of the 6. The main remaining cause is long scenario questions (B). The Phase 2 premise is not supported by these sets. Reported to the author; waiting for the go-ahead.

## Frontend test, 15 questions (author, 2026-12-04; analysed 2026-12-05, read-only)

Trace: `data/eval/runs/2026-12-04_frontend15_trace.json` (script beside it). The backend log (no query text) gives the decision, turns, region, gate and status per request; mapped to the questions by order. Exact-text retrieval reproduced for every KEEP; RQ-01's rewrite text was not logged (resolver re-run 3 times).

- All 5 declines: resolver KEEP on fluent everyday English (RQ-02, 05, 09, 14: 3/3 or 6/6 KEEP; RQ-01 rewrote only "boss"), gate scores 0.002 to 0.022. The right provision is rank 1 in RQ-01 / 02 / 05, rank 4 in RQ-09, rank 9 to 14 in RQ-14. A legal-wording probe (Claude-written, diagnostic) passes in every case (0.33 to 0.996).
- RQ-06 follow-up: gate passed (0.084), context only EA s.24; s.69 not in the candidates; the model refused correctly. Retrieval miss, not missing law.
- RQ-12: Sabah s.7A (Director's complaints power) not retrieved; RQ-11: EA s.10 (contracts in writing) not retrieved; RQ-04: s.60D(1) rank 9, outside the top 5.
- Mismatch: RQ-15's text as reported declines on exact reproduction (0.022) but was answered; one extra declined request in the log. Exact typed text needed (browser `getright.history.v2`).
- Revises Phase 0: vocabulary mismatch is fixed for misspelled / slang text, not for fluent everyday English, which neither test set contains.

## Glossary expansion experiment (2026-12-05, read-only)

Draft glossary fixed before the run: `data/eval/runs/2026-12-05_glossary_v0_draft.json` (15 safe, 3 context-dependent, 5 excluded; every added term occurs in the corpus). Results: `2026-12-05_glossary_exp_results.json`, `2026-12-05_glossary_oos_results.json` (scripts beside them). Append-only, after the resolver, same index / reranker / threshold 0.0325 / region.

- Five declined questions (8 wordings: the author's list and the earlier frontend wording; Q2 and Q3 as listed already pass at baseline): resolver KEEP on all 8 this run. Baseline 3/8 pass; safe glossary 8/8 pass (scores 0.23 to 0.96); the main provision at rank 1 in 7/8 (Q4 rank 2 in format F1, rank 1 in F2).
- Side effects: secondary provisions pushed down (Q1 s.60A(1) 4 to 10; Q3-fe s.20 5 to 8, the resign terms pull in notice sections).
- Benchmark harm check (glossary fires on 12 gold v2 + 7 noisy, all in scope): gate passes 16 to 18 of 19 (RDT-010, NOISY-RDT-010 rescued; RDT-008 still declined); hit@5 17 to 18; one loss: RDT-007 ("sacked") EA s.10(1) rank 1 to 8.
- Out of scope: the safe set fires on 1 item (no gate change); the context-dependent "complain" entry lets NOISY-RDT-009 (EPF) through: rejected.
- Placement if adopted: inside Retriever.retrieve after the language gate, search text only; result.query must stay unexpanded because the answer prompt uses it (src/generation/prompt.py:227).
