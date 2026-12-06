# GetRight: evaluation results summary (for the Results and Discussion chapters)

Source of every figure: `data/eval/runs/2026-12-06_end_to_end/REPORT.md` (Experiment D, audited 2026-12-06). Section numbers in brackets refer to that report.

## Results

### Evaluation design

The frozen system was evaluated end to end through the production pipeline:
- hybrid retrieval with cross-encoder reranking;
- a reranker-score abstention gate at 0.01;
- prompt m4-v6-layout;
- DeepSeek `deepseek-flash` as the generator.

Two kinds of question set were used.
- **Previously seen sets.** Gold v2 (77 items), a fresh set (60), a noisy everyday-language set (40) and 12 regression cases. These sets informed development decisions, including gate selection and the adoption of query understanding.
- **An unseen set** of 30 real questions, taken from a public forum (24) and official FAQs (6). It was frozen with its reference answers before any run: 22 in scope, 3 out of scope, and 5 that depend on statutes the system does not hold.

Every set was run twice.

Evidence came from three sources, kept separate throughout:
1. automatic checks over every record;
2. RAGAS metrics computed by an LLM judge (GPT-6.2 Sol);
3. a rubric-based assessment by a second LLM (Claude).

**None of these is a human evaluation or an independent legal review.** Faithfulness means traceability of each statement to the provisions shown to the generator, not legal correctness.

### Coverage on seen and unseen questions

**Table 1. Coverage and declines (automatic)**

| | Gold v2 (seen) | Unseen v1 |
|---|---|---|
| In-scope questions answered | 55/60 (91.7%), both runs | 12/22 (54.5%), both runs |
| In-scope questions stopped by the score gate | 1/60 (1.7%) | 5/22 (22.7%) |
| In-scope questions declined by the generator | 4/60 | 5/22 |
| Out-of-scope or external questions declined | 14/17 and 15/17 | 7/8 and 8/8 (5/6 and 6/6 without the two borderline items) |

**Coverage on the unseen set was markedly lower than on the seen set.** Coverage here is the share of in-scope questions that received an answer. It is not a measure of answer accuracy.

### Retrieval

| | Gold v2 R1 | Unseen R3 / R4 |
|---|---|---|
| hit@5 over all in-scope items (gate-declined items count as misses) | 0.900 | 0.682 / 0.636 |
| hit@5 over items that passed the gate | 54/59 | 15/17 / 14/17 |
| Recall@5 | 0.769 | 0.424 |

The difference in hit@5 between the two sets therefore comes almost entirely from the gate-declined items. Recall@5 is lower on the unseen set, so even questions that pass the gate often retrieve only part of the provisions the reference answer relies on.

### Answer quality where an answer was given

- **Citations.**
  - The expected provision was cited in 23 of 24 unseen answers (both runs) and in 53 of 55 gold v2 answers.
  - No answer applied the law of the wrong region, and no citation marker was invalid.
  - A manual inspection of 30 citations against the source PDFs found that all 30 matched in label, text and page.
- **Amendments.** The three unseen questions that test amendments were answered with the amended law in both runs: deleted night-work restrictions, 98-day maternity leave, and the substituted First Schedule.
- **LLM judge (RAGAS).**
  - Faithfulness 0.895 on 55 gold v2 answers.
  - Faithfulness 0.819 on 9 of the 12 answered unseen questions. The other three were not judged because of a budget cap; all are East Malaysia items.
  - Much of the judged unfaithfulness comes from sentences stating that no provision was found, and from facts restated from the user's question. The metric penalises both.
- **Rubric assessment (Claude).**
  - Faithfulness 4.92 out of 5 on the unseen answers and 4.88 on a fixed sample of seen answers.
  - Of the 12 answered unseen questions, 10 were judged correct and complete and 2 correct but incomplete. Both incomplete answers were traced to retrieval gaps.
- **Claim-level audit (Measure F).** An AI-audited reading of 127 claim lines in 20 answers gave 93.6% supported claims.

### Consistency

- Retrieval was deterministic for identical query text.
- **Outcome:** the answer/decline outcome was identical for 184 of 189 seen items and 27 of 30 unseen items.
- **Wording:** identical in no item. The cited provision sets matched in 73 of 125 seen and 2 of 11 unseen items answered in both runs.
- **Query rewriting** produced identical output for 157 of 189 seen and 15 of 30 unseen items.

## Discussion

### The gap between seen and unseen performance

The gap between 91.7% and 54.5% coverage should not be read as a fall in answer quality. On both sets the answers that were produced were well grounded: high citation agreement, no wrong-region law, and no zero-tolerance defect on the unseen set.

The gap is better explained by the kind of question.
- **Seen sets.** They were curated or reused during development, and the gate threshold was chosen with reference to two of them. Their scores are therefore optimistic, and they are not evidence of generalisation.
- **Unseen questions.** Taken from a public forum, they are longer, combine several issues, include personal circumstances, and often use everyday rather than statutory wording.

The unseen result is the more realistic estimate of coverage for new users. With 22 in-scope items, however, it is imprecise: one question moves the figure by 4.5 percentage points.

### Retrieval and the gate as the main bottleneck

The losses on the unseen set occur before generation:
- Five of the ten unanswered in-scope questions never reached the generator, because their best reranker score fell below 0.01.
- Two more reached it with none of the expected provisions in the context.
- In the remaining three, part or all of the expected material was present, and the generator declined cautiously. One of these questions has a reference answer that is essentially "the statute does not provide for this".

Among questions that passed the gate, retrieval hit@5 was similar on the two sets. This suggests that the gate decision is where the sets differ most.

The records cannot show whether gated questions had their relevant provisions ranked low, or not retrieved at all. **A causal attribution to gate calibration rather than ranking would go beyond the evidence.**

The design accepts this trade-off on purpose. The gate exists so that the system declines rather than answers from irrelevant text, and on the unseen set it contributed to declining all out-of-scope questions in the second run. Lowering it would likely raise coverage at some risk of off-target answers. The earlier gate experiments recorded this risk on the seen sets (Section 3).

### Answer quality and coverage are separate properties

The evaluation supports two distinct statements:
- **Quality:** when GetRight answers, the answer is usually traceable to the right provision.
- **Coverage:** GetRight answers only about half of realistic in-scope questions.

Conflating the two would either overstate the system (by reading quality scores as overall performance) or understate it (by reading declines as errors). All unseen in-scope losses were declines, not wrong answers. This fits the design principle that a confident answer with wrong citations is the worst failure.

### Variability

Generation and query rewriting both vary between runs. Their effect on outcomes was small:
- of the 15 unseen questions whose rewritten form differed between runs, only one changed outcome;
- two further outcome changes occurred with identical retrieved context, so they reflect generator variance;
- the gate declines were identical in both runs.

Variability therefore does not explain the coverage gap. It does mean that any single answer is one sample from a distribution: the exact wording and the set of cited provisions often differ between runs.

### Known defects

Several material defects remain open after the freeze:
- **REG-12:** a wrong final-pay period, because the governing provision (EA s.20) is not retrieved.
- **JPPM-013, SWK-069 and NOISY-SWK-069:** out-of-scope questions answered from off-target provisions as if they were covered.
- **NOISY-JTKSM-74:** in one of two runs, an unsupported statement that no writing requirement exists. EA s.10(1) requires writing for contracts for a specified period exceeding one month, or for a specified piece of work that may take more than one month.
- **UN-06:** a misleading framing of coverage under the First Schedule.
- **JTKSM-35:** a citation marker form that the parser does not recognise.

These are reported with type, severity and pipeline stage in REPORT Section 3. They were not fixed, to keep the evaluated system frozen.

### Limitations

- **Unseen set.** It is small. East Malaysia questions come only from official FAQs, and three external items concern the same statute (EPF). Some forum posts predate current law and were evaluated against the current text.
- **Reference answers.** They were prepared by an LLM against the statute text and approved by the author, without independent legal review.
- **Evaluators.**
  - The LLM judge is a single, uncalibrated model, and it covered only 9 of 12 unseen answers.
  - The rubric assessment and the claim-level audit were done by an LLM.
  - No human evaluation has been completed.
- **Repeats.** Two runs per set show that variation exists but not its full range.
- **No significance testing.** No statistical significance is claimed for any comparison.

### Conclusion

Within these limits, the evaluation supports a qualified conclusion:
- GetRight's answers are reliably traceable to the cited statutory provisions;
- it declines out-of-scope questions in most cases;
- its coverage of realistic, unseen questions is limited, mainly at the retrieval and gating stages.

Improving coverage without weakening the abstention behaviour is the principal direction for future work. Whether the system generalises beyond the 30 unseen questions tested here remains to be shown.
