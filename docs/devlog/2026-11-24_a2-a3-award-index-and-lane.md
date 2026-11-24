# Devlog 2026-11-24: A2 award index and A3 award lane

Plan `docs/plans/2026-11-13-a2-a3-award-index-and-lane.md`; design `docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md`, Sections 5 and 6.

## 1. Summary

The 1,143 Industrial Court award paragraphs from A1 are now in the index, and the award lane is built. The lane is **switched off** in `config.yaml`. Statute retrieval is unchanged: all 231 gold v1 records (77 items x 3 modes) are identical before A2, after A2, after A3 with the lane off and after A3 with the lane on. No calibrated threshold was changed. Backend tests 524 -> 595, frontend 55, index smoke 9/9, retrieval smoke 12/12.

## 2. Decisions (author, 2026-11-24)

1. **Separate BM25 index for awards.** BM25 scores depend on statistics over the whole indexed set. Measured on 2026-11-13: one shared index moves the statute top 20 for 76 of 77 gold v1 questions. Same tokenizer, class and settings; separate files.
2. **Lane off until A4 is done and validated.** Prompt m4-v3 would show an award paragraph to the model like statute text, with no "this is one case" rule.
3. **Reuse the statute embeddings; embed only the new award chunks.**

Also kept from the plan:
- Lane only in hybrid_rerank mode.
- Award chunks after the statutes and their expansion, outside the 12-chunk cap, `rank` null.
- Region rule read from the corpus.
- `jurisdictions_found` counts statutes only.

## 3. What changed

### A2, index

| File | Change |
|---|---|
| `src/indexing/bm25.py` | Optional `doc_ids` saved with the index; `search(..., doc_ids=)` filters by document. An index saved before still loads (the filter then raises). |
| `src/indexing/store.py` | New column `doc_type` (`statute` / `award`), added to an existing table by `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`. `dense_search` is `doc_type="statute"` by default, so every existing caller stays statute-only. New `doc_ids` filter in SQL. New `stored_vectors()` for reuse. |
| `src/indexing/build.py` | Reads `chunks.jsonl` and `award_chunks.jsonl`. Index version = sha256 of both (the same hash as before when there are no awards). Statutes and awards embedded in separate calls. A stored vector reused when content and model are unchanged; `--reembed` turns reuse off. Statute BM25 and award BM25 saved apart. Manifest gains `statute_chunks`, `award_chunks`, `reused_vectors`, `embedded_vectors`. |
| `src/indexing/smoke.py` | Statute checks fail if an award appears; 2 award checks added (dense, BM25). |
| `config.yaml` | `indexing.award_bm25_dir`. |

**Why separate embedding calls:** bge-m3 groups its input by length into batches. A list mixing statutes and awards would change the statute batches, and fp16 results can then differ in the last digits. Reuse already makes this moot for the statutes; the separate calls keep a future `--reembed` close to the original as well.

### A3, award lane

| File | Change |
|---|---|
| `src/retrieval/schema.py` | `RetrievedChunk.doc_type` (default `statute`) and the award fields (`case_name`, `award_number`, `award_date`, `paragraph`, `venue`, `chairman`, `statutes_applied`); `added_because` gains `award`. `RetrievalResult` is unchanged. The API schema is unchanged (OpenAPI test passes). |
| `src/retrieval/pipeline.py` | `Retriever(..., awards=, award_bm25=)`. The statute dense search passes `doc_type="statute"` explicitly. `_awards()` = dense (award rows, allowed docs) + award BM25 -> RRF -> top `rerank_pool` -> reranker -> scores >= threshold -> first `max_awards`. It runs only when the lane is enabled, the mode is hybrid_rerank and the statute result is not an abstention. `award_documents_by_region()` implements the region rule. Awards are loaded only when the lane is enabled, so with it off nothing award-related is loaded and `/api/provisions` behaves as before. |
| `src/evaluation/retrieval_eval.py` | `ranked` / `final` hold statute chunks only; awards recorded apart in `awards`. `--config` runs from another config file (used for the lane-on run). |
| `src/retrieval/smoke.py` | The chunk cap check counts statutes only (awards sit outside the cap). |
| `scripts/compare_retrieval_runs.py` | New. Compares two `retrieval_eval` record files item by item (ranked, final, gate score, abstain reason, multi-jurisdiction flag); exit 1 on any difference. |
| `scripts/award_lane_probe.py` | New. Gold v1 questions with the lane on and no threshold. Records the best award paragraphs and scores, the share of questions with an award at candidate thresholds, region leaks and the extra time. |
| `config.yaml` | `retrieval.award_lane`: `enabled: false`, `top_k_dense: 20`, `top_k_sparse: 20`, `rerank_pool: 10`, `max_awards: 2`, `threshold: 0.2` (PROVISIONAL). |

**Region rule:**
- A statute's territory is the jurisdiction of its own chunks.
- An award is allowed in a region when every statute in its `statutes_applied` has a jurisdiction in that region's list. No region: all awards.
- A name that matches no statute stops the Retriever at start-up.
- On the real data: awards 1821 and 1942 apply the EA, so Peninsular and no-region only. The other 17, including the Sabah (1900) and Sarawak (1891) awards, are allowed everywhere.

**Checked with tests, no code change needed:**
- `Expander` works on statute chunks only.
- `Engine.provision` on an award chunk gives `section` null and `section_chunk_ids` = the chunk itself.
- Known gap for A4: `Provision` has no award fields (case name, award number, date, chairman, venue).

## 4. Tests (TDD; 71 new, backend 524 -> 595)

- **Regression (the author's request): the statute pipeline gives exactly today's result**, parametrised over 7 question shapes (regions, no region, superseded Sarawak text, dense / hybrid / hybrid_rerank, gate off):
  1. lane disabled, award chunks loaded -> result equal to a Retriever without awards;
  2. no `award_lane` setting at all -> equal;
  3. lane enabled -> statute chunks, scores, gate score and flags equal (only award chunks added).
  Plus: an award with the highest scores of all never enters the statute candidate list.
- **Lane:**
  - awards come after statutes and expansion, `rank` null, score kept;
  - at most `max_awards`; the threshold is inclusive; none above the threshold -> none added, still answered;
  - awards are outside the statute cap;
  - a failed gate means the lane never runs, and the lane cannot open the gate;
  - only in hybrid_rerank; the language gate stops it;
  - `jurisdictions_found` ignores awards.
- **Region rule:**
  - an EA-applying award is excluded for Sabah and Sarawak and allowed for Peninsular and no region;
  - a Sabah-statute award is shown only in Sabah;
  - an unknown statute name is an error.
- **Settings:** enabled without awards, or without a threshold, is an error.
- **Index:**
  - doc_type on rows; a default search never returns an award (DB test);
  - award-only search; `doc_ids` in SQL; `stored_vectors`; an old table gets the column;
  - award embedding in its own call; reuse; a changed chunk re-embedded; `--reembed`; no reuse after a model change;
  - the statute BM25 is the same with or without awards; skip when unchanged; old hash without awards.
- **Callers:** `retrieval_eval.run` keeps awards out of `ranked` / `final`; the compare script; schema and provision checks.

## 5. Results on the real system

**Baseline first.** Before any code change, `retrieval_eval` on index `459843bf28ba`: hybrid_rerank hit@5 0.926, MRR 0.793, recall 0.808 / 0.836, AUC 0.918, 5-fold 60% out-of-scope declined / 11% in-scope wrongly declined. Record by record identical to the 2026-10-16 run.

**A2 build:**

```
built index cdc071fb7d34: 3040 chunks (1897 statute, 1143 award), 1024-dim,
1897 vectors reused, 1143 embedded in 21.4s, 0 stale rows removed
```

- **Statute rows unchanged:** an md5 over chunk_id, vector, sparse weights, metadata and content of all 1,897 statute rows is the same before and after (`6351f439...`).
- **Statute BM25:** the files on disk differ, but searches give the same scores and order. bm25s numbers its vocabulary in a different order on each build; the set of words is equal, and so are the full ranked lists with scores for 81 queries (the 77 gold questions with their region filters, plus 4 keyword queries).
- **Smoke:** index 9/9 (7 statute + 2 award).

**Gold v1, item by item** (`scripts/compare_retrieval_runs.py` against `2026-11-24_retrieval_records_before-a2.jsonl`):

| Run | Records identical |
|---|---|
| after A2 (`..._after-a2`) | 231 / 231 |
| after A3, lane off (`..._after-a3-lane-off`) | 231 / 231 |
| after A3, lane on, threshold 0.2 (`..._after-a3-lane-on`) | 231 / 231 |

With the lane on (gate off, as `retrieval_eval` runs), 7 of 77 hybrid_rerank items get awards: 6 get 2 and 1 gets 1. Retrieval smoke 12/12.

**Award lane probe** (`2026-11-24_award_lane_probe.json`; gate on, so these are the questions that would be answered):

- **Region rule:** 56 of 77 pass the statute gate. No region leaks: no Sabah or Sarawak question got award 1821 or 1942.
- **Time:** the lane adds a median 234 ms, max 523 ms per question (second reranker pass over 10 paragraphs).
- **Share of answered questions whose best award reaches the threshold:**

| threshold | dismissal | termination | wages | leave | hours | other | out-of-scope passes |
|---|---|---|---|---|---|---|---|
| 0.05 | 4/5 | 5/6 | 3/8 | 1/14 | 0/3 | 3/11 | 0/7 |
| 0.1 | 3/5 | 5/6 | 3/8 | 1/14 | 0/3 | 1/11 | 0/7 |
| **0.2** | 3/5 | 2/6 | 1/8 | 0/14 | 0/3 | 0/11 | 0/7 |
| 0.5 | 2/5 | 2/6 | 0/8 | 0/14 | 0/3 | 0/11 | 0/7 |

**Provisional threshold 0.2, chosen by reading the paragraphs:**
- **At 0.2 and above (11 paragraphs, 7 questions), on point:**
  - JPPM-002: burden of proof in unfair dismissal (Award 1874 para 41).
  - JPPM-003: s.20 IRA remedies (1874 para 57, 148).
  - JTKSM-13: EA s.41A, pregnant employee (1942 para 115, 95).
  - RDT-007: dismissal for poor performance (1817 para 50).
  - RDT-006: punitive compensation for unpaid salary (1923 para 35).
  - SBH-041: frustration of contract and termination against the contract's notice clause.
- **Between 0.1 and 0.2, mostly facts or evidence from one case, not about the question:**
  - "10 days unused annual leave" for a leave-entitlement question;
  - a tardiness clause for a late-wages question;
  - a fixed-term contract for a licensing question;
  - "a notice period of two days" for a notice question.

This is the risk the plan named: a paragraph that restates the facts of one case can match the words of a question.

The value is **PROVISIONAL, never report**. Gold v1 was used only to look at score ranges, and A6 calibrates on gold v2.

## 6. Problems and fixes

- **Port 5432 taken:** another project's PostgreSQL container (`wastewise-postgres-1`) held the port, so `getright-db` could not start. I did not stop the other project's container. Instead `getright-db` ran from a Compose override in the session scratch folder that drops the host port. The `ml` container reaches the database by service name, so the host port is not needed. Nothing in the repo changed.
- **`stored_vectors`:** pgvector returns a `Vector` object, not a list (`TypeError` in the DB test); fixed with `to_list()`. Vectors go in and out as float32, so a reused vector is bit-identical.
- **Two of my own test mistakes:** a muddled assertion in the jurisdictions test, and a test award the fake store could not see. Both fixed in the tests; no code change.
- **Unlabelled duplicates:** `retrieval_eval` writes dated file names, so each run overwrote `2026-11-24_retrieval_*.jsonl/json`; every run was copied to a labelled name. `2026-11-24_retrieval_records.jsonl` and `2026-11-24_retrieval_report.json` are now byte copies of the `_after-a3-lane-off` files and can be removed by the author.

## 7. Flagged separately

The Sarawak "superseded" problem (whole sections marked superseded when A1754 changes only some subsections; s.84 all 11 chunks) has its own note: `docs/investigations/2026-11-24_sarawak-superseded-chunks.md`. Read-only look so far:
- 138 superseded chunks from 61 A1754 chunks;
- a rough heuristic finds about 50 possibly over-marked;
- likely cause: amending chunks such as `A1754_s24` that were not split at their instruction paragraphs, so they link to the whole section.

Not fixed; it changes `chunks.jsonl` and needs the author's decision.

## 8. Next

- **A4:**
  - prompt m4-v4 (award blocks labelled as one Industrial Court decision; "in one case the court held ...");
  - `Citation` and `Provision` award fields;
  - a check counting awards stated as general rules.
  - Then validate on the gold set with the lane on before `enabled: true`.
- **A5:** frontend award labels and source panel header.
- **A6:** gold v2, calibrate the statute threshold and the award threshold (5-fold), report the award lane separately.
- **For Dr Azam:**
  - separate award BM25 (why: the 76 of 77 measurement);
  - gold v1 identical after A2 / A3;
  - the provisional award threshold and how it was chosen;
  - the 234 ms median cost.

## 9. Later the same day: database port 5433, award lane switched on

Author's decisions (2026-11-24), replacing decision 2 in Section 2 for now:
- **Database host port 5432 -> 5433.** `docker-compose.yml` maps `127.0.0.1:${GETRIGHT_DB_PORT:-5433}:5432`, so GetRight and the other project's PostgreSQL run side by side and the scratch override is no longer needed. Only host tools use this port; the `ml` container still uses `db:5432`. The other project's container was left running.
- **Award lane ON** (`retrieval.award_lane.enabled: true`), to see real answers before A4. **Threshold kept at 0.2** (still PROVISIONAL, never report). The prompt is still m4-v3.

Checks with the lane on: backend tests 595/595, index smoke 9/9, retrieval smoke 12/12, API smoke 7/7. Statute results with the lane on were already shown identical on gold v1 (231/231, Section 5).

**Demo** (`python -m scripts.award_lane_demo`, report `data/eval/runs/2026-11-24_award_lane_demo_m4-v3.json`, renamed after A4 added the prompt version to the file name): 10 questions, the 6 gold v1 items whose best award scored >= 0.2 in the probe plus 4 of my own. Generator: DeepSeek (frontend development setting), so these answers are for looking at behaviour only and are never reported.

| Result | Count |
|---|---|
| Answered / abstained | 9 / 1 |
| Award paragraphs in context | 9 of 10 |
| Answer cites an award | 6 of 10 |
| Region leaks (EA award for Sabah / Sarawak) | 0 |
| Invalid markers | 0 |

What it shows:
- **Region rule works on real data.** The Sarawak poor-performance question got awards 1895 and 1817 (IRA cases), never 1821 or 1942. The Peninsular pregnancy question (JTKSM-13) got award 1942 (EA s.41A), which is right there.
- **The A4 risk is real.** Without an award rule in the prompt, the model states award reasoning as general law: "The employer bears the onus ..." (Sarawak question, from Award 1895 para 36), "the employer bears the burden of proving ..." (JPPM-002, Award 1874 para 40), and "Malaysia-wide rules" (the award chunks carry `jurisdiction: "Malaysia"`). Once (RDT-007) it wrote "The award source says ...", but that came from the wording, not a rule.
- **Noise at 0.2 on simple questions.** "How many days of annual leave do I get?" got Award 1900 para 67 (0.251). The model left it out (rule 2), but it shows 0.2 is low for short questions. A6 calibrates this.
- **Award-only topics still abstain.** "Is that constructive dismissal?" was declined by the statute gate, so the lane never ran: the lane comes after the gate by design. Constructive dismissal is case law, so this needs a decision for A5 / A6 (and Dr Azam).
- Awards in context but not cited: RDT-006, SBH-041, the annual leave question.
- Award citations show "Award No. N of 2025, para P" with no case name yet. `Citation` and `Provision` award fields are A4.
