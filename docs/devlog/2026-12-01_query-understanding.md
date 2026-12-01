# Devlog 2026-12-01: unified Query Understanding Module

Plan `docs/plans/2026-12-01-query-understanding.md` (approved; the author's decisions are in Section 7). Branch `query-understanding`, from `main` at `f044862` (m4-v5 and the generator-thinking change merged earlier today). Committed and pushed; **not merged** (waiting for the author's review).

## 1. Merge before the work

- The acceptance check passed, so `prompt-m4-v5` and `generator-thinking` were fast-forwarded into `main` (`f044862`).
- The reported suggested-question issue is resolved. On the thinking-on gold v2 run of 51 answers:
  - clarification appears in 6 (was 53/53 in the mandatory draft);
  - suggestions appear in 17 (was 52/53);
  - all suggestions are short questions; 2 are phrased about the user's own facts.
- Backend 694, frontend 75, build clean.
- Tag `rag-freeze-2026-11-30` (`d4b8b0f`) and all baseline files are unchanged.

## 2. What was built

- **Every English query** goes through the existing resolver (`src/generation/condense.py`, DeepSeek with thinking off), including the first question of a conversation. Switch: `api.query_understanding` (now `true`; `false` gives the evaluated single-turn path of the freeze).
- **The language gate on the raw text comes first.** Malay is never translated: English only, by the author's decision.
- **Resolver rules:**
  - KEEP for clear standard English;
  - REWRITE to correct spelling, write out abbreviations (MC, OT), use the plain words of employment law (boss: employer; salary: wages; fired / sacked: dismissed; maid: domestic servant) and drop filler, or to resolve references in a follow-up;
  - every fact, number, condition and negation is kept, and the user's viewpoint too;
  - nothing is added;
  - UNCLEAR only for an unresolved follow-up.
- **Code checks on a rewrite:**
  - no added number, Act or section (existing);
  - **no dropped number** (new; the pronoun "one" is exempt);
  - word and digit numbers count as the same fact ("two" = "2");
  - a length limit of twice the question, never below 300 characters (see Section 3).
- **Fallbacks:**
  - a first question falls back to the user's text on any failure: an error, an unreadable reply, UNCLEAR or a rejected rewrite;
  - a follow-up keeps the existing rules (UNCLEAR asks for the full question, and an error reaches the user).
- **Retrieval uses the understood question.** Generation receives both: prompt **m4-v6** adds "The user's own words (for reference, not a source): ..." only when the two differ, so a KEEP prompt is byte-identical to m4-v5.
- `interpreted_as` is shown whenever the question was rewritten (it already existed). The API log line is now `understanding decision=... turns=... ms=...` (no text).
- Tests: backend 694 to 706, frontend 75 (unchanged), typecheck clean.

## 3. Bug fix after the first run (the only change after any test run)

The first follow-up run (`2026-12-01_qu_followups_prefix.json`) made 3 standalone gold questions UNCLEAR after an unrelated turn: JTKSM-11, JTKSM-45 and RDT-010 (266 to 310 characters).
- **Cause:** the 300-character limit was made for short follow-ups; a faithful rewrite of a long question exceeds it, and a rejected rewrite with history becomes UNCLEAR.
- **Fix:** the limit is now twice the question's length, never below 300, with a test.
- Retrieval and follow-ups were rerun once. The first run's files are kept as `*_prefix.*`. Its retrieval numbers were within one item of the final ones.
- The resolver wording was **not** tuned on the test sets: only the 8 development probes were used (`scripts/query_understanding_eval.py dev`).

## 4. Results (gate 0.0325 unchanged; small samples: gold v2 60 in scope / 14 out of scope, noisy 30 / 10)

Script `scripts/query_understanding_eval.py`; runs `data/eval/runs/2026-12-01_qu_*`. Noisy set `data/eval/noisy_set_v1.jsonl`, frozen before any run (`ccd409b`).

**Retrieval** (`2026-12-01_qu_retrieval_report.json`):

| | Gold v2 off | Gold v2 on | Noisy off | Noisy on |
|---|---|---|---|---|
| hit@5 | 0.900 (54/60) | **0.900 (54/60)** | 0.833 (25/30) | **0.933 (28/30)** |
| MRR / recall_final | 0.766 / 0.794 | 0.774 / 0.797 | 0.731 / 0.797 | 0.800 / 0.872 |
| In scope wrongly declined (fixed 0.0325) | 7/60 (11.7%) | 7/60 (11.7%) | 6/30 (20.0%) | **2/30 (6.7%)** |
| Out of scope accepted by the gate | 4/14 | 4/14 | 2/10 | 2/10 (different items) |
| KEEP | | 75/77 | | 8/40 |
| Same decision / text when understood twice | | 76/77, 76/77 | | 40/40, 32/40 |
| Added latency median / P95 | | 691 / 981 ms | | 699 / 988 ms |

The 2 noisy questions still declined:
- NOISY-JTKSM-26: "MC n hospital leave ... after the 1 jan 2023 changes"; the rewrite scores 0.024;
- NOISY-RDT-010: "x1.5" is not read as a number, so the rewrite's "1.5" looks added; it fell back safely to the user's text.

**Manual review of every rewrite** (34: 2 gold v2, 32 noisy): no change of intent or of any fact. Minor points:
- NOISY-SBH-033: "company shutdown" became "If the company shuts down" (less clearly temporary; the item is out of scope);
- a few lose the user's "I" ("how many days annual leave" became "an employee").

**Answers** for the 34 changed items, off vs on (DeepSeek, thinking on, m4-v6, `2026-12-01_qu_answers.jsonl`):

| | Off | On |
|---|---|---|
| In scope answered | 20/25 | **23/25** |
| Expected provision cited (of answered) | 18/20 | 21/23 |
| Out of scope answered | 1/9 | 1/9 |
| Region leaks / invalid markers / section names in prose / award as rule / answered without citation | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Uncited sentences per answer | 1.10 | 1.08 |
| Non-current citations | 1 | 2 (NOISY-SBH-027 cites Sabah s.121AG and says it is not yet in force: correct) |

The 3 newly answered questions (NOISY-JTKSM-44, SBH-027, SWK-044) were read: correct, cited, and consistent with the reference answers. NOISY-SBH-033 (out of scope) now passes the gate, but the model replies INSUFFICIENT_CONTEXT: the second line of defence held.

**Follow-ups** (`2026-12-01_qu_followups.json`, against the resolver thinking-off results of earlier today):
- **The 12 conversations:** 11 had a resolver call; 11/11 made the same decision as before. "Explain the third one" now names the point instead of "the third point about rest days".
- **Independence test** (77 standalone questions after an unrelated turn):
  - 62/77 KEEP or the same as the question alone; most of the rest differ only in normalisation wording between runs;
  - content leaking in from the unrelated turn: 3/77 (JTKSM-05, JTKSM-07, SBH-040), against 2 to 3 before (DeepSeek variance);
  - **new: 2/77 get a clarification request** (JTKSM-45 "10:00 p.m.", RDT-010 "x1.5"): the number check rejects the rewrite, and inside a conversation that means "ask". Recorded as a limit.

## 5. Adoption criteria (fixed before the runs)

| Criterion | Result | Met |
|---|---|---|
| Gold v2 hit@5 drops by at most 2 points | 0.900 to 0.900 (54/60 both) | yes |
| Noisy false abstention falls by at least 50% relative | 6/30 to 2/30 (-67%) | yes |
| No increase in out-of-scope acceptance | gold 4/14 to 4/14, noisy 2/10 to 2/10; answered 1/9 to 1/9 | yes |
| No material change of intent or facts | 34 read, 0 material | yes |
| No increase in unsupported legal claims | all checks equal or better; 3 new answers read, correct | yes |
| No material regression in follow-ups | 11/11 conversations the same; 2/77 new clarification requests | yes, with the recorded limit |
| Added median latency under 1 s | 0.69 to 0.70 s (P95 0.99 s) | yes |

**Decision under the agreed rule: adopted** (`query_understanding: true` on this branch).
- **Live check through the API:**
  - "mc how many days" was understood as "How many days of sick leave am I entitled to with a medical certificate?" and answered from EA s.60F;
  - a formal question was kept as written;
  - "boss suruh kerja OT tapi tak bayar" was declined by the language gate.
- The first live understanding calls took 0.96 and 1.22 s (cold connections).

## 6. Limits (for the report)

- The noisy set is synthetic (written by Claude under fixed rules, labels inherited), and small: 30 in scope, 10 out of scope.
- Retrieval is no longer purely deterministic for rewritten questions: the rewrite text varies between runs (noisy 32/40 identical when understood twice). Every answer records what was searched (`interpreted_as`).
- The number check is literal: "x1.5", "10:00 p.m." and "s20" are not read as numbers. A rewrite that writes them differently is rejected: the user's text for a first question, a clarification request inside a conversation (2/77).
- Everyday words the resolver does not map (it did not map "salary" in "cut my salery") can still be declined.
- Malay sentences are declined, as before (English-only scope).
- Every gold v2 and noisy result above is in-sample at the fixed threshold. The 5-fold figures in CLAUDE.md come from the frozen retrieval on raw questions.

## 7. Next (author's order)

Abstention experience, guided clarification and suggested questions; then the system freeze, RAGAS, usability testing and the report.
