# Plan (revised): clarification, one bounded recovery attempt, honest declines (2026-12-01)

Status: **approved by the author 2026-12-01** (revision of the "Did you mean" plan). Branch `query-understanding` (not merged).

**Outcome 2026-12-02:** A (CLARIFY, the KEEP / terminology fix) and C (honest wording, collapsible list) are built and kept. **B (the recovery retry) was built, then removed** by the author's decision after the approach B experiment (`docs/investigations/2026-12-01_gate-and-reranker.md`): simplicity, and the questions it would rescue are the weak-evidence band where B gave a wrong answer. Section 5 ran with recovery off; results in `docs/devlog/2026-12-02_final-abstention-and-freeze.md`.

## 1. The problem

Live test: "can my emplyer cut my salery".
- **Understood as** "Can my employer cut my salary?" (3 of 3 calls), with gate 0.024, so it was declined as "outside what GetRight covers".
- **Retrieval was right:** EA s.24 (deductions) was top every time. "... cut my **wages**?" gives 0.284, and "... make deductions from my wages?" gives 0.986.
- **Root cause:**
  - resolver rule 1 (KEEP standard English) conflicts with rule 2 (salary to wages);
  - "salary" is standard English, so only the spelling was fixed;
  - the evaluation missed it because this was a development probe that failed and was not treated as a blocker, and the criteria were aggregate.
- **"Cut" has two legal meanings:** deductions from wages, or a reduction of the wage rate.

## 2. Design

Reuse the existing resolver (`condense.py`, thinking off), its code checks (no added or dropped number, Act or section; length) and `QuestionChips`. The threshold (0.0325) and the grounding safeguards are unchanged.

**A. The first pass (every English query): rule conflict fixed, CLARIFY added.**
- KEEP only when the question is clear **and already uses the words of employment law**. The terminology mapping applies even to correctly spelled English ("salary" becomes "wages").
- New form **`CLARIFY: <question 1> | <question 2>`**:
  - only when a word or phrase gives **two materially different legal questions** and nothing in the question decides between them (for example "cut my salary": deductions from wages, or a reduction of the wage rate);
  - each option is a full question in the words of employment law;
  - both options must pass the code checks, otherwise the normal fallback applies (the user's text for a first question, UNCLEAR for a follow-up);
  - **options are not filtered by retrieval score.**
- A clarification answer: status `abstained`, reason **`clarify`**, message "Your question could mean more than one thing. Which do you mean?", options in `follow_up_questions`. Nothing is searched and nothing is generated.

**B. One bounded recovery attempt** (only when retrieval declines with `low_score` and understanding is on).
1. One call with a recovery prompt: no provision matched the searched question; write it in the words the statutes use. Reply:
   - **`REWRITE:`** when the intent is clear;
   - **`CLARIFY:`** with two options when it is materially ambiguous;
   - **`NONE`** when it cannot be rephrased without guessing.
2. The code checks run against the user's own text and history.
3. **REWRITE:** retrieve once through the same gate.
   - **Pass:** answer automatically. `interpreted_as` shows the recovered question; generation gets the user's own words too (m4-v6).
   - **Fail:** an honest decline.
4. **CLARIFY:** the clarification answer above (options not filtered by score).
5. **NONE**, a rejected rewrite, an unreadable reply or an error: an honest decline.
6. **At most one recovery per question.** The recovered search is final.
7. The same `Engine` method serves `POST /api/ask` and the stream. Logs keep the decision and time only (`recovery decision=... ms=`), never text.

**C. Honest decline wording, with a collapsible list.**
- For `low_score` / `no_candidates`:
  - title **"No matching provision found"**;
  - message "GetRight could not find a provision that clearly matches this question in the statutes it holds. Try naming the workplace issue in plain terms, for example "wages" instead of "salary" or "employer" instead of "boss". For help with your situation, contact the Department of Labour (JTKSM, JTK Sabah or JTK Sarawak).";
  - the statute list leaves the message text.
- **Frontend:**
  - the statutes held are shown from `abstention.statutes_held` in a collapsible `<details>` ("Statutes GetRight holds");
  - the clarification shows `QuestionChips` labelled "Which do you mean?", where a pick fills the question box (the existing behaviour);
  - the language and unclear-follow-up notices keep their meaning, and their list also becomes collapsible.

**Not done:**
- more than one recovery;
- answering an ambiguous question on a guess;
- filtering options by score;
- lowering the threshold;
- the two-signal gate.

## 3. Risks and how each is handled

| Risk | Handling |
|---|---|
| Silent change of meaning | Material ambiguity gives CLARIFY at the first pass or in recovery; only a clear intent is answered automatically, and `interpreted_as` shows what was searched. |
| Too many clarifications (the LIMITS lesson) | "Only when two materially different legal questions"; measured on gold v2 (target at most 3/77, each read). |
| Recovery answers an out-of-scope question | Same gate, same INSUFFICIENT_CONTEXT backstop; measured on every out-of-scope decline (target: no increase in out of scope answered). |
| Invented facts | The existing checks on every rewrite and option; a rejected line falls back. |
| Recovery loops | One attempt, enforced in code and by a test. |
| The prompt change shifts other questions | Gold v2 and noisy retrieval rechecked (retrieval only); hit@5 must not drop by more than 2 points. |
| Follow-ups change | The 12 conversations are rechecked. |
| Tuning to the test sets | The wording is fixed on the **regression cases** (Section 4) only; the test sets run once. |

## 4. Mandatory regression cases (development; all must pass before the test run)

The everyday failures found so far, each with its required outcome (Peninsular unless stated):

| Question | Required |
|---|---|
| can my emplyer cut my salery | CLARIFY (deductions / reduction), never an answer on a guess |
| my boss never pay my salary for 2 month | answered |
| how many day annual leve i get | answered, EA s.60E |
| kena fired without notis, can or not | answered |
| my maid also need minimum wage? | answered, Minimum Wages Order |
| pregnant can kena sack? | answered, EA s.41A |
| mc how many days | answered, EA s.60F |
| how many days MC n hospital leave i get now after the 1 jan 2023 changes | answered, EA s.60F |
| boss suruh kerja OT tapi tak bayar | language decline (English-only scope) |
| wat is judicial review (out of scope) | declined |
| private employment agency licence fee how much (Sabah, out of scope) | declined |

They live in `scripts/query_understanding_eval.py` (`REGRESSION`), and a `regression` step checks each.

## 5. Targeted test (once, after the regression cases pass)

- **Resolver and retrieval** on gold v2 and noisy v1 (retrieval only):
  - hit@5;
  - wrongly declined and out-of-scope accepted at 0.0325, **after recovery**;
  - KEEP / REWRITE / CLARIFY counts.
- **Answers** for every item whose outcome changed against the 2026-12-01 run: grounding checks; every rewrite, option and new answer read.
- **The 12 conversations.**

**Adopt if:**
- regression cases 11/11;
- gold v2 hit@5 drops by at most 2 points;
- no increase in out-of-scope answered (gold v2 and noisy);
- clarifications on gold v2 at most 3/77, each genuinely ambiguous;
- no rewrite or option changes the intent or a fact;
- grounding checks equal or better;
- conversations without material regression;
- added median latency on declines under 2 s.
