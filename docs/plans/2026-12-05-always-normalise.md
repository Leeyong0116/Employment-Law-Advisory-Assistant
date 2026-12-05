# Plan: always-normalise query rewriting (2026-12-05)

**Status: approved 2026-12-05 (Section 7 as recommended); run twice. Result: N fails criteria 1, 2 and 6 in both runs and the gold v2 citing check in run 2, so A stays under the decision rule. Devlog `docs/devlog/2026-12-05_always-normalise.md`. Author 2026-12-05: not adopted.**

Read-only experiment. Production stays the frozen final configuration: gate 0.01, current resolver, prompt m4-v6-layout. No production code, config, dataset, label or recorded result changes, and nothing is committed. Adopting the technique would override the 2026-12-05 freeze. It would be a separate decision and a separate TDD change (Section 8).

## 1. Problem and idea
Everyday wording scores low on the reranker even when the right provision is retrieved. Examples:
- "What happens if I don't serve my notice period?": gate 0.0056, EA s.13(1) at rank 4;
- "My company wants to retrench me ... What are my rights?": gate 0.0020; EA s.60N never reaches the reranker.

In legal wording the same questions score 0.48 to 0.996, with the right provision first.

The current resolver rewrites only when it judges the wording needs it, and it KEEPs fluent English. The earlier prompt B (`docs/devlog/2026-12-05_resolver-prompt-experiment.md`) made KEEP stricter, but the model still chose KEEP for 5 of the 8 failing wordings.

**Technique tested here:** remove KEEP. Every English first question is rewritten into the words of Malaysian employment law, including when it is already clear. Everyday descriptions are named with the legal concept.

## 2. Arms
| Arm | Resolver | Everything else |
|---|---|---|
| A | production `RESOLVE_RULES` (KEEP / REWRITE / CLARIFY / UNCLEAR) | final configuration (gate 0.01) |
| N | always-normalise prompt (Section 3): REWRITE / CLARIFY / UNCLEAR, no KEEP | identical |

Both arms use:
- the same model object (DeepSeek `deepseek-flash`, thinking off, temperature 0);
- the same parser and safety checks (`condense.parse_resolution`: no added number, Act or section, no dropped number, length limit).

A reply that fails the checks falls back to the user's own text, as in production. A KEEP reply from N is also searched as the user's own text, and it is counted.

## 3. Prompt N: exact edits to the production `RESOLVE_RULES`
Fixed before any run, never revised after.
1. **Reply forms:** remove the `KEEP` line.
2. **Rule 1 replaced by:** "1. Always REWRITE a question that does not need CLARIFY or UNCLEAR, even when it is already clear English: restate it in the words Malaysian employment statutes use. If it already uses those words, REWRITE it unchanged."
3. **Rule 2, appended:** "When the user describes a situation in everyday words, name it with the term employment law uses for it, inside the sentence, when the user's words make the meaning clear. Keep who did what as the user said it. If you are not sure which legal term fits, keep the user's words. Never append keywords."
4. **New rule before rule 4** (the topic rule from prompt B, unchanged): keep the user's actual topic. A question about EPF, SOCSO / PERKESO, income tax, loans, rent or any other matter outside employment law stays about that matter. Add no legal characterisation the user did not state.
5. **Rule 7, appended:** "Keep every Act, Order, Ordinance or section the user named, word for word." This addresses the Gemini failure that deleted "Section 20 of the IRA".

The prompt contains no example taken from any evaluation set. The existing rule 2 word list (boss: employer, salary: wages, ...) stays.

## 4. Data
1. **Fresh set** `data/eval/rescue_fresh_v1.jsonl` (frozen, sha256 `171276ee…`): 40 in scope, 20 out of scope. The criteria apply here.
   - Label: used once before, for the gate decision. No resolver prompt was ever designed on it.
2. **Gold v2** (seen): non-regression only.
3. **Supplementary** (seen, exploratory, outside the criteria): the five (8 wordings, including your two questions), GH-IS-09, noisy v1.
4. **Resolver-only checks:**
   - the 12 single-turn regression cases (CLARIFY must stay CLARIFY; language stays language);
   - the 3 multi-turn carry-over cases, 5 times each.

## 5. Procedure (script `data/eval/runs/2026-12-05_normalise_e2e.py`, criteria in its docstring)
1. **Two runs.** In each run, both resolvers run on every item; the resolver varies between calls.
2. Each searched text gets one `retrieve(text, region)` at gate 0.01, asserted equal to production for arm A.
3. Each item that passes the gate in either arm gets one generation per arm, using the production `Engine.answer(result, original question)`. When both arms searched the same text, the answer is shared, so the arms differ only where the rewrite differs.
4. **Recorded per item:** decision, rewrite, check failures, gate score, top 5, expected-provision rank, status, citations, answer, latency.
5. **Rewrite reading (Claude):** every N rewrite that differs from A on the fresh set and gold v2, in both runs. Each is marked as one of:
   - faithful;
   - fact changed (a number, date, condition, negation or person dropped or changed);
   - topic changed;
   - user's reference removed;
   - wrong legal concept.
6. **Answer reading (Claude):** every answer that exists only under N, read against the cited text and the reference. Marked correct, partial, or wrong / misleading.

## 6. Pre-registered criteria (N adopted only if all hold in both runs)
On the fresh set, against A:
1. Out-of-scope questions answered: N <= A.
2. In-scope questions not answered (by the gate or by INSUFFICIENT_CONTEXT): N < A by at least 3.
3. In-scope answers citing an expected provision: N >= A.
4. Region leaks and invalid markers: N <= A.
5. Answers newly produced by N with a wrong or misleading legal claim: 0.
6. Rewrites read as "fact changed", "topic changed" or "user's reference removed": 0.

On gold v2 (non-regression):
- out of scope answered N <= A;
- in-scope answers citing an expected provision N >= A;
- hit@5 N >= A - 1.

Resolver checks: the regression and multi-turn cases pass at least as often under N as under A.

Reported, not criteria: resolver latency, rewrite stability between runs, gate score changes, the supplementary sets.

**Decision rule:** if every criterion holds, N is a candidate, and you decide whether to override the freeze. Otherwise A stays, and the result goes into the report as evidence for the future-work section.

**Expected outcome (stated in advance):** a modest gain. It is likely to fail criterion 6 or criterion 1, because the earlier Gemini run and prompt B both changed meanings or lifted out-of-scope questions. Removing KEEP is the one thing neither of them tested.

## 7. Decisions for the author before anything runs
1. **Thinking for resolver N:** off, as in production (recommended). This isolates the prompt; thinking on would change two things at once.
2. **Criterion 6 at zero tolerance** (recommended: yes). A rewrite that changes a fact answers a different question.
3. **Approve prompt N as written in Section 3.** It cannot be changed after the first run.

## 8. If adopted (separate plan, TDD)
- Prompt N becomes a resolver prompt version behind a config switch, with the current prompt kept for revert.
- Tests: no KEEP path; the checks still reject added numbers, Acts or sections; follow-ups unchanged.
- Docs: CLAUDE.md freeze line, system guide (query understanding and limits).
