# Handover for a fresh session (2026-12-02)

Read this first, then `CLAUDE.md` (rules and current status). Details: `docs/system-guide.md` (how everything works, every number, Section 9 = limits for the report) and the latest devlog `docs/devlog/2026-12-02_final-abstention-and-freeze.md`.

## 1. Where things stand

- **The system is built and frozen.** No architectural changes unless the evaluation finds a material defect (author, 2026-12-02). Do not add modules, retry loops, gate variants or reranker swaps.
- **Branch:** `main` at `5369367`. The `query-understanding` branch is fully merged.
- **Freeze tags (keep both):**
  - `rag-freeze-2026-12-02` (`89f4272`): the final retrieval architecture;
  - `rag-freeze-2026-11-30` (`d4b8b0f`): the earlier baseline.
- **Post-freeze change:** `5369367` is the only change after the freeze. It is a defect fix in query understanding: a meaning picked from a clarification now carries over into follow-ups.
- **Tests:** backend 700, frontend 77.
- **Smokes:** index 9/9, retrieval 16/16. The API smoke gives 6/7; the stream check compares the citations of two separate DeepSeek calls, which can differ (a known flake).

## 2. The frozen configuration (`config/config.yaml`)

| Part | Setting |
|---|---|
| Index | `043b2e106d76`: 2,055 statute and 1,143 Industrial Court award chunks; 10 instruments (`CLAUDE.md` corpus table) |
| Retrieval | `hybrid_rerank`: bge-m3 dense + BM25, RRF, bge-reranker-large, top 5, expansion (amendments, definitions; cap 12) |
| Abstention | statute gate **0.01** (final, 2026-12-05, replacing the calibrated 0.0325; system guide Section 6.5) (no generation below it); the model's own INSUFFICIENT_CONTEXT check after it |
| Award lane | threshold 0.2, at most 2 paragraphs, after the statute gate (PROVISIONAL: never report this threshold) |
| Query understanding | `api.query_understanding: true`: every English question goes through the resolver (`src/generation/condense.py`) with thinking off. KEEP / REWRITE / CLARIFY / UNCLEAR. There is no recovery retry. |
| Generation | DeepSeek `deepseek-flash`, thinking on, prompt **`m4-v6-layout`** (deployed 2026-12-02 by the author's explicit decision, overriding the pre-registered rule: `data/eval/runs/2026-12-02_prompt_final_decision.md`); citations from chunk metadata only |
| Language | English only; Malay is declined by the language gate |

## 3. Evaluation baselines already recorded (`data/eval/runs/`)

- **Retrieval, gold v2** (`data/eval/gold_set_v2.jsonl`, 60 in scope / 14 out of scope, 77 items):
  - hit@5 0.900, MRR 0.766, AUC 0.949;
  - 5-fold: 71% out of scope declined, 10% in scope wrongly declined.
- **Final query-understanding check** (`2026-12-02_qu_retrieval_report.json`):
  - gold v2: hit@5 0.900, 7/60 in scope wrongly declined, 3/14 out of scope pass the gate;
  - noisy v1 (`noisy_set_v1.jsonl`, 30 / 10, synthetic): hit@5 0.933, 1/30 wrongly declined, 3/10 pass the gate (all refused by the model).
- **Regression cases:**
  - single-turn 11/11 (`2026-12-02_qu_regression.json`);
  - multi-turn 15/15 (`2026-12-02_qu_follow_up_regression.json`);
  - run with `python -m scripts.query_understanding_eval regression|follow_up_regression`.
- **Answers, gold v2:**
  - the latest full run is m4-v5 with thinking on (`2026-12-01_answers_deepseek_m4-v5_gold-v2_think-on.jsonl`);
  - the recorded baseline is m4-v4 (`2026-11-30_answers_deepseek_m4-v4_gold-v2*`): 49/60 answered, 13/14 out of scope not answered.
  - Gold v2 answer runs on the frozen front end (saved contexts `2026-12-02_prompt_gold-v2_contexts.jsonl`): m4-v6 ×2 and m4-v8.2-2shot ×2 (`..._gold-v2_final_report.md`). The deployed m4-v6-layout final run comes next (the final evaluation).

## 4. Next phase (author's order)

1. **Final answer run on gold v2** with the frozen configuration. Record the generator, prompt version and thinking setting in the run file.
   - DeepSeek is not deterministic: status agrees 76/77 between runs, cited sets 33/45.
   - Run twice, or report with that caveat.
2. **RAGAS** (`ragas==0.4.3` is already installed in the `ml` image).
   - ID-based context precision and recall need no judge. Faithfulness and answer relevancy need a judge model that is **not DeepSeek**; the author has not chosen it yet, so ask.
   - Use the same judge and prompts for every configuration compared.
   - Report the metrics separately. Abstention is reported as % out of scope declined and % in scope wrongly declined.
3. **Manual legal answer review:** a sample checked by reading, against the reference answers and the cited provision text.
   - Faithfulness is not legal correctness (core contribution 2); say so in the report.
   - Known example: the EA s.24(8) 50% deduction limit can be stated without its s.24(9) exceptions when s.24(9) is not retrieved.
4. **Usability testing:** with real users and the live app (no personal data stored; history stays in the browser).
5. **Demo preparation.**
   - `docker-compose.yml` reserves an NVIDIA GPU for the `ml` service. A laptop without one needs a CPU-only override file; the code itself falls back to CPU.
   - CPU speed is not measured.
   - Answers take 10 to 30 s with thinking on.
6. **Report:** use the limits in `docs/system-guide.md` Section 9 and the devlogs.

## 5. Limitations to carry into the report (full list: system guide Section 9)

- **Long multi-issue scenario questions:** at 0.0325, 7/60 gold v2 were declined. The 2026-12-01 coarse gate (0.00157) was not adopted (`docs/investigations/2026-12-01_gate-and-reranker.md`). The final gate 0.01 (2026-12-05) answers 54/60 in scope, but gives one known wrong answer, GH-IS-09 (EA s.20 not retrieved; system guide Section 9).
- **Near-domain out-of-scope questions** (EPF, how to complain, a Minister's decision) pass the gate. Only the model's refusal stops them.
- **The resolver's rewrite wording varies between runs,** so items near the threshold can flip. Every answer records `interpreted_as`.
- **Clarification fires only when the resolver notices the ambiguity:** 0/117 on the test sets, 1 development case. A chosen meaning carries over only when the browser sends the clarify turn's options; conversations saved before 2026-12-02 do not have them.
- **The number check is literal** ("x1.5", "10:00 p.m."), so some rewrites are rejected.
- **A qualifying sibling subsection can be missed:** expansion adds amendments and definitions, not neighbouring subsections.
- **Corpus currency:** Sarawak principal text to 2006 plus A1754; P.U. (A) 92/11 unknown; no Sabah / Sarawak overtime or termination regulations.
- **Questions and context go to DeepSeek** (an external API). The API never logs question or answer text.
- **The samples are small;** the noisy set is synthetic; correctness so far was judged by Claude, not a lawyer.

## 6. Waiting for the author

- the RAGAS judge model;
- `docs/plans/2026-11-27-s2-definition-expansion.md` (JTKSM-16), and the gold v1 re-run after it;
- the 4 decisions in `docs/plans/2026-11-27-gold-set-v2.md`;
- R6 (award lane reuses the query vector);
- 15 gold v1 reference answers rewritten by Claude, to be read;
- files to delete (never delete them yourself): the list at the end of `CLAUDE.md`, plus the untracked `data/raw/...:Zone.Identifier` files.

## 7. Working rules (from `CLAUDE.md`, the ones that bite)

- **Running things:**
  - all Python runs in the container: `docker compose run --rm ml python -m <module>`;
  - the API: `docker compose run --rm -p 127.0.0.1:8000:8000 ml uvicorn src.api.app:build --factory --host 0.0.0.0 --port 8000 --workers 1`;
  - the frontend: `cd frontend && npm run dev` (port 5173).
- **The GPU has 8 GB and is shared.** Stop the API before running a script that loads the models (`Engine.from_config()`, smokes), then restart it.
- **Files:**
  - files the container writes are root-owned: `docker compose run --rm ml chown 1000:1000 <file>`;
  - the database is on host port 5433;
  - committed `data/processed/` files are CRLF.
- **Evaluation discipline:**
  - never overwrite an earlier run file; date new ones;
  - do not tune against a test set; fix criteria before running.
- **The author's preferences:**
  - the author decides; bring a recommendation;
  - plan first, then TDD;
  - plain, concise wording, no em dashes;
  - write the session devlog;
  - never add Claude attribution to commits;
  - never delete files;
  - the author builds the frontend unless they ask otherwise.
