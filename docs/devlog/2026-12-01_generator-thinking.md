# Devlog 2026-12-01: DeepSeek thinking on vs off (generation and the follow-up resolver)

Branch `generator-thinking` (from `prompt-m4-v5`, `5ccf670`). Committed after the author's approval (2026-12-01: answers thinking ON, resolver OFF; reliability before speed). Not merged. Retrieval, thresholds, prompt (m4-v5) and model (`deepseek-flash`) unchanged; only the provider request body differs.

## 1. Finding

Answers took 7 to 30 s. DeepSeek thinks before answering by default: about 1,800 hidden reasoning tokens per answer for about 250 visible ones. The config's `enable_thinking: false` was a Qwen / vLLM switch (`chat_template_kwargs`) that DeepSeek ignores, so **every DeepSeek run so far had thinking on** (m4-v4, m4-v5, follow-up tests).

## 2. Changes

- `config.generation.extra_body`: the provider request body, sent as is (`src/generation/llm.py` no longer hardcodes the Qwen switch). DeepSeek: `{thinking: {type: enabled | disabled}}`; Qwen3 on vLLM: `{chat_template_kwargs: {enable_thinking: false}}` (comment in config).
- `config.generation.resolver_overrides`: keys that differ for the follow-up resolver (`resolver_settings` in `answer.py`); the `Answerer` builds a second chat model for it. No routing layer.
- Every answer records `generator.extra_body`, `reasoning_tokens` and `latency_ms` (the generator call, retries included): future runs state their thinking setting. API schema and frontend types regenerated (3 optional fields; no UI change).
- The API logs the resolver time (`follow-up decision=... ms=`).
- `scripts/thinking_experiment.py`: `answers on|off`, `resolver`, `compare`.
- Tests: backend 689 to 694 (body from config, no body sends no keys, reasoning tokens read, body recorded per answer, resolver on its own model and settings). Frontend 75, typecheck clean.

## 3. Answers: gold v2, m4-v5, the same retrieval file (`2026-11-30_retrieval_gold-v2.jsonl`)

Runs `data/eval/runs/2026-12-01_answers_deepseek_m4-v5_gold-v2_think-{on,off}.jsonl`, comparison `2026-12-01_thinking_comparison.json`. The 2026-11-30 m4-v5 run (thinking on, unknowingly) is a repeat that shows DeepSeek's run-to-run noise. The two runs ran at the same time.

| Gold v2, 58 generator calls each | Thinking on | Thinking off | Repeat (on, 2026-11-30) |
|---|---|---|---|
| Latency median / P95 / max | 13.6 s / 35.1 s / 58.8 s | **2.0 s / 4.1 s / 15.0 s** | not recorded |
| Completion tokens median (of which reasoning) | 2,008 (1,837) | 251 (0) | 1,603 |
| Cost per 1,000 answers (V4-Flash list price, cache misses) | $0.89 | **$0.31** | $0.77 |
| In scope answered | 49/60 | 53/60 | 49/60 |
| Out of scope not answered | **13/14** | 11/14 | 13/14 |
| Answered in scope citing an expected provision | 48/49 | 50/53 | 48/49 |
| Invalid markers / region leaks / answered without citation | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Section or Act names in the prose (rule: never) | **0** | 8 | 0 |
| Non-current law cited / award stated as a rule | 3 / 1 | 4 / 2 | 3 / 0 |
| Uncited sentences per answer | 0.84 | 1.09 | 0.84 |
| LIMITS question ("only if the answer turns on a fact") | **6/58** | 52/58 | 9/58 |
| Suggested follow-ups / words per answer | 17 / 169 | 5 / 205 | 16 / 165 |
| Status changes against thinking on | | **6** | 1 |
| Same cited set (both answered) | | 24/51 | 40/50 |

The six status changes are all INSUFFICIENT_CONTEXT (on) to answered (off): JTKSM-16, JTKSM-68, SBH-043, SBH-078 (in scope, the known context gaps) and JPPM-013, SBH-033 (out of scope). Read by hand:
- each opens with "GetRight did not find ..." (rule 10 holds) and then lists loosely related cited provisions, so none states a false rule outright;
- **JTKSM-68** tells a job applicant "You can raise a dispute with your employer about ... discrimination" (s.69F); the reference answer says that protection covers only someone already employed. Misleading for this user;
- JPPM-013 and SBH-033 answer out-of-scope questions with lists of unrelated appeal and monthly-pay provisions.

Thinking also failed once: one empty reply (GeneratorError, which the user sees as an error); the rerun succeeded.

**Judgement: thinking off reduces answer quality materially** on the rules the core contribution depends on: declining with INSUFFICIENT_CONTEXT, no section names in prose, and conditional clarification (52/58 asked, the behaviour the author rejected on 2026-12-01). The gap is well beyond the run-to-run noise (6 status changes vs 1; same cited set 47% vs 80%). **Answers keep thinking on.**

## 4. Resolver: thinking on vs off on the same inputs (`2026-12-01_resolver_thinking.json`)

| | Thinking on | Thinking off |
|---|---|---|
| Independence (77 standalone questions after an unrelated turn): KEEP | 74/77 | 74/77 |
| Latency median / P95 | 649 / 2,071 ms | **426 / 1,372 ms** |
| Live conversations (11 with a resolver call): same decision | 11/11 | |

The non-KEEP cases differ by one each way:
- On rewrote SBH-040 by adding "for paternity leave" from the unrelated turn (wrong).
- Off kept SBH-040 (right), and rewrote JTKSM-10 "this act" to "the Employment Act 1955" from the earlier turn (correct for that FAQ, but it changes retrieval).

In the conversations, "Explain the third one" is vaguer with off ("the third point about rest days in the earlier answer") than with on (names the point); the others are the same or equivalent. The recorded 2026-11-30 baseline was 75/77.

**Judgement: no material change in accuracy; resolver thinking off adopted** (`resolver_overrides`). Checked live through the API: the resolver took 527 ms with thinking off (the same conversation took 1,918 ms with it on), and the answer recorded `thinking: enabled`.

## 5. Not done

- Faithfulness is the deterministic checks plus reading the 6 changed answers, not RAGAS (judge model still open).
- There is no query normalisation step to test (it does not exist).
- Cost uses the V4-Flash list price; third-party reports in October 2026 describe newer peak / off-peak prices. The ratio (off is about 35% of on) holds while output tokens dominate.
- A middle option (thinking off plus prompt changes that restore the rules) would be a separate prompt experiment, not combined with this one.

## 6. The thinking setting of every earlier run (baseline files unchanged)

Inferred from completion tokens per word of answer (thinking adds hidden reasoning tokens):

| Runs | Generator | Tokens per word | Thinking |
|---|---|---|---|
| 2026-10-21 m4-v1, m4-v2, rewrite runs | Qwen3-14B (HPC) | 1.2 to 1.3 | **off** (the `chat_template_kwargs` switch worked on vLLM) |
| 2026-11-26, 11-27 repeat, 11-30 gold v2 (m4-v4); 11-30 m4-v5 and draft | DeepSeek | 8.2 to 16.0 | **on** (DeepSeek default) |
| 2026-12-01 think-on / think-off | DeepSeek | 13.6 / 1.3 | on / off (recorded in `generator.extra_body`) |

The follow-up checks of 2026-11-30 (independence 75/77, the 12 conversations) also ran the resolver with thinking on. So the m4-v4 baseline is "DeepSeek, thinking on", the same as the setting kept for answers.

## 7. Known limitations (recorded, not fixed)

- **Latency:** answers take a median 13.6 s, P95 35 s, max 59 s with thinking on.
- **Empty reply:** 1 of 77 calls with thinking on. It fails closed:
  - `Answerer.answer` raises `GeneratorError`, and the API returns 502 `generator_error`; the page shows its error message and nothing ungrounded;
  - `invoke_with_retry` retries only 5xx and connection errors, so the user must resend;
  - in a batch run, rerunning the command resumes and fills the gap;
  - an empty resolver reply becomes UNCLEAR (nothing searched).
- No further prompt experiment on thinking off (author's decision).
