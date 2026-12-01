# Devlog 2026-12-01 / 12-02: clarification, honest declines, gate and reranker checks, retrieval freeze

Branch `query-understanding` (from `f89cc32`). Plans:
- `docs/plans/2026-12-01-recovery-suggestions.md` (approved 2026-12-01, outcome recorded at the top);
- investigation `docs/investigations/2026-12-01_gate-and-reranker.md`.

## 1. The trigger

Live question "can my emplyer cut my salery":
- it was understood as "Can my employer cut my salary?";
- its gate score was 0.024, so it was declined as "outside what GetRight covers";
- the retrieval was right (EA s.24 on top).

**Root causes:**
- resolver rule 1 (KEEP standard English) overrode rule 2 (salary to wages);
- "cut" has two legal meanings (a deduction from wages, or a reduction of the wage rate);
- the decline message wrongly said the topic was not covered.

## 2. What was kept (built 2026-12-01)

- **Resolver (`src/generation/condense.py`):**
  - KEEP only when the question already uses the words of employment law;
  - the terminology mapping applies even to correctly spelled English;
  - new form `CLARIFY: <q1> | <q2>` for two materially different legal questions. Both options pass the rewrite checks, or the normal fallback applies.
  - `Resolution.options`.
- **Clarification answer:**
  - status `abstained`, new reason `clarify` (`AbstainReason`);
  - nothing searched, nothing generated;
  - the options go in `follow_up_questions`.
  - `Engine.ask` and the stream share the branch (`src/api/engine.py`, `src/api/stream.py`).
- **Honest decline wording (`src/generation/answer.py`):**
  - "GetRight could not find a provision that clearly matches this question in the statutes it holds. Try naming the workplace issue in plain terms, ...";
  - the statute list is no longer in the text.
- **Frontend (`AnswerView.tsx`):**
  - title "No matching provision found";
  - the statutes held in a collapsible `<details>` ("Statutes GetRight holds");
  - clarify shows "Which do you mean?" with `QuestionChips` labelled "Choose one" (a pick fills the question box).
- **Regression cases:** the 11 mandatory cases (`REGRESSION` in `scripts/query_understanding_eval.py`, step `regression`).

## 3. Experiments that changed nothing (2026-12-01; investigation doc)

- **Approach B** (a gate from the out-of-scope side by the rule fixed 2026-10-21, threshold 0.00157):
  - it newly answered 11 questions;
  - 4 to 5 were useful;
  - SWK-145 got a cited but legally wrong answer;
  - NOISY-SBH-010 (out of scope) was answered about the wrong licence.
  - It fails both pre-set criteria. Not adopted; C (no gate) rejected on this evidence.
- **Score separation reconciled:**
  - only the 10 clearly unrelated out-of-scope questions score at most 0.0016;
  - the 4 near-domain ones score inside the in-scope range and rely on the model's INSUFFICIENT_CONTEXT check.
- **Reranker:** bge-reranker-v2-m3 was tested on the same candidate pools, with thresholds calibrated per model.
  - gold v2 AUC 0.956 vs 0.949;
  - noisy raw 0.87 vs 0.87;
  - noisy understood 0.930 vs **0.973** (current).
  - No gain on everyday wording. Not adopted. Cohere was not benchmarked (a second external provider, cost, reproducibility).

## 4. Recovery retry: built, then removed (2026-12-02)

One recovery call after a low-score decline (REWRITE / CLARIFY / NONE, then one more search) was built and unit-tested on 2026-12-01.

**Removed by the author's decision 2026-12-02:**
- simplicity;
- the questions it would rescue are the weak-evidence band where B produced the wrong answer;
- "keep the current reranker and abstention threshold".

**What was removed:**
- `RECOVER_RULES` / `RECOVER_PROMPT` / `parse_recovery` / `recover` (condense.py);
- `Answerer.recover`;
- `Engine.search`;
- the fake's `recover`;
- 7 recovery tests.

A low-score decline is now final. Added tests:
- one asserts a single search on a decline;
- one covers the clarify branch of the stream.

Tests:
- **8 recovery tests removed:** 6 in the engine, 2 in the parser.
- **Totals:** backend 699 (706 at `f89cc32`), frontend 76 (75 at `f89cc32`), typecheck clean.

## 5. Final targeted tests, recovery off (2026-12-02)

**Regression cases** (`data/eval/runs/2026-12-02_qu_regression.json`): **11/11, twice.**
- "cut my salery" gets CLARIFY: "make a deduction from my wages" / "reduce my wage rate".
- Answered:
  - s.60E for annual leave;
  - s.41A for pregnancy;
  - s.60F for MC (both cases);
  - the Minimum Wages Order for the maid;
  - unpaid wages;
  - dismissal without notice.
- Language decline for the Malay sentence.
- Both out-of-scope questions declined.

**Retrieval only, gold v2 and noisy v1** (`2026-12-02_qu_retrieval_report.json`, against the adopted `2026-12-01_qu_retrieval_report.json`; the 2026-12-01 files are untouched):

| | Adopted 12-01 | Final 12-02 |
|---|---|---|
| Gold v2 hit@5 / MRR | 0.900 / 0.774 | 0.900 / 0.766 |
| Gold v2 in scope wrongly declined | 7/60 | 7/60 (same items) |
| Gold v2 out of scope passing the gate | 4/14 | 3/14 |
| Noisy hit@5 / MRR | 0.933 / 0.800 | 0.933 / 0.800 |
| Noisy in scope wrongly declined | 2/30 | **1/30** (NOISY-RDT-010, the "x1.5" number check) |
| Noisy out of scope passing the gate | 2/10 | 3/10 |
| CLARIFY decisions | n/a | 0/117 |
| KEEP gold v2 / noisy | 75/77, 8/40 | 70/77, 5/40 |
| Added median / P95 | 691 / 981 ms | 507 / 1001 ms |

**Read against the plan's criteria:**
- **hit@5:** unchanged.
- **Clarifications:** 0/77 on gold v2 (target at most 3).
- **The 7 gold v2 rewrites:**
  - salary to wages, and grammar;
  - two identical to the question;
  - RDT-009 "leaving" became "resigning" (minor; the item is out of scope).
  - No intent or fact changed.
- **Out of scope passing the gate:**
  - 6/24 overall both times;
  - RDT-009 dropped below the gate on gold v2;
  - the same EPF question (NOISY-RDT-009) rose above it on the noisy set (0.050), because the rewrite wording varies.
  - NOISY-RDT-009 was answered twice: INSUFFICIENT_CONTEXT both times, so no out-of-scope question is newly answered.
- **Answers:** no full answer rerun. The only items whose gate outcome changed are NOISY-JTKSM-26 (now passes, answered from s.60F in the regression run) and the EPF item above.

## 6. Retrieval freeze

Frozen as tag **`rag-freeze-2026-12-02`** on this branch's commit (the earlier `rag-freeze-2026-11-30` stays):
- index `043b2e106d76`;
- `hybrid_rerank`;
- bge-reranker-large;
- statute gate 0.0325;
- award lane 0.2;
- query understanding on (resolver thinking off, KEEP / REWRITE / CLARIFY / UNCLEAR);
- no recovery;
- prompt m4-v6;
- answers thinking on.

No further modules or optimisation experiments unless a critical defect is found (author, 2026-12-02).

## 7. Limits (also in `docs/system-guide.md` Section 9)

- **CLARIFY depends on the resolver noticing the ambiguity:** 0/117 on the test sets, only the development case. A missed ambiguity is searched as one meaning, shown in `interpreted_as`.
- **A low-score decline is final:** long scenario questions are still declined (gold v2 7/60, unchanged).
- **Near-domain out-of-scope questions pass the gate,** and only the model's refusal stops them (3 of 4 on gold v2).
- **Rewrite wording varies between runs,** so items near 0.0325 can flip (the EPF item).
- **Small, partly synthetic samples.** Correctness was judged by Claude against reference answers, not by a lawyer.

## 8. Next (author's order)

RAGAS (judge model to be decided), usability testing, the report. `query-understanding` is not merged into `main` (the author's call).

## 9. Post-freeze defect: a chosen meaning flipped in a follow-up (2026-12-02)

**Report (author's manual test):**
1. "can my emplyer cut my salery" gave the clarification options, and the author picked the deduction option.
2. GetRight answered about lawful deductions.
3. The follow-up "what the range of salary he can cut" was rewritten as "What is the range of wages my employer can **reduce**?", silently switching to the other meaning.

**Investigation:**
- **History is passed correctly.** `historyFor` sends the last 2 turns: the clarify turn and the picked question with its answer and citations.
- **But the clarify turn went with `answer: null`.** The resolver could not see that turn 2 was the user's pick between two offered meanings.
- **The prompt did not cover it.** Rule 0 said CLARIFY "when nothing in **the question** decides", and no rule said a meaning settled earlier carries over.
- **Reproduced** with a real turn-2 answer: "reduce" in 1/10 resolver calls.

**Probes on the reported conversation (development only, never a test set):**

| Prompt | Options in history | Result |
|---|---|---|
| unchanged | no | 1/10 reduce |
| unchanged | yes | **20/20 reduce** |
| "the earlier conversation decides" only | no | 0/20 reduce, 10/20 asks again |
| "the earlier conversation decides" only | yes | 14/20 reduce |
| plus "if the user already chose one meaning, REWRITE with it, do not ask again" | no | 3/20 reduce |
| same | yes | **20/20 deduct** |

So both parts are needed.

**Fix (generalisable; nothing about this question is hardcoded):**
1. **Frontend `historyFor` (`frontend/src/state/history.ts`):** a clarify turn sends its message and options as that turn's answer, so the picked meaning is visible.
2. **Resolver rules (`condense.py`):**
   - rule 0: CLARIFY only when nothing in the question **or the earlier conversation** decides;
   - rule 0: if the user already chose one meaning (for example by asking one of the offered options), REWRITE with it and do not ask again;
   - rule 3: in a continuing question, a word whose meaning the user chose keeps that meaning unless the latest question clearly changes it.
3. **The first wording of rule 3 caused leaks.** It said "or the topic of the last answer", and the independence test leaked unrelated earlier turns into standalone questions in 7/77. It was narrowed to "a meaning the user chose" (one revision; recorded here because the independence test is a test set).

**Tests:**
- **Multi-turn regression** (`scripts/query_understanding_eval.py follow_up_regression`, `data/eval/runs/2026-12-02_qu_follow_up_regression.json`): 3 cases, 5 calls each, **15/15**:
  - the reported case gives "deduct" (never "reduce");
  - the same pattern with another verb ("stop my pay", the user picked withholding; "how long he can stop it") gives withholding, never suspension;
  - a control where the user explicitly switches ("what about lowering my pay rate from next month, can he cut it?") gives "reduce".
- **Unit tests:**
  - `test_a_meaning_the_user_chose_carries_over_to_a_follow_up` (rule wording);
  - `historyFor` sends a clarify turn's options (frontend).
- **The 11 single-turn regression cases:** 11/11.
- **Follow-up set** (`2026-12-02_qu_followups.json`; the 2026-12-01 file is kept). Leaks from an unrelated turn, counted by added Act or topic names:
  - old prompt: 3 and 4 in two runs;
  - new prompt: 4 and 3 in two runs (the same items, JTKSM-05, JTKSM-07 and JTKSM-10, plus one varying);
  - so no change beyond DeepSeek variance.
- **Conversations: "Explain the third one" became UNCLEAR in both new runs** (each run generates a fresh first answer). Probed on three fresh answers:
  - a clear list: rewritten correctly 4/4;
  - an ambiguous one: CLARIFY "third source or third point";
  - one where the third item is unclear: UNCLEAR 4/4, where the old prompt guessed three different meanings in 3 of 4 calls.
  - More conservative, not a wrong interpretation.
- **End to end through the API**, the three turns: clarify, then the deduction answer, then "What is the range of wages my employer may deduct from my wages?", answered from EA s.24(8) **and s.24(9)**.

**The 50% limit (checked against the corpus text):**
- **s.24(8):** total deductions in any one month must not exceed 50% of the wages earned that month.
- **s.24(9) excludes three cases:**
  - (a) deductions from the indemnity the employer pays under s.13(1);
  - (b) deductions from the final wages for an amount still owed on termination;
  - (c) housing-loan repayments, which may exceed 50% by up to a further 25% with the Director General's prior written permission.
- **The turn-2 answer** stated the 50% limit without these exceptions, because s.24(9) was not retrieved for the broad question. It also omitted the deductions that need a written request, or the Director General's permission (s.24(3), (4)).
- **The follow-up answer** retrieved s.24(9) and stated all three.
- This is an answer completeness limit of top-5 retrieval (expansion adds amendments and definitions, not sibling subsections). Not changed: the retrieval architecture is frozen.
- The EA applies to Peninsular Malaysia and Labuan; Sabah and Sarawak have their own provisions.

**Freeze:** `rag-freeze-2026-12-02` stays on `89f4272`. This fix is a critical-defect change to query understanding after the freeze (retrieval, reranker and gate untouched). Backend 700, frontend 77.

## 10. Merge and handover (2026-12-02)

- **Readiness check:**
  - no tracked changes (only the author's untracked raw PDFs, `scripts/_tmp_flags.py` and the 11-24 copies);
  - `main` (`f044862`) is an ancestor of `query-understanding`;
  - backend 700, frontend 77.
- **API smoke:** 6/7, twice. The stream check compares the citations of two separate DeepSeek calls. The stream answer also cited Sarawak s.84(1)/(3) beside A1754 s.24, and both answers were correct. This is the known flake, not a defect.
- **Merge:** `main` fast-forwarded to `5369367` and pushed. Both freeze tags unchanged (`rag-freeze-2026-11-30` on `d4b8b0f`, `rag-freeze-2026-12-02` on `89f4272`).
- **Handover:** `docs/HANDOVER.md` for a fresh session. Next phase:
  - final gold v2 answer run on the frozen configuration (none exists yet);
  - RAGAS (judge model to choose);
  - manual legal answer review;
  - usability testing;
  - demo preparation;
  - the report.
  - No architectural changes unless the evaluation finds a material defect.
