# Devlog 2026-12-05: single AI evidence-sufficiency gate vs the threshold gate (read-only)

Author's design: one gate only. An LLM reads the user's original question and the top 5 reranked chunks and answers SUFFICIENT (generate) or INSUFFICIENT (existing decline). No scope detector, no keyword list, no extra stage. Retrieval and reranking unchanged.

No production file, threshold or index changed; nothing committed. Files: `data/eval/runs/2026-12-05_ai_gate_script.py` (prompt in full, pre-registered criteria in its docstring), `..._analysis.py`, `..._results.json`.

## Setup
- Items: 154 searched items (gold v2 73 + 3 external, noisy v1 40, dev30 30, the five 8; 1 CLARIFY not searched). Top 5 = the frozen rerank top 5 (asserted equal to production in the feasibility run); retrieval searched the recorded resolver output; the gate saw the original question.
- Sources formatted by the production answer prompt's `_block` (citation, title, jurisdiction, status).
- Model: the existing DeepSeek `deepseek-flash`, temperature 0; thinking OFF and ON, 2 runs each (616 calls, 0 unreadable). Unreadable would count as INSUFFICIENT.
- The prompt was fixed before any run and not revised. It names no topics (no EPF / SOCSO / tax examples), so the out-of-scope dev items were not written into it.
- Pre-registered: better only if on gold v2, in both runs, out-of-scope false passes <= threshold AND in-scope false abstentions < threshold; all sets combined not more false passes; run agreement >= 95%.

## Results (FA = in scope declined, FP = out of scope passed)
| Set | Threshold | AI off, run 1 / 2 | AI on, run 1 / 2 |
|---|---|---|---|
| gold v2 (59 / 14) | FA 6, FP 4 | FA 11 / 11, FP 0 / 0 | FA 8 / 9, FP 1 / 1 |
| noisy v1 (30 / 10) | FA 1, FP 2 | FA 3 / 3, FP 0 / 0 | FA 3 / 3, FP 1 / 1 |
| dev30 (20 / 10), seen | FA 6, FP 0 | FA 1 / 1, FP 0 / 0 | FA 3 / 2, FP 0 / 0 |
| five (8), seen | FA 6 | FA 3 / 6 | FA 1 / 1 |
| All (117 / 34) | FA 19, FP 6 | FA 18 / 21, FP 0 / 0 | FA 15 / 15, FP 2 / 2 |
- External (3): all declined by the AI gate; the threshold passes SWK-033.
- Run agreement: off 149/154, on 150/154. Latency per call: off median 0.43 s (p95 0.8 s); on median 1.2 s (p95 12.9 s). About 950 prompt tokens per call.
- When the AI gate says SUFFICIENT for an in-scope item, the provision it names is a labelled one in 91/102 (on) and 85 to 87 of 96 to 99 (off).
- Evidence-aware view (post hoc, not the criterion): in-scope items with a labelled provision in the top 5 that were declined: gold v2 threshold 4, AI on 5 / 7, off 7 / 8; all sets threshold 13, on 8 / 9.

## Pre-registered verdict
**Fails** for both arms: on gold v2 the AI gate declines more in-scope questions (on 8 / 9, off 11, threshold 6), although it removes 3 (on) or 4 (off) of the 4 gold false passes. Agreement criterion met (96.8%, 97.4%).

## What the AI gate does well and badly
- Removes false passes the threshold cannot: JPPM-013 (Minister's decision), RDT-009 and NOISY-RDT-009 (unpaid EPF), SBH-033 (shutdown wages), in both runs, both arms. Remaining with thinking on: SWK-069 / NOISY-SWK-069 "How to file a complaint?" (names IRA s.8(1)).
- Rescues everyday wording (thinking on): F1, F2-fe, F3-fe, F4, F5 all SUFFICIENT naming the labelled provision (the five: 7/8 vs 2/8); GH-IS-04, IS-07, JTKSM-26, RDT-010.
- Defensible new declines: SWK-152 (only superseded Sarawak s.105E(1) retrieved, A1754 missing), SBH-078 (wrong provision, known regression), SBH-043 (s.83(1) not in the top 5), JTKSM-68 (inference item; job applicant, s.69F).
- Real misses: JTKSM-35 (ORP / HRP formulas s.60I(1A) to (1C) are in the top 5; declined in all 4 runs), RDT-007, NOISY-JTKSM-68, NOISY-RDT-005, NOISY-JPPM-003.
- Risky passes: GH-IS-09 SUFFICIENT on s.19(1) (s.20 not in the top 5); SWK-089 on MWO para 3 (the labelled provisions not in the top 5).
- Thinking off is unstable on the target cases (the five: 3 vs 6 declines between runs) and declines more; thinking on is better on every set except gold FA.

## Limits
Small groups (14 gold out of scope, 11 in scope without labelled evidence); dev30 and the five are seen and Claude-authored; noisy derives from gold; 2 runs per arm; gate-level only: the generator's own INSUFFICIENT_CONTEXT already catches many threshold false passes, so the end-to-end difference was not measured. Design notes for the author: the abstention decision becomes non-deterministic (about 3% flips) and depends on the API; core contribution 3 in CLAUDE.md (calibrated reranker threshold) would need rewording.
