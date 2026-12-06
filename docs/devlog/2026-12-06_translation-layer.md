# 2026-12-06 / 12-07: DeepSeek translation layer (branch `translation-layer`)

**Status:** built and checked on branch `translation-layer`, **not merged, not committed**. `main` is unchanged and still frozen. Waiting for the author's merge decision.

## Decision (author)
- DeepSeek for translation, from the Malaysian context translation benchmark.
- On a branch; translate only questions the language gate stops; answers in English with "Interpreted as".
- Plan: `docs/plans/2026-12-06-translation-layer.md`.

## What changed
- `src/generation/translate.py` (new): the benchmark prompt verbatim (sha256 tested), a fail-closed check (empty, CJK or a residual Malay lexicon word = refused).
- `src/generation/answer.py`: `Answerer.translate`, on the answer model (thinking on, as benchmarked).
- `src/generation/condense.py`: `Resolution.translation`.
- `src/api/engine.py`: gate first; a stopped question is translated when `api.translation` is on, then goes through the existing resolver; a failed or refused translation gives the usual language decline. The answer model gets the English text only. Shared `_with_answerer` for the expired-session handling. `src/api/stream.py`: same for the stream.
- `config/config.yaml`: `api.translation`, **false by default** (author 2026-12-07; false = the frozen path). The live checks ran with it set to true.
- `src/api/smoke.py`: the Malay smoke question now expects a translation, not a decline.
- Tests: `tests/unit/test_translate.py`, 10 engine tests, 1 answerer test, fake `translate`. Backend 749 passed, 12 skipped. Frontend not changed (it already shows `interpreted_as`).

## Checks (plan, fixed before the run)
- English path: gold v2, noisy and unseen questions all pass the gate, so none is translated.
- Live, 40 Malay / Chinese items x 2 runs (`data/eval/runs/2026-12-06_translation_layer/REPORT.md`): 0 dropped numbers, 0 non-English answers, 0 invalid markers, 0 leaks; in scope answered 51/72, out of scope declined 8/8; outcome the same 36/40. About USD 0.08.

## Problem during the session
- The check script imported the benchmark's `checks.py`, which runs on import and rewrote four files in `data/eval/runs/2026-12-06_malaysian_context_translation/`. Seeded, same inputs: recomputed results byte-identical. Fixed by copying the helper.

## Waiting for the author
- Merge `translation-layer` into `main` (ends the freeze for this change), or keep it on the branch.
- Report wording: Bahasa Malaysia was future work; this brings in Malay / Chinese questions with English answers.
- Human check of a sample of translations (records.jsonl `interpreted_as` vs `reference_en`).

## Addendum 2026-12-07: why Manglish is not translated, and the check (option 1)
- Manglish passes the language gate (30% English words is enough), so it goes to the resolver, not the translator. The author asked to measure that path before changing it.
- 30 Manglish items x 2 runs: the resolver rewrote 60/60 into standard English with **0 Malay words left** and 0 dropped numbers; items with Malay words answered 18/30 in scope vs 14/26 for the others; MG-06 now answered. MG-07 still becomes an "if". About USD 0.06.
- Conclusion (pre-set reading): option 2 not needed; Manglish stays on the resolver path. Details: `data/eval/runs/2026-12-06_translation_layer/REPORT.md`, addendum.

## Commit (author's approval 2026-12-07)
- Committed to `translation-layer` and pushed; not merged into `main`. `api.translation` committed as **false**.
- The benchmark folder `data/eval/runs/2026-12-06_malaysian_context_translation/` is committed here for the first time. Its four files rewritten during the session (`automated_checks.jsonl`, `blind_key.json`, `blind_sheet.md`, `human_review_sheet.csv`) had **no earlier committed version** to compare with. The evidence that they are unchanged is indirect: the script is seeded, its inputs did not change, and the results recomputed from them (`summary.json`, `evaluation_results.csv`, `consistency_analysis.csv`) were byte-identical.
- Not committed: `src/generation/prompt.py` (a trailing-whitespace change that predates this work) and the other untracked files that predate it.
- Tests: backend 761 passed (database up). No paid run for the commit.
