# 2026-12-06: Malaysian context translation benchmark (ILMU v3.1 vs DeepSeek vs Gemini)

**Status:** done. Isolated, nothing integrated, nothing committed. Results are automated + Claude (blind), **not human-verified**. The dataset is `draft_unverified`.

**Folder:** `data/eval/runs/2026-12-06_malaysian_context_translation/`. Read `FINAL_REPORT.md` there first.

## What was done
- **Brief:** the author's (pasted) brief, "does a Malaysia-focused model translate Malaysian employment queries better?"
- **Pre-registration:** `PREREGISTRATION.md` was written before any paid call. It fixes the metrics, the critical-error rule, the residual-word lexicon, the decision rules with a 3-error noise margin, and the spend guards.
- **Dataset:** 100 new draft queries:
  - 20 Malay, 30 Manglish, 20 Chinese (12 Simplified, 8 Traditional), 15 Malaysian English, 15 mixed;
  - written by Claude;
  - MG-06 and MG-07 verbatim from v1 (seen).
- **Run:** 600 calls (3 models x 100 items x 2 runs), the brief's prompt verbatim, settings copied from the earlier verified runs.
  - 600/600 succeeded, with no retries.
  - Spend: ILMU RM 0.29, DeepSeek about USD 0.018 actual (off-peak), Gemini USD 0.44.
- **Checks:**
  - automated checks;
  - the production language gate, run unchanged in `ml`;
  - blinded manual scoring by Claude, with the key opened after scoring.
- **Retrieval stage: not run.** There are no expected provisions, and writing them would break the gold-set rule.

## Results
- **Critical errors (200 outputs each):** DeepSeek 1, Gemini 2, ILMU 5.
- **Weighted score (1 to 5):**

| | ILMU | DeepSeek | Gemini |
|---|---:|---:|---:|
| All 100 | 4.92 | 4.88 | 4.97 |
| Manglish | 4.85 | 4.66 | 4.95 |

- **Pre-registered answers:**
  - ILMU: no measurable advantage, overall or on Manglish.
  - Selection: DeepSeek (Gemini is within the margin, so the tie-break applies).
  - Gemini does not justify its cost.
  - The frozen architecture should not change.
- **Sensitivity, which reverses the selection:**
  - DeepSeek returned 14 of 30 Manglish items unchanged (25 outputs).
  - They are scored minor because they contain only English words; the rule was fixed blind, before unblinding.
  - Counted as critical: Gemini 4, ILMU 11, DeepSeek 26.
  - Cause: the prompt line "If the input is already English, return it unchanged".
- **MG-06:** ILMU untranslated again, in both runs. It knows "potong gaji" (MG-01, MX-05 correct), so this is a "this is English" classification error.
- **MG-07:** no model kept "I must work" + the question. Gemini now adds "if" in both runs; it was the only one that kept the statement on 2026-12-05.
- **Language gate:** it passes all 600 outputs, all 30 Manglish queries returned unchanged, 85/85 half-translations and the empty string.
  - **Correction:** earlier in the session I said the gate would catch MG-06. It does not.
  - The strict residual-word check does catch it.

## Problems found
- **Commentary pattern bug:** `here is` matches inside "there is" (11 false positives, real count 0). Left as pre-registered and reported.
- **Strict check false positive:** a correctly quoted 'gaji' (BM-17).

## Waiting for the author
- **Bilingual human review:** `human_review_sheet.csv`.
- **Decision on a follow-up test:** Manglish through DeepSeek translation, then the existing resolver, then retrieval. This shows whether DeepSeek's pass-through matters in the real pipeline.
- **Whether any of this goes into the report** (as future work, given the freeze).
