# GetRight: Malaysian employment law answers with citations

Final Year Project: "AI-Powered Employment Rights Advisory Chatbot Using
Retrieval-Augmented Generation (RAG)". GetRight answers English questions about
Malaysian employment law from the statutory text it holds, and cites the exact
provision (Act, section, subsection) for every statement. Citations are copied
from chunk metadata, never written by the model. A citation shows where a
statement came from (traceability); it does not prove the provision legally
supports it. `CLAUDE.md` holds the full project context and decisions.

## How a question is answered

```
question + region
  -> language gate (English only)
  -> dense search (bge-m3, PostgreSQL + pgvector) + BM25 keyword search,
     both filtered to the region's jurisdictions
  -> reciprocal rank fusion -> reranker (bge-reranker-large)
  -> abstention gate: below the calibrated reranker threshold, no answer
  -> expansion: amendment links, same-section definitions
  -> award lane: at most 2 Industrial Court award paragraphs, after the statutes
  -> prompt (numbered sources + fixed rules) -> generator (DeepSeek API)
  -> markers [n] resolved to citations from chunk metadata
```

The sequence is fixed (no agent decides what to do next), so the same
question always retrieves the same chunks.

## Layout

```
config/config.yaml   document registry, model names, index paths, thresholds
data/
  raw/               source PDFs (statutes, regulations, Industrial Court awards), read-only
  processed/         chunks.jsonl and award_chunks.jsonl (output of src/ingestion)
  eval/              gold set, audit samples, evaluation runs (runs/)
src/                 the system
  ingestion/         PDF text, section parser, schedules, amendment links, awards, validation
  indexing/          bge-m3 embeddings, PostgreSQL store, BM25 indexes, index build
  retrieval/         the pipeline above, up to the abstention gate and expansion
  generation/        prompt, generator call, citations from markers
  evaluation/        retrieval evaluation and threshold calibration (plus two
                     experiment-only modules, marked in their docstrings)
  api/               FastAPI over the retriever and the answerer
frontend/            React + TypeScript app over the API
tests/unit/          backend tests
scripts/             hand tools, frozen experiments, audit samplers (see scripts/README.md)
docs/                plans, devlogs, specs, investigations
```

## Corpus

Seven statute PDFs and 19 English Industrial Court awards are indexed. The statutes:
Employment Act 1955 with two of its regulations (Peninsular Malaysia and
Labuan), the Industrial Relations Act 1967 (whole of Malaysia), the Labour
Ordinance of Sabah, and the Labour Ordinance of Sarawak with its 2025 amending
Act. The Sarawak Ordinance and its amending Act are held as separate documents
rather than merged into a consolidated text. `config/config.yaml` declares the
registry (jurisdiction, currency date, in-force status, amendment links); the
filenames themselves are inconsistent and are never parsed for meaning. The
PDFs are committed, so a fresh clone has the full corpus and the `corpus`
tests run without extra setup.

## Setup

Python 3.12 specifically — 3.13/3.14 have no stable wheels yet for the
indexing stack.

Development runs on Linux (WSL 2) with Docker and an NVIDIA GPU. All Python
runs inside the `ml` container, so no local venv is needed:

```bash
cp .env.example .env                                        # then fill it in
docker compose up -d                                        # PostgreSQL + pgvector
docker compose --profile ml build ml                        # ML image, once
docker compose run --rm ml python -m pytest
```

## Ingestion

```bash
docker compose run --rm ml python -m src.ingestion.pipeline
```

Reads the five PDFs and writes to `data/processed/`:

- `chunks.jsonl`: one citation-ready chunk per line (schema in
  `docs/chunk_schema.md`)
- `toc_inventory.jsonl`: every section each ARRANGEMENT OF SECTIONS lists
- `ingestion_report.json`: counts, inferred titles, and validation problems

It exits with status 1 if any listed section has no chunk, or if editorial
text, missing citation fields or broken amendment links are found.

## Indexing

Set `POSTGRES_PASSWORD` in `.env` to any random string.

```bash
docker compose run --rm ml python -m src.indexing.build     # embed + index
docker compose run --rm ml python -m src.indexing.smoke     # sanity checks
```

The ML code (bge-m3, BM25) runs in the `ml` container. This started on
Windows, where Smart App Control blocked native DLLs in a venv; on Linux the
container is kept so local and HPC runs (Apptainer) share one environment.
`build` skips work when `chunks.jsonl` and `award_chunks.jsonl` have not
changed; `--force` rebuilds; `--reembed` also embeds every chunk again.

Industrial Court awards (milestone A2, 2026-11-24) share the PostgreSQL table
with the statutes (column `doc_type`: `statute` / `award`; every search is
statute-only unless it asks for awards) and get their own BM25 index in
`data/processed/index/bm25_awards`. A shared BM25 would change word statistics
and move statute retrieval. A stored vector is reused when a chunk's content
and the embedding model are unchanged, so adding awards embedded only the
1,143 award chunks and left the 1,897 statute vectors as they were. Smoke:
9 checks (7 statute, 2 award).

The award retrieval lane (A3) is in `src/retrieval/pipeline.py` and is **on**
(`retrieval.award_lane.enabled: true`, author's decision 2026-11-24); prompt
m4-v4 (A4) presents an award as a decision on one case. Its threshold (0.2) is
provisional until the gold v2 evaluation (A6). Regression check for any change near retrieval:
`python -m src.evaluation.retrieval_eval`, then
`python -m scripts.compare_retrieval_runs <before_records> <after_records>`
(every gold item, all three modes). Award scores on the gold questions:
`python -m scripts.award_lane_probe`.
Award answers end to end (lane on, configured generator; `--fixtures` refreshes the A5 frontend fixtures):
`python -m scripts.award_lane_demo`.

## Frontend

The web app lives in `frontend/` (Vite, React 19, TypeScript, Tailwind 4,
shadcn/ui). It runs on the host with Node 24, not in the `ml` container. Plans:
`docs/plans/2026-11-01-m6-frontend.md` (with the 2026-11-04 and 2026-11-11
amendments) and `docs/plans/2026-11-12-answer-structure-and-source-panel.md`.

```bash
# terminal 1: the API (GPU; the generator is set in config.yaml `generation`)
docker compose run --rm -p 127.0.0.1:8000:8000 ml uvicorn src.api.app:build --factory --host 0.0.0.0 --port 8000 --workers 1

# terminal 2: the app on http://localhost:5173 (Vite proxies /api to port 8000)
cd frontend
npm ci
npm run dev
```

Wait for `Uvicorn running` (about 25 s, the models load at start) before asking.
After a backend change, stop the API with Ctrl+C, wait for the prompt, then start it again.

What the app does:

- History sidebar (this browser only, at most 50 questions), question box at the bottom,
  required "Where do you work?" region, light / dark button, disclaimer under the box.
- One question per history entry: the API answers each question on its own.
- Answer: direct answer, sections and bullets (prompt `m4-v4`), numbered chips after
  each statement, a "What the sources cannot tell you" callout, notes, and Sources.
  Abstention and "no answer from the statutes held" are shown as information.
- Source panel: beside the answer on screens at least 1024 px wide, a full-width
  sheet below that. Shows the provision text, status warnings (deleted, amended,
  not yet in force), the official source link and the traceability note; previous /
  next step through the sources; the cited sentence is highlighted in the answer.

Checks: `npm test -- --run`, `npm run typecheck`, `npm run lint`, `npm run build`.
Tests run on saved real API responses (`frontend/src/test/fixtures/`, MSW for HTTP).
After a schema change in `src/api/`: `docker compose run --rm ml python -m scripts.dump_openapi`,
then `cd frontend && npm run gen:types` (a backend test fails while the copy is stale).

Final run of the demo questions (8, one per display state and region; saves the
responses for the frontend tests and checks region, markers and source links):
`docker compose run --rm ml python -m scripts.frontend_demo_run`.

## Recovery

Only the Docker volumes hold state: `<project>_getright-pgdata` (the index)
and `<project>_getright-hf-cache` (model weights), where `<project>` is
`COMPOSE_PROJECT_NAME` in `.env`. If the index is lost:

1. `data/processed/chunks.jsonl` and `award_chunks.jsonl` are tracked in git.
   The index version is the first 12 hex digits of a sha256 over
   `chunks.jsonl`, then `\0award_chunks.jsonl\0`, then `award_chunks.jsonl`
   (`src/indexing/build.py`, `index_version`).
2. `docker compose run --rm ml python -m src.indexing.build --force`
3. `docker compose run --rm ml python -m src.indexing.smoke`

Re-running ingestion is only needed when the PDFs or the parser change; it
produces a new index version, and gold chunk ids must then be rechecked.

`requirements.txt` pins every Python dependency (torch comes from the
Dockerfile). Copy `.env.example` to `.env` for the database password and the
generator settings; `.env` is gitignored.
