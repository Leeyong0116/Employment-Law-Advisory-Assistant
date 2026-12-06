# Pre-registration: Malaysian context translation benchmark (2026-12-06)

Written before any paid call. Nothing below changes after the run; deviations are reported as deviations.

**Isolated experiment.** No production code, config, prompt, index or retrieval setting is changed. Nothing is integrated, merged or committed. Everything lives in this folder.

## Question
Does a Malaysia-focused model (ILMU v3.1) translate Malaysian employment queries measurably better than DeepSeek Flash (thinking on) and Gemini 4 Hydrogen?

## Fixed inputs
- **Dataset:** `dataset_draft.jsonl`, sha256 `813051a5…fb14`, 100 items:
  - 20 standard Malay, 30 Manglish, 20 Chinese (12 Simplified, 8 Traditional), 15 Malaysian English, 15 mixed Malay-English-Chinese.
  - **Status: `draft_unverified`.** Claude wrote every item and every reference translation. No bilingual human has reviewed them.
  - MG-06 and MG-07 are copied verbatim from `translation_set_v1` and were **seen** in earlier benchmarks. All other items are new.
- **Prompt:** the author's brief, Section 4, verbatim, as the system message. sha256 `3d95d6be…1c60`. Output is plain text, as in the earlier runs.
- **Models, settings copied from the verified earlier runs:**

| Model | Settings |
|---|---|
| `ilmu-v3.1` | temperature 0, max_tokens 1024 |
| `deepseek-flash`, thinking on | `thinking: enabled`, temperature 0, max_tokens 1024 |
| `gemini-4-hydrogen` | `reasoning_effort: low` (the lowest), max_tokens 1024, no temperature (Gemini 4 ignores it) |

- **Runs:** 2 runs, so 600 calls. Every output is stripped with `.strip()` before any check.
- **Spend guards** (list price from usage, checked after every item): ILMU RM 3.00, DeepSeek USD 0.40 (this keeps about USD 1.5 of DeepSeek balance for the demo), Gemini USD 2.00.
  - Expected spend: ILMU about RM 0.4, DeepSeek about USD 0.08, Gemini about USD 0.6.

## Scoring
1. **Automated checks** on all 600 outputs:
   - `must_keep` groups (amounts, dates, quantities, key nouns);
   - empty output;
   - English controls returned exactly;
   - CJK characters left in the output;
   - residual Malay / Manglish words from the fixed lexicon below;
   - commentary patterns (`translation`, `already in English`, `note:`, `here is`, more than 3x the reference length);
   - question-mark agreement with `form`;
   - the production language gate (`src/retrieval/language.py`, `min_words` 3, `min_english_share` 0.3, run unchanged in the `ml` container).
2. **Blinded manual scoring by Claude** (not human):
   - Run-1 outputs are shown per item as X / Y / Z, shuffled with seed 20261206. Model names are in a separate key, opened only after scoring.
   - Run-2 outputs are shown under the same label where they differ.
   - Seven dimensions, scored 1 to 5 (default 5, every deduction with a reason), with these weights:

| Dimension | Weight |
|---|---:|
| Meaning | 0.20 |
| Malaysian context | 0.20 |
| Legal intent | 0.20 |
| Terminology | 0.15 |
| English quality | 0.10 |
| Completeness | 0.10 |
| Consistency | 0.05 |

   - **Consistency:** 5 if run 2 has the same meaning, 3 if a nuance differs, 1 if run 2 adds or removes a critical error.
   - **Error flags per output (run 1 and run 2):**
     - meaning changed;
     - untranslated language;
     - wrong legal term;
     - wrong employer / employee / third party;
     - statement and question swapped;
     - negation changed;
     - hallucinated detail;
     - amount or date missing;
     - commentary.
   - **Critical error:** any flag except a wrong legal term that does not change the meaning. The scorer marks each wrong legal term as critical or minor, with a reason.
3. **Human review:** `human_review_sheet.csv` is prepared, blinded, for a bilingual Malaysian reviewer. Until it is filled in, every result is "automated + Claude", never "human-verified".

## Residual-word lexicon for the strict post-translation check (fixed now)
`saya majikan syarikat gaji potong tak boleh kena buang kerja cuti bagi masuk lagi dah nak sudah tanpa bayar kalau tapi betul sebab pun lah leh meh macam suruh hangus caruman sukarela esok paksa tukar sekarang berhenti notis pekerja hamil bersalin sakit dapat berapa jadi ke ka`

A post-translation output fails the strict check if it contains any CJK character or at least one lexicon word (whole word, case-insensitive). English controls are exempt.

## Language-gate test cases (Section 8 of the brief)
The production gate runs on six case types:
- the 85 non-English originals, as if returned unchanged;
- all 600 real outputs;
- synthetic partial translations, built by replacing the English reference's second half with the original's second half;
- mixed outputs (the MX originals);
- empty output;
- invalid-format outputs (JSON wrapper, commentary prefix).

Language-detection failures (the gate verdict) are reported apart from semantic failures (the manual flags).

## Decision rules (fixed before the run)
- **Error count:** critical errors are counted over both runs (200 outputs per model). The **noise margin is 3 errors**: a difference of 3 or fewer is "no measurable difference".
- **Q1, ILMU advantage on Malaysian-language queries** (BM + Manglish + Mixed, 65 items):
  - "advantage" only if ILMU has more than 3 fewer critical errors than **each** other model **and** a run-1 weighted mean at least 0.10 higher than each;
  - "disadvantage" if the reverse holds against either model;
  - otherwise "no measurable advantage".
- **Q2:** the same rule on the 30 Manglish items, with a margin of 2 errors.
- **Q3:** answered from Q1 and Q2 together with the "Malaysian context" dimension.
- **Q6, selection for the experimental translation layer:**
  - the model with the fewest critical errors wins if it beats the next one by more than 3;
  - otherwise, among the models within 3 errors of the best, the order is: no new provider (DeepSeek), then lower cost per 1,000 queries, then lower P95 latency.
  - This tie-break is stated in advance so that integration convenience only decides when quality does not.
- **Q5, Gemini justifies its cost** only if it has more than 3 fewer critical errors than both other models.
- **Q7, changing the frozen architecture:** this experiment cannot justify it on its own. The dataset is draft_unverified, it was written and scored by Claude, and no human has reviewed it. The answer is "not sufficient" unless a bilingual human review confirms the result; it can only recommend that review.

## Retrieval stage (Section 9 of the brief): not run
The new dataset has no expected provisions. Writing them now would mean Claude labelling items while reading the statute, which the project's gold-set rule forbids, so the existing evaluation data does not support this stage. It is recorded as future work.
