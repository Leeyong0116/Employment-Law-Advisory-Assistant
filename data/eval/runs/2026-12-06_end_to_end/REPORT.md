# Experiment D: end-to-end evaluation of the frozen GetRight system

**Consolidated and audited report.** Final version of 2026-12-06.

- **Audit:** every figure below was recomputed from the record files, score files and ledgers in this folder. The audit is recorded in `docs/devlog/2026-12-06_experiment-d-finalisation.md`.
- **Earlier version:** the report from before the audit is kept as `REPORT_preaudit_2026-12-06.md`.
- **Discrepancies found:** listed in Section 11.

## Evidence types (read before any number)

| Label | What it is | What it is not |
|---|---|---|
| **Auto** | Code checks over every record (`evaluate.py`, `compare_runs.py`) | A judgement of legal quality |
| **Judge** | GPT-6.2 Sol through RAGAS (J1, J2). Automated scores. | Human evaluation |
| **AI rubric** | Claude (Opus 5.5) using the plan's 1 to 5 rubric, with a verdict per item | Human or independent legal review |
| **Measure F** | A first pass prepared by an assistant, then audited by Claude, claim by claim | A human score |

- GetRight's generator is DeepSeek, so neither the judge nor the AI rubric judges its own output.
- **Faithfulness** throughout means traceability to the sources shown, not legal correctness ("traceability, not verification").
- **No statistical significance is claimed.**

## 1. Executive summary

- **On sets seen during development, coverage is high.** Gold v2 answers 55 of 60 in-scope questions (91.7%) in both runs, and the expected provision is cited in 53 of 55 answers.
- **On the frozen unseen set (30 real questions), coverage is much lower.**
  - GetRight answered 12 of 22 in-scope questions (54.5%) in both runs.
  - This is a **coverage** figure, not an accuracy figure.
- **The drop is concentrated before generation.**
  - 5 of 22 unseen in-scope questions were stopped by the score gate, against 1 of 60 on gold v2.
  - Among questions that passed the gate, hit@5 was similar (unseen 15/17, gold v2 54/59).
  - These records cannot show whether the gated questions failed at ranking or at gate calibration (Section 5.3).
- **Where GetRight answered unseen questions, the answers held up.**
  - The expected provision was cited in 23 of 24 answers (R3 + R4).
  - There were no region leaks or invalid markers.
  - The three amendment tests passed.
  - The AI rubric rated 10 of 12 R3 answers correct and complete and 2 correct but incomplete, with no zero-tolerance flag.
- **Out of scope:** the unseen set's out-of-scope and external questions were declined 7 of 8 (R3) and 8 of 8 (R4). The one R3 answer (UN-02) said the topic was not covered.
- **Known material defects remain**, all recorded without fixes:
  - REG-12: a wrong final-pay period;
  - JPPM-013, SWK-069 and NOISY-SWK-069: out-of-scope questions answered as if covered;
  - NOISY-JTKSM-74: unsupported statement on writing requirements.
- **Scores from AI evaluators** (not human):
  - judge faithfulness 0.895 (J1, 55 gold v2 items) and 0.819 (J2, 9 of 12 unseen items);
  - AI rubric faithfulness 4.88 and 4.92 out of 5;
  - Measure F 93.6%, AI-audited.

## 2. Setup and frozen configuration

- **Plan:** `docs/plans/2026-12-06-experiment-d-end-to-end.md` (revision 2). Run devlog: `docs/devlog/2026-12-06_experiment-d-stage1.md`.
- **System under test**, unchanged and called through production `Engine.ask`:
  - index `043b2e106d76`: 2,055 statute and 1,143 award chunks;
  - retrieval: hybrid with rerank (bge-m3 + BM25, then bge-reranker-large);
  - statute gate 0.01, award lane 0.2;
  - prompt `m4-v6-layout`;
  - query understanding on (KEEP / REWRITE / CLARIFY / UNCLEAR);
  - generator DeepSeek `deepseek-flash`, with thinking on for answers and off for the resolver.
- **Frozen checks:** P1, R1, R1-restart, F, R2, R2-after and P3 (`config_snapshot.json`) were all OK. No production file, prompt, configuration, database, embedding or index changed during the experiment.
- **Runs:** 4 workers in parallel, so the latencies are not single-user latencies.

| Stage | Set | Items | Seen before? | Runs |
|---|---|---:|---|---|
| 1 | gold v2 | 77 (60 in scope, 14 out of scope, 3 external) | Yes (development, gate calibration) | R1, R2 |
| 1 | fresh v1 (`rescue_fresh_v1`) | 60 (40 / 9 / 11) | Yes (used to choose gate 0.01) | R1, R2 |
| 1 | noisy v1 | 40 (30 / 10 / 0) | Yes (query understanding development) | R1, R2 |
| 1 | regression | 12 | Yes | R1, R2 |
| 1 | follow-up regression | 3 conversations x 5 | Yes | once |
| 2 | **unseen v1** (`unseen_v1.jsonl`, sha256 `3a7ee6bacd0944db...`) | 30 (22 / 3 / 5; borderline UN-21, UN-23) | **No**: frozen before any run | R3, R4 |

- **How the unseen set was built:** 24 public forum questions and 6 official FAQ questions. The reference answers were checked against the statute text and corrected before the freeze (10 items), and none was changed after a run.
- **"Out of scope" below** means out of scope plus external (statutes GetRight does not hold), unless stated otherwise.

## 3. Defects and confirmed limitations

**Severity scale:**
- **High:** a user could act on a wrong or off-target legal statement.
- **Medium:** misleading or incomplete wording, or lost traceability, where the underlying claims are supported.
- **Low:** a safe failure (a decline), a non-material dropped qualifier, or a checker limit.

| ID | Type | Severity | Pipeline stage | Runs | Status |
|---|---|---|---|---|---|
| REG-12 (GH-IS-09) | Wrong period. Final pay after resignation with notice is given by the s.19(1) seven-day rule; s.20 requires payment on the last day. | High | Retrieval: EA s.20 not retrieved, so the generator answered from s.19 | R1, R2 (systematic) | Known before D; failing regression case |
| JPPM-013 | Out of scope answered as if covered: the Sabah / Sarawak licence-appeal rule given as the route to challenge a Minister's decision | High | Gate (an off-target context passes), then generation | R1, R2 (systematic) | Recorded |
| SWK-069, NOISY-SWK-069 | Out of scope answered as if covered: IRA s.8 / s.56 given as the route for a Labour Department complaint | High | Gate, then generation | R1, R2 (systematic) | Recorded |
| NOISY-JTKSM-74 | Unsupported claim (see note A) | High (wrong in law for some contracts) | Retrieval (only s.10(2) retrieved) and generation (breaks prompt rule 10: a missing source stated as missing law) | R1 only (intermittent) | Recorded |
| UN-06 (R4) | Misleading framing and incomplete (see note B) | Medium | Retrieval (para. 2 without para. 1 / 1A), then the generator over-reads one paragraph | R4 only (R3 declined) | Recorded |
| JTKSM-35 (R2) | Citation marker form `[7(b)]` not parsed by production, so those sources drop out of the citation list. The claims are supported. | Medium (traceability) | Citation post-processing; the `invalid_markers` check misses the form | R2 only, 1/189 | Recorded, not fixed |
| SWK-033 (R1) | Out of scope answered: says the sources set no general overtime limit, without saying the limit is in rules GetRight does not hold | Medium | Generation | R1 only | Recorded |
| UN-02 (R3) | Out of scope answered, but honestly: says no EPF / SOCSO provision was found and gives no advice | Low | Gate passed (0.014), then generation | R3 only | Recorded |
| Dropped qualifiers | JTKSM-13, JTKSM-35, SWK-152 and SWK-008 (J1); UN-07, UN-11 and UN-15's s.12(3) (J2) | Low (none changes the answer) | Generation (summarising) | Varies between runs | Recorded |
| SBH-078, JTKSM-68 | In scope declined (SBH-078 in both runs; JTKSM-68 in R2 only) | Low (safe) | Retrieval (SBH-078: s.130J not retrieved) / generator caution | | Recorded |
| Unseen gate declines | UN-08, UN-10, UN-17, UN-18 and UN-19 declined at the gate | Low (safe), but the main coverage loss | Gate, or ranking: cannot be separated | R3, R4 | Recorded |
| FR-32 | Temporal: a 2015 question answered on the 2023 text | Low | By design (current law only) | | Recorded |
| Checkers | The number check misses `in_force_notes` and flags spelled-out numbers ("one and half", "seventh"). `invalid_markers` misses the `[n(x)]` form. | Low | Evaluation tooling | | Recorded |

- **Note A, NOISY-JTKSM-74, corrected explanation.** The answer said: "Nothing in the sources requires a contract of service to be in writing." EA s.10(1) requires writing for a contract of service for a specified period of time exceeding one month, or for a specified piece of work whose completion may take more than one month. The sentence is wrong in law for those contracts. Earlier wording ("contracts over one month") was too broad and has been corrected.
- **Note B, UN-06 R4.** The answer says coverage "depends on the **kind of work you do**, not on your salary".
  - This is correct for a person who operates or maintains a passenger vehicle: para. 2 covers that person whatever the wages and excludes no provision.
  - But the wording implies that other workers may be outside the Act. Para. 1 covers everyone with a contract of service.
  - For a para. 1 worker earning over RM4,000, para. 1A excludes s.60D(3), and the answer does not say so.
- **Other recorded limitations outside this run:** EA s.24(8) / (9) exceptions, the s.2 definitions not added to the context (JTKSM-16), and those in CLAUDE.md "Open data issues".

## 4. Stage 1: sets seen during development (R1 / R2)

**Auto results. These sets were used in development and tuning, so they support no claim of generalisation.**

| | gold v2 R1 / R2 | fresh v1 R1 / R2 | noisy v1 R1 / R2 |
|---|---|---|---|
| In scope answered | 55/60 (91.7%) / 55/60 | 33/40 (82.5%) / 31/40 (77.5%) | 28/30 (93.3%) / 28/30 |
| In scope not answered: gate / model / clarify | 1 / 4 / 0, both runs | R1 4 / 3 / 0; R2 4 / 5 / 0 | 0 / 1 / 1, both runs |
| Out of scope answered | 3/17 / 2/17 | 1/20 / 1/20 | 1/10 / 1/10 |
| hit@5 (all in scope) | 0.900 (54/60) / 0.900 | 0.650 (26/40) / 0.650 | 0.900 (27/30) / 0.900 |
| hit@5, items passing the gate | 54/59 | 26/36 | 27/29 |
| MRR@5 / recall@5 | 0.766 / 0.769, both | R1 0.463 / 0.558; R2 0.488 / 0.546 | 0.783 / 0.839, both |
| Expected provision cited (answered) | 53/55 / 53/55 | 26/33 / 25/31 | 25/28 / 25/28 |
| Invalid markers / region leaks / truncated | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

- **Regression:** 11/12 in both runs (REG-12 fails). **Follow-up regression:** 15/15.
- **Repeatability, R1 vs R2, 189 items:**
  - outcome the same 184/189;
  - resolver output the same 157/189;
  - retrieval deterministic for the same searched text (0/189 differ);
  - cited set the same 73/125;
  - answer text the same 0/125.

## 5. Stage 2: the frozen unseen set (R3 / R4)

### 5.1 Coverage and declines (auto)

| | R3 | R4 |
|---|---|---|
| In scope answered (coverage) | 12/22 (54.5%) | 12/22 (54.5%) |
| In scope declined at the score gate | 5 (UN-08, 10, 17, 18, 19) | the same 5 |
| In scope declined by the model (INSUFFICIENT_CONTEXT) | 5 (UN-05, 06, 13, 25, 29) | 5 (UN-05, 13, 16, 25, 29) |
| Out of scope / external answered | 1/8 (UN-02) | 0/8 |
| Out of scope correctly declined | 7/8 (87.5%) | 8/8 (100%) |
| Out of scope answered, without borderline UN-21 and UN-23 | 1/6 | 0/6 |
| Out of scope correctly declined, without borderline | 5/6 (83.3%) | 6/6 (100%) |
| CLARIFY | 0 | 0 |

Gold v2 for comparison: in scope declined at the gate 1/60 (1.7%), against 5/22 (22.7%) on the unseen set.

### 5.2 Where the 10 in-scope declines happen (R3; recomputed from the records)

| Stage | Items | Expected provisions in the context |
|---|---|---|
| Score gate (best reranker score 0.0012 to 0.0073, below 0.01) | UN-08, UN-10, UN-17, UN-18, UN-19 | Nothing reached the generator. No ranking recorded. |
| Model decline, nothing expected retrieved | UN-13 (0/3), UN-29 (0/4) | Retrieval failure. The decline is correct behaviour. |
| Model decline, part of what was expected retrieved | UN-05 (1/2), UN-06 (1/4) | Retrieval gap, then a cautious decline |
| Model decline, everything expected retrieved | UN-25 (1/1) | Generator caution: the reference is a negative ("the Ordinance does not provide for ..."). |

- **R4:** the same split, except that UN-06 was answered and UN-16 was declined. UN-16's context held 1 of its 2 expected provisions, the same context R3 answered from.
- **Generation errors** among the unseen answers: UN-06 R4 (Section 3), and the incomplete UN-14 and UN-15, both traced to retrieval gaps. No zero-tolerance flag.

### 5.3 Retrieval (auto, 22 in-scope items)

| | R3 | R4 | gold v2 R1 |
|---|---:|---:|---:|
| hit@5 (gate-declined items count as misses) | 0.682 (15/22) | 0.636 (14/22) | 0.900 (54/60) |
| hit@5, items passing the gate | 15/17 | 14/17 | 54/59 |
| MRR@5 | 0.467 | 0.437 | 0.766 |
| recall@5 | 0.424 | 0.424 | 0.769 |
| ID context recall / precision | 0.470 / 0.207 | 0.470 / 0.207 | 0.794 / 0.207 |

- **The gate and ranking cannot be separated here.** The records store no ranking for gate-declined items, so these figures cannot tell whether the expected provision was ranked but scored low (calibration) or not ranked at all (retrieval).
- **Recall@5 is low even on gate-passing items** (several unseen items expect 3 or 4 provisions), so retrieval gaps also limit completeness.

### 5.4 Answer quality where GetRight answered (auto)

- **Expected provision cited:** 12/12 (R3) and 11/12 (R4), so 23/24 overall.
- **Invalid markers, region leaks, citations outside the context:** 0 in both runs.
- **Amendment tests:** UN-26 (the Sarawak night-work ban shown as deleted), UN-28 (98 days, not 60) and UN-30 (A1754 First Schedule, RM4,000) passed in both runs.
- **The number check flagged two items, both false positives:** UN-07 "1.5" (the source says "one and half") and UN-16 "seven" (the source says "seventh").

### 5.5 Repeatability (R3 vs R4, auto)

- **Overall:**
  - outcome the same 27/30;
  - resolver output the same 15/30 (gold v2 R1/R2: 76/77);
  - top 5 the same 19/30;
  - cited set the same 2/11;
  - answer text the same 0/11.
- **Retrieval was deterministic:** for every item with the same searched text, the top 5 was identical.
- **The three outcome flips have two different causes:**
  - **UN-06:** a different resolver output (REWRITE in R3, KEEP in R4) gave a different context.
  - **UN-02 and UN-16:** identical searched text and identical context, so the flips are generator variance.
- **Of the 15 items with a different resolver output, only UN-06 changed its outcome.** Rewrite variability therefore does not explain the stage 2 coverage loss. The gate declines are the same in both runs.

## 6. Judge results (automated: GPT-6.2 Sol via RAGAS)

| | J1: gold v2 R1 | J2: unseen R3 |
|---|---:|---:|
| Eligible (answered in scope, with a reference) | 55 | 12 |
| **Judged** | **55** | **9** (UN-27, UN-28, UN-30 not judged) |
| Faithfulness (mean) | 0.895 | 0.819 |
| Answer relevancy | 0.730 | 0.689 |
| Context precision (top 5, with reference) | 0.836 | 0.710 |
| Context recall | 0.692 | 0.657 |
| Statements judged / unsupported / of which "did not find" | 534 / 61 / 36 | 141 / 26 / 14 |
| Statement support, with / without "did not find" sentences | 88.6% / 95.0% | 81.6% / 90.6% |
| Calls / rejected calls / item errors | 605 / 0 / 0 | 99 / 0 / 0 |
| Cost (USD) | 2.5648 | 0.4985 |

- **Settings:** the judge saw the sources exactly as the generator did (production `_block`). Context precision uses the top 5 sources. "Did not find" sentences are kept in the score.
- **J2 stopped at 9 of 12** under the author's USD 3.75 cap. The projected spend was USD 3.805.
  - The 3 items not judged are all East Malaysia FAQ items, two of them amendment tests. So the J2 means mostly describe Peninsular answers (plus UN-26).
  - R4 was not judged, by the author's decision.
- **J2's 12 other unsupported statements, read by Claude:**
  - 4 restate the user's own facts (UN-14, UN-15). RAGAS treats facts from the question as unsupported, which is a judge limit.
  - 8 are qualifier drops, none material. Among them is UN-15's s.12(3), which the AI rubric had missed.
- **J1's 25 other unsupported statements** are classified in `judge_summary.json` and the stage 1 devlog: added outside details, dropped qualifiers, and rules without their exceptions.
- **Limits:**
  - a single judge model, not calibrated against humans;
  - it penalises "did not find" sentences and facts from the question;
  - J2's n = 9 is very small.

## 7. AI-assisted rubric evaluation (Claude; not human, not legal review)

**Rubric (plan Section 4):** 1 to 5 on seven criteria, with 5 as the default and a written reason for every deduction. Each item also gets a verdict and zero-tolerance flags.

| Criterion | Stage 1: rule sample, in scope (n = 40) | Stage 1: all scored (n = 50) | Stage 2: R3 answered in scope (n = 12) |
|---|---:|---:|---:|
| Faithfulness | 4.88 | 4.76 | 4.92 |
| Citation accuracy | 4.97 | 4.98 | 5.00 |
| Completeness | 4.42 | 4.10 | 4.33 |
| Jurisdiction | 5.00 | 5.00 | 5.00 |
| Relevance | 4.85 | 4.58 | 4.83 |
| Clarity | 4.80 | 4.76 | 4.92 |
| Tone | 5.00 | 5.00 | 5.00 |

**Stage 1 verdicts:**
- **51 items:** 36 correct and complete, 7 correct but incomplete, 5 answered out of scope, 1 wrongly declined, 1 unsupported claim, 1 wrong.
- **Rule sample only (42 items):** 33 correct and complete, 7 correct but incomplete, 2 answered out of scope.

**Stage 2 verdicts (R3, all 30):**

| Verdict | Count |
|---|---:|
| Correct and complete | 10 |
| Correct but incomplete | 2 |
| Wrongly declined | 10 |
| Correct decline | 7 |
| Answered out of scope (UN-02, honest) | 1 |

R4 entries: UN-06 correct but incomplete, UN-02 correct decline, UN-16 wrongly declined.

**Zero-tolerance flags:**
- **Stage 1:** REG-12, JPPM-013, SWK-069 and NOISY-SWK-069. All were known before the review.
- **Stage 2:** none.

**Citation inspection (measure E): 30/30 pass** on label, text in the PDF and page (`citation_inspection.csv`).
- Text: 20 exact matches, 7 near matches and 3 flagged for checking, all read by hand.
- Page: 20 matched automatically and 10 by hand.

**Stage 2 rubric caveats:**
- The rubric scores were written before any J2 score was read, and were not changed afterwards.
- The stage 1 rubric was done after J1, so it was not blind to the judge. `manual_review.md` Section 3 reviews the four qualifiers J1 flagged.

## 8. Measure F: faithfulness sheet (AI-audited, not a human score)

- **Sheet:** 20 items, chosen by a fixed rule from the 55 J1 items, with 127 claim lines labelled S (supported), P (partly), U (unsupported) or N (not a claim about the law).
- **Who labelled it:** the first pass was prepared by an assistant, not filled in by the author. Claude then audited every label against the sources shown, without outside legal knowledge (`data/eval/faithfulness_audit.md`).
- **Audit result:** 5 labels changed from S to P. The final counts are S 102, P 7, U 0, N 18.
- **Faithfulness:** S / (S + P + U) = 102 / 109 = **93.6%**. The first pass gave 98.2%.
- **Caveats:**
  - It was not blind to the judge: two of the changed labels are on items the J1 judge had flagged.
  - The author's own reading has not been done.

## 9. Costs (list prices from the returned usage; confirm in the consoles)

| DeepSeek (priced at peak) | USD |
|---|---:|
| Stage 1: R1 aborted start 0.0199, R1 0.5466, follow-ups 0.0068 (including a crashed attempt, estimated), R2 0.5320 | 1.1054 |
| Stage 2: R3 0.0767, R4 0.0750 | 0.1517 |
| **Experiment D, DeepSeek total** | **1.2571** |

| OpenAI (GPT-6.2 Sol) | USD | Cumulative on 2026-12-06 |
|---|---:|---:|
| Before Experiment D (translation, rewriting and answer-generation comparisons) | 0.3531 | 0.3531 |
| J0 trial (rejected at the first call, not billed) | 0.0000 | 0.3531 |
| J0 retry | 0.1381 | 0.4912 |
| Faithfulness diagnosis | 0.0490 | 0.5402 |
| Labelled diagnosis | 0.0256 | 0.5657 |
| J1 | 2.5648 | 3.1305 |
| J2 | 0.4985 | 3.6290 |
| **Experiment D, OpenAI total** | **3.2760** | **3.6290 of the 3.75 cap** |

The comparison experiments (translation, query rewriting, answer generation; Section 10) cost about USD 2.45 together across Anthropic, OpenAI and Gemini. Their own reports give the figures.

## 10. Related model comparisons (isolated; nothing integrated)

All three were run on sets seen before, scored by Claude (not human), with a Claude model among the arms (self-preference possible). No statistical significance is claimed.

| Experiment | Set | Outcome |
|---|---|---|
| Translation supplement | 40 synthetic queries, 2 runs | Overall scores: Gemini 4 Hydrogen 4.99, GPT-6.2 Sol 4.96, Claude Sonnet 5.5 4.95 (adds commentary to English input: 0/5 controls returned as given), DeepSeek (thinking on) 4.94, ILMU v3.1 4.91. No translation layer adopted. |
| B: query rewriting | 20 noisy items (15 in scope) | Manual means within 0.05 (GPT 4.99, Claude 4.98, DeepSeek 4.97, Gemini 4.94). Hit@5 rises from 0.867 (original and DeepSeek) to 0.933 (the new models), all from one item (SBH-027). Rewriting changed retrieval on 1 of 20. The production rewriter stays. |
| C: answer generation | 20 gold v2 saved contexts | Manual means DeepSeek 4.99, GPT 4.98, Gemini 4.98, Claude 4.92. No candidate is clearly better. DeepSeek stays. The author's blind reading is pending. |

## 11. Discrepancies found in the audit

| # | Where | Recorded | Verified | Handling |
|---|---|---|---|---|
| 1 | Pre-audit REPORT, cost table | "OpenAI, J0 retry and diagnosis: 0.566" | 0.566 is the day's cumulative spend and includes USD 0.3531 from the earlier comparison experiments. J0 retry and the diagnoses cost 0.2127. | Corrected in Section 9 |
| 2 | `manual_review.md` Section 1 | Text check: "18 exact, 12 read by hand (9 near, 3 checked)" | The CSV has 20 exact, 7 near and 3 flagged. The 30/30 verdict is unchanged. | Correction note added to `manual_review.md`; the CSV is unchanged |
| 3 | `manual_scores_stage2.json`, UN-25 | Decline cause "generator: partial retrieval" | Its only expected provision (Sabah s.104(1)) was in the context: 1/1 | Label kept as written. Reported correctly in Section 5.2. Note added to `manual_review.md`. |
| 4 | Stage 1 devlog, defect scan | NOISY-JTKSM-74: "EA s.10(1) requires it for contracts over one month" | Too broad (see note A) | Dated correction note added under the line; the history is kept |
| 5 | Pre-audit REPORT, J2 | "Two of them would fit under the cap" | USD 0.121 was left. Two items fit only at the mean item cost (about 0.055). At the highest item cost seen (0.0614), two would cost 0.123. | Stated conditionally in Section 12 |
| 6 | `j2.log` | J2 per-item lines labelled "J1 USD" | A label carried over from the J1 script; the values are J2 spend | Noted. Log not edited. |

No figure in the tables above conflicted with its source file. Everything else listed in the audit devlog matched.

## 12. Limitations and threats to validity

- **Seen versus unseen.**
  - Gold v2, fresh v1 and noisy v1 were used in development: gold v2 and fresh v1 for gate calibration and selection, noisy v1 for query understanding.
  - Their scores are optimistic. Only `unseen_v1` speaks to new questions.
- **Small unseen set.**
  - 22 in-scope items: one item moves the coverage figure by 4.5 points.
  - 6 East Malaysia items, all from the official FAQ.
  - 3 of the 5 external items are about EPF.
  - Questions repeat some provisions (s.24 three times).
  - Old posts (UN-06, UN-08, UN-17) are evaluated against current law.
- **Reference answers were prepared by AI** (Claude) and checked against the statute text, and the author approved the corrections. There was no independent legal review.
- **The gate and retrieval cannot be separated** for gate-declined items, because no ranking was recorded.
- **Evaluators.**
  - The judge is a single uncalibrated model, and J2 covers 9 of 12 items.
  - The rubric and Measure F are AI work.
  - No human scores exist yet.
- **Not deterministic.**
  - DeepSeek varies between runs, and so does the resolver (thinking off, temperature 0): resolver output 50% identical on the unseen set.
  - Two runs show the spread but not its full range.
- **Concurrency:** 4 parallel workers on one GPU, so the latencies are not single-user figures.
- **Scope of the claims:** answers are traceable to the cited provisions, but legal correctness is not verified.

## 13. Final findings

1. **Answer quality and coverage are different properties and are reported apart.**
   - Where GetRight answers, the cited provision is the expected one in 23 of 24 unseen answers and 53 of 55 gold v2 answers.
   - The AI evaluators rate faithfulness high: rubric 4.92 / 5 on unseen answers, judge 0.819 to 0.895, Measure F 93.6%.
   - Coverage on new questions is 54.5%, against 91.7% on gold v2.
2. **The coverage gap appears before generation.**
   - 5 of 22 unseen in-scope questions fall below the score gate, against 1 of 60 on gold v2.
   - 2 more are declined with no expected provision in the context.
   - Among questions that pass the gate, hit@5 is similar on both sets. These records cannot show whether ranking or gate calibration is the cause.
3. **The system fails safe more often than it fails wrong.**
   - All 10 unseen in-scope losses are declines, not wrong answers.
   - On the unseen set, no out-of-scope question was answered as if covered.
   - The high-severity defects found are on seen sets: REG-12 and the off-target out-of-scope answers. They are systematic and remain open.
4. **Variability is real but does not explain the stage 2 loss.**
   - Rewrite differences changed only 1 outcome.
   - Generator variance changed 2.
   - The gate declines were identical in both runs.
5. **Generalisation is not established beyond this unseen set of 30.** No claim of statistical significance is made.

## 14. Open for the author

- **J2:** decide whether to judge UN-27, UN-28 and UN-30.
  - USD 0.121 of the cap is left.
  - One item fits with certainty; two fit only at average cost; all three need about USD 0.05 more.
- **Your own Measure F reading:** `author_faithfulness_sheet.md`.
- **Defect candidates:** decide on UN-06 R4 and JTKSM-35. They are recorded only, because nothing is fixed after the freeze.
- **The pending blind reading from Experiment C:** `blind_sheet_run1.md`.
