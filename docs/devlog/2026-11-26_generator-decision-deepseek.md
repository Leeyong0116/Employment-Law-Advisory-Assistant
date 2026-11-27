# Devlog 2026-11-26: DeepSeek is the generator for the remaining work

## Decision (author, 2026-11-26)

The generator for all remaining work and the final presentation is the **DeepSeek hosted API** (`deepseek-flash`, OpenAI-compatible, Bearer key). It was first used on 2026-11-06 for frontend development. Qwen3-14B AWQ on the Sunway HPC stays a config switch away (`config.yaml` `generation` comment), but it is no longer the working setup.

Nothing in the code changes: the generator was always called through one interface (`src/generation/llm.py`). Updated: CLAUDE.md (architecture step 8, tech stack, status) and the `generation` comment in `config.yaml`.

## Consequences

1. **Results must come from DeepSeek runs.**
   - The reported M4 gold v1 run (m4-v2, 49 answered / 21 gate abstained / 7 model refused) is Qwen3-14B. It stays as the earlier baseline, labelled by generator, and is never mixed into DeepSeek tables.
   - Next: a gold v1 answer run on DeepSeek with prompt m4-v4 (`python -m src.generation.run`), then A6 (gold v2) on DeepSeek.
   - Qwen vs DeepSeek on identical retrieval is a fair comparison if both are kept, and matches the evaluation plan line "generators compared on identical retrieval".
2. **Reproducibility.** Temperature 0 and seed 0 are still sent, but a hosted model can change or be updated server-side, and the seed may not be honoured. Record the model name (`GeneratorInfo.model`) and the run date with every run, and say this in the report.
3. **Privacy.** Questions and the retrieved context (statute text and award paragraphs with party names as published) are sent to an external API. The report must say so; no accounts or server-side history change.
4. **RAGAS judge.** Should not be DeepSeek itself (a model judging its own answers). The author chooses the judge model.
5. **Presentation day.** The live demo needs network access and a valid `DEEPSEEK_API_KEY`. The saved demo responses (`frontend/src/test/fixtures/demo/`, `answer_award_m4v4.json`) are a fallback.
6. **Decision authority (author, 2026-11-26):** the author decides the remaining work and its finalisation; no supervisor approval is needed (CLAUDE.md, Scope discipline). Open items once marked "needs Dr Azam" are the author's decisions now.

## Gold v1 answer run on DeepSeek, prompt m4-v4 (2026-11-26)

Commands:
```
docker compose run --rm ml python -m src.retrieval.run data/eval/gold_set.jsonl data/eval/runs/2026-11-26_retrieval.jsonl
docker compose run --rm ml python -m src.generation.run data/eval/runs/2026-11-26_retrieval.jsonl data/eval/runs/2026-11-26_answers_deepseek_m4-v4.jsonl
docker compose run --rm ml python -m scripts.answer_run_summary data/eval/runs/2026-10-21_answers.jsonl data/eval/runs/2026-11-26_answers_deepseek_m4-v4.jsonl
```
Retrieval: index `cdc071fb7d34`, hybrid_rerank, gate on, award lane on (threshold 0.2 PROVISIONAL). Statute retrieval is identical to the Qwen run's (gold v1 231/231, devlog 2026-11-24); the DeepSeek run also has award paragraphs. The first generation attempt stopped at 10/77 when a turn was interrupted; rerunning the same command finished the other 67 (resume works).

New script `scripts/answer_run_summary.py` (4 tests) does the automatic levels:
- scope outcomes;
- checks: answers with invalid markers, non-current law, section names in the prose, awards stated as rules;
- region leaks, including awards that apply the EA for Sabah / Sarawak;
- whether an answered in-scope item cites an expected provision.

It ends with a "read first" list. Content correctness still needs reading (traceability, not verification).

| | Qwen3-14B m4-v2 (2026-10-21) | DeepSeek m4-v4 (2026-11-26) |
|---|---|---|
| In scope answered | 46/54 | 43/54 |
| Out of scope not answered | 18/20 | 18/20 |
| Answered in scope citing an expected provision | 41/46 | 42/43 |
| Section names in the prose | 9 | 1 |
| Non-current law cited | 4 | 4 |
| Region leaks / invalid markers / answered without citation | 0 / 0 / 0 | 0 / 0 / 0 |

Status changes:
- Qwen answered, DeepSeek replied insufficient context: JTKSM-16, JTKSM-68, RDT-006.
- Out of scope: DeepSeek answers JPPM-013 (Qwen declined) and declines SWK-092 (Qwen answered).

The prompt version differs as well as the generator, so this is not a pure generator comparison.

The three new declines:
- **JTKSM-16** (paternity leave after a miscarriage at 22 weeks). Retrieval found EA s.60FA but not `EA1955_s2_1_def_confinement` (22 weeks): expansion skips s.2 definitions by design. DeepSeek's refusal is right; Qwen answered without the definition. A pipeline gap; fix planned (`docs/plans/2026-11-27-s2-definition-expansion.md`).
- **JTKSM-68** (job applicant and discrimination). s.69F(1) retrieved; the reference answer needs an inference (protection only for people already employed). Gold-item question, already in the open items.
- **RDT-006** (quit after 3 months unpaid). EA s.15(1) and s.13(2) not retrieved (long scenario question). DeepSeek **answered** this item in the 2026-11-24 demo from the same context and prompt, so DeepSeek is not fully repeatable at temperature 0 / seed 0. A repeat run measures this (2026-11-27).

Read by eye next (author): JTKSM-16, JTKSM-68, RDT-006, JPPM-013, SWK-069, JTKSM-10, SBH-027, SWK-184, JPPM-008.
