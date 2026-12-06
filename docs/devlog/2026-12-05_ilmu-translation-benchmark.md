# Devlog 2026-12-05: ILMU translation benchmark (isolated)

**Status: run and scored. Waiting for the author's decision. Nothing integrated, no production change, not committed.**

- **Task:** compare ILMU text models as a translation-only layer (Malay, Manglish, Simplified / Traditional Chinese into English; English passed through).
- **Report:** `data/eval/runs/2026-12-05_ilmu_translation/REPORT.md`. All scripts, data and results are in that folder.
- **Models:** `ilmu-v3.1` and `ilmu-mini-v3.3`, verified via `GET /v1/models` and in every response.
- **Method:** the author's system prompt verbatim, temperature 0. 40 synthetic queries (frozen, sha256 `d8116665…`), two runs.
- **Results:** 160/160 calls succeeded, 0 reasoning tokens.
  - Means: v3.1 4.91, Mini 4.83.
  - Meaning-changing errors: v3.1 2, Mini 3 (Mini: resigned became "asked to resign"; a layoff became "fire the employee").
  - v3.1 returned one Manglish query untranslated (MG-06).
  - Both turned "Chinese New Year also must work" into a question.
  - Latency P95: 455 ms (v3.1), 438 ms (Mini).
  - Cost per 1,000 queries: RM 1.14 (v3.1), RM 0.07 (Mini).
- **Recommendation:** v3.1, with safeguards: re-run the language gate on the output, show the translation, strip whitespace. Neither model is error-free. Bilingual human review is needed before any report claim.
- **Scope:** Bahasa Malaysia is future work in `CLAUDE.md`; integration is the author's decision. A second external provider would receive questions.

## Addendum: DeepSeek comparison (same day)
`deepseek-flash` ran on the same benchmark: identical prompt and dataset, temperature 0, thinking off and thinking on, two runs, 160/160 calls succeeded.

| Measure | ILMU v3.1 | ILMU Mini | DeepSeek off | DeepSeek on |
|---|---:|---:|---:|---:|
| Mean score | 4.91 | 4.83 | 4.89 | 4.94 |
| Meaning-changing errors | 2 | 3 | 1 | 1 |
| P95 latency | 455 ms | 438 ms | 1.1 s | 1.8 s |
| Identical text across runs | 39/40 | 38/40 | 27/40 | 14/40 |

- **Cost per 1,000 queries:** USD 0.04 (DeepSeek off) and USD 0.11 (DeepSeek on), off-peak.
- **Malay:** DeepSeek translated the two tricky items (BM-01, BM-04) correctly.
- **Manglish:** the weak point for every model.
- **Recommendation, if a translation layer is adopted:** DeepSeek with thinking on. It adds no new provider and makes the fewest errors. ILMU v3.1 is the alternative. Details: REPORT.md, Addendum.
