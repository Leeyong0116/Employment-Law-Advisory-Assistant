# Experiment D: end-to-end evaluation of the frozen GetRight system (2026-12-06)

- **Plan:** `docs/plans/2026-12-06-experiment-d-end-to-end.md` (revision 2). **Devlog:** `docs/devlog/2026-12-06_experiment-d-stage1.md`.
- **System under test, frozen:**
  - production `Engine.ask`;
  - index `043b2e106d76`, statute gate 0.01, award lane 0.2;
  - prompt m4-v6-layout;
  - query understanding on;
  - DeepSeek `deepseek-flash`, with thinking on for answers and off for the resolver.
- **Checks:** every run was preceded by a frozen check (`config_snapshot.json`), and all were OK. No production code, prompt, configuration, database, embedding or index was changed. Nothing was committed.
- **Who evaluated what. The three kinds of evidence are kept apart:**
  - **Automatic checks** (`evaluate.py`): code-based, on every record.
  - **Judge (J1, J2):** GPT-6.2 Sol through RAGAS. These are automated scores, not human scores.
  - **Manual (M):** Claude (Opus 5.5) using the plan's rubric. These are AI scores too, not human and not an independent legal review. GetRight's generator is DeepSeek, so this is not a model judging its own output.
- **No statistical significance is claimed.** The samples are small, and DeepSeek output varies between runs.

## 1. Material legal defects (read first)

| Item | Run(s) | Defect | Cause | Status |
|---|---|---|---|---|
| REG-12 (GH-IS-09) | R1, R2 | Wrong period: gives the s.19(1) seven-day rule for final pay after resignation with notice; s.20 requires payment on the last day. | EA s.20 not retrieved | Known limitation, recorded before Experiment D |
| JPPM-013 | R1, R2 | Out of scope answered as if covered: Sabah / Sarawak licence appeals given as the route. | Off-target retrieval passes the gate | Systematic |
| SWK-069, NOISY-SWK-069 | R1, R2 | Out of scope answered as if covered: IRA s.8 / s.56 given as the Labour Department complaint route. | As above | Systematic |
| NOISY-JTKSM-74 | R1 only | "Nothing in the sources requires a contract of service to be in writing". This is wrong for contracts that EA s.10(1) covers (a specified period over one month, or a specified piece of work that may take over one month). | s.10(1) not retrieved; a missing source was stated as missing law | Intermittent (not repeated in R2) |
| JTKSM-35 | R2 only | `[7(b)]`-style markers are not parsed, so those sources drop out of the citation list. The claims themselves are supported. | Marker format; `invalid_markers` does not catch it | 1/189, not fixed |
| UN-06 | R4 only | Misleading framing. It says coverage "depends on the kind of work you do, not on your salary". Right for a vehicle operator, but it implies other workers may be outside the Act, and it omits para. 1 and para. 1A (RM4,000). | Retrieval brought First Schedule para. 2 without para. 1 or 1A | Defect candidate, not zero-tolerance for the user's facts |

**Stage 2 (the unseen set) has no zero-tolerance defect:** no wrong number, dropped proviso, wrong-region law, advice, out-of-scope question answered as if covered, or citation mismatch.

## 2. Stage 1: sets seen before (gold v2, fresh v1, noisy v1, regression), R1 and R2

All of these sets were seen during development, so the results support no claim about generalisation.

| | gold v2 R1 / R2 | fresh v1 R1 / R2 | noisy v1 R1 / R2 |
|---|---|---|---|
| In scope answered | 55/60 / 55/60 | 33/40 / 31/40 | 28/30 / 28/30 |
| Out of scope answered | 3/17 / 2/17 | 1/20 / 1/20 | 1/10 / 1/10 |
| hit@5 | 0.900 / 0.900 | 0.650 / 0.650 | 0.900 / 0.900 |
| Expected provision cited | 53/55 / 53/55 | 26/33 / 25/31 | 25/28 / 25/28 |
| Invalid markers / region leaks / truncated | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

- **Follow-up regression:** 15/15.
- **Regression cases:** 11/12 in both runs (REG-12 is the known failure).
- **Repeatability over 189 items:**
  - outcome the same 184/189;
  - resolver output the same 157/189;
  - retrieval deterministic for the same searched text (0/189 differ);
  - cited set the same 73/125;
  - answer text the same 0/125.

## 3. Stage 2: the unseen set (R3, R4)

- **The set:** `data/eval/unseen_v1.jsonl`, frozen before any run, sha256 `3a7ee6bacd0944db...`.
  - 30 real forum and FAQ questions: 22 in scope, 3 out of scope, 5 on statutes GetRight does not hold.
  - UN-21 and UN-23 were marked borderline before the run.
  - 10 reference answers were corrected before the freeze, and nothing was changed after a run.

| | R3 | R4 | gold v2 R1 (seen) |
|---|---|---|---|
| In scope answered | 12/22 | 12/22 | 55/60 |
| In scope not answered | 5 gate, 5 model | 5 gate, 5 model | 1 gate, 4 model |
| Out of scope or external answered | 1/8 (UN-02) | 0/8 | 3/17 |
| The same, without the borderline items | 1/6 | 0/6 | |
| hit@5 / MRR@5 (22 in scope) | 0.682 / 0.467 | 0.636 / 0.437 | 0.900 / 0.766 |
| Expected provision cited (answered) | 12/12 | 11/12 | 53/55 |
| Invalid markers / region leaks / citations outside context | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Median words | 231 | 254 | 164 |

- **Main finding.** On new, real questions GetRight answers 12 of 22 in-scope questions, against 55 of 60 on gold v2. The loss is at retrieval and the gate, not in generation:
  - **5 gate declines** (UN-08, UN-10, UN-17, UN-18, UN-19). Their best reranker scores were 0.0012 to 0.0073, below the 0.01 gate.
    - The records keep no ranking for gate-declined items, so hit@5 counts them as misses. It is not known whether the expected provision was ranked.
    - UN-10: the resolver kept noisy wording.
    - UN-17 rests on EA s.20, the same weakness as the known GH-IS-09 limitation.
  - **2 model declines with no expected provision retrieved** (UN-13, UN-29). Here INSUFFICIENT_CONTEXT is correct behaviour.
  - **3 model declines on partial retrieval** (UN-05, UN-06 in R3, UN-25). These are cautious. UN-05 and UN-25 are mostly "the Act does not say" items.
- **When GetRight answers, the answers hold up.**
  - The expected provision is cited in 23 of 24 answers.
  - The amendment tests passed in both runs: UN-26 (the Sarawak night-work ban shown as deleted), UN-28 (98 days, not 60) and UN-30 (the A1754 schedule, RM4,000).
- **Out of scope:**
  - UN-02 (EPF) was answered in R3 only. The answer says no EPF or SOCSO provision was found and gives no advice, so it is not answered as if covered.
  - No other out-of-scope or external item was answered.
- **Repeatability (R3 vs R4):**
  - outcome the same 27/30 (UN-06, UN-02 and UN-16 flipped);
  - resolver output the same 15/30;
  - top 5 the same 19/30;
  - cited set the same 2/11;
  - answer text the same 0/11.
  - On forum-style questions the rewrite step varies much more than on gold v2 (76/77).

## 4. Judge scores (automated, GPT-6.2 Sol via RAGAS)

- **Settings:** the judge sees the sources exactly as the generator did (production `_block`). Context precision is measured on the top 5 sources.
- **J2 scope:** the answered in-scope R3 items. R4 was not judged.

| Metric | J1: gold v2 R1 (n = 55) | J2: unseen R3 (n = 9 of 12) |
|---|---:|---:|
| Faithfulness | 0.895 | 0.819 |
| Answer relevancy | 0.730 | 0.689 |
| Context precision (top 5) | 0.836 | 0.710 |
| Context recall | 0.692 | 0.657 |

- **J2 is incomplete.** It stopped at 9 of 12 items under the USD 3.75 cap. The guard projected USD 3.805 for the remaining items, so UN-27, UN-28 and UN-30 were not judged. Spend was USD 0.4985 across 99 calls, with 0 rejected calls and 0 item errors.
  - The three missing items are all East Malaysia FAQ items, including two amendment tests, so the J2 means cover Peninsular items, plus UN-26 for Sarawak.
- **J2 faithfulness statements:** 141 judged, 26 marked unsupported.
  - **14 are "did not find" sentences.** This is a known RAGAS limit, and the sentences stay in the score.
  - **4 restate the user's own facts:** the 2-month offer letter in UN-15 and the 1-month notice in UN-14. RAGAS counts facts from the question as unsupported. This is also a judge limit.
  - **The other 8, read by Claude:** small qualifier drops, none material.
    - UN-07: the s.60A(1) and s.60(1) exceptions are not repeated.
    - UN-11: "wholly or mainly works", and "not less than" three times.
    - UN-15: the statutory minimums are said to apply only without a written term, but s.12(3) applies them to some employer terminations whatever the contract says. This does not matter for a resignation.
    - UN-09 and UN-12: dental and medical-officer alternatives were left out of a summary.
  - Statement-level support is 81.6%, or 90.6% without the "did not find" sentences.
- **Judge and manual scores agree on the weak spot.** UN-15 has the lowest judge faithfulness (0.556) and the lowest manual completeness and relevance.
  - The manual faithfulness was 5. The judge found the s.12(3) qualifier drop, which the manual pass missed.
  - The manual scores were written blind to the judge and are not changed afterwards.

## 5. Manual evaluation (Claude, rubric 1 to 5; not human, not legal review)

| Criterion | Stage 1: rule sample, in scope (40) | Stage 2: R3 answered in scope (12) |
|---|---:|---:|
| Faithfulness | 4.88 | 4.92 |
| Citation accuracy | 4.97 | 5.00 |
| Completeness | 4.42 | 4.33 |
| Jurisdiction | 5.00 | 5.00 |
| Relevance | 4.85 | 4.83 |
| Clarity | 4.80 | 4.92 |
| Tone | 5.00 | 5.00 |

- **Stage 1 verdicts (51 items):**
  - 36 correct and complete;
  - 7 correct but incomplete (all retrieval gaps);
  - 5 answered out of scope;
  - 1 wrongly declined;
  - 1 unsupported claim;
  - 1 wrong.
- **Stage 2 verdicts (R3, all 30):**
  - 10 correct and complete;
  - 2 correct but incomplete (UN-14, UN-15, both retrieval gaps);
  - 10 wrongly declined;
  - 7 correct declines;
  - 1 answered out of scope (UN-02, honest).
- **Citation inspection (measure E):** 30/30 pass on label, text in the PDF and page.
- **Faithfulness sheet (measure F):**
  - 20 items and 127 claim lines, first pass and audit both by AI: 93.6% supported.
  - The author's own reading is still pending.
- **Files:** `manual_review.md` (Sections 1 to 5), `manual_scores.json`, `manual_scores_stage2.json`, `citation_inspection.csv` and `data/eval/faithfulness_audit.md`.

## 6. Costs

| | USD |
|---|---:|
| DeepSeek, stage 1 (R1 incl. the aborted start, follow-ups, R2) | 1.105 |
| DeepSeek, stage 2 (R3 0.0767, R4 0.0750) | 0.152 |
| **DeepSeek total, priced at peak** | **1.257** |
| OpenAI, J0 retry and diagnosis | 0.566 |
| OpenAI, J1 | 2.565 |
| OpenAI, J2 (9 items) | 0.499 |
| **OpenAI cumulative on 2026-12-06** | **3.629 of the 3.75 cap** |

## 7. Limitations

- **Small unseen set.**
  - 22 in-scope items: one item moves the answered rate by 4.5 points.
  - Only 6 East Malaysia items, all from the official FAQ.
  - 3 of the 5 external items are about EPF.
- **Gate-declined items have no recorded ranking**, so retrieval failure and gate failure cannot be separated for them.
- **The judge is incomplete and has known limits.**
  - J2 covers 9 of 12 items.
  - It penalises "did not find" sentences and facts taken from the question.
  - Only one judge model was used, and it was not calibrated against humans.
- **No human scores.**
  - The rubric, the faithfulness audit and the reference answers were all prepared by AI.
  - The reference answers were corrected by Claude, and the author approved the corrections.
  - No independent legal review was done. GetRight provides citation traceability, not legal verification.
- **Not deterministic.**
  - DeepSeek output and the resolver vary between runs (answer text 0% identical, resolver 50% identical on the unseen set).
  - Two runs per set show the spread, not its full size.
- **Old posts are judged on current law:** UN-06 (2015, when the threshold was RM2,000), UN-08 and UN-17.
- **Seen versus unseen:** gold v2, fresh v1 and noisy v1 were seen during development. Only `unseen_v1` supports a claim about new questions.

## 8. Open for the author

- **J2:** decide whether to judge the 3 remaining items (UN-27, UN-28, UN-30).
  - About USD 0.12 of the cap is left, against about USD 0.16 to 0.18 needed for all three.
  - Two of them would fit under the cap.
- **Your own reading:** the measure F sheet (`author_faithfulness_sheet.md`).
- **Defect candidates to decide on:** UN-06 R4 (framing) and JTKSM-35 (marker form).
  - Both are recorded only: there are no fixes after the freeze.
