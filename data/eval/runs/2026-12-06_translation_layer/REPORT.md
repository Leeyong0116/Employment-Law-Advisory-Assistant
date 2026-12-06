# Translation layer: live check (2026-12-06, branch `translation-layer`)

**Plan:** `docs/plans/2026-12-06-translation-layer.md` (checks fixed before the run). **Script:** `run_check.py`. **Records:** `records.jsonl`, `run_status.json`, `run.log`.

**Set:** the 40 Malay and Chinese items of the benchmark dataset (`../2026-12-06_malaysian_context_translation/dataset_draft.jsonl`): seen, `draft_unverified`, no expected provisions. 36 in scope, 4 out of scope (EPF, SOCSO). 2 runs, region peninsular, through `Engine.ask` (the production path with `api.translation: true`; the committed default is false).

## Pre-registered pass checks (all met)
| Check | Result |
|---|---|
| Every question stopped by the gate on its raw text, so it took the new path | 80 / 80 |
| Translated (shown as "Interpreted as") | 80 / 80; 0 refused by the translation check |
| Numbers, amounts, durations missing from the translation (`must_keep`) | **0** |
| Answers not in English (CJK, gate fail or Malay lexicon word) | **0** |
| Invalid citation markers | **0** |
| Region leaks (a citation outside Peninsular Malaysia / nationwide) | **0** |

## Descriptive results (not scored against a gold standard)
| | Run 1 + run 2 |
|---|---:|
| In scope answered | 51 / 72 (Malay 28 / 36, Chinese 23 / 36) |
| In scope INSUFFICIENT_CONTEXT | 11 / 72 |
| In scope declined at the gate (low score) | 10 / 72 |
| Out of scope declined | **8 / 8** (BM-14 EPF, BM-15 PERKESO, ZH-10 EPF, ZH-19 SOCSO) |
| Same outcome in both runs | 36 / 40 (BM-08, BM-09, ZH-08, ZH-14 differ) |
| Median time per question (translate + resolve + retrieve + answer) | 10.4 s |

For comparison only (different sets): unseen English set 12 / 22 in scope answered, gold v2 55 / 60. The in-scope declines here are of the same kind as for English questions (retrieval and the gate), not translation failures: every translation was read and keeps the meaning, though a human has not checked them.

## English path
- The language gate passes every question of gold v2 (77), the noisy set (40) and the unseen set (30): none of them is ever translated, so their recorded results stand.
- Backend tests: 749 passed, 12 skipped.

## Cost
DeepSeek balance CNY 13.31 to 12.76 (about USD 0.08; off-peak). Estimate at peak list prices: USD 0.25 of the 0.40 guard.

## Limits
- Seen, Claude-written items; translations and answers not human-verified.
- Malay or Chinese input only; Manglish keeps the existing path (the gate passes it).
- An intent change (a statement turned into an "if", benchmark MG-07) cannot be detected automatically.
- Running note: the first attempt imported the benchmark's `checks.py`, whose import re-ran it and rewrote `automated_checks.jsonl`, `blind_key.json`, `blind_sheet.md` and `human_review_sheet.csv` there. Its output is seeded and its inputs unchanged; re-deriving `summary.json`, `evaluation_results.csv` and `consistency_analysis.csv` gave byte-identical files. The helper is now copied into `run_check.py`.

## Addendum 2026-12-07: Manglish check (option 1)
**Plan:** addendum in `docs/plans/2026-12-06-translation-layer.md`. **Script:** `run_manglish.py`. **Records:** `records_manglish.jsonl`, `run_status_manglish.json`, `run_manglish.log`. The 30 Manglish items (28 in scope, 2 out of scope), 2 runs, same branch, no code change.

| Measure | Result |
|---|---|
| Stopped by the gate / sent to the translator | 0 / 60, 0 / 60 (as designed) |
| Rewritten by the resolver into standard English | **60 / 60** (no KEEP, CLARIFY or UNCLEAR) |
| **Malay words left in the searched text** (15 items contain one) | **0** |
| Numbers missing from the searched text | 0 |
| Non-English answers / invalid markers / leaks | 0 / 0 / 0 |
| In scope answered: items with a Malay word | 18 / 30 |
| In scope answered: items with English words only | 14 / 26 |
| Out of scope declined (MG-12 SOCSO) | 2 / 2 |
| Same outcome in both runs | 26 / 30 |
| Median time per question | 5.6 s |

**Reading (as fixed before the run):** the resolver already turns Manglish into standard English, Malay words included ("Boss potong gaji RM300 because I MC 2 days" became "Can my employer deduct RM300 from my wages because I took 2 days of sick leave?"; MG-06 is now answered). Questions with Malay words are not declined more often than the others. **Option 2 is not needed; Manglish stays on the resolver path.**

Notes:
- The resolver prompt says "Do not translate a question written in Malay", yet it normalises Malay words inside Manglish. That is the behaviour wanted here.
- MG-07 ("Chinese New Year also must work, got triple pay or not?") is still rewritten as "If I am required to work...": the statement becomes a condition, as in the translation benchmark. Recorded, not fixed.
- The declines (10 low score, 12 INSUFFICIENT_CONTEXT) come after a clean English rewrite, so they are retrieval and gate limits, not language problems.
- Cost: DeepSeek CNY 12.76 to 12.35 (about USD 0.06); peak-price estimate USD 0.16 of the 0.40 guard.
