# Supplementary translation benchmark: Claude Sonnet 5.5, GPT-6.2 Sol, Gemini 4 Hydrogen (2026-12-06)

**Isolated experiment. Nothing was integrated, no production code or prompt was changed, and nothing was committed.**

The two baselines were reused, not rerun:
- DeepSeek thinking on: `../2026-12-05_ilmu_translation/results_raw_deepseek.jsonl`
- ILMU v3.1: `../2026-12-05_ilmu_translation/results_raw.jsonl`

No DeepSeek credit was spent.

## Setup (checked before any paid call)
**Shared by all three new models:**
- **Dataset:** `translation_set_v1.jsonl`, 40 items, sha256 `d8116665…` (verified by the runner).
- **Prompt:** the author's translation prompt, parsed from the 2026-12-05 `run_benchmark.py`, sha256 `4a81e9c3…` (verified).
- **Order and output:** same query order, 2 runs, output limit 1,024 tokens. For these models the limit includes reasoning.

**Request settings.** Each model used its lowest documented reasoning setting, and no unsupported parameter was sent. Full detail is in `model_configs.json`.

| Model | Endpoint | Reasoning setting | Temperature |
|---|---|---|---|
| `claude-sonnet-5-5` | Messages API, `anthropic-version: 2026-10-21` | `thinking: {type: between_tools}` (turns off up-front thinking; `disabled` returns 400 on this model) and `output_config.effort: low` | Not sent (returns 400) |
| `gpt-6.2-sol` | Chat Completions, prompt in the `developer` role | `reasoning_effort: low` (`none` is rejected) | Not sent (must be omitted) |
| `gemini-4-hydrogen` | OpenAI-compatible endpoint | `reasoning_effort: low` (the lowest; reasoning cannot be turned off on Gemini 4) | Not sent (ignored by Gemini 4) |

**Estimated cost before the run** (budget audit, expected / worst), against the USD 3.50 stop:

| Provider | Expected | Worst |
|---|---:|---:|
| Anthropic | 0.28 | 0.87 |
| OpenAI | 0.20 | 0.87 |
| Gemini | 0.17 | 0.65 |

**Guards:**
- Each item went to all three models, in rotated order, before the next item.
- Spending was checked after every item against a USD 3.50 limit per provider.
- At most 2 retries per call.
- An error on the first call stops everything.

## Execution
- **First attempt, aborted.**
  - The key names in `.env` had been corrected to `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` since the audit. The runner still used the old names, so the Claude and GPT calls failed before sending anything.
  - The first-call stop rule only covered HTTP errors, so I stopped the runner by hand after item 1.
  - One Gemini call was billed, USD 0.0034.
  - Kept as `aborted_attempt1_results_raw.jsonl` and `aborted_attempt1.log`.
  - The key names and the stop rule were fixed, and the run restarted from the beginning, so all models have the same item set.
- **Main run:**
  - 240/240 calls succeeded on the first attempt, with no retries and no failures.
  - Every reply ended normally (`end_turn` or `stop`), and the returned model always matched the requested ID.
  - Finished at 2026-12-05 16:45 UTC.
  - The spend guard never came close to triggering.

## Results: all five models on the same 40 items
Scoring is Claude's manual method from 2026-12-05: run 1 scored, run-2 differences read, and only deviations from 5 listed with a reason (`scores_supplement.py`). **This is not a human or legal review.** The scorer is also a Claude model, so a self-preference bias is possible.

| Metric | ILMU v3.1 | DeepSeek, thinking on | Claude Sonnet 5.5 | GPT-6.2 Sol | Gemini 4 Hydrogen |
|---|---:|---:|---:|---:|---:|
| Meaning | 4.85 | 4.92 | 4.90 | 4.92 | **4.97** |
| Factual | 4.95 | 4.97 | 4.97 | 4.97 | **5.00** |
| Intent | 4.95 | 4.97 | 4.97 | 4.97 | **5.00** |
| Uncertainty | 4.95 | 4.95 | 4.95 | 4.95 | **5.00** |
| Completeness | 4.90 | **5.00** | **5.00** | **5.00** | **5.00** |
| Fluency | 4.85 | 4.85 | 4.88 | 4.95 | **4.97** |
| **Overall** | 4.91 | 4.94 | 4.95 | 4.96 | **4.99** |
| Malay / Manglish | 4.92 / 4.69 | 4.94 / 4.83 | 4.97 / 4.79 | 4.99 / 4.85 | **4.99 / 5.00** |
| Items below 5 / at 3 or less | 9 / 2 | 7 / 2 | 6 / 2 | 4 / 1 | **2 / 0** |
| English controls returned exactly (run 1, run 2) | 5/5 | 5/5 | **0/5, 0/5** | 5/5, 5/5 | 5/5, 5/5 |
| Identical text in both runs | **39/40** | 14/40 | 13/40 | 18/40 | 19/40 |
| Latency mean / median / P95 | **295 / 270 / 455 ms** | 1,198 / 1,190 / 1,802 ms | 1,573 / 1,554 / 1,843 ms | 1,536 / 1,488 / 1,886 ms | 3,136 / 3,014 / 4,516 ms |
| Tokens in / out (80 calls) | 12,786 / 2,085 | 14,196 / 11,306 | 20,992 / 3,210 | 12,358 / 2,207 | 15,976 / 25,108 |
| Reasoning tokens | 0 | 9,312 | 0 | 0 | about 23,072 (hidden) |
| Cost of 80 calls | RM 0.091 | USD 0.009 off-peak | USD 0.074 | USD 0.047 | USD 0.212 |
| Cost per 1,000 queries | RM 1.14 | USD 0.11 | USD 0.93 | USD 0.58 | USD 2.65 |

Notes on the table:
- **Gemini's reasoning tokens** are not reported by its OpenAI-compatible endpoint. They are worked out as total tokens minus prompt and completion tokens, and they are billed at the output rate.
- **Currency:** ILMU costs are in RM including SST; the others are in USD.

## Main findings
- **Gemini 4 Hydrogen scored highest (4.99) and was the only model to keep MG-07 a statement.** "Chinese New Year also must work" became "I have to work on Chinese New Year too, do I get triple pay?". Every other model turned it into an "if" or a question. Its only deductions:
  - BM-07: awkward wording;
  - ZT-05: "離職" (leaving the job) narrowed to "resigning".

  It costs more and is slower than the other two, at about USD 2.65 per 1,000 queries and a 4.5 s P95, because its reasoning cannot be turned off.
- **GPT-6.2 Sol came second (4.96) with clean output.** Its deductions:
  - MG-07: turned into an "if";
  - ZH-04: "赔偿" (compensation) became "severance pay", which adds a legal term the prompt forbids (run 2 said "compensation");
  - two wording points.
- **Claude Sonnet 5.5 translates well (4.95) but fails the output requirement.**
  - On all 5 English controls, in both runs, it added commentary such as "The input is already in English, so no translation is needed:", and sometimes "If you meant to submit text in another language, please send it". In a pipeline this text would go on to retrieval.
  - Its translation deductions: BM-04 "buang pekerja" became "terminate" (run 2: "dismiss"), MG-04 kept "burned", and MG-07 became an "if".
- **All three new models handled the tricky Malay items:** BM-01, stop working immediately, and BM-04, laying off workers. The exception is Claude's broader "terminate".
- **Stability:** all three new models vary between runs at the default temperature (13 to 19 of 40 identical). None of the run-2 differences I read added a new meaning error.

## Spending
| Provider | Estimated (expected) | Actual |
|---|---:|---:|
| Anthropic | 0.28 | **0.0741** |
| OpenAI | 0.20 | **0.0468** |
| Gemini | 0.17 | **0.2156** (0.2123 main run + 0.0034 aborted attempt) |
| DeepSeek | 0 | 0 |
| ILMU | 0 | 0 |
| **Total** | 0.65 | **USD 0.3365** |

Gemini came in about 27% above its expected estimate, because of its hidden reasoning. All three stayed far below their USD 0.65 to 0.87 worst-case estimates and the USD 3.50 stop. These are list prices worked out from the returned usage; confirm against the provider consoles.

## Recommendation (the author's decision)
- **On quality alone, Gemini 4 Hydrogen is best,** with no meaning-changing errors. It is about 2.5 times slower and 5 to 25 times more expensive than DeepSeek per query, but it is still well under 1 cent per query.
- **On architecture, DeepSeek thinking on remains reasonable.** It scored 4.94 and adds no new provider. The difference between these models (4.94 to 4.99) is a few items, scored by one non-human scorer.
- **Claude Sonnet 5.5 is not recommended as a translation layer as configured.** Its added commentary on English input would need stripping code, or English kept out of the translation step altogether.
- **For any choice, keep the safeguards:**
  - run the language gate again on the output;
  - show the translation to the user (`interpreted_as`);
  - have a bilingual human review real queries before any report claim.

## Limitations
- The queries are synthetic, there is one scorer (Claude, not human), and the scorer is from the same model family as one of the arms.
- Temperature differs between arms:
  - DeepSeek and ILMU ran at temperature 0;
  - the three new models ran at their default, because temperature is unsupported, rejected or ignored.
- Reasoning settings are the lowest each model allows. Those are not the same amounts of reasoning:
  - Claude and GPT reported 0 reasoning tokens;
  - Gemini reasoned about 290 tokens per call;
  - the reused DeepSeek baseline ran with thinking on.
- No legal-accuracy claim is made.

## Files
- `run_supplement.py`: the runner
- `model_configs.json`
- `results_raw.jsonl`: 240 rows, with raw usage
- `run.log`
- `run_status.json`
- `scores_supplement.py`
- `summarise.py`
- `summary.json`: includes the reused baselines
- `cost_breakdown.json`
- `failures.json`
- `aborted_attempt1_results_raw.jsonl`
- `aborted_attempt1.log`
