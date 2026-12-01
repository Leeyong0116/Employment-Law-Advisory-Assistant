# Investigation: dismissal and unpaid wages answers miss notice, payment in lieu and remedies (2026-11-30)

Reported by the author from live use (Peninsular):
- Q1 "My boss fired me without any notice period."
- Q2 (follow-up) "What if I also don't receive any wages?", resolved to "What if I am fired without any notice period and also don't receive any wages?" (correct).

The answers discussed misconduct and sexual harassment, and missed notice, payment in lieu, unpaid wage claims and unfair dismissal representations. Status: **option A done 2026-12-01** (prompt m4-v5, devlog `docs/devlog/2026-12-01_prompt-m4-v5.md`); retrieval limits documented, pipeline frozen at `rag-freeze-2026-11-30`.

## 1. What the model was given (index `043b2e106d76`, hybrid_rerank, gate on)

| | Q1 | Q2 (resolved) |
|---|---|---|
| Gate score | 0.572 | 0.291 |
| Top 5 | EA s.14(1) (dismissal for misconduct after inquiry), s.81C (sexual harassment inquiry findings), s.81E(1), TLB reg. 4(4), s.14(3) | EA s.14(1), s.21(2), TLB reg. 4(4), s.18(2), s.21(1) |
| Award | Award 1900 para 50 | none |
| Cited | s.14(1), s.81C, award | s.14(1), s.18(2), s.21(1) |

Where the missing provisions were (rank at each stage; "no" means not in that list):

| Provision | Q1: dense / BM25 / pool / reranker rank (score) | Q2: same |
|---|---|---|
| EA s.12(2): notice periods | 39 / 22 / no / no (0.062) | 41 / 49 / no / no |
| EA s.13(1): payment in lieu of notice | 13 / **1** / **2** / **10** (0.051) | 14 / **1** / **3** / **6** (0.031) |
| EA s.13(2) | no / 2 / 11 / 9 (0.056) | no / 6 / 13 / 12 |
| EA s.15(1): unpaid wages = breach | 17 / no / no / no | 30 / no / no / no |
| EA s.69(1): Director General inquires into complaints | no / no / no / no | no / no / no / no |
| IRA s.20(1): representations on dismissal | no / no / no / no (0.031) | no / no / no / no |
| IRA s.20(1A) | 19 / 17 / 10 / 12 | no / 22 / no / no |

## 2. Root cause

1. **Retrieval, not generation.** None of s.12, s.13, s.15, s.69 or IRA s.20 reached the model. The model did not ignore evidence; it answered from what it was given, and it cited what it used.
2. **The reranker matches the literal situation**: "fired ... without notice" scores highest against text saying "dismiss ... without notice" (s.14(1) misconduct, s.81C harassment). s.13(1) was 2nd after fusion and fell to 10th after reranking. This is the same pattern recorded on 2026-11-12 (dismissal and notice questions miss s.12 / s.13; no tested deterministic change fixed it).
3. **One broad scenario question gets one search.** Remedies (complaints, representations) are not in the question's wording, so they are never searched. Asked directly, the same index finds them with high gate scores:

| Focused question | Gate | Retrieved |
|---|---|---|
| "How much notice must my employer give before terminating my contract?" | 0.961 | **EA s.12(2)** first |
| "Can my employer terminate me without notice if he pays me instead?" | 0.950 | **EA s.13(1)** |
| "I was dismissed without just cause. What can I do?" | 0.993 | **IRA s.20(1)** first, s.20(1A) |
| "What can I do if my employer does not pay my wages?" | 0.650 | **EA s.15(1)**, s.100 (penalties); **s.69 still not found** |

4. **Generation made it worse in two ways:**
   - **Wrong viewpoint.** "The sources expressly allow an employer to dismiss an employee without notice after a due inquiry" tells a dismissed worker what the employer may do, from facts the worker never stated (misconduct, harassment). Rule 2 ("use only sources that bear on the question") did not stop it: s.81C does mention dismissal without notice.
   - **Absence stated as law.** "The sources do not set out a general notice period for every dismissal" is literally true of the 5 chunks, but a user reads it as "the law has none". EA s.12 does set notice periods. This is the most serious finding: incomplete context produced a misleading negative statement.
5. **No route to next steps.** Rule 7 forbids telling the user what to do. The "What the worker can do next" section only appears when a remedy provision is in the context; here none was.

## 3. Options (smallest first), for the author's decision

**A. Prompt m4-v5 (recommended).** Retrieval, thresholds and the frozen pipeline are unchanged. Three additions to the system rules:
1. **The user's viewpoint.** Answer from the position of the person asking. Where a source allows something only under a condition the user did not state (misconduct after an inquiry, proven harassment), present it as that condition, not as the answer.
2. **No absence as law.** If the sources do not cover part of the question, say that GetRight did not find a provision on it in what was retrieved; never say or imply the law has no such rule.
3. **Clarification and next questions on the existing `LIMITS:` line** (no schema, API or frontend change):
   - name the facts the retrieved provisions turn on, as short questions ("Was there an inquiry into misconduct before you were dismissed?");
   - name up to 2 focused questions the user can ask next ("You can also ask: How much notice must my employer give? What can I do about unpaid wages?").

   The evidence in Section 2 shows that such focused follow-ups do retrieve the missing provisions. Suggesting a question is not a legal claim, so grounding is unaffected.

Cost:
- a prompt version bump;
- rerunning gold v2 answers, the summary and the 12 conversations;
- reading a sample;
- reporting m4-v5 beside the m4-v4 baseline (DeepSeek varies between runs, so compare statuses and read answers).

It does not put s.12, s.13 or IRA s.20 into Q1's context; it makes the answer say what it did not find and lead the user to the questions that do find them.

**B. Larger context (measured, not recommended now).** `top_k_final` 5 to 8 on gold v2: recall_final 0.794 to 0.850, precision 0.209 to 0.148, gate unchanged. top 10 gives 0.859 / 0.123. It changes the frozen pipeline (new freeze, a rerun of everything). It does not fix this case: s.13 ranks 9th to 10th and s.12 never reaches the candidate pool. The cost is more off-topic chunks in every prompt.

**C. Not recommended:**
- splitting a question into several searches with the model (more calls, non-deterministic retrieval, beyond an FYP freeze);
- a fixed rule adding remedy provisions to dismissal questions (a hardcoded rule for one topic);
- a reranker change (tested on 2026-11-12, nothing better).

**To record as limitations either way:**
- broad scenario questions retrieve the literally closest provision, not every relevant one;
- EA s.69 (complaints to the Director General) is not found even by a direct question.

Evidence: probe scripts were run from the session scratch folder; the numbers above are their output.
