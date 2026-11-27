# Devlog 2026-11-27: code simplification audit and cleanup R1 to R5

The author asked for a read-only simplification audit of the whole repository, then a
cleanup in small milestones. Goal: code the author can explain and defend, with the
lowest cognitive load, and no change to algorithms, behaviour, the API contract or
calibrated thresholds. Branch `cleanup-r1-r5` (from `m6-frontend` at `4bc00c2`), one
commit per milestone.

## 1. Audit result

No bugs found on the main paths (language gate, ranking, gate, expansion, award lane,
prompt, marker resolution, API errors, frontend fetch and history). The core
(`src/retrieval`, `src/generation`, `src/api`) was already small. The accidental
complexity was at the edges: config keys no code reads, outdated docs, experiment code
inside `src/`, unused frontend packages, small duplicates.

Kept as genuine domain complexity: the ingestion parsers, the three chunk-dict builders
(merging them would change JSON key order, so the bytes of `chunks.jsonl`, so the index
version), the two `join_lines` (different rules for statutes and awards), the separate
award BM25, the expansion rules, the word-share language gate, the LLM retry and
`SessionExpired` handling (HPC stays a config switch away), the `CatchAll` middleware,
the three retrieval modes, and `POST /api/ask/stream` (in the API contract).

Author's decisions: option B for experiment code (stay in place, documented); skip
finding 9 (old-index compatibility code stays); skip finding 15 (no config helper);
R6 (award lane reuses the query vector) later as a performance task with award
equivalence and latency measurements; R7 (amendment linking readability) not now.

## 2. Baseline (before any change)

- Backend 641 tests pass; frontend 61 tests pass, typecheck clean, lint 4 warnings
  (all shadcn files; the audit said 3 because the output was cut off).
- Retrieval eval, gold v1, index `f31a260399bd`: saved as
  `data/eval/runs/2026-11-27_retrieval_records_baseline-pre-cleanup.jsonl` and
  `..._report_baseline-pre-cleanup.json`, byte-identical to the committed
  `2026-11-27_retrieval_records.jsonl`. hybrid_rerank hit@5 0.926, MRR 0.793,
  recall_final 0.836, AUC 0.918, 5-fold 60% out of scope declined / 11% in scope
  wrongly declined.

## 3. Milestones

| | Commit | What changed | Checks |
|---|---|---|---|
| R1 | `c65b90c` | README top rewritten (scaffold text out; pipeline, layout, corpus as now). Award lane and prompt described as they run (lane on, m4-v4). Generator comments no longer assume vLLM / OOD. `requirements.txt` header. Comments only. | 641 pass |
| R2 | `7c438af` | Removed `ingestion.sections_path`, `ingestion.normalise_section_case`, `retrieval.follow_amendment_links`, `retrieval.prefer_in_force_wording`, `evaluation.metrics` (no code read them; setting one to false changed nothing). `database.port` 5432 -> 5433 (host port; the container still uses `DB_PORT=5432`). Parsed config differs only in these keys. | 641 pass; 231/231 records identical incl. awards |
| R3 | `a8fd90d` | `scripts/README.md` (tools, frozen experiments with their devlog and outcome, audit samplers). `src/evaluation/gate_rules.py` and `rewrite.py` marked EXPERIMENT ONLY at the top; nothing moved. | 641 pass |
| R4 | `e3aacf0` | Uninstalled `@tanstack/react-query`, `react-router`, `react-markdown`, `remark-gfm` (scaffold, never imported; lockfile -98 packages, no version changed). `client.ts`: one `fetchJson` helper. `history.ts` reuses `REGIONS`. `use-mobile.ts` returns `useMediaQuery`. | vitest 61/61, typecheck, build, lint 3 warnings |
| R5 | `5666c6b` | `src/chunk_text.py` `labelled_text()`: the one text BM25 indexes and the reranker reads (`bm25.index_text`, `rerank.passage` kept as names). `Provision.doc_type` uses `DocType`. `build.py` counts reused vectors once. | 642 pass (+1 test); output equal to both old functions on all 3,040 chunks; 231/231 identical incl. awards; index smoke 9/9 |

Bundle size did not change in R4: the removed packages were never imported, so the
build never included them. The gain is a smaller dependency list and install.

## 4. Left for the author

Files to delete by hand (purpose checked, no longer needed):

- `scripts/_tmp_flags.py` (untracked): one-off rescoring of `award_rule_sentences` in the
  two `2026-11-24_award_lane_demo_*.json` files. Its result is committed (both files carry
  `award_rule_sentences_note`). Running it again rewrites those files.
- `scripts/answer_check.py`: printed three answers through the pipeline (2026-11-12).
  Nothing references it; the frontend, `ask.py` and `award_lane_demo.py` do the same.
- `frontend/src/components/ui/scroll-area.tsx`: shadcn component, never imported.
- Empty scaffold placeholders: `notebooks/.gitkeep`, `tests/integration/__init__.py`,
  `scripts/.gitkeep`, `frontend/.gitkeep`.

Untracked and not touched: `data/eval/runs/2026-11-24_retrieval_records.jsonl` and
`2026-11-24_retrieval_report.json`.

Next: R6 (award lane query vector reuse: award equivalence check plus before / after
latency), R7 later.
