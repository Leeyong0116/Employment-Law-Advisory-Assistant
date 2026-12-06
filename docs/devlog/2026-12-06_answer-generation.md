# Devlog 2026-12-06: Experiment C, answer generation benchmark (isolated)

**Status:** done. Not integrated, no production change, not committed. Waiting for the author's decision.

- **Report:** `data/eval/runs/2026-12-06_answer_generation/REPORT.md`. Plan: `docs/plans/2026-12-06-experiment-c-answer-generation.md` (approved by the author with "ok proceed"; recommended options taken: high reasoning, 20 items x 2 runs, 8,192 tokens, the numbers check). Whether the author will do a blind reading is still open; the sheet is ready.
- **Setup:** 20 saved gold v2 contexts, the deployed prompt m4-v6-layout rendered offline with a sha256 per item. Every reply was replayed through the unchanged production `Answerer.answer()`. The DeepSeek thinking-on baseline (2026-12-02) was reused.
- **Results** (run 1 / run 2):

  | Arm | In scope answered | Out of scope answered | Expected cited | Manual mean | Cost of 40 |
  |---|---|---|---|---:|---:|
  | DeepSeek | 13, 14 /15 | 1, 1 /5 | 12, 12 | 4.99 | 0 |
  | Claude Sonnet 5.5 | 13, 13 | 2, 1 | 12, 12 | 4.92 | 0.49 |
  | GPT-6.2 Sol | 14, 15 | 2, 2 | 12, 13 | 4.98 | 0.22 |
  | Gemini 4 Hydrogen | 14, 14 | 1, 1 | 13, 13 | 4.98 | 1.07 |

- **Notable:**
  - Gemini answers JTKSM-68 correctly, where DeepSeek declines.
  - Claude (run 1) and GPT answer the out-of-scope JPPM-013. Claude adds an unsupported "nothing further to do" conclusion.
  - Claude leaves about 31 claim sentences per run without their own marker.
  - GPT writes half the words. No wrong numbers in any arm.
- **Dry-run fix:** the blind sheet first used the wrong citation field names (`marker` / `label` instead of `number` / `citation`). Fixed before the final evaluation.
- **Spending:** USD 1.78 (Anthropic 0.49, OpenAI 0.22, Gemini 1.07). Cumulative today: 0.69 / 0.35 / 1.41.
- **Recommendation:** keep DeepSeek (no candidate clearly better; far cheaper). Record Gemini as the strongest on hard in-scope items and GPT as the most traceable.

## Closed (author's decision, 2026-12-06)
- **DeepSeek, thinking on,** stays the production generator and the baseline. Nothing is integrated.
- **Recorded:**
  - Gemini: strongest on difficult in-scope questions. The author wrote "multilingual", but the set was English only, so multilingual was not tested and this was raised with the author.
  - GPT: strongest traceability.
  - Claude: careful, but has citation coverage gaps.
- **Blind evaluation by the author:** pending.
- **Cases:**
  - SWK-106 is a regression case (sole-proprietor condition).
  - JTKSM-68 and JPPM-013 are kept as key evaluation cases.
- **Files and production:** all files kept; production unchanged.
- **Next:** Experiment D (end-to-end) proposal, `docs/plans/2026-12-06-experiment-d-end-to-end.md`. Not run.
