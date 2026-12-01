# Investigation: over-abstention (2026-12-01)

The author asked why GetRight declines questions it should answer. Diagnosed from the gold v2 runs (index `043b2e106d76`, gate `hybrid_rerank` 0.0325) and the author's live tests. **Nothing changed.**

## 1. Where in-scope questions are declined (gold v2, 60 in scope)

11 questions were declined in the m4-v4 or m4-v5 run (identical lists).

| Cause | Questions | Right provision found? | Verdict |
|---|---|---|---|
| **A. Gate declined a correct retrieval** | RDT-010 (55 words, 0.0132), RDT-008 (49 words, 0.0180), SWK-145 (42 words, 0.0286), JTKSM-26 (18 words, 0.0325: at the threshold) | yes, in the top 5 | **wrongful decline** |
| B. Gate declined a failed retrieval | JTKSM-07, JTKSM-45 (FAQ wording "this Act" / "Does this mean"), SWK-089 ("Who is eligible to receive the minimum wage?") | no | declining is the safe outcome |
| C. Gate passed, the model replied insufficient context | JTKSM-16 (s.2 definition not retrieved), JTKSM-68 (needs an inference), SBH-078 (Act 732 s.43 outranks Sabah s.130J), SBH-043 (expected provision missed) | partly | mostly correct: the context did not answer |

So 4 of the 11 are true over-abstention by the gate; the rest are retrieval or context gaps where declining protects the user (CLAUDE.md core contribution 3).

## 2. Three mechanisms

**M1. Long scenario questions score low on the reranker.**

| Question length | Median reranker score (in scope) | Below the threshold |
|---|---|---|
| 15 words or fewer (28 questions) | 0.919 | 2 |
| 16 to 25 words (16 questions) | 0.933 | 1 |
| Over 25 words (16 questions) | **0.183** | 4 |

The cross-encoder rates how well one passage matches the whole question. A long story with several issues matches no single subsection strongly, even when retrieval puts the right one first. This was first measured on 2026-10-10 (median 0.117 for more than 25 words).

**M2. Everyday words score low against statutory words.** The author's live tests, retrieval only:

| Everyday wording | Gate | Statutory wording | Gate | Top provision |
|---|---|---|---|---|
| "Does the minimum wage apply to my **maid**?" | 0.0066 | "... to a **domestic servant**?" | **0.925** | Order para 2 in both |
| "Can my employer deduct money from my **salary** for uniforms?" | 0.0154 | "... make deductions from my **wages** for uniforms?" | **0.117** | EA s.24 in both |
| "What is the minimum wage ... if the company has 10 workers instead of 3?" (a rewritten follow-up, 18 words) | 0.0296 | | | Order paras 5, 4, 3 |

Retrieval found the right provision every time; only the gate declined. The reranker rewards wording that matches the statute ("domestic servant", "wages", "employer") and penalises the words people use ("maid", "salary", "boss", "fired").

**M3. The threshold rule spends the whole 10% budget even where it buys no protection.** On gold v2 every out-of-scope question scores either 0.0016 or less, or 0.042 or more. Nothing falls between those values. The fixed rule ("highest threshold that declines at most 10% of in-scope questions") therefore stops at 0.0325, although a lower value declines exactly the same out-of-scope questions:

| Budget | Threshold (in sample) | 5-fold: out of scope declined / in scope wrongly declined |
|---|---|---|
| 10% (current) | 0.0325 | 71% / 10% |
| 5% | 0.0181 | 71% / 5% |
| 2% | 0.0132 | 71% / 2% |

Caveats:
- 14 out-of-scope items is thin evidence;
- changing the budget after seeing results is post hoc and would have to be reported as such;
- it would not rescue "my maid" (0.0066) or "10 workers" (0.0296 at 5%).

**User-facing aggravation.** A wrongful decline shows "This question is outside what GetRight can answer from the statutes it holds". For a question about a held statute ("my maid", "deduct ... from my salary") that tells the user the law is not covered, which is the over-abstention version of presenting a missing source as missing law.

## 3. Options (smallest and safest first)

**1. Honest decline wording** (no pipeline change; `abstention_message` in `src/generation/answer.py` plus the frontend notice title):
- say GetRight did not find a provision that clearly matches the question, not that the topic is outside the law it holds;
- suggest rephrasing with workplace terms ("wages" for salary, "employer" for boss, "domestic servant" for maid);
- keep the list of statutes held and the Labour Department pointer.

This reduces the harm of every wrongful decline at no risk to the evaluation numbers.

**2. A two-signal gate for long questions** (deterministic; the option recorded as pending since 2026-10-10): answer if the reranker score is at or above the threshold **or** the top dense cosine is above the highest out-of-scope cosine seen in calibration. Measured on gold v2, 5-fold:

| Gate | Out of scope declined | In scope wrongly declined |
|---|---|---|
| Reranker only (current) | 71% (10/14) | 10% (6/60) |
| Reranker OR cosine | 71% (10/14) | **5% (3/60)** |

- It rescues exactly the 3 long scenario questions with correct retrieval: SWK-145, RDT-008, RDT-010 (cosine 0.654 to 0.665 against the highest out-of-scope cosine of 0.648). It admits no out-of-scope question.
- It **does not** rescue the everyday-wording cases (cosines 0.58 to 0.64, below 0.648): M2 needs option 3.
- It changes the frozen gate. That needs a new freeze, a rerun of the retrieval and answer evaluations, and must be reported as a change made after the first calibration. It is consistent with the 2026-10-10 measurement (11% to 6%).

**3. Everyday wording (M2), not recommended now:**
- (a) **A small fixed glossary** applied before retrieval (maid to domestic servant, salary to wages, boss to employer, fired / sacked to dismissed). Deterministic and transparent, but hand-made, and it changes retrieval for every question using those words; it must be measured on the whole gold set.
- (b) **An LLM rewrite only when the gate declines** ("original first, else rewrite", the author's preference after the 2026-10-21 experiment): 11.1% wrongly declined there, but one confident wrong answer (JTKSM-07), and non-deterministic retrieval for those questions.

Both are larger changes than an FYP freeze calls for. With option 1, the user is told how to rephrase, and the rephrased question is answered.

**4. Lowering the budget alone: not recommended.** It is post hoc, rests on thin out-of-scope evidence, and option 2 reaches the same 5% with a rule defined before the results.

**Not over-abstention, keep:** the retrieval-miss declines (cause B) and most model refusals (cause C) protect users from answers built on the wrong provisions.
