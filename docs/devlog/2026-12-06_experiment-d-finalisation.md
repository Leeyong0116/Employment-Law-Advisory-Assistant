# 2026-12-06: Experiment D finalisation (audit and consolidation)

**Task (author):** audit and consolidate the final evaluation results.
- No new experiments, no API calls, no production change.
- No change to frozen datasets, scores or labels.
- No deletions, no commit.

## What was audited

Every headline figure was recomputed with read-only Python over the files in `data/eval/runs/2026-12-06_end_to_end/` and compared with the reports.

| Check | Source | Result |
|---|---|---|
| Outcomes per set and run: in scope answered, not answered by stage, out of scope answered | `records_run1` to `run4.jsonl` | All match `eval_run*.json`, the pre-audit REPORT and the devlog |
| Denominators | records | gold v2 = 60 in scope + 14 out of scope + 3 external; fresh 40 / 9 / 11; noisy 30 / 10 / 0; unseen 22 / 3 / 5 |
| Decline rates with and without the borderline items | records (`borderline` field) | R3 out of scope answered 1/8, or 1/6 without the borderline items; R4 0/8 and 0/6. Match `A_abstention_without_borderline`. |
| hit@5, MRR, recall, ID context metrics | records, `eval_run*.json` | Match. Added: hit@5 on items that passed the gate (gold v2 54/59, fresh 26/36, noisy 27/29, unseen 15/17 and 14/17) |
| Expected provision cited | records | gold v2 53/55 (both runs), fresh 26/33 and 25/31, noisy 25/28, unseen 12/12 and 11/12 |
| Regression and follow-ups | `eval_run1/2.json` | Regression 11/12 in both runs, REG-12 failing. Follow-ups 15/15 (devlog). |
| R1/R2 repeatability | records | Outcome 184/189, resolver 157/189, same query with a different top 5 0, cited set 73/125, text 0/125: match |
| R3/R4 repeatability | records | Outcome 27/30, resolver 15/30, top 5 19/30, cited 2/11, text 0/11: match |
| Cause of each R3/R4 flip | records | Found: UN-06 (different resolver output), UN-02 and UN-16 (identical context, so generator variance). Of the 15 items with a different rewrite, only 1 changed outcome. |
| Expected provisions in the context, for model declines | records | UN-13 0/3, UN-29 0/4, UN-05 1/2, UN-06 1/4, UN-25 1/1 (R3); UN-16 1/2 (R4) |
| J1 / J2 coverage and cost | `ragas_scores*.jsonl`, `judge_raw*.jsonl`, `judge_summary*.json` | J1 55/55 items, 605 calls, USD 2.5648. J2 9/12 items, 99 calls, USD 0.4985. 0 rejected calls and 0 item errors in both. Means and statement counts match. |
| OpenAI spend chain | the `judge_trial*`, `judge_faithfulness_diagnosis*` JSON files, the comparison experiments' `cost_breakdown.json` | 0.3531, then 0.4912, 0.5402, 0.5657, 3.1305 and 3.6290 at each step. Consistent. The Experiment C cumulative (0.353) equals J0's starting value. |
| DeepSeek ledger | `deepseek_ledger.json`, `eval_run*.json` | Parts sum to 1.2571 (stage 1 1.1054, stage 2 0.1517): match |
| AI rubric means and verdicts | `manual_scores.json`, `manual_scores_stage2.json` | All means and verdict counts match `manual_review.md` and the REPORT |
| Measure F | `data/eval/faithfulness_audit.md` | S 102, P 7, U 0, N 18 (127); 102 / 109 = 93.6%: match |
| Citation inspection | `citation_inspection.csv` | 30/30 pass; the text-match counts differ (discrepancy 2) |
| Comparison experiment reports | their `summary.json`, `retrieval_metrics.json`, `auto_metrics.json`, `cost_breakdown.json` | Headline scores and costs spot-checked: match |

## Discrepancies and how they were handled

1. **Pre-audit REPORT cost table.**
   - It gave "J0 retry and diagnosis" as USD 0.566. That figure is the day's cumulative OpenAI spend, and it includes USD 0.3531 spent before Experiment D.
   - The actual figure is USD 0.2127. Experiment D's OpenAI total is USD 3.276; the day's total is 3.629.
   - Corrected in the consolidated REPORT.
2. **`manual_review.md` citation text counts.**
   - It says 18 exact and 9 near; the CSV has 20 exact, 7 near and 3 CHECK. The 30/30 verdict is unchanged.
   - A correction note was added; the original line was kept.
3. **`manual_scores_stage2.json`, UN-25 decline cause.**
   - It is labelled "partial retrieval", but the one expected provision was in the context.
   - The label was kept, because scores and labels are not changed. A note was added to `manual_review.md`, and the REPORT gives the verified split.
4. **Stage 1 devlog, NOISY-JTKSM-74.**
   - The defect-scan line still had the too-broad s.10(1) wording.
   - A dated correction was added under it; the line was kept.
5. **Pre-audit REPORT, J2.**
   - "Two of them would fit" holds only at the mean cost per item. At the highest item cost seen, two would cost USD 0.123, more than the 0.121 left.
   - Restated in the REPORT.
6. **`j2.log`.** The J2 lines are labelled "J1 USD", a label carried over from the J1 script. The values are J2 spend. Noted only.

No reported figure conflicted with its source data apart from these.

## Interpretation points fixed in the final texts

- **Kinds of evaluation:** the judge, the AI rubric and Measure F are each labelled as AI evaluation. None is a human score or a legal review.
- **12/22 is coverage, not accuracy.** Answer quality is reported on the answered items only.
- **Declines are split by stage:** score gate, model decline with nothing retrieved, partial retrieval, or full retrieval. The records cannot separate gate calibration from ranking for gated items.
- **Rewrite variability:** it is not presented as a cause of the stage 2 loss (1 of 3 flips).
- **Correct decline, wrongly declined, and out of scope answered** are kept as separate categories.

## Files

- **Rewritten:** `data/eval/runs/2026-12-06_end_to_end/REPORT.md`. The pre-audit version is kept as `REPORT_preaudit_2026-12-06.md`.
- **Correction notes added** (existing text unchanged):
  - `manual_review.md` (Sections 1 and 5);
  - `docs/devlog/2026-12-06_experiment-d-stage1.md`.
- **New:**
  - `docs/reports/fyp-evaluation-results-summary.md` (Results and Discussion text);
  - this devlog.
- **CLAUDE.md:** one status line updated.

## Production and data

- No production code, prompt, configuration, database, embedding or index was changed.
- The frozen datasets are unchanged. Their sha256 prefixes, rechecked at the end, match `frozen_check.py`:
  - `unseen_v1` `3a7ee6bacd0944db`;
  - `gold_set_v2` `1ea84f069d90afae`;
  - `noisy_set_v1` `6226cd0679fa4b81`;
  - `rescue_fresh_v1` `171276ee00bee980`.
- No API call was made, and nothing was committed or deleted.
- The only diff under `src/` is the trailing space in `src/generation/prompt.py` from 2026-12-04, which is not from this session.
