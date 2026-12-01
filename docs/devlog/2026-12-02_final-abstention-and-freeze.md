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
