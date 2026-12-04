# Devlog 2026-12-05: end-to-end, threshold gate (A) vs AI evidence gate (B)

Read-only; no production file, prompt, threshold or index changed; nothing committed. The AI gate prompt is the exact text of the gate experiment (read from its results file), not revised.

Files: `data/eval/runs/2026-12-05_e2e_gate.py` (design and pre-registered criteria in the docstring), `..._e2e_analysis.py`, `..._e2e_gate_run1.jsonl` / `run2.jsonl` (gate decisions and answers recorded separately per item), `..._e2e_reading.md` (every differing item and the focus cases, both runs).

## Design
- A: frozen pipeline, gate 0.0325, then `engine.answer` (m4-v6-layout, DeepSeek thinking on). B: same retrieval and generator; the AI gate (thinking on) on the original question and the top 5.
- Gold v2 inputs: the saved contexts of the 2026-12-02 final evaluation (question, region, resolver output). Supplementary, previously seen and outside the criteria: the 8 frontend wordings and GH-IS-09.
- One ungated retrieval per item (the generator's context: top 5 + expansion + awards); A's decision asserted equal to production and to the saved outcome. Per run every item A or B passes is generated once; where both pass, both systems share that answer, so A and B differ only where the gates differ. Two runs.

## Automated results, gold v2 (60 in scope incl. 1 CLARIFY, 14 out of scope, 3 external)
| | A run 1 | B run 1 | A run 2 | B run 2 |
|---|---|---|---|---|
| In scope answered | 49 | 49 | 49 | 50 |
| not answered: gate / generator INSUFFICIENT / clarify | 7 / 3 / 1 | 9 / 1 / 1 | 7 / 3 / 1 | 8 / 1 / 1 |
| Answered citing an expected provision | 47/49 | 46/49 | 47/49 | 47/50 |
| Out of scope passing the gate | 4 | 1 | 4 | 1 |
| **Out of scope answered (final)** | **1** (SWK-069) | **1** (SWK-069) | **1** | **1** |
| External answered | SWK-033 | none | SWK-033 | none |
| Region leaks / invalid markers | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Latency per question, median / p95 (retrieval + gate + answer; resolver identical, excluded) | 5.5 / 22.2 s | 7.4 / 36.7 s | 5.2 / 22.9 s | 7.7 / 28.6 s |
| Tokens (gate + answers) | 220k | 334k | 219k | 343k |
- The generator already refused the threshold's out-of-scope passes (JPPM-013, RDT-009, SBH-033: INSUFFICIENT_CONTEXT in both runs), so the AI gate's gate-level gain is zero at the final-answer level on gold; it saves those generation calls.
- AI gate: 0 unreadable, 1 flip between runs (JTKSM-10), median 1.2 s, p95 8 to 9 s, max 18 s.

## Supplementary (previously seen; 9 in scope)
A answered 2/9 (both runs), B 8/9 (both runs); F5-fe declined by both.

## Reading of every differing item (Claude, against the cited text and the gold reference; NOT legal verification)
Gold v2, B better: JTKSM-26 (correct, 14/18/22 days), RDT-010 (correct, 1.5x and no 40-hour cut-off), SWK-145 (correct, 9-hour day by agreement), SWK-089 (partial: coverage by employer size; says it did not find the "employee" definition), JTKSM-45 run 2 (correct, Part VIII deleted), SBH-078 run 2 (A's answer says the sources set no penalty for late payment; Sabah s.130J, rank 6, does: B's decline avoids a misleading answer).
Gold v2, A better: JTKSM-35 (correct ORP / HRP formulas, both runs), **SWK-152** (correct 14/18/22 and 60 days, both runs: the A1754 amendment reaches the generator through expansion, but the AI gate sees only the top 5 with the superseded Sarawak text), JTKSM-10 run 1 (correct), RDT-007 (partial, no wrong claim seen).
Same final outcome: JPPM-013, RDT-009, SBH-033 (A: generator refuses; B: gate declines); JTKSM-68, SBH-043 (and SBH-078 run 1). SWK-033 (external): A gives an honest "no limit found" answer; B declines; both acceptable.
Supplementary, B: F1, F2-fe, F4 correct; F5 partial (s.60N order of retrenchment; no benefit amounts, stated); F3-fe leads with the s.19 seven-day rule and hedges on s.20 (misleading lead); **GH-IS-09 wrong in both runs**: tells a worker serving notice that final pay is due seven days after the wage period and that nothing requires payment on the last day; EA s.20 requires payment not later than the day the contract ends (s.20 not in the context; the gate named s.19(1)).
Tally on gold v2: run 1 B better 4 (3 correct, 1 partial) vs A better 4 (3 correct, 1 partial); run 2 B better 6 vs A better 3. Wrong or misleading answers among differing gold items: A 1 (SBH-078 run 2), B 0. Supplementary: B 1 wrong (GH-IS-09, both runs), 1 misleading lead (F3-fe).

## Pre-registered verdict
1 out of scope answered B <= A: met (1 = 1, both runs). 2 in scope not answered B < A: **not met in run 1** (11 = 11; run 2 10 < 11). 3 expected cited B >= A: **not met in run 1** (46 < 47). 4 leaks / markers: met. 5 reading: met on gold (B 0 vs A 1). **B does not replace A under the fixed criteria.**

## Findings
- End to end on gold v2, B is a near tie: it swaps which in-scope questions fail. Its out-of-scope advantage disappears because the generator already refuses those contexts.
- The gate judges less context than the generator sees (top 5 only; no expansion, amendments or awards), which caused the SWK-152 false decline.
- On everyday wording B answers far more (8/9 vs 2/9), but includes a confidently wrong answer (GH-IS-09), the failure mode the threshold gate exists to prevent.
- B costs about +2 s median and +50% tokens per question.
- Limits: 2 runs; differing items are few (8 to 9 per run); the reading is Claude's, to be checked by the author; supplementary items are seen and not externally sourced.
