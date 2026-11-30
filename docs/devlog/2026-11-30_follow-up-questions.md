# Devlog 2026-11-30: follow-up questions (final major feature before evaluation)

Plan: `docs/plans/2026-11-30-follow-up-questions.md`, including Section 8 (KEEP / REWRITE, bounded history with answers and source labels for resolution only). Author's approval 2026-11-30.

## 1. Before building

**Freeze.** Ancestry was checked first: `origin/main` (3807428) is an ancestor of `m6-frontend` (4bc00c2), which is an ancestor of `cleanup-r1-r5` (d4b8b0f). Linear history, so fast-forward only, no merge commit.
- `main` and `m6-frontend` are now at `d4b8b0f`, pushed.
- Annotated tag **`rag-freeze-2026-11-30`**, pushed. The tag message records the index, prompt, generator and baselines.
- Feature branch: `follow-up-questions`, from `main`.

**One requirement challenged.** The author asked that "if resolution fails and the question cannot be understood independently, the system does not guess". The approved Section 8 fell back to KEEP when a rewrite failed a check, which would send a context-dependent question such as "explain the second one" into retrieval as-is: a guess. So the same single call has a third outcome, **UNCLEAR**:
- the model replies UNCLEAR, or its REWRITE fails a check;
- the app shows a "please ask the full question" notice;
- nothing is searched.

KEEP remains the fallback only for a reply in an unexpected format, where the question is most likely standalone. No new component, no extra call.

## 2. Review guide: how the feature works, file by file

Read in this order.

**1. `src/generation/condense.py` (new, about 140 lines): the whole decision.**
- `RESOLVE_RULES`: the model replies with one line, `KEEP`, `REWRITE: <question>` or `UNCLEAR`. Rules:
  - rewrite only references to earlier turns;
  - the latest question wins over earlier facts;
  - earlier answers are "not a legal source";
  - no answering, no added facts, numbers, Acts or sections.
- `format_history(turns)`: earlier turns, oldest first. Each answer is labelled "for reference only, not a legal source", and the source labels are listed.
- `parse_resolution(text, question, turns)`: code, not the model, decides what happens:
  - `KEEP` means the **user's exact text** (not the model's echo);
  - `UNCLEAR` means unclear;
  - `REWRITE:` is accepted only if it adds no number, Act or section that the conversation never mentions, and is at most 300 characters; otherwise UNCLEAR;
  - anything else means KEEP.
- `clean_rewrite` and `added_numbers` moved here from the experiment-only `src/evaluation/rewrite.py`, which now imports them, so the 2026-10-21 experiment still runs.

**2. `src/generation/answer.py`:**
- `Answerer.resolve(question, turns)`: the same chat model and retry settings, through `RESOLVE_PROMPT`.
- `unclear_answer(...)`: the abstention notice for UNCLEAR (`reason: "unclear_follow_up"`), with no model call.
- The answer prompt (m4-v4) is **unchanged**. It receives only the resolved question and the retrieved provisions, so a previous answer can never appear as a numbered source or be cited.

**3. `src/api/engine.py`:**
- `resolve(query, history)`:
  - **no history: returns the exact query with no model call.** This is today's single-turn path; every first question and every old client takes it.
  - With history: the language gate on the **raw** text first; a non-English follow-up is not resolved and `retrieve()` then abstains on language, so a model cannot translate a Malay question past the gate. Then one resolver call.
  - Logs only `decision=` and the number of turns, never text.
- `ask(query, region, history=())`: UNCLEAR gives the notice; otherwise `retrieve(resolution.query)` and `answer()`, as before.
- `interpreted()`: on REWRITE the answer keeps the user's own `query` and adds `interpreted_as` (the question actually searched and answered).

**4. `src/api/stream.py`, `src/api/app.py`:** the same steps for `/api/ask/stream` (UNCLEAR: events stage, retrieval with `abstain_reason: "unclear_follow_up"`, answer) and `/api/ask`.

**5. `src/api/schema.py`:** `AskRequest.history: list[HistoryTurn]`, default empty, at most 2 turns. Each turn has `question` (at most 2,000 characters), `answer` (at most 1,000), and `citations` (at most 10 labels of at most 300 characters). Anything bigger gets 422. `src/generation/schema.py`: `GeneratedAnswer.interpreted_as` (optional). `src/retrieval/schema.py`: the abstain reason `unclear_follow_up`.

**6. Frontend:**
- `frontend/src/state/history.ts`:
  - `Conversation { id, region, createdAt, turns[] }`, stored under a new key `getright.history.v2`;
  - old one-question entries (`v1`) load as one-turn conversations, so nothing is lost;
  - `historyFor(conversation, turnId)`: the last 2 answered turns before the new one; each question is the one that was searched (`interpreted_as` if it had one), each answer cut to 1,000 characters, plus its citation labels.
- `frontend/src/App.tsx`:
  - a question sent inside the open conversation is a follow-up;
  - "New conversation" or a different region starts a new one (the region is fixed per conversation);
  - a follow-up naming another territory ("What about in Sabah?") is **not sent**, and a notice asks for a new conversation with that region (`otherRegionNamed`, `frontend/src/lib/regions.ts`);
  - each turn shows "Interpreted as: ..." when the server rewrote it;
  - the source panel is opened per turn.
- `frontend/src/api/client.ts`: a first question sends exactly `{query, region}` as before; a follow-up adds `history`.
- `AnswerView.tsx`: the notice title "Please ask the full question" for `unclear_follow_up`.
- `AppSidebar.tsx`: one entry per conversation, "New conversation".

**What did not change:**
- ingestion, indexing, `src/retrieval/*` (apart from one Literal value), the prompt, citations, the gate, the thresholds, the award lane, `/api/provisions`, the source panel's content;
- no new dependency, framework or storage;
- history stays in the browser.

**Questions to check yourself:**
- Why is KEEP decided by code and not by comparing the model's echo? A tidied echo would silently become a rewrite.
- Where would a previous answer be able to become evidence? Nowhere: it only reaches `RESOLVE_PROMPT`; `PROMPT` never sees it.
- What happens to "Berapa hari cuti sakit?" as a follow-up? The language gate on the raw text, then a language abstention, with no resolver call.

## 3. Tests

**Backend 659 to 682** (`python -m pytest`):
- `test_condense.py` (12): KEEP uses the exact text; a valid rewrite; a rewrite using what the earlier answer's sources name; UNCLEAR; an added number becomes UNCLEAR; an added Act becomes UNCLEAR; too long or empty becomes UNCLEAR; an unreadable reply becomes KEEP; the history format; the rules (latest wins, different topic, no Act from another topic); one model call.
- `test_api_engine.py` (6):
  - no history: no resolver call, unchanged retrieval;
  - REWRITE: searched and shown;
  - KEEP: the exact text;
  - UNCLEAR: no search;
  - a Malay follow-up: stopped before resolution;
  - no history or rewrite text in the logs.
- `test_api_schema.py`, `test_api_app.py`, `test_api_stream.py`: the history bounds give 422; old bodies stay valid; `interpreted_as` in the JSON and stream answers; the UNCLEAR stream events.

**Frontend 61 to 71** (vitest): conversation storage and v1 migration; `historyFor` (last 2 answered turns, the interpreted question, answers cut to 1,000 characters, labels only); `otherRegionNamed`; the client sends a first question unchanged and a follow-up with history; App:
- a follow-up is sent with the earlier turn;
- New conversation;
- a region change starts a new conversation;
- the territory notice blocks sending;
- "Interpreted as";
- the UNCLEAR notice title.

Type-checking clean, lint has no new warnings, the build is fine. `new Date()` in the send handler was flagged by oxlint's purity rule, so it moved to a module helper.

## 4. Live acceptance (real models, DeepSeek `deepseek-flash`, index `043b2e106d76`)

`scripts/follow_up_checks.py`; results in `data/eval/runs/2026-11-30_follow_up_independence.json` and `2026-11-30_follow_up_conversations.json`.

**A. Backward compatibility: passed.** All 77 gold v2 questions with empty history resolve to the exact string with **0 model calls**. Their retrieval (chunks and abstention) is identical to `2026-11-30_retrieval_gold-v2.jsonl` for **77/77**.

**B. Independence (standalone questions after an unrelated earlier turn; a real answered gold turn of another topic as history, seed 42):**

| Resolver rules | KEEP | REWRITE | UNCLEAR | KEEP retrieval identical |
|---|---|---|---|---|
| First version | 66/77 (85.7%): **failed** the 95% target | 7 | 4 | 66/66 |
| After tightening (final) | **75/77 (97.4%): passed** | 1 | 1 | 75/75 |

- **First run's failure:** 9 of the 11 non-KEEP were gold FAQ questions worded "this amendment", "this Act" or "Does this mean". The model attached the Act named in the unrelated turn's sources: JTKSM-40 (Peninsular) got the Sarawak Amendment Act, JTKSM-07 the Minimum Wages Order. The number and Act checks did not catch it, because those names were in the history's citation labels, which count as legitimately mentioned.
- **Fix** (rules 1 and 2 of `RESOLVE_RULES`):
  - KEEP also when the question is on a different topic from the earlier turns;
  - "this amendment", "this Act" or "this" in a question on a different topic do not refer to the earlier turns;
  - never add an Act, Order or Ordinance name from an earlier turn to a question on a different topic.
- **Final non-KEEP:** JTKSM-05 ("Does this amendment apply throughout Malaysia?") is UNCLEAR, which is honest: nothing searched. JTKSM-07 is still rewritten with the Minimum Wages Order (a borderline "this"; recorded).

**C. Live conversations** (12, through `Engine.ask` with history built exactly as the browser builds it):

| Outcome | Conversations |
|---|---|
| Resolved and answered as intended (5) | "What if I have worked there for 6 years?": 16 days, EA s.60E(1). "And on a public holiday?": overtime rate s.60D(3). "What if I am hospitalised?" (Sabah): s.104E(1). "What does that mean for me?" (pregnant employee): EA s.41A. "Is it paid?" (Sarawak maternity): A1754 s.24, Cap. 76 s.86. |
| Behaved as designed (3) | A new topic ("Can my employer deduct money for uniforms?") stayed KEEP, identical to single-turn (declined by the gate, as alone). The Malay follow-up was stopped by the language gate with no resolver call. "Explain the third one" was UNCLEAR: not guessed. |
| Correctly interpreted, then declined by the gate (3) | "Does it apply to my maid?" became "Does the minimum wage apply to my maid?". "What if the company has 10 workers instead?" became "... if the company has 10 workers instead of 3?" (the latest fact won). "Can you explain the second one?" became "... the second point in your previous answer about when wages must be paid?". All three are the known reranker-gate limit on informal or long wording, not the resolver. In the first run the third one resolved to EA s.21(2) and was answered; the tighter rules resolve it more cautiously. |
| Out of scope (1) | "And my EPF?" became "What about EPF contributions in relation to the minimum wage?", declined. |

Between `resolve` (the probe) and the actual `ask`, DeepSeek can decide differently ("What does that mean for me?" was UNCLEAR in the first run and REWRITE in the second). That is why the answer shows "Interpreted as".

## 5. Limits to state in the report

- The resolver is an LLM step: follow-ups are not deterministic. Mitigations:
  - KEEP decided by code;
  - rule-based checks;
  - UNCLEAR instead of a guess;
  - the interpretation is shown;
  - single-turn questions never call it.
- A correctly resolved follow-up still faces the same gate. Informal or long rewritten questions can be declined (3 of 12 above).
- Independence 97.4%: a question worded "this ..." after an unrelated turn can still be rewritten with that turn's subject (JTKSM-07).
- Out of scope, as planned:
  - server-side or cross-device history;
  - memory beyond 2 turns;
  - model-driven clarification;
  - rewriting standalone questions;
  - several regions in one conversation;
  - multi-turn evaluation metrics (RAGAS stays single-turn on the frozen pipeline).


## 6. Final review before merging (author's request)

**Accounting of the 12 live conversations** (final run, `2026-11-30_follow_up_conversations.json`). Section 4 first said "6 answered", which made the four groups add up to 13: an error, corrected above.

| Group | n | Conversations |
|---|---|---|
| Resolved and answered as intended | 5 | 6 years (EA s.60E(1)); public holiday overtime (s.60D(3)); hospitalised, Sabah (s.104E(1)); "What does that mean for me?" (EA s.41A); "Is it paid?", Sarawak maternity |
| Behaved as designed, no answer expected | 3 | the uniforms question KEEP (identical to single-turn, gate-declined as alone); the Malay follow-up (language gate); "Explain the third one" (UNCLEAR) |
| Correctly interpreted, declined by the gate | 3 | "my maid"; "10 workers instead of 3"; "explain the second one" |
| Out of scope, correctly declined | 1 | "And my EPF?" became "What about EPF contributions in relation to the minimum wage?", declined `low_score` (EPF is outside the corpus) |
| Total | 12 | |

**The 2 independence cases that were not KEEP** (final run, 75/77 KEEP):
- **JTKSM-05** after JTKSM-13: "Does this amendment apply throughout Malaysia?" became **UNCLEAR**. Nothing was searched; the user would be asked for the full question. Single-turn it would be searched.
- **JTKSM-07** after SWK-091: "Does this mean that high-salaried employees are also eligible for overtime pay?" became **REWRITE** "Does the Minimum Wages Order 2024 mean that high-salaried employees are also eligible for overtime pay?". The Order named in the unrelated earlier turn was attached: contamination through a borderline "this". Recorded as a limitation; no further prompt tuning.

**No guessed meaning on failure** (checked in code; two gaps fixed):

| Failure | Behaviour |
|---|---|
| Resolver reply in an unexpected format | **Fixed:** was KEEP (would search "Is it paid?" bare), now UNCLEAR. A follow-up whose meaning was not established is never searched. Unit test `test_an_unreadable_reply_is_unclear_never_a_guess`. |
| REWRITE adds a number, Act or section, or is too long or empty | UNCLEAR (unchanged) |
| Generator error, expired session or missing setting during resolution | The exception reaches the API error handler: 502 / 503 JSON (or the stream's error event). Retrieval is never called. |
| Request validation failure (history over the bounds) | 422; nothing runs. The browser sends within the bounds (2 turns, 1,000 characters, 10 labels). |
| Non-English follow-up | Language abstention before the resolver; nothing searched. |
| An earlier turn without an answer (network or API error) | **Fixed (frontend):** `historyFor` dropped such turns, so a follow-up after a failed turn went out without history and was searched as a first question. Now the turn is sent as its question alone. Test in `history.test.ts`. |

Remaining paths where a dependent question is sent without history, documented as limitations:
- the 11th question of a conversation starts a new one (`MAX_TURNS` 10);
- a question after changing the region starts a new conversation by design (the region is fixed per conversation);
- a context-dependent **first** question ("Is it paid?" with no conversation) is the pre-existing single-turn behaviour.

**Backend persistence and logging** (checked):
- Log lines carry region, status, timings, `decision=` and the number of turns only. No question, answer, history entry or rewrite: `test_logs_never_contain_history_or_the_rewrite`, `test_logs_never_contain_text`.
- Errors log type names only.
- uvicorn's access log records method, path and status, not bodies.
- The API writes no file and keeps no state between requests; the history lives in the browser's localStorage.
- The history goes to the DeepSeek API inside the resolver prompt (the same external service that already receives the question and context; stated in CLAUDE.md, Privacy).

Tests after the fixes: backend 682, frontend 72.
