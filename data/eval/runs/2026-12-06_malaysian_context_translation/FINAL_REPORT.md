# Malaysian context translation benchmark: ILMU v3.1 vs DeepSeek Flash vs Gemini 4 Hydrogen (2026-12-06)

**Isolated research experiment:**
- no production code, config, prompt, index, retrieval or generation setting was changed;
- nothing was integrated, merged or committed;
- the frozen `main` is untouched.

**Evidence status:**
- the dataset is `draft_unverified`, written by Claude;
- scoring is automated checks plus blinded scoring by Claude;
- **nothing here is human-verified.**

## 1. Executive summary
- **ILMU v3.1 shows no measurable advantage on Malaysian-language queries, under the pre-registered rules.**
  - It is the fastest (P95 0.4 s) and the most stable (88/100 identical across runs).
  - It also has the most critical errors (5 of 200 outputs).
  - It again returned MG-06 untranslated, in both runs.
- **The pre-registered criteria select DeepSeek Flash, thinking on:** 1 critical error.
  - Gemini (2 errors) is within the 3-error noise margin, so the pre-set tie-break decides: no new provider, then cost.
- **Main caveat: the selection depends on one scoring rule.**
  - DeepSeek returned 14 of the 30 Manglish items unchanged (25 of 60 outputs). They are scored "not normalised" (minor) because they contain only English words.
  - If those count as critical, the selection reverses: Gemini 4, ILMU 11, DeepSeek 26.
  - On the weighted scores, Gemini is best overall (4.97) and on Manglish (4.95, against ILMU 4.85 and DeepSeek 4.66).
- **The production language gate does not validate translations.**
  - It passed every real output.
  - It also passed all 30 Manglish queries returned unchanged (MG-06 included), every half-translated output and an empty string.
  - My earlier statement that the gate "would catch MG-06" was wrong.

## 2. Method
- **Same for all three models:** 100 queries, 2 runs (600 calls), one system prompt (the brief's Section 4 verbatim, sha256 `3d95d6be…`), plain-text output, `.strip()` on every reply.
- **Settings**, copied from the earlier verified runs:
  - ILMU v3.1: temperature 0;
  - DeepSeek `deepseek-flash`: `thinking: enabled`, temperature 0;
  - Gemini 4 Hydrogen: `reasoning_effort: low`, no temperature (ignored by Gemini 4).
  - All with max_tokens 1024. Model IDs were checked against `GET /models` before the run.
- **Pre-registration:** `PREREGISTRATION.md` was written before any paid call. It fixes the metrics, the critical-error definition, the residual-word lexicon, the decision rules and the spend guards.
- **Automated checks** (`checks.py`):
  - kept amounts, dates and quantities;
  - empty output;
  - CJK characters left in;
  - residual Malay words;
  - commentary patterns;
  - question-mark agreement;
  - English controls returned exactly;
  - the production language gate (`gate_check.py`, in the `ml` container, unchanged settings).
- **Blinded manual scoring** (`scores_manual.py`):
  - outputs labelled X / Y / Z per item;
  - seven weighted dimensions (meaning, context and intent 20% each; terminology 15%; English and completeness 10% each; consistency 5%);
  - critical flags for both runs.
- **One rule fixed during blind scoring, before unblinding:** "untranslated" (critical) means Malay or Chinese content words are left in. Manglish returned unchanged but made only of English words is "not normalised" (minor).

## 3. Dataset distribution
| Category | Items | Notes |
|---|---:|---|
| Standard Malay | 20 | |
| Manglish | 30 | MG-06 and MG-07 verbatim from v1 (**seen** before); the rest new |
| Chinese | 20 | 12 Simplified, 8 Traditional, Malaysian usage (块 = ringgit, 公积金 = EPF, 社險 = SOCSO, 做工, 外劳) |
| Malaysian English | 15 | should be returned unchanged |
| Mixed Malay-English-Chinese | 15 | e.g. "头家 suruh saya kerja public holiday, 但是没有 extra pay." |

- Each row has:
  - intended meaning, draft reference translation;
  - terminology, traps;
  - `must_keep` groups, form, a negation marker, scope (8 out of scope: EPF / SOCSO).
- **Limitation:** Claude wrote every item. The code-switching is realistic in intent but not sampled from real users.

## 4. Model comparison (run 1 weighted score; critical errors over both runs)
| | ILMU v3.1 | DeepSeek, thinking on | Gemini 4 Hydrogen |
|---|---:|---:|---:|
| Weighted mean, all 100 | 4.92 | 4.88 | **4.97** |
| Meaning / Malaysian context / Legal intent | 4.92 / 4.92 / 4.93 | **4.99** / 4.74 / **4.97** | 4.97 / **4.98** / **4.97** |
| Terminology / English quality / Completeness / Consistency | 4.94 / 4.77 / 4.97 / 4.94 | 4.98 / 4.49 / 5.00 / 4.88 | **4.99 / 4.93 / 5.00 / 4.98** |
| **Critical errors (200 outputs)** | 5 | **1** | 2 |
| Not-normalised Manglish outputs | 6 | 25 | **2** |
| Items with any deduction / with a score of 3 or less | 22 / 9 | 26 / 19 | **8 / 5** |
| Missing amounts or dates (automated) | 0 | 0 | 0 |
| English controls exact (run 1, run 2) | 15, 15 | 15, 15 | 15, 15 |
| Real commentary | 0 | 0 | 0 |

## 5. Results by language
| | ILMU | DeepSeek | Gemini |
|---|---:|---:|---:|
| Standard Malay | 4.96 (0 critical) | 4.98 (0) | 4.98 (0) |
| Manglish | 4.85 (2) | 4.66 (1) | **4.95** (2) |
| Chinese (Simplified / Traditional) | 4.96 / 4.98 (0) | 5.00 / 4.95 (0) | 4.97 / 5.00 (0) |
| Malaysian English | 5.00 (0) | 5.00 (0) | 5.00 (0) |
| Mixed | 4.84 (**3**) | 4.94 (0) | **4.99** (0) |

**All three models are near ceiling on standard Malay, Chinese and Malaysian English.** The differences are all in Manglish and mixed text.

## 6. Malaysian context understanding
- **All three got these right:**
  - "potong gaji" as a deduction;
  - "kena buang kerja" as dismissed;
  - MC as medical leave;
  - 炒鱿鱼 as fired;
  - 公积金 as EPF and 社險 as SOCSO;
  - 块 kept as RM, never yuan or dollars;
  - "hangus" as forfeited;
  - 头家 as boss.
- **ILMU is better on one Malaysian Chinese usage:** ZH-07 算给我 (pay me), which ILMU rendered as "paid". DeepSeek and Gemini read it literally as "calculated".
- **DeepSeek and Gemini are better at turning mixed sentences into English while keeping the statement.**
- **Conclusion:** no model shows a systematic gap in Malaysian vocabulary. The errors come from **deciding whether to translate at all** and from **sentence structure**.

## 7. Post-translation validation (language gate)
The production gate (`min_english_share` 0.3) was run unchanged:

| Case | Passed the gate |
|---|---:|
| Real outputs | 600 / 600 |
| Originals returned unchanged: Malay / Chinese | 0 / 20, 0 / 20 (stopped correctly) |
| Originals returned unchanged: **Manglish / mixed** | **30 / 30, 8 / 15** |
| Half-translated outputs | **85 / 85** |
| Empty output | **passes** (fewer than 3 words passes by design) |
| JSON wrapper / commentary prefix | passes |

- **What the gate is for:** it stops text that is mostly Malay or Chinese before retrieval. It is not a translation validator.
- **The strict check** (CJK characters or residual Malay words) works better:
  - it caught ILMU MG-06 in both runs;
  - it also flagged two particles ("pun", "meh");
  - it had one false positive (a correctly quoted 'gaji').
- **Neither check can see a meaning change.** The intent swaps (MG-07, MX-05, MX-13) pass both.
- **So a translation layer would need three safeguards:**
  - an explicit empty-output check;
  - the strict residual-word check;
  - showing `interpreted_as` to the user.

## 8. MG-06 and MG-07
- **MG-06:**
  - **ILMU understands the vocabulary but did not translate this item.** It translated "potong gaji" in MG-01 and MX-05, but returned MG-06 unchanged in both runs, as on 2026-12-05 under a different prompt. The failure reproduces and is a classification error ("this is English").
  - **It is not caught by the production gate**, only by the strict check.
  - DeepSeek and Gemini translated it correctly in both runs.
- **MG-07:**
  - **No model kept the statement "I have to work even on CNY" together with the question.**
  - Gemini (the only model to keep it on 2026-12-05) now writes "If I have to work..." in both runs.
  - DeepSeek returned it unchanged (run 1), then wrote "If I also have to work..." (run 2).
  - ILMU wrote "Do I get triple pay for working on Chinese New Year?": the obligation is lost (minor), but nothing is made hypothetical.
  - All kept Chinese New Year and triple pay, and none added assumptions.
  - This item is sensitive to the prompt and to sampling. It should not decide anything alone.

## 9. Consistency and latency
| | ILMU | DeepSeek | Gemini |
|---|---:|---:|---:|
| Identical text across runs | **88** | 39 | 52 |
| Same meaning across runs | 98 | 95 | **99** |
| Latency median / P95 | **258 / 406 ms** | 687 / 1,228 ms | 2,529 / 4,036 ms |
| Failed calls / retries | 0 / 0 | 0 / 0 | 0 / 0 |

- ILMU's raw replies all start with whitespace: 200 of 200, stripped before every check.
- **Identical wording is not correctness:** ILMU's most stable item, MG-06, is stably wrong.

## 10. Cost
- ILMU: RM 1.46 per 1,000 queries (about USD 0.35).
- DeepSeek: USD 0.18 at peak rates, about 0.09 off-peak.
- Gemini: **USD 2.22**.
- This whole experiment cost RM 0.29 + USD 0.018 (DeepSeek, actual) + USD 0.44. Details are in `cost_latency_report.md`.

## 11. Answers to the decision questions
1. **Does ILMU show an advantage on Malaysian-language queries?** **No measurable advantage** (pre-registered rule).
   - On the 65 Malaysian items it has 5 critical errors, against DeepSeek 1 and Gemini 2.
   - Weighted: ILMU 4.88, DeepSeek 4.82, Gemini 4.97.
2. **On Manglish?** **No measurable advantage.**
   - Critical errors: ILMU 2, DeepSeek 1, Gemini 2.
   - Weighted: ILMU 4.85 is above DeepSeek's 4.66 but below Gemini's 4.95.
   - ILMU normalises Manglish more often than DeepSeek (6 vs 25 unchanged outputs), but less often than Gemini (2).
3. **Is its Malaysian context understanding reflected in translation quality?** Partly.
   - Its vocabulary is right, and it is the only model to get ZH-07 right.
   - But its errors (MG-06 untranslated, MX-05 / MX-13 statements made hypothetical) are exactly on Malaysian code-switched input.
4. **Is DeepSeek still the better engineering choice?** **Yes:**
   - no new provider, key or privacy statement;
   - the fewest critical errors;
   - P95 1.2 s;
   - the cheapest per query.
   - **The condition:** its Manglish pass-through. DeepSeek is only right if Manglish returned unchanged is acceptable downstream. In production, the existing query-understanding resolver already rewrites everyday and Manglish wording, but this was **not tested** here.
5. **Does Gemini justify its extra cost?** **Not under the pre-registered rule.**
   - It has 2 critical errors against DeepSeek's 1.
   - Under the sensitivity rule, where not normalising counts as critical, **yes:** 4 vs 11 and 26.
   - Its quality lead is real on Manglish and mixed text, at 12 to 25 times DeepSeek's cost (peak / off-peak) and about 3 times its P95 latency.
6. **Which model for the experimental translation layer?** **DeepSeek Flash, thinking on**, by the pre-registered tie-break. Gemini is within the margin.
   - **My recommendation:** keep DeepSeek, but only together with the strict residual-word and empty-output checks and `interpreted_as`.
   - Run a follow-up before any claim: Manglish through DeepSeek translation, then the existing resolver, then retrieval.
   - If that follow-up shows the pass-through hurts retrieval, Gemini is the evidence-backed alternative.
7. **Is there enough evidence to change the frozen architecture?** **No.**
   - The data is draft_unverified, Claude wrote and scored it, and no human reviewed it.
   - The selection reverses under a reasonable alternative scoring rule.
   - At most, this justifies a bilingual human review and the follow-up retrieval test.

## 12. Limitations
- **Synthetic data:** 100 Claude-written queries, all draft references unverified.
- **Seen items:** MG-06 and MG-07 were seen in two earlier benchmarks.
- **One scorer:** Claude. It is not one of the three arms, so there is no self-preference. Blinding is partial, because writing styles can be recognised.
- **Sampling differs:** Gemini runs at its default sampling, the other two at temperature 0. DeepSeek is not deterministic even at 0.
- **The prompt drives a key behaviour:** its line "If the input is already English, return it unchanged" causes the Manglish pass-through. Another prompt could change the ranking (MG-07 already changed between prompts).
- **Retrieval impact (brief Section 9) was not run.** The new items have no expected provisions, and writing them now would break the gold-set rule. Future work.
- **Two checker defects, reported and not fixed:**
  - the commentary pattern matches "there is" (11 false positives, real count 0);
  - the strict check flags a correctly quoted word (BM-17).

## 13. Human review status
`human_review_sheet.csv` is ready: blinded X / Y / Z, both runs, with columns for the reviewer.
- **For a bilingual Malaysian reviewer:** confirm or correct each draft reference, and mark each output correct / minor / critical.
- **Not started.** Until it is done, every result above is "automated + Claude", not human-verified.

## Files
- **Inputs and run:** `PREREGISTRATION.md`, `build_dataset.py`, `dataset_draft.jsonl`, `run_translation.py`, `model_configs.json`, `run.log`, `run_status.json`, `translation_outputs.jsonl` (600 rows, raw usage and cost).
- **Checks:** `checks.py`, `automated_checks.jsonl`, `gate_check.py`, `gate_results.json`.
- **Scoring:** `blind_sheet.md`, `blind_key.json`, `scores_manual.py`, `summarise.py`, `summary.json`.
- **Results:** `evaluation_results.csv`, `consistency_analysis.csv`, `error_analysis.md`, `cost_latency_report.md`.
- **Review:** `human_review_sheet.csv`.
