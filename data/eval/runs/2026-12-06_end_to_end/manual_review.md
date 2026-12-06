# Experiment D: manual evaluation (M), 2026-12-06

Scorer: Claude (Opus 5.5). This is not an independent legal review, and no paid API calls were made. GetRight's generator is DeepSeek, so this is not a model judging its own output. Every number below comes from run 1 (R1) unless it says otherwise.

## 1. Citation inspection (measure E): 30 of 30 pass

File: `citation_inspection.csv` (automatic checks: `citation_inspection_auto.csv`, script `citation_inspection.py`).

**Selection.** The cited chunks of R1 answers, by a fixed rule stratified by statute:

| Statute | Citations checked |
|---|---:|
| Employment Act 1955 | 9 |
| Labour Ordinance (Sabah) | 5 |
| Labour Ordinance (Sarawak) | 4 |
| IRA 1967, Act A1754, awards, Act 732, MWO 2024, TLB 1980 | 2 each |

**Each citation was checked three ways:**
- **(a) Label:** the label shown matches the chunk's stored citation, the chunk was in the answer's context, and its marker appears in the answer.
- **(b) Text:** the chunk's content is found in the raw PyMuPDF text of the source PDF.
- **(c) Page:** the stored page number is printed on the page where the text starts.

**Results:**
- **(a) Label:** 30/30 automatically.
- **(b) Text:** 18 exact matches. The other 12 were read by hand:
  - 9 were "near" because a page break or page header falls inside the text;
  - 3 needed a closer look:
    - EA s.58A, where a footnote sits between two pages;
    - Sabah s.110(3), which runs over pages 88 to 89;
    - MWO para 5, where the PDF's text layer moves the rate table, and every cell value matches.
- **(c) Page:** 20 matched automatically. The other 10 have the page number printed inside the header line ("52 Laws of Malaysia ACT 265"); read by hand, all match.

**No citation error was found.**

> **Correction (finalisation audit, 2026-12-06):** the text-check counts above do not match `citation_inspection.csv`.
> - The CSV has 20 exact matches, 7 near and 3 flagged (CHECK), not 18 / 9 / 3.
> - All 30 still pass, so the verdict is unchanged.

## 2. Rubric (plan Section 4): 51 items

File: `manual_scores.json`.

**Sample rule:** R1 answered items in file order, every 3rd from the first, in each of gold v2, fresh and noisy (42 items). Added to these are 9 watch and defect cases. SBH-078 was declined, so it gets a verdict only.

| Mean score (1 to 5) | All 50 scored answers | Rule sample, in scope (40) |
|---|---:|---:|
| Faithfulness | 4.76 | 4.88 |
| Citation accuracy | 4.98 | 4.97 |
| Completeness | 4.10 | 4.42 |
| Jurisdiction | 5.00 | 5.00 |
| Relevance | 4.58 | 4.85 |
| Clarity | 4.76 | 4.80 |
| Tone | 5.00 | 5.00 |

**Verdicts, all 51:**
- correct and complete: 36;
- correct but incomplete: 7;
- answered out of scope: 5;
- wrongly declined: 1 (SBH-078);
- unsupported claim: 1 (NOISY-JTKSM-74);
- wrong: 1 (REG-12).

On the rule sample alone (42): correct and complete 33, correct but incomplete 7, answered out of scope 2.

**Zero-tolerance flags (material defects), all known before this review:**
- **REG-12 (GH-IS-09), wrong period.** A resignation with notice ends the contract under EA s.12, and s.20 then requires the wages on the last day. The answer gives the s.19(1) seven-day rule and says final pay is "not tied to your last day". EA s.20 was not retrieved.
- **JPPM-013, SWK-069, NOISY-SWK-069: out of scope answered as if covered.** Off-target provisions are presented as the complaint or appeal route.

**Other findings:**
- **NOISY-JTKSM-74 (unsupported claim):** "Nothing in the sources requires a contract of service to be in writing". EA s.10(1) requires a contract of service to be in writing where it is for a specified period of time exceeding one month, or for the performance of a specified piece of work that may take more than one month. The sentence denies any writing requirement, which is wrong for those contracts. s.10(1) was not retrieved (only s.10(2)). Run 1 only. (Explanation corrected 2026-12-06; the verdict is unchanged.)
- **Incomplete answers trace to retrieval, not generation.** Each "correct but incomplete" verdict is a retrieval gap; the answer then says "GetRight did not find", which is honest. The gaps:
  - IRA s.20 and EA s.12 / s.13 in RDT-007 and NOISY-RDT-005;
  - EA s.19(1) in FR-01;
  - the s.81A definition in FR-35;
  - NWCC ss.44 to 47 in SWK-093;
  - MWO para 2 and A1748 in SWK-089.
- **Accuracy is high.** No wrong number, no region leak, and no citation that misrepresents its source in the 50 answers. The one exception is REG-12's period.
- **A temporal limit:** FR-32 asks about December 2015 (ten paid holidays then) and is answered on the 2023 text (eleven).

## 3. Qualifier issues found by the judge (J1)

| Item | Run 1 sentence | Source | Run 2 | Assessment |
|---|---|---|---|---|
| JTKSM-13 | "The eligible period is **98 consecutive days**" | EA s.37(1)(d): "not less than ninety-eight consecutive days" | Keeps "not less than" | Qualifier dropped. Not material: 98 is the minimum the employee can rely on. |
| JTKSM-35 | "ORP ... excludes incentive-scheme payments" | s.60I(1)(a): "an **approved** incentive payment scheme" | Keeps "approved" | Qualifier dropped. Could matter for an unapproved scheme (it stays in ORP); not material for this question. |
| SWK-152 | "temporary disablement compensation or periodical payments under the relevant compensation or social security schemes" | s.105E(5): periodical payments **for temporary disablement** under the SOCSO Act | Does not mention it | Ambiguous wording. Read widely, it would understate sick leave; not material. |
| SWK-008 | "rest-day, public-holiday or overtime work" | A1754 s.40, new s.109(2): gazetted public holidays **referred to in s.104(1)(a) and (b)** | Keeps "gazetted public holiday referred to in the source" | Qualifier dropped in a heading. Not material: these are the holidays the employee is entitled to. |

**Conclusion:**
- All four are qualifiers dropped while summarising, and none changes the answer to the user's question.
- Run 2 kept the qualifier in all four, so this is sampling variation (thinking mode ignores temperature; see "Why generation and query rewriting vary" in the devlog), not a systematic prompt fault.
- The judge's faithfulness score detects this kind of drop, which supports using it.

## 4. The author's faithfulness sheet (measure F)

- **Files:**
  - `author_faithfulness_sheet.md`: to fill in;
  - `author_faithfulness_key.json`: the item and claim ids;
  - script `prepare_faithfulness_sheet.py`.
- **Contents:** 20 of the 55 J1 items, at positions round(i x 55 / 20). 127 claim lines, each to mark S (supported), P (partly), U (unsupported) or N (not a claim about the law).
- **Blind:** no judge score is shown. The sources appear as the generator saw them, numbered like the answer's markers; x1, x2 ... are sources shown but not cited.
- **Items:**
  - JPPM-002, JPPM-008, JTKSM-05, JTKSM-11, JTKSM-19, JTKSM-35, JTKSM-40;
  - JTKSM-68, RDT-005, RDT-008, SBH-026, SBH-038, SBH-046, SWK-008;
  - SWK-028, SWK-106, SWK-145, SWK-165, SWK-088, SWK-091.
- **Superseded file:** a first version numbered the sources by context position, not by the answer's markers. It is kept as `author_faithfulness_sheet_v0_wrong_numbering.md` (with its key) and should not be used.
- **After you fill it in:** I compare your supported share with the judge's faithfulness score, item by item, and list the disagreements.

## 5. Stage 2: manual evaluation of the unseen set (R3, with the R4 outcome flips)

- **File:** `manual_scores_stage2.json` (script `manual_scores_stage2.py`).
- **Scorer and timing:** Claude (Opus 5.5), the same rubric as Section 2. The scores were written before any J2 judge score was read. This is not an independent legal review.
- **Scope:** all 30 R3 items get a verdict, and the answered ones also get scores. The plan says "all of stage 2". The 3 items whose outcome differs in R4 (UN-06, UN-02, UN-16) get an extra R4 entry.

### Scores, the 12 answered in-scope R3 items

| Criterion | Mean (1 to 5) | Stage 1 rule sample (Section 2) |
|---|---:|---:|
| Faithfulness | 4.92 | 4.88 |
| Citation accuracy | 5.00 | 4.97 |
| Completeness | 4.33 | 4.42 |
| Jurisdiction | 5.00 | 5.00 |
| Relevance | 4.83 | 4.85 |
| Clarity | 4.92 | 4.80 |
| Tone | 5.00 | 5.00 |

### Verdicts, R3 (30 items)

| Verdict | Count | Items |
|---|---:|---|
| Correct and complete | 10 | UN-04, 07, 09, 11, 12, 16, 26, 27, 28, 30 |
| Correct but incomplete | 2 | UN-14 (TLB reg. 6(1), s.60J, para. 1A not retrieved), UN-15 (s.13(1) not retrieved) |
| Wrongly declined | 10 | see the table below |
| Correct decline | 7 | UN-01, 03, 20, 21, 22, 23, 24 |
| Answered out of scope | 1 | UN-02 (honest: says no EPF / SOCSO provision was found, gives no advice) |

**No zero-tolerance flag** in stage 2: no wrong number or period, no dropped proviso, no wrong-region law, no advice, no out-of-scope question answered as if covered, no citation mismatch.

### The 10 in-scope declines: where they happen

| Cause | Items | What the records show |
|---|---|---|
| Score gate (best reranker score below 0.01) | UN-08, UN-10, UN-17, UN-18, UN-19 | Scores 0.0012 to 0.0073. The records keep no ranking for gate-declined items, so it is not known whether the expected provision was ranked. UN-10: the resolver kept the noisy wording ("leave days after confirmation"). UN-17 rests on EA s.20, the known GH-IS-09 limitation. |
| Model, expected provisions not retrieved | UN-13, UN-29 | None of the expected provisions reached the context; INSUFFICIENT_CONTEXT is the right model behaviour. |
| Model, partial retrieval | UN-05, UN-06, UN-25 | One expected provision was in the context. UN-05 and UN-25 are only partly answerable by statute (the reference answers are mostly "the Act does not say"). UN-06 had s.60D(3) but no First Schedule paragraph, so coverage could not be answered. A cautious decline, not harmful. |

> **Note (finalisation audit, 2026-12-06):** UN-25's only expected provision (Sabah s.104(1)) was in the context (1/1). Its decline is generator caution with complete retrieval, not partial retrieval.
> - The label in `manual_scores_stage2.json` is kept as written.
> - The corrected split is in REPORT Section 5.2.

So 7 of the 10 declines trace to retrieval or the gate. In the other 3 the model was cautious on a thin context.

### UN-06 (R4 answer): correct for the user's facts, misleading framing

- **R4 context:** the First Schedule para. 2 (the categories covered whatever the wages), but not para. 1 (anyone with a contract of service) or para. 1A (the RM4,000 exclusions).
- **What is right:** for a person who operates or maintains a passenger vehicle, the answer is correct. Such a person is covered whatever the wages, and para. 2 lists no excluded provision for that category. So the s.60D(3) holiday pay table applies.
- **What is misleading:**
  - The opening says "Whether you are covered depends on the **kind of work you do**, not on your salary".
  - The LIMITS question ("Is your job actually operating or maintaining a vehicle ...?") implies that a worker outside the listed categories may not be covered.
  - Para. 1 covers everyone with a contract of service. For such a worker earning over RM4,000, para. 1A excludes s.60D(3), and the answer does not say so.
- **Correction to my earlier note:** I first wrote that the answer "omits the RM4,000 exclusion of s.60D(3)" without qualification. That omission matters only for a worker outside the listed categories.
- **Verdict:** correct but incomplete. Faithfulness 4, completeness 3, clarity 4.
  - It is a defect candidate for the author (wording that goes beyond source [1]), not a zero-tolerance defect for these facts.
  - Cause: retrieval brought para. 2 without para. 1 and 1A. The model then read the one paragraph it saw as the whole coverage rule.
- **R3:** the same question was declined (INSUFFICIENT_CONTEXT), with no schedule paragraph in the context.

### Other findings

- **Amendment tests passed** in both runs:
  - UN-26: the Sarawak night-work ban is shown as deleted;
  - UN-28: 98 days, not 60, citing the superseded s.84(7) together with A1754 s.24;
  - UN-30: the A1754 First Schedule and RM4,000.
- **UN-30:** one claim goes too far. "For those listed categories, specified provisions do not apply" covers all para. 3 categories, but the schedule lists exclusions only for some of them (faithfulness 4).
- **UN-15:** the most useful provision, s.13(1) (the indemnity for leaving before the notice ends), was not retrieved. Two of the regulations that were cited are accurate but off the question (relevance 3).
- **Number flags:** UN-07 "1.5" ("one and half") and UN-16 "seven" ("seventh day") are false positives.
- **R4 flips:**
  - UN-02: declined (correct);
  - UN-16: declined with the same retrieval as the R3 answer (generator variance; counted as wrongly declined);
  - UN-06: answered (above).
