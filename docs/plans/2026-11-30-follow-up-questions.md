# Plan: follow-up questions in GetRight (2026-11-30)

Status: **proposal for the author's approval.** Nothing is built.

## 1. Assessment of the proposed direction

**Freezing ingestion, indexing and retrieval is sound.**
- All 1,897 original chunks were unchanged by the last corpus change.
- The retrieval baseline (gold v2: hit@5 0.900, 5-fold 71% / 10%) and the answer baseline (49/60, 13/14) are recorded.
- 659 backend tests pass.

Three items should be settled before the freeze, because the user-facing system runs on them:

| Item | Blocker? | Recommendation |
|---|---|---|
| Branches: `main` is at `3807428` and lacks everything since the M6 wrap-up (awards, DeepSeek, Sarawak fix, cleanup, minimum wages) | **Yes, for a freeze** | Fast-forward `m6-frontend` to `cleanup-r1-r5`, then `main` to it, and tag the freeze (e.g. `rag-freeze-2026-11-30`). Build follow-ups on a new branch from there. |
| The award threshold 0.2 is provisional; gold v2 has no award items | No | Keep the lane on; state in the report that the award threshold was set by inspection, not calibrated. Building award gold items is a separate, optional task. |
| The RAGAS judge model is not chosen | No for building; yes for the evaluation chapter | RAGAS should run on the frozen single-turn pipeline. The design below keeps that path byte-for-byte the same, so RAGAS results stay valid after follow-ups ship. |

The s.2 definitions plan (JTKSM-16) is not a blocker; it can be listed as a known limitation if not done.

**A conversational assistant: partly agree.** Users do ask follow-ups ("What if I've worked 6 years?", "Does it apply to my maid?"), and today each of those is answered without its context, so it is retrieved badly or declined. But the evidence in this repository argues for a narrow feature, **follow-up questions**, not a general conversational assistant.

## 2. Where I disagree, with evidence

1. **No general query rewriting.** Rewriting every question was measured on 2026-10-21 (`docs/devlog/2026-10-21_query-rewrite-experiment.md`):
   - rewrite hit@5 fell to 0.833 (prompt v2) and 0.852 (prompt v3) against 0.926 for the original;
   - before the rules were tightened, 21 of 97 rewrites named an Act the user never stated, one of them invented ("Minimum Wages Act 1961"), and 82 of 97 came out in Malay.

   Your constraint "standalone questions keep the original query" is right. I would make it stronger: **only a follow-up inside a conversation is ever rewritten**, and only to resolve references to earlier turns, never to "formalise" wording.
2. **No LLM clarification turns.** The one piece of information that is essential and often missing is the **region**, and the app already requires it before sending. Other missing facts (employer size, length of service, wage level) are already handled:
   - the model states conditional rules ("if your employer has fewer than five employees ...", seen in the 2026-11-30 minimum-wage checks);
   - the `LIMITS:` line says what the sources cannot tell about the user's own case.

   A model-decided "ask the user first" step would be a second agent-like decision. It is hard to evaluate, and it could withhold an answer the sources do give. Instead: **one deterministic clarification**. If a question names a territory other than the conversation's region ("What about Sabah?" in a Peninsular conversation), the app asks the user to start a Sabah conversation. No API call is made, nothing is guessed.
3. **No server-side history and no model answers in the context.** CLAUDE.md forbids server-side conversation storage. The browser already keeps history (`frontend/src/state/history.ts`), so the request carries the **previous questions only**, not previous answers. Answers are model output; feeding them back would let an unverified statement steer retrieval. Previous questions are enough to resolve "it", "that", "what if ..." (examples in Section 4).
4. **The language gate must run on what the user typed.** If a follow-up were condensed first, a Malay follow-up would come back as English and pass the gate. The language check runs on the raw text, before condensation.
5. **A follow-up costs determinism, so it must be visible.** The condensed question comes from DeepSeek, which varies between runs (2026-11-27 repeat). Retrieval stays deterministic **given** the condensed question. So the API returns it, and the app shows "Interpreted as: ...": every citation stays traceable to the exact question that was searched.

## 3. Minimal design on the existing code

```
no history (every question today, and every first turn)  ->  exactly the current path (unchanged code)

with history (a follow-up in the same conversation):
  1 language gate on the user's raw text            (existing LanguageGate)
  2 condense: previous questions + new question -> one standalone question
      (one LLM call, same chat model; rules reused from the rewrite experiment:
       English, no Act or section the user did not state, no added facts or numbers;
       return the question unchanged if it is already standalone)
  3 guard: if the condensed text adds a number the user never typed, or the call fails,
       use the raw question (existing added_numbers() check)
  4 retrieve + gate + expansion + award lane + generate   (existing pipeline, unchanged)
  5 response = the existing GeneratedAnswer + interpreted_as (null when unchanged)
```

### Affected files

| File | Change |
|---|---|
| `src/api/schema.py` | `AskRequest.history: list[str] = []`: previous questions of this conversation, oldest first; at most 3, each at most 2,000 characters. The default keeps every existing client valid. |
| `src/generation/condense.py` (new, about 40 lines) | `CONDENSE_PROMPT`, `condense(chain, history, question) -> str`. `clean_rewrite` and `added_numbers` move here from the experiment-only `src/evaluation/rewrite.py`, which then imports them, so the experiment still runs. |
| `src/generation/schema.py` | `GeneratedAnswer.interpreted_as: str \| None = None` (the only response change; optional). |
| `src/api/engine.py` | `Engine.ask(query, region, history=())`: no history means the current two calls, unchanged. With history: the language check, condense, then the existing `retrieve` and `answer`; set `interpreted_as`. One small helper used by both endpoints. Never logs the history or the condensed text. |
| `src/api/stream.py` | Uses the same helper, so `/api/ask/stream` behaves the same. |
| `scripts/dump_openapi.py` (run only), `frontend/src/api/openapi.json`, `schema.d.ts` | Regenerated. |
| `frontend/src/state/history.ts` | `Conversation { id, region, createdAt, turns: Turn[] }`, new key `getright.history.v2`. Old v1 entries load as one-turn conversations (nothing lost). At most 50 conversations, 10 turns each. |
| `frontend/src/App.tsx` | The active conversation; send appends a turn and passes its last 3 questions; the existing "New" button starts a new conversation. The region is fixed per conversation (changing it starts a new one). The territory-mismatch notice. |
| `frontend/src/api/client.ts` | `askQuestion(query, region, history)`. |
| `frontend/src/components/AnswerView.tsx` (or the turn header in `App.tsx`) | One muted line "Interpreted as: ..." when `interpreted_as` is set. |
| Tests | Section 5. |

**Not changed:** ingestion, indexing, `src/retrieval/*`, the prompt (m4-v4), citations, the gate, the thresholds, the award lane, `/api/provisions`, and the source panel.

## 4. Example conversation flows (Peninsular unless stated)

1. **Reference to the previous question**
   - Q1 "How many days of annual leave do I get?" gets EA s.60E(1).
   - Q2 "What if I've worked there for 6 years?" is interpreted as "How many days of annual leave do I get if I have worked for my employer for 6 years?". The answer gives 16 days, from s.60E(1).
2. **Pronoun**
   - Q1 "What is the minimum wage?" (Sarawak) gets RM1,700 (Order paras 3 and 5).
   - Q2 "Does it apply to my maid?" is interpreted as "Does the minimum wage apply to my maid?". Answered from para 2 if the gate passes; today the same question alone was declined (2026-11-30 checks).
3. **New topic inside a conversation:** Q2 "Can my employer deduct money for uniforms?" is returned unchanged, so `interpreted_as` is null and the answer is the single-turn result.
4. **Territory mismatch:** in a Peninsular conversation, "What about in Sabah?" shows "This conversation is about Peninsular Malaysia and Labuan. Start a new conversation with Sabah selected to ask about Sabah law." No API call.
5. **Malay follow-up:** "Berapa hari cuti sakit?" is stopped by the language gate on the raw text: the English-only notice.
6. **Out-of-scope follow-up:** "And my EPF?" is interpreted as "What about my EPF contributions?". The gate declines and the out-of-scope notice is shown, as today.
7. **Guard:** if the condensed text adds "RM1,500" or "6 months" that the user never typed, the raw question is used instead.

## 5. Acceptance criteria and tests

**Backward compatibility (must hold):**
- A request without `history` gives the same retrieval as today. Shown by: gold v2 retrieval run through `Engine.ask` with empty history, then `scripts/compare_retrieval_runs.py` against `2026-11-30_retrieval_records_gold-v2.jsonl`, 0 differences. A unit test with fakes asserts the condenser is never called when history is empty.
- Existing backend (659) and frontend (61) tests pass. The OpenAPI test passes after regeneration.
- `/api/ask` and `/api/ask/stream` accept the old request body unchanged.

**New unit tests (backend):**
- `AskRequest.history`: default empty; more than 3 entries or an over-long entry gives 422.
- Engine with history: condense is called with the previous questions; `retrieve` gets the condensed question; `interpreted_as` is set only when it differs.
- Language gate on raw text: a Malay follow-up abstains with reason `language`, and condense is not called.
- Guard: an added number, an empty reply or a generator error falls back to the raw question (no crash, `interpreted_as` null).
- No log line contains the history or the condensed question (same style as the existing query-logging test).
- Stream: the same behaviour through `ask_events`.

**New tests (frontend):**
- v1 history migrates to v2 conversations.
- A follow-up sends the last 3 questions of the active conversation and no answers.
- "New" starts an empty conversation; changing the region starts a new one.
- The territory-mismatch notice shows and sends nothing.
- "Interpreted as" shows only when set.

**Live acceptance (functional check, not a reported metric):**
- About 12 two-turn conversations, the flows above plus a few per region, run through the real API.
- Pass when, read by the author:
  - each condensed question keeps the user's meaning;
  - no Act is added that the user did not name;
  - follow-ups get the provision a standalone version of the question gets;
  - standalone second questions come back unchanged.
- Saved under `data/eval/runs/`.

## 6. Definition of done

- Follow-up questions in the browser: history kept per conversation in the browser, the last 3 questions sent, the "Interpreted as" line, the territory-mismatch notice, "New conversation".
- The single-turn path is unchanged and proven by the retrieval comparison.
- All tests green, OpenAPI regenerated, devlog and CLAUDE.md updated, committed and pushed on a branch from the frozen `main`.

**Outside the scope** (state in the report as future work):
- server-side or cross-device history, accounts;
- memory across conversations, vector or semantic memory;
- model-driven clarification dialogues;
- rewriting standalone questions;
- several regions in one conversation;
- previous answers as context;
- token streaming;
- editing earlier turns;
- multi-turn evaluation metrics: RAGAS stays single-turn on the frozen pipeline; follow-ups get the functional check above only.

Rough effort: backend 1 day, frontend 1 to 2 days, tests and the live check 1 day.

## 7. Decisions for the author

1. Merge and tag the freeze first (recommended), or build follow-ups on `cleanup-r1-r5`?
2. Follow-ups only (recommended), or also rewriting of standalone questions (not recommended: the 2026-10-21 evidence)?
3. The deterministic territory-mismatch notice as the only clarification (recommended), or none?
4. Previous questions only in the request (recommended), or previous answers too?
5. Who writes the frontend part: you (as in M6, with my review), or me with a review guide?

## 8. Amendment (author's questions, 2026-11-30): KEEP / REWRITE, and bounded answers for resolution only

Principle (author):
- conversation history is for understanding intent;
- retrieved provisions are for grounding;
- independent questions stay unchanged;
- irrelevant history must not change retrieval.

This replaces the parts of Sections 2 and 3 it contradicts.

**Decision step.** No history means no call (unchanged path). With history, one call (same chat model, temperature 0) answers:
```
KEEP
```
or
```
REWRITE: <one standalone English question>
```
- **KEEP** means the backend uses the user's exact string; it does not trust an echo.
- **Anything else** (empty reply, any other format, two lines, a generator error) also means KEEP. KEEP is the safe default.
- This removes the earlier "returned unchanged" comparison, which would have turned a small wording tidy-up into a silent rewrite.

**History sent** (bounded, used only for this decision):
- the last 2 turns;
- each turn: the user's question, the assistant's answer cut to 1,000 characters, and the answer's citation labels ("[1] Employment Act 1955, s. 60E(1)", at most 10);
- server-side validation enforces the caps.

The answer prompt (m4-v4) is unchanged: it receives only the resolved question and the retrieved provisions, so a previous answer can never be shown to the model as a source or cited.

**Checks on a REWRITE** (rule-based; any failure means KEEP):
1. no number in the rewrite that appears neither in the user's messages nor in the history sent (`added_numbers`, extended to the history);
2. no Act, Ordinance or section name that appears neither in the user's messages nor in the history's citation labels (the existing `SECTION_MENTION` / `STATUTE_MENTION` patterns in `citations.py`);
3. at most 300 characters.

**Language gate** on the raw user text, before the call (unchanged from Section 2).

**Shown to the user:** "Interpreted as: ..." on REWRITE only.

**Changes to Section 3:**
- `AskRequest.history` becomes `list[HistoryTurn]`, where `HistoryTurn = {question: str, answer: str | None, citations: list[str]}`; at most 2 turns. An old body without `history` stays valid.
- The frontend sends them from the stored answers.

**New acceptance test (independence):**
- all 77 gold v2 questions, each preceded by an unrelated earlier turn (a fixed pairing, seed 42), through the decision step;
- pass: at least 95% KEEP, and retrieval for every KEEP identical to `2026-11-30_retrieval_records_gold-v2.jsonl`;
- every REWRITE listed for reading;
- saved in `data/eval/runs/`.

The 12 live follow-up conversations (Section 5) add "Can you explain the second one?" and "What does that mean?" cases.

**Still out of scope:**
- older turns beyond 2;
- full answers;
- summarised memory;
- the model asking clarifying questions (the territory-mismatch notice stays the only clarification).
