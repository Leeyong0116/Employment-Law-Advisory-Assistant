# Devlog 2026-12-05: Gemini query rewrite experiment (read-only, exploratory)

**Status: CLOSED 2026-12-05 by the author, not integrated.** Exploratory only: previously seen datasets (gold v2, noisy v1, the Claude-authored dev30, the frontend five), one model (`gemini-3.5-flash-lite`, Free Tier), two runs; not independent validation. No further Gemini runs or prompt changes planned. Production resolver, retrieval, reranker, threshold and generator unchanged.

No production file, index, threshold, resolver or generator changed; nothing committed. `google-genai` 3.7.0 installed only in an isolated venv in the session scratch area (author's choice); `requirements.txt` and the image unchanged.

Files: `data/eval/runs/2026-12-05_gemini_rewrite_script.py` (model and prompt verbatim), `..._analysis.py`, `..._results.json` (A / B / C1 / C2 traces per item), `2026-12-05_gemini_rewrites_raw.json` (every Gemini reply, latency, tokens), `2026-12-05_gemini_rewrite_cases.md` (every case where Gemini differs from the original: texts, expected, top 5 with scores).

## Setup
- A original question; B existing DeepSeek resolver output (saved: gold / noisy 2026-12-04, dev30 / five 2026-12-05 A1; CLARIFY = not searched); C Gemini rewrite of the original question, two runs (C1, C2).
- Model `gemini-3.5-flash-lite` via the Interactions API, temperature 0. The only model the Free Tier key could use on 2026-12-05 (gemini-4-carbon: 0-token quota; gemini-4-hydrogen: 503; 3.8 / 3.6-flash: no reply in 45 to 60 s; 2.5-flash retired). Offered to the author before the run.
- Prompt fixed before the run, never revised; no example from any set; names the out-of-scope topics of the author's specification (EPF, SOCSO, tax, immigration, loans, rent), which are the dev30 out-of-scope topics: dev30 out-of-scope results are optimistic.
- Retrieval identical for all variants (frozen hybrid_rerank, 0.0325), every trace asserted equal to production. All data previously seen; dev30 and the five Claude-authored or development data. Exploratory, not validation.

## Results (in scope: Hit@1, Hit@5, MRR over the reranker pool of 20, pass rate, pass with an expected provision in the top 5; out of scope: false passes)
| Set | Variant | Hit@1 | Hit@5 | MRR | Pass | Pass + expected | OOS false pass |
|---|---|---|---|---|---|---|---|
| gold v2 (60 / 14) | A | 40 | 54 | 0.773 | 53 | 50 | 4 |
| | B | 40 | 54 | 0.773 | 53 | 50 | 4 |
| | C1 / C2 | 40 / 39 | 53 / 52 | 0.769 / 0.755 | 54 / 54 | 50 / 51 | 3 / 3 |
| noisy v1 (30 / 10) | A | 20 | 25 | 0.731 | 24 | 21 | 2 |
| | B | 21 | 28 | 0.794 | 29 | 27 | 2 |
| | C1 / C2 | 23 / 23 | 28 / 29 | 0.839 / 0.839 | 30 / 30 | 28 / 29 | 1 / 1 |
| dev30 (20 / 10) | A | 8 | 17 | 0.560 | 13 | 13 | 0 |
| | B | 9 | 17 | 0.597 | 14 | 14 | 0 |
| | C1 / C2 | 8 / 12 | 17 / 18 | 0.588 / 0.722 | 15 / 18 | 15 / 16 | 1 / 1 |
| five (8) | A | 6 | 7 | 0.795 | 2 | 2 | - |
| | B | 6 | 7 | 0.795 | 2 | 2 | - |
| | C1 / C2 | 5 / 6 | 7 / 7 | 0.745 / 0.828 | 3 / 4 | 3 / 4 | - |
| All (118 / 34) | A | 74 | 103 | 0.727 | 92 | 86 | 6 |
| | B | 76 | 106 | 0.750 | 98 | 93 | 6 |
| | C1 / C2 | 76 / 80 | 105 / 106 | 0.754 / 0.776 | 102 / 106 | 96 / 100 | 5 / 5 |
External SWK-033 passes in every variant.

## Findings
- Gain over the existing resolver: +3 (C1) / +7 (C2) passes with an expected provision in the top 5, of 118; out-of-scope false passes 6 to 5. The two Gemini runs differ by 4 on the same items: the gain is the size of Gemini's own run-to-run variation (C1 and C2 texts differ in 72/155 at temperature 0).
- Everyday failures (five): 2/8 to 3/8 (C1) or 4/8 (C2). F2-fe passes at 0.038 by dropping "just"; F1 only in C2 (0.046); F4, F5, F5-fe still declined. Gemini rewrites lightly (54/155 unchanged) and rarely maps everyday words to legal terms.
- Genuine improvements: RDT-010 and NOISY-RDT-010 ("OT" to overtime, expected rank 3 to 1, 0.013 to 0.45), RDT-005 / NOISY-RDT-005 ("fired" to dismissed, s.14(1) to rank 1), GH-IS-07 (rank 3 to 1), GH-IS-04 (pass, rank 2), NOISY-SWK-044, NOISY-JTKSM-68 / 44 (as B).
- Score lifts without the right provision: GH-IS-09 C2 passes with s.20 at rank 10 (the case answered wrongly in the AI gate experiment); GH-IS-11 C2 passes with s.13(1) not in the pool; JTKSM-07 C1 passes on s.60A(1) without the First Schedule (B asks for clarification); JTKSM-26 passes at 0.0338 only because a space before "?" was removed (threshold fragility).
- Out of scope: removes RDT-009 (EPF, 0.080 to 0.012) and NOISY-JPPM-013; adds GH-OS-01 (EPF written out as "Employees Provident Fund": 0.016 to 0.213, top EA s.24(4), which lists provident-fund deductions).
- Meaning changes: the prompt rule "never mention an Act or section" made Gemini delete the user's own references: JPPM-003 ("Section 20 of the IRA 1967"; C1 0.706 to 0.021, now declined), NOISY-JPPM-003 C2, SWK-106 C1 ("Section 9D"), SBH-007 (Act name). RDT-006 C1 dropped the 1-month notice clause; RDT-009 C2 dropped "I am leaving". Regression: JTKSM-34 pass (rank 2) to decline in both runs.
- Latency and cost: Gemini median 3.9 s, p95 33 s, max 51 s (Free Tier queueing; the DeepSeek resolver median is about 0.4 to 0.7 s). Tokens per run: 43,285 in, about 3,300 out, 0 thinking (about 280 in and 21 out per question). Free Tier: no charge; paid price not checked.
- Privacy note: C would send every question to a second external provider (Google) besides DeepSeek.

## Conclusion
Gemini (flash-lite) rewrites are not reliably better than the existing resolver: the gain is within run-to-run variation, the everyday failures stay mostly declined, some passes are on the wrong provision, one out-of-scope question is newly passed, and the prompt caused meaning loss. Not recommended for a fresh holdout as a replacement for the resolver in this FYP. If revisited: a stronger model on a paid tier, a prompt that keeps user-cited references (a change made after seeing these results, so only a fresh externally sourced set may judge it).
