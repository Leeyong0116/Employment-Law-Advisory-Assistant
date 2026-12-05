# GetRight system guide: every stage, every number, how to run and change it

Written 2026-11-27 for the author: to understand the whole system, defend each decision in the viva, and change it safely later. It describes the code on branch `cleanup-r1-r5` (index `043b2e106d76` since the minimum wages corpus of 2026-11-30, prompt `m4-v4`, generator DeepSeek `deepseek-flash`).

Where a number comes from a measurement, the devlog or plan that holds the evidence is named. If a number in this guide and in a devlog disagree, the devlog of the later date wins; update this guide.

Contents
1. The whole system on one page
2. Running it
3. Offline: from PDF to index (ingestion, awards, embedding, storage, BM25)
4. Online: from question to answer (language gate, dense, BM25, RRF, reranker, gate, expansion, award lane, prompt, generator, citations, API, frontend)
5. Every setting and threshold, and where it came from
6. Evaluation: gold set, hit@k, MRR, recall, precision, AUC, calibration, 5-fold, answer checks
7. Tests: what each kind proves
8. How to change things safely (recipes)
9. Known limits
10. Where each decision is recorded

---

## 1. The whole system on one page

```
OFFLINE (run once, or when a source or the parser changes)

  official PDFs ──► src/ingestion/pipeline.py ──► data/processed/chunks.jsonl        (2,055 statute chunks)
  award PDFs    ──► src/ingestion/awards.py   ──► data/processed/award_chunks.jsonl  (1,143 award paragraphs)
                         │
                         ▼
               src/indexing/build.py
                 ├─ bge-m3 embeds `content` ──► PostgreSQL + pgvector (one row per chunk: text, metadata, vector)
                 ├─ BM25 over citation + title + content (statutes)  ──► data/processed/index/bm25/
                 ├─ BM25 (awards, separate)                           ──► data/processed/index/bm25_awards/
                 └─ manifest.json (index_version = hash of the two .jsonl files)

ONLINE (every question; src/retrieval/pipeline.py, then src/generation/answer.py)

  question + region
     │
     ├─ 1 language gate ............ not English? -> "English only" notice, stop
     ├─ 2 dense search (bge-m3, top 20, region filter in SQL)
     ├─ 3 BM25 search (top 20, region filter)
     ├─ 4 RRF fusion (c = 60) -> top 20 candidates
     ├─ 5 reranker (bge-reranker-large) -> top 5
     ├─ 6 abstention gate .......... top reranker score < 0.01? -> "No matching provision found", stop, NO LLM call
     ├─ 7 expansion (amendments, same-section definitions; total cap 12)
     ├─ 8 award lane (up to 2 Industrial Court paragraphs scoring >= 0.2, region rule)
     ├─ 9 prompt m4-v4: numbered blocks [1]..[n] with metadata headers + 9 rules
     ├─ 10 generator (DeepSeek, temperature 0): answer text with [n] markers
     └─ 11 citations: each [n] -> block n's metadata (never the model's text) -> GeneratedAnswer (answer and citations as separate fields)

  FastAPI (src/api/)  ──►  React frontend (frontend/)
```

The four core contributions (CLAUDE.md) and where they live in code:

| Contribution | Where it is enforced |
|---|---|
| Citation traceability: citations come from metadata | `src/generation/prompt.py` (headers from metadata), `src/generation/citations.py` (`[n]` -> `Citation.from_chunk`) |
| Traceability, not verification | Comments in `pipeline.py`, `citations.py`, `rerank.py`; the frontend note "GetRight does not check that it legally supports the statement" |
| Abstention gate | `Retriever.retrieve` step 6; `Engine.answer` makes no model call for an abstention |
| Jurisdiction awareness | Region filter in SQL and BM25; expansion `allowed`; award region rule; prompt rule 8; `answer_run_summary.py` region-leak check |

Why a fixed pipeline and not an agent: the same question must give the same chunks every time, so a citation can be traced and two configurations can be compared fairly (CLAUDE.md "Not allowed"). Retrieval is fully deterministic; every sort breaks ties by `chunk_id`. The generator is not (Section 6.8).

---

## 2. Running it

Everything Python runs in the `ml` Docker container (same image on this PC and the HPC). Commands are run from the repo root.

```bash
docker compose up -d                                              # PostgreSQL + pgvector, host port 5433

# offline (only when sources or parsers change)
docker compose run --rm ml python -m src.ingestion.pipeline       # statutes -> chunks.jsonl (exit 1 if validation fails)
docker compose run --rm ml python -m src.ingestion.awards         # awards -> award_chunks.jsonl
docker compose run --rm ml python -m src.indexing.build           # embed + store + BM25 (skips if nothing changed)
docker compose run --rm ml python -m src.indexing.smoke           # 9 checks on the index

# the app
docker compose run --rm -p 127.0.0.1:8000:8000 ml uvicorn src.api.app:build --factory --host 0.0.0.0 --port 8000 --workers 1
cd frontend && npm ci && npm run dev                              # http://localhost:5173

# evaluation
docker compose run --rm ml python -m src.evaluation.retrieval_eval                    # hit@5, MRR, AUC, 5-fold (no LLM)
docker compose run --rm ml python -m src.retrieval.run data/eval/gold_set.jsonl data/eval/runs/<date>_retrieval.jsonl
docker compose run --rm ml python -m src.generation.run data/eval/runs/<date>_retrieval.jsonl data/eval/runs/<date>_answers_<generator>_<prompt>.jsonl
docker compose run --rm ml python -m scripts.answer_run_summary <answers.jsonl> [<other answers.jsonl>]

# tests
docker compose run --rm ml python -m pytest                      # backend unit tests
cd frontend && npm test -- --run && npm run typecheck && npm run lint
docker compose run --rm ml python -m src.retrieval.smoke         # 12 live retrieval checks
docker compose run --rm ml python -m src.api.smoke               # 7 live API checks (calls the generator)
```

Secrets live in `.env` (never committed): `POSTGRES_PASSWORD`, `DEEPSEEK_BASE_URL`, `DEEPSEEK_API_KEY`. `.env.example` lists them.

Hardware rule: bge-m3 and the reranker share the 8 GB GPU (about 2.5 GB). The generator is never loaded locally; it is called over HTTP.

---

## 3. Offline: from PDF to index

### 3.1 Ingestion of statutes (`src/ingestion/`)

**What it does.** Turns each official PDF in the registry (`config.yaml` `corpus.documents`) into chunks, one per legal rule, with the metadata needed to cite it.

| Module | Job | Key decisions |
|---|---|---|
| `extract.py` | PDF to clean per-page text with the **printed** page number | PyMuPDF. Headers and footers are found by **position**, not by how often they repeat: Sabah has 142 identical "deleted section" lines that a frequency rule would wrongly strip. Footnotes (IRA not-yet-in-force notes) go to `in_force_notes`, never into `content`. Letter-spaced lines are rebuilt from x-coordinates. Sarawak's three-line header needs a wider page-number window. |
| `toc.py` | Reads the ARRANGEMENT OF SECTIONS: the list of sections that must exist | Lets validation prove nothing was lost. |
| `sections.py` | Section and subsection chunks; definitions | **Boundary = subsection**, the smallest complete legal rule; a short undivided section is one chunk; no fixed-length splitter. **Provisos stay with their subsection**: a chunk without its proviso still reads fluently and cites correctly, but is wrong. s.2(1) is split into one chunk per defined term (`chunk_type: "definition"`), or one definition would be diluted among dozens. Deleted / omitted sections stay as real placeholder chunks with `status`. |
| `schedules.py` | Schedules (tables) | The EA First Schedule is a two-column table, read from coordinates. |
| `amendments.py` | Act A1754 chunks, linked to Sarawak Cap. 76 | Cap. 76 and A1754 stay **two documents**: never merged into an unofficial consolidated text. An amended Cap. 76 chunk gets `status: "superseded"` and `amended_by: [A1754 chunk]`; the A1754 chunk gets `amends`. Since 2026-11-27 an unsplit A1754 chunk links only the subsections its instructions name (`named_targets`). |
| `validate.py` | Every listed section has at least one chunk; every chunk has the same keys | `pipeline.py` exits 1 on any problem. |
| `pipeline.py` | Runs all of the above | Writes `chunks.jsonl`, `toc_inventory.jsonl`, `ingestion_report.json`. |

**Chunk schema.** Canonical field names are in CLAUDE.md and `docs/chunk_schema.md` (`chunk_id`, `statute`, `section`, `subsection`, `citation`, `content`, `cross_references_internal`, `jurisdiction`, `source_version`, `source_page`, `source_url`, `status`, `amended_by`, ...). **Only `content` is embedded**; everything else is for filtering and citing.

**Evidence it is right.**
- A manual audit of 60 random chunks against the PDFs: 60/60 on content, boundaries and pages (devlog 2026-10-08, Section 14).
- Validation clean: all 721 listed sections and every schedule have chunks.

**Current corpus.** 2,055 statute chunks: EA 370, IRA 273, Sabah 627, Sarawak 435, A1754 147, the two EA regulations (2 + 43), and since 2026-11-30 Act 732 (150), Act A1748 (2) and the Minimum Wages Order 2024 (6).

**Minimum wages documents (2026-11-30).** Three per-document registry options, off for every other document:
- `wage_tables`: rate tables read with `find_tables()`, cut to their 5 rows, written as one line with the printed values, placed by page position. The plain text layer puts tables at the end of the page, which would attach para 3(1)'s table to para 4.
- `split_subsections: false`: one chunk per Order paragraph, because "(3) This paragraph shall apply to ..." governs the rates, like a proviso.
- `status_overrides`: para 4 (RM1,500, effect 1 Feb to 31 Jul 2025) is `superseded` by para 5, with the Order's para 1(3) as its in-force note. The existing superseded mechanism then labels it, brings para 5 and flags it if cited alone.

Running headers are learnt only from pages from `body_start_page` on, so the Order's Malay pages cannot teach a false header. Devlog `2026-11-30_minimum-wages-corpus.md`.

**How to change it.**
- Parser rules: add a test in `tests/unit/test_sections.py` (or the module's test file) with the real line from the PDF first.
- Then run the pipeline and check validation.
- Then `git diff --stat --ignore-cr-at-eol data/processed/` to see which chunks changed.
- The committed processed files have Windows CRLF line endings; the pipeline writes LF. Convert before committing (devlog 2026-11-27), or git shows every line as changed.

### 3.2 Ingestion of Industrial Court awards (`src/ingestion/awards.py`)

- **One chunk per numbered paragraph of the court's reasoning**: from the registry's `reasoning_from` paragraph to the end. Not the header, the parties' details, the evidence summaries or the submissions (author's decision A-D1).
- Cited as "Award No. N of 2025, para P".
- Header facts (case name, award number, date, chairman, venue, statutes applied) are declared in `config.yaml` `awards.documents`, hand-checked against the PDF, and cross-checked by the parser. They are never guessed at query time.
- A paragraph runs from marker k to marker k+1 only, so a numbered list inside a quotation never splits a paragraph.
- 19 English awards with numbered paragraphs (out of 35 PDFs: 9 Malay and 7 unnumbered English left out), 1,143 chunks.
- Audit: 38/38 correct (2 per award, seed 42).
- Output is a separate file, `award_chunks.jsonl`, so award text never enters the statute lane.

### 3.3 Embedding (`src/indexing/embed.py`)

**Model: BAAI/bge-m3.** Why:
- multilingual (Malaysians mix English and Malay);
- reads up to 8,192 tokens, so a long subsection is never cut;
- one pass gives a dense vector and learned sparse weights.

Settings and why:

| Setting | Value | Why |
|---|---|---|
| `embedding_dim` | 1,024 | bge-m3's output size |
| `max_length` | 8,192 | Longest chunk fits whole |
| `embed_batch_size` | 16 | Fits the 8 GB GPU beside the reranker |
| fp16 | on when a GPU is present | Half the memory, same ranking for practical purposes |
| what is embedded | `content` only | CP1 schema rule. Tested alternative: embedding citation + title + content (`scripts/exp_contextual_dense.py`, 2026-11-12) was **not** better, so not adopted. |

Vectors are unit length, so cosine similarity = dot product.

The sparse weights are stored (for the "bge-m3 learned sparse" alternative in CLAUDE.md) but not used in the running system; BM25 is the sparse side.

`close()` releases the model and GPU memory, so the builder does not hold the GPU after embedding.

### 3.4 Storage (`src/indexing/store.py`, `build.py`)

**PostgreSQL + pgvector, one table, one row per chunk:**
- filter columns (`doc_id`, `jurisdiction`, `statute`, `section`, `chunk_type`, `status`, `citation`, `doc_type`);
- `content`;
- all fields as `metadata` (jsonb);
- the dense vector;
- the sparse weights;
- `index_version`.

Decisions:
- **Exact cosine search, no approximate (HNSW) index.** 3,040 vectors scan in milliseconds, and an approximate index can silently drop rows once a jurisdiction filter applies. Exact search is also deterministic.
- **Filters inside the SQL query** (CLAUDE.md): jurisdiction, `doc_type`, `index_version`, and placeholder exclusion. Placeholders ("(Deleted by ...)") have near-empty text that is a little similar to every query, so nonsense questions landed on them. BM25 still finds them by section number.
- **`doc_type`** separates statutes from awards. An award has jurisdiction "Malaysia", so the jurisdiction filter alone would let awards into the statute lane. `dense_search` returns statutes unless it asks for awards.
- **`index_version`** = the first 12 hex characters of a SHA-256 of `chunks.jsonl` (+ `award_chunks.jsonl`). It is on every row, in the manifest and in every API answer, so any citation can be traced to the exact corpus build.
- **Vector reuse:** a stored vector is reused when the chunk's `content` and the model are unchanged. So a metadata-only fix (like the Sarawak status fix) re-embeds nothing (2026-11-27: 3,040 reused, 0 embedded). `--reembed` forces a full re-embed.

### 3.5 BM25 (`src/indexing/bm25.py`)

**Why a keyword index next to embeddings:** it finds what dense search is weak at.
- Exact rare legal words: "overtime", "Industrial Court".
- Section numbers: "section 60E".

It cannot match a synonym ("fired" vs "terminate"); that is the dense side's job. Combining both is "hybrid retrieval".

Decisions:
- **Indexed text = citation + section title + content** (`src/chunk_text.py` `labelled_text`, the same text the reranker reads). The citation makes "section 60E" match (measured 2026-10-10).
- **Tokenizer:**
  - lower case;
  - "60e", "2(1)", "60i(1a)" stay one token, so a section-number query does not match every chunk with the digits;
  - a subsection token also adds its section ("60e(1)" also gives "60e");
  - a short stop-word list.
- **Library:** `bm25s`, default parameters.
- **Two separate BM25 indexes**, statutes and awards. BM25 scores depend on statistics over the whole indexed set (word rarity, average length): one shared index moved the statute top 20 for 76 of 77 gold v1 questions (measured 2026-11-13).
- Equal scores are broken by `chunk_id` (deterministic). Chunks with no query word are never returned.

---

## 4. Online: from question to answer

The online path is `Retriever.retrieve(query, region, mode="hybrid_rerank", gate=True)` in `src/retrieval/pipeline.py`, then `Answerer.answer(result)` in `src/generation/answer.py`, wrapped by `Engine` in `src/api/engine.py`.

**Region.** The user picks Peninsular, Sabah or Sarawak (required in the app). `config.yaml` `retrieval.regions` maps each to allowed jurisdictions. For example `sabah: [Sabah, Malaysia]`: Sabah law plus nationwide law (IRA). So a Sabah question can never retrieve the EA (core contribution 4). With no region (evaluation only), all jurisdictions are searched and the answer must say which rule applies where (prompt rule 8).

### 4.1 Language gate (`src/retrieval/language.py`)

**Why:** the corpus is English. A Malay question gets zero BM25 overlap, while dense search still returns its nearest (wrong) chunks, which would become a confident wrong answer.

**How:** whole-text detection fails on mixed questions ("Can I claim cuti sakit?" scores 0.16 English, close to pure Malay), so the gate counts words.
1. Mostly non-Latin letters (Chinese, Tamil): stopped.
2. Fewer than **3** words: passes with no verdict ("EPF", "section 60E"; too short to judge).
3. Share of English words below **0.3**: stopped. A word is English if it is an English function word or lingua scores it English at confidence >= 0.5.

**Where 0.3 came from:** 27 questions measured on 2026-10-10. English and mixed questions scored 0.4 and above, Malay ones 0.17 and below, so 0.3 sits in the gap.

A stopped question returns `abstain_reason: "language"` and no model call.

### 4.2 Dense search

The question is embedded with bge-m3 (same model as the chunks). SQL returns the **top 20** statute chunks by cosine similarity, within the region's jurisdictions, current index version, placeholders excluded.

### 4.3 BM25 search

The same question goes through the statute BM25 index, **top 20**, same region filter.

### 4.4 RRF fusion (`src/retrieval/fusion.py`)

**Problem:** dense scores are 0 to 1, BM25 scores are unbounded; they cannot be added.

**Reciprocal Rank Fusion** uses ranks only:

```
RRF score(chunk) = sum over the lists it appears in of 1 / (c + rank)        c = 60
```

Example: a chunk at dense rank 1 and BM25 rank 3 scores 1/61 + 1/63 = 0.0323. A chunk at dense rank 2 only scores 1/62 = 0.0161. Being found by both lists wins.

- **c = 60** is the value from the original paper (Cormack, Clarke and Buettcher, 2009). It damps the advantage of the very top ranks, so one list cannot dominate.
- Ties are broken by `chunk_id`.
- The fused list is cut to **`rerank_pool` = 20** candidates.

The RRF score itself is nearly the same at the top for every question, so it carries no "is this relevant at all" signal and cannot be used as a gate (`hybrid` mode gates on the best cosine instead).

### 4.5 Reranker (`src/retrieval/rerank.py`)

**Model: BAAI/bge-reranker-large**, a cross-encoder. Dense search and BM25 read the question and the chunk *separately*; a cross-encoder reads them *together*, so it can tell "maternity leave" from "annual leave" where both share most words. It is slow, so it only rescores the 20 candidates.

- **Input text:** citation + section title + content (`labelled_text`). Measured with `scripts/exp_rerank_input.py` (2026-10-10): without the citation it cannot match "section 60E".
- **512-token limit and windows:** the model reads at most 512 tokens for question + passage. A longer chunk is split into overlapping windows (stride = half the window), each starting with the citation and title. The chunk scores as its **best window**, so the end of a long subsection is never ignored. `SAFETY_MARGIN = 8` tokens keeps every window inside the limit.
- **Score:** `normalize=True` gives 0 to 1. It means "this pair resembles relevant pairs in training". It is **not** a probability of being correct, which is why the threshold is calibrated on labelled questions (Section 6.5).
- Keeps the **top 5** (`top_k_final`).
- A different cross-encoder was tried (`scripts/exp_reranker_model.py`, 2026-11-12): not adopted.

### 4.6 Abstention gate

**Why:** a confident answer with wrong citations is the worst failure (core contribution 3). If nothing retrieved is relevant enough, the system does not call the LLM and shows an informational "No matching provision found" notice (since 2026-12-02; it was "outside what GetRight covers", which was wrong for a question the corpus covers but whose wording scored low). It suggests plain workplace words, points to the Department of Labour, and the page lists the statutes held in a collapsible "Statutes GetRight holds" list (from `Abstention.statutes_held`; no longer in the message text).

**Gate score per mode:**

| Mode | Gate score | Threshold (config) |
|---|---|---|
| `dense` | top cosine similarity | 0.5598 |
| `hybrid` | best cosine among the top 5 (RRF scores carry no relevance signal) | 0.5598 |
| `hybrid_rerank` (the running system) | top reranker score | **0.01** (final, 2026-12-05; calibrated value was 0.0325) |

The question is declined if the score is **below** the threshold; a score equal to it is answered.

Where the calibrated 0.0325 comes from, and why the final value is 0.01, is in Section 6.5. The values look tiny because reranker scores on this corpus are bimodal: clear matches score 0.5 to 1.0, while long scenario questions score low even when retrieval is right (median 0.117 for questions over 25 words vs 0.908 for 15 words or fewer).

Optional, **off**: `context_min_ratio` (drop chunks scoring below a fraction of the top score). On gold v1 any ratio dropped correct chunks (hit@5 0.926 -> 0.852 at 0.1), because a relevant provision can score far below the top one (2026-11-12).

### 4.7 Expansion (`src/retrieval/expand.py`)

After the gate, extra chunks the model needs to read the top 5 correctly are added, in this order:

1. **Forward amendments:** a retrieved chunk that is `superseded` brings its amending chunk(s) (`amended_by`). Without it the model would state the old law. Example: Sarawak s.84(1) (60 days maternity leave) brings A1754 s.24 (98 days).
2. **Same-section definitions:** a definition inside the same section ("in this section, 'children' means ..."). s.2 (the general interpretation section) is skipped: it has 171 definitions and would flood the context. This is the cause of JTKSM-16 (plan `2026-11-27-s2-definition-expansion.md`).
3. **Reverse amendments:** a retrieved A1754 chunk brings the principal Cap. 76 chunks it amends, **at most 3 per amending chunk** (`reverse_amendment_cap`), so the model sees what was changed.

Rules:
- The **total cap is 12 chunks** (top 5 + at most 7 added, `max_chunks`); extra candidates are counted in `expansions_dropped`.
- Every added chunk must be in the region's jurisdictions.
- Each added chunk records `added_because` and `linked_from`, so the context is explainable.

### 4.8 Award lane (`Retriever._awards`)

Runs only when the statute result was **not** an abstention, and only in `hybrid_rerank` mode. Awards never decide whether a question is answered, and never push out a statute.

1. **Region rule** (`award_documents_by_region`): an award is allowed in a region only if every statute it applies belongs to that region's jurisdictions. Awards 1821 and 1942 apply the EA, so they are never shown for Sabah or Sarawak; IRA-only awards are allowed everywhere. The territory of a statute is read from its own chunks, not a hand list.
2. Dense search over award rows (top 20) + award BM25 (top 20) -> RRF -> top **10** (`rerank_pool`; award paragraphs are long, so many reranker windows).
3. Reranker scores them; keep at most **2** (`max_awards`) with score >= **0.2** (`threshold`).
4. Added after the statutes and their expansion, **outside** the 12-chunk cap, with `added_because: "award"` and no rank.

**Threshold 0.2 is PROVISIONAL** (never report it as a result). It was chosen by reading the paragraphs the lane added for gold v1 questions (`scripts/award_lane_probe.py`, 2026-11-24): at 0.2 and above they bore on the question (burden of proof, s.20 IRA remedies, EA s.41A, poor performance); between 0.1 and 0.2 they were mostly facts of one case. Gold v2 calibrates it (plan `2026-11-27-gold-set-v2.md`).

**Cost:** the lane adds a median 234 ms.

**Check that it does not disturb statutes:** gold v1 statute records identical 231/231 with the lane off and on.

### 4.9 Prompt m4-v4 (`src/generation/prompt.py`)

Each retrieved chunk becomes a numbered block. The header is built **from metadata only**:

```
[1] Employment Act 1955, s. 60E(1) | Annual leave | Peninsular Malaysia and Labuan | in force
<content>

[3] Labour Ordinance (Sarawak), s. 84(1) | ... | Sarawak | SUPERSEDED, amended by A1754_s24 (see block 4)

[6] Award No. 1900 of 2025, para 32 | AWARD (Industrial Court decision on one case) | applied: Industrial Relations Act 1967
<paragraph>
```

Award headers have no jurisdiction (the model read "Malaysia" as "Malaysia-wide rules"), no status, no award heading and no party names.

Notes may be added above the sources. Example: Sarawak's A1754 s.2 replaced "worker" with "employee" throughout (from `config.yaml` `jurisdiction_notes`).

**The 9 rules** (system message), with why:

| # | Rule (short) | Why |
|---|---|---|
| 1 | Answer only from the sources; otherwise reply exactly `INSUFFICIENT_CONTEXT` | Faithfulness; the second safety net after the gate |
| 2 | Use only sources that bear on the question | Retrieval brings related but off-point chunks (m4-v3, 2026-11-12) |
| 3 | A marker `[n]` after each sentence that states the law | Traceability |
| 4 | Do not name Acts or sections yourself | The model's own section numbers cannot be traced; citations come from metadata |
| 5 | SUPERSEDED: state the amended rule | Sarawak 60 -> 98 days |
| 6 | DELETED / OMITTED / NOT YET IN FORCE is not current law | Found in the M4 code review (m4-v2) |
| 7 | Explain what the law says; no advice, no telling the user what to do | Legal information, not legal advice |
| 8 | More than one territory: say which rule applies where | Jurisdiction awareness |
| 9 | AWARD: one case on its facts, "in one case the court held ...", no party names | A4: award reasoning was being stated as law (23 such sentences in the demo under m4-v3, 0 under m4-v4) |

**Format:**
- a direct answer in 1 or 2 sentences;
- up to four `## ` sections with short paragraphs or `- ` bullets;
- a final `LIMITS:` line saying what the sources cannot tell about the user's own case. It is taken out into `GeneratedAnswer.limits` and shown as a callout.

**Prompt history:**
- m4-v1: first version.
- m4-v2: rule on non-current law; sentinel anywhere counts.
- m4-v3: direct answer, sections, LIMITS, rule 2.
- m4-v4: awards.
- m4-v5 (2026-12-01): the user's viewpoint, conditions as conditions, rule 10, LIMITS and FOLLOW-UPS only when needed.
- m4-v6 (2026-12-01): the user's own words beside an understood question (query understanding).
- **m4-v6-layout (2026-12-02, deployed):** m4-v6 with its layout bullet edited in two places. A short paragraph is allowed under a heading, and "No bold text and no tables." became bold for a few amounts, deadlines and entitlements, plus Markdown tables only for comparisons the question needs, with a marker in every cell. The frontend renders both (`answerText.ts`, `AnswerView.tsx`), and the uncited check counts each unmarked table value cell. **This is the author's explicit decision, overriding the pre-registered rule of the final prompt experiment:**
  - the variant answered one out-of-scope question (medical insurance) in 2/2 runs where m4-v6 declines it;
  - small samples; AI-assisted, non-blind readings.
  - Records: `data/eval/runs/2026-12-02_prompt_final_decision.md`.
- **Evaluated and not deployed** (still in `PROMPTS` for reproducibility): m4-v7, m4-v8.2, m4-v8.2-2shot (two demonstrations; an off-topic out-of-scope answer on gold v2 in 2/2 runs, +53% words) and m4-v6-fmt.
  - Devlogs `2026-12-02_answer-readability-two-shot.md` and `2026-12-02_m4-v6-formatting-only.md`.
- **Selection:** `generation.prompt_version` in `config.yaml` (`version_for`); without it, `PROMPT_VERSION`.

`PROMPT_VERSION` is stored in every answer (`generator.prompt_version`) and reported by `/api/meta`.

**Known limit (report):** every looser-format prompt moved the model from INSUFFICIENT_CONTEXT towards answering. In scope this gave honest partial answers; out of scope, answers the strict m4-v6 declines.

### 4.10 Generator (`src/generation/llm.py`, `answer.py`)

- A fixed LangChain chain `PROMPT | ChatOpenAI`: one call, no tools, no agent, no second retrieval.
- **One interface for every generator:** any OpenAI-compatible server. Now DeepSeek (`deepseek-flash`, `DEEPSEEK_BASE_URL` + `DEEPSEEK_API_KEY`). Earlier results came from Qwen3-14B AWQ via vLLM on the Sunway HPC. Switching is a config change; the switch-back values are in the `generation` comment in `config.yaml`.

| Setting | Value | Why |
|---|---|---|
| `temperature` | 0 | As repeatable as the server allows |
| `seed` | 0 | Same; DeepSeek does not honour it fully (Section 6.8) |
| `max_tokens` | 1,024 | Room for the structured answer; `checks.truncated` flags a cut-off |
| `timeout_seconds` | 120 | A slow call fails clearly |
| `retries` | 3 | Only on 5xx and connection errors; never on an expired HPC session (`SessionExpired`) |
| `extra_body` | `{thinking: {type: enabled}}` | provider request body, sent as is; DeepSeek thinking ON for answers (2026-12-01 experiment); Qwen3: `{chat_template_kwargs: {enable_thinking: false}}` |
| `resolver_overrides` | `{extra_body: {thinking: {type: disabled}}}` | settings that differ for the resolver (follow-ups and query understanding): thinking OFF |
| `api.query_understanding` | true | every English query goes through the resolver before retrieval (2026-12-01); false = the frozen single-turn path |

**Outcomes:**
- `answered`;
- `abstained` (the gate; no call made);
- `insufficient_context` (the model replied the sentinel, anywhere in its reply).

### 4.11 Citations and checks (`src/generation/citations.py`, `answer.py`)

**Markers to citations:**
- The model writes `[2]`, `[1, 3]`, `[1-3]`.
- Each number is looked up in the blocks. Markers are renumbered in order of first use: block 5 used first becomes citation [1].
- The citation fields are **copied from that block's metadata** (`Citation.from_chunk`).
- A number with no block is removed from the text and recorded in `invalid_markers`, never guessed.

**Checks on every answer** (`AnswerChecks`; evaluation signals, they do not change the answer):

| Check | What it counts |
|---|---|
| `invalid_markers` | `[n]` with no block |
| `uncited_sentences` | sentences of 6 or more words with no marker |
| `provision_mentions` | Acts or sections named in the prose (rule 4) |
| `non_current_citations` | cited chunks that are deleted / omitted / not yet in force, or superseded and cited without their amending chunk |
| `award_rule_sentences` | sentences citing an award with no case wording ("in one case", "the court held", "that award") |
| `truncated` | the model stopped at `max_tokens` |

**Extra fields:**
- `external_dependencies`: statutes the cited chunks depend on but GetRight does not hold, from `cross_references_external`;
- `notes`: jurisdiction notes, and currency caveats such as "the Sarawak text is amended only to 2006".

### 4.12 API (`src/api/`)

FastAPI over `Engine`. The retriever and models load once at start (about 25 s). The answerer is built on first use; one worker, with a lock around retrieval.

| Endpoint | Returns |
|---|---|
| `GET /api/health` | status, `index_version` |
| `GET /api/meta` | statutes held, regions, prompt version, model |
| `POST /api/ask` `{query, region}` | `GeneratedAnswer` (the frontend uses this) |
| `POST /api/ask/stream` | server-sent events of pipeline stages (not tokens) |
| `GET /api/provisions/{chunk_id}` | full chunk text and metadata for the source panel, with sibling chunk ids |

Rules:
- An abstention is a normal **200** answer.
- An expired HPC session or a missing setting returns **503**; any other generator error **502**; an unexpected error a JSON **500**. All carry fixed public messages.
- **Query and answer text are never logged** (privacy).
- CORS allows `http://localhost:5173` only.

### 4.13 Frontend (`frontend/`)

React + TypeScript + Tailwind + shadcn/ui on Vite. Types are generated from the API's OpenAPI schema (`scripts/dump_openapi.py`, then `npm run gen:types`), so a backend field change shows up as a type error.

- Region dropdown (required).
- History sidebar in the browser only (localStorage, at most 50).
- Answer with headings, bullets and numbered chips; the limits callout; the Sources list.
- Source panel beside the answer (on wide screens) with the full provision text from `/api/provisions`, status banners (superseded, deleted) and links to the amending provision.
- An award panel with case details and the note "An award is a decision on one case, not a rule that binds every employer".
- The disclaimer.

---

### 4.14 Follow-up questions (2026-11-30)

- **No history** (every first question): no extra step; the single-turn path above, unchanged.
- **A follow-up** (`AskRequest.history`, at most 2 earlier turns sent by the browser):
  1. the language gate on the raw text;
  2. one resolver call (`src/generation/condense.py`, same chat model): KEEP (the user's exact text), REWRITE (one standalone question, accepted only if it adds no number, Act or section the conversation never mentioned, and is at most 300 characters) or UNCLEAR (no search; "please ask the full question");
  3. the normal pipeline on the resolved question.
- The earlier answers and their citation labels only help the resolver; the answer prompt never sees them, so they cannot be cited.
- The response carries `interpreted_as` when the question was rewritten.
- In the browser, a conversation keeps one region; a follow-up naming another territory gets a notice instead of a search.
- Devlog `2026-11-30_follow-up-questions.md` (review guide, independence test 97.4% KEEP, 12 live conversations).

### 4.15 Query understanding and clarification (2026-12-01 / 12-02)

- Since 2026-12-01 **every** English question (not only follow-ups) goes through the resolver, with thinking off (`api.query_understanding: true`). Devlog `2026-12-01_query-understanding.md`.
- Four forms: KEEP (only when the question already uses the words of employment law), REWRITE (spelling, abbreviations, everyday words to legal words, applied even to correctly spelled English: salary to wages), **CLARIFY** (2026-12-02) and UNCLEAR (an unresolved follow-up).
- **CLARIFY: `<q1> | <q2>`:** only when a word gives two materially different legal questions (for example "cut my salary": a deduction from wages, or a reduction of the wage rate). Both options must pass the same code checks as a rewrite, or the normal fallback applies. Nothing is searched or generated: status `abstained`, reason `clarify`, message "Your question could mean more than one thing. Which do you mean?", the options in `follow_up_questions`, shown as `QuestionChips` ("Choose one") that fill the question box. Options are not filtered by retrieval score.
- **A meaning the user chose carries over** (2026-12-02): the browser sends a clarify turn's options as that turn's answer, and the resolver keeps the chosen meaning in a continuing question unless the user clearly changes it.
- **No recovery retry:** a low-score decline is final. A one-retry recovery was built and removed on 2026-12-02 (author's decision: simplicity; the questions it would rescue are the weak-evidence band where approach B gave a wrong answer). Devlog `2026-12-02_final-abstention-and-freeze.md`.

## 5. Every setting and threshold, and where it came from

`config/config.yaml`, section by section. "Measured" means a number came from an experiment; "design" means it was a reasoned choice with no tuning; "calibrated" means set on labelled data by a fixed rule.

| Key | Value | Kind | Origin |
|---|---|---|---|
| `indexing.embedding_model` | BAAI/bge-m3 | design | Multilingual, 8k tokens, dense + sparse (Section 3.3) |
| `indexing.embedding_dim` | 1024 | fixed by model | |
| `indexing.embed_batch_size` | 16 | design | GPU memory |
| `retrieval.regions` | region -> [territory, Malaysia] | design | Core contribution 4 |
| `retrieval.top_k_dense` | 20 | design | Plan 2026-10-10: wide enough for RRF, cheap |
| `retrieval.top_k_sparse` | 20 | design | Same |
| RRF `c` (code, `RRF_C`) | 60 | literature | Cormack et al. 2009 |
| `retrieval.rerank_pool` | 20 | design | Reranker cost; plan 2026-10-10 |
| `retrieval.reranker_model` | BAAI/bge-reranker-large | design + measured | Alternative model not better (2026-11-12) |
| reranker `MAX_LENGTH` (code) | 512 | fixed by model | Windows handle longer chunks |
| `retrieval.top_k_final` | 5 | design | Most gold items need 1 to 3 provisions |
| `retrieval.max_chunks` | 12 | design | Top 5 + at most 7 expansions; keeps the prompt short |
| `retrieval.reverse_amendment_cap` | 3 | design | One amending chunk can touch many subsections |
| `retrieval.exclude_placeholders_from_dense` | true | measured | Nonsense queries landed on near-empty placeholders (M2/M3) |
| `retrieval.abstention_threshold.hybrid_rerank` | 0.01 | **experiment** | Pre-registered A/B/C on a fresh set, 2026-12-05 (Section 6.5). Calibrated value 0.0325 (gold v1, 10% budget) |
| `retrieval.abstention_threshold.dense` / `hybrid` | 0.5598 | **calibrated** | Same rule; gold v2 (was 0.5555 on gold v1) |
| `retrieval.language_gate.min_words` | 3 | design | Detection on 1 or 2 words is unreliable |
| `retrieval.language_gate.min_english_share` | 0.3 | measured | 27 questions: English / mixed >= 0.4, Malay <= 0.17 |
| word confidence (code) | 0.5 | design | lingua's English confidence per word |
| `retrieval.context_min_ratio` | null (off) | measured | Any ratio lost correct chunks (2026-11-12) |
| `retrieval.award_lane.enabled` | true | author's decision | 2026-11-24 |
| `retrieval.award_lane.top_k_dense` / `top_k_sparse` | 20 / 20 | design | Same as statutes |
| `retrieval.award_lane.rerank_pool` | 10 | design | Long paragraphs = many windows |
| `retrieval.award_lane.max_awards` | 2 | author's decision | Design A-D2: awards never crowd out statutes |
| `retrieval.award_lane.threshold` | 0.2 | **PROVISIONAL** | Read from the probe; calibrate on gold v2 |
| `generation.temperature` / `seed` | 0 / 0 | design | Repeatability |
| `generation.max_tokens` | 1024 | design | |
| `generation.retries` / `timeout_seconds` | 3 / 120 | design | |
| `api.retrieval_mode` | hybrid_rerank | measured | Best mode on gold v1 (Section 6.6) |
| evaluation budget (`--budget`) | 0.10 | design, fixed before the runs | At most 10% of in-scope questions may be wrongly declined |

---

## 6. Evaluation: what every metric means and how it is computed

### 6.1 Gold set v1 (`data/eval/gold_set.jsonl`)

- **77 items:**
  - 54 in scope: Peninsular 19, IRA 6, Sarawak 13, Sabah 11, no region 5;
  - 20 out of scope;
  - 3 external (the law exists but GetRight does not hold it).
- **Questions come from outside sources:** official JTKSM, JPPM, JTK Sabah and JTK Sarawak FAQs, plus Reddit posts. Never written while reading the statute, so the system is not tested on its own wording.
- Each item has:
  - the question and region;
  - `expected_chunk_ids` (the provisions a correct answer needs; any one of them counts as a hit);
  - a reference answer, topic, difficulty (single / multi-provision) and a `check` label (verified / corrected / inference).
- Per-item corpus check: `data/eval/gold_review.json`.
- **Rule:** v1 is not edited after seeing answer-level results, except for documented errors.

### 6.2 Retrieval metrics (`src/evaluation/retrieval_eval.py`)

Computed on the **54 in-scope items**, with the **gate off** (so every item has a ranked list). `ranked` = the top 5 after the reranker; `final` = top 5 + expansion (statutes only).

| Metric | Formula | Example |
|---|---|---|
| **hit@1** | share of items whose rank-1 chunk is an expected chunk | |
| **hit@5** | share of items with **at least one** expected chunk in the top 5 | 50 of 54 = 0.926 |
| **MRR** (mean reciprocal rank) | mean over items of 1 / rank of the **first** expected chunk; 0 if none in the top 5 | first hit at rank 2 gives 0.5; at rank 1 gives 1.0 |
| **recall_top5** | expected chunks found in the top 5 / all expected chunks, averaged | expects 2, finds 1: 0.5 |
| **recall_final** | the same on the final context (shows what expansion adds) | |
| **RAGAS ID precision** | share of the final context's chunks that are expected | 12 chunks, 2 expected: about 0.17. Low by nature: the context holds up to 12 chunks and 1 to 3 are expected. Use it to compare runs, not as an absolute. |
| **RAGAS ID recall** | RAGAS's name for recall_final | |

hit@5 answers "did the right provision reach the model at all?". MRR answers "how high was it?". recall answers "did it find *all* the provisions a multi-part answer needs?".

### 6.3 Abstention metrics

On in-scope (54) vs out-of-scope (20) items; external items are reported apart.

- **ROC AUC** of the gate score: the probability that a random in-scope question scores higher than a random out-of-scope one (ties count half).
  - 1.0 = perfect separation; 0.5 = no better than chance.
  - It needs no threshold, so it compares the *score itself* across modes.
  - Code: `calibration.roc_auc`.
- **Out of scope declined:** share of out-of-scope questions with score below the threshold (higher is better).
- **In scope wrongly declined:** share of in-scope questions below the threshold (lower is better).

### 6.4 Why a "budget" rule and not "best accuracy"

There are two errors: declining a real question (annoying) and answering an out-of-scope one (dangerous). Their trade-off is a value judgement, so it was fixed **before** any run, for every mode:

> Choose the highest threshold that wrongly declines at most 10% of in-scope questions.

Then the modes are compared on how many out-of-scope questions each declines at that equal cost to real users.

### 6.5 How 0.0325 was computed (`calibration.select_threshold`)

1. Run all gold items with the gate off and record each one's top reranker score.
2. Take the 54 in-scope scores and sort them. Budget 10%: at most int(0.10 x 54) = **5** may be declined.
3. The lowest in-scope scores were JTKSM-07 0.0095, RDT-010 0.0132, RDT-008 0.0180, JTKSM-45 0.0181, SWK-145 0.0286, then JTKSM-26 **0.0325**.
4. The threshold is the 6th score, **0.0325**: the 5 below it are declined (9%), everything at or above is answered.

Only in-scope scores are candidates: between two of them the in-scope rate does not change, so the highest allowed threshold is always one of them.

The same rule on dense / hybrid cosines gave 0.5555. **Recalibrated on gold v2 (2026-11-30):** hybrid + rerank 0.0325 again (60 in-scope items, 6 may be declined; the 7th lowest is still 0.0325); dense / hybrid 0.5598.

**Final value 0.01 (author's decision, 2026-12-05; plan `docs/plans/2026-12-05-rescue-gate.md`, devlog `docs/devlog/2026-12-05_rescue-gate-fresh-set.md`).**
- **Why:** the calibrated 0.0325 declined many in-scope questions written in everyday words. The reranker's absolute score follows statutory vocabulary, so "my boss cut my salary" scores about 0.003 even when the right provision ranks first.
- **Arms**, pre-registered on a fresh, externally sourced set (`data/eval/rescue_fresh_v1.jsonl`: 40 in scope, 20 out of scope), two end-to-end runs:
  - A: 0.0325;
  - B: 0.01;
  - C: 0.0325 plus an LLM rescue check below it.
- **Fresh set, run 1 / run 2:** in scope not answered A 12 / 14, B 9 / 10, C 6 / 9; out of scope answered A 0 / 1, B 0 / 1, C 0 / 3.
- **Verdict:** B met every criterion, and its newly answered fresh items were read as accurate (one partial). C failed:
  - it answered out-of-scope questions (EIS, retirement age);
  - its rescue decisions agreed between runs on 92.3% of items, below the 95% bar.
- **Gold v2 (seen):** in scope answered 49 to 54, out of scope answered unchanged.
- **0.01 was read off previously seen data** (the 12-05 score distribution), not calibrated by the Section 6.5 rule. The 5-fold rates in Section 6.6 describe the calibration rule at 0.0325, not 0.01. Report B with the fresh-set numbers.
- **Known failure: GH-IS-09** (Section 9).

### 6.6 Why 5-fold cross-validation, and the numbers to report

Choosing a threshold and measuring on the same 74 items is optimistic: the threshold was fitted to those exact items. In **5-fold cross-validation** (`kfold_abstention`):
1. Items are split into 5 folds: in-scope and out-of-scope separately, sorted by id, dealt round-robin. This is deterministic and keeps the in / out mix in each fold.
2. For each fold, the threshold is chosen by the same rule on the other 4 folds and applied to this fold.
3. Counts are pooled over the folds.

Each item is tested once by a threshold chosen without it. Five folds leave 4 out-of-scope items per fold; more folds would leave too few. The running system uses the in-sample threshold; the **report uses the 5-fold rates**.

**Results before the minimum wages corpus** (gold v1, index `f31a260399bd`, 2026-11-27):

| Mode | hit@1 | hit@5 | MRR | recall top 5 | recall final | AUC | 5-fold out declined | 5-fold in wrongly declined |
|---|---|---|---|---|---|---|---|---|
| dense | 0.611 | 0.815 | 0.682 | 0.719 | 0.747 | 0.893 | 55% | 13% |
| hybrid | 0.537 | 0.870 | 0.670 | 0.751 | 0.769 | 0.905 | 60% | 13% |
| **hybrid + rerank** | **0.704** | **0.926** | **0.793** | **0.808** | **0.836** | **0.918** | **60%** | **11%** |

**Current results** (index `043b2e106d76`, 2026-11-30, hybrid + rerank):

| Gold set | hit@5 | MRR | recall final | AUC | 5-fold out declined | 5-fold in wrongly declined |
|---|---|---|---|---|---|---|
| **v2** (6 minimum-wage items in scope) | 0.900 | 0.766 | 0.794 | 0.949 | **71%** | **10%** |
| v1 labels (those 6 still out of scope) | 0.907 | 0.789 | 0.817 | 0.802 | 55% | 11% |

- Report the v2 figures.
- On v1 labels, correct minimum-wage retrievals count against the system.
- The one real regression is SBH-078: Act 732 s.43 outranks Sabah s.130J.

- hybrid + rerank fold thresholds: 0.0325, 0.0286, 0.0325, 0.0325, 0.0419 (stable).
- Misses at 5 (hybrid + rerank): JTKSM-07, JTKSM-45, RDT-006, SBH-043.
- Out-of-scope declined fell from 70% to 60% when the two EA regulations were added (2026-10-16): two out-of-scope questions now find near-miss regulation text.

Conclusion used in the report: hybrid beats dense on hit@5 (BM25 finds exact terms), and the reranker adds the most (hit@1 0.537 -> 0.704, MRR 0.670 -> 0.793) and gives the best gate score (AUC 0.918).

### 6.7 Answer-level checks (`scripts/answer_run_summary.py`)

For each answers file it computes:
- in-scope answered;
- out-of-scope not answered;
- answered in-scope items citing an expected provision;
- the check counts (Section 4.11);
- region leaks: a Sabah / Sarawak answer citing the EA or an EA award, or a Peninsular answer citing Sabah / Sarawak law.

It ends with a "read first" list for manual reading. **Content correctness is never automatic** (traceability, not verification): read a sample by eye.

| | Qwen3-14B m4-v2 (2026-10-21) | DeepSeek m4-v4 (2026-11-26) | DeepSeek m4-v4 repeat (2026-11-27) |
|---|---|---|---|
| In scope answered | 46/54 | 43/54 | 44/54 |
| Out of scope not answered | 18/20 | 18/20 | 18/20 |
| Expected provision cited | 41/46 | 42/43 | 43/44 |
| Section names in prose | 9 | 1 | 2 |
| Non-current law cited | 4 | 4 | 3 |
| Region leaks / invalid markers / uncited answers | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

These DeepSeek runs used the context from before the Sarawak status fix.

### 6.8 Repeatability

- **Retrieval:** fully deterministic; the same question gives byte-identical records.
- **DeepSeek, same input twice** (2026-11-27):
  - answer / decline status the same in 76/77;
  - answer text identical in 0/45;
  - same set of cited provisions in 33/45.
- Report answer-level numbers with this caveat, or average several runs.

### 6.9 Not done yet

- RAGAS answer metrics (faithfulness, answer relevancy) need a judge model other than DeepSeek.
- Gold v2 and the award threshold calibration (plan `2026-11-27-gold-set-v2.md`).

---

## 7. Tests: what each kind proves

| Kind | Command | Proves |
|---|---|---|
| Backend unit tests (about 640, `tests/unit/`, 37 files) | `python -m pytest` | Each function's rules, with fakes for the models and DB. Parser tests use real PDF lines; corpus tests (`@pytest.mark.corpus`) parse the real PDFs. |
| Frontend tests (61, vitest) | `npm test -- --run` | Rendering of real saved API responses (`frontend/src/test/fixtures/`), chips, source panel, history. |
| OpenAPI check | in pytest (`test_openapi_dump.py`) | The committed schema matches the API; the frontend types are not stale. |
| Ingestion validation | `python -m src.ingestion.pipeline` | Every listed section has a chunk; uniform keys. |
| Index smoke (9) | `python -m src.indexing.smoke` | Real index answers known lookups, statutes and awards apart. |
| Retrieval smoke (12) | `python -m src.retrieval.smoke` | Live pipeline: regions, Sabah has no EA, Sarawak amendment brought in, cap 12, gates. |
| API smoke (7) | `python -m src.api.smoke` | Health, meta, ask, stream, language and low-score abstention, provision text equals the corpus. Calls the real generator. |
| Generation smoke (7) | `python -m src.generation.smoke` | Known answers (overtime 1.5x, 104 hours, Sarawak 98 days, ...). |
| Regression check | `python -m scripts.compare_retrieval_runs <before> <after>` | Two retrieval_eval runs are identical item by item (exit 1 on any difference). Run after **any** change near retrieval. |
| Manual audits | `data/eval/chunk_audit_sample.csv`, `award_audit_sample.csv` | Chunks match the PDFs (60/60, 38/38). |

How TDD was used: a failing test first (with a real line from the source where possible), then the code, then the full suite and the relevant smoke.

---

## 8. How to change things safely (recipes)

Before any change: note the current index version, and save a retrieval baseline (`retrieval_eval`, keep the records file).

**Change the statute abstention threshold**
1. Never hand-pick it. Run `retrieval_eval` (gate off is built in) and read `abstention.in_sample.threshold` for the budget you choose (`--budget`).
2. Put that value in `config.yaml` `abstention_threshold.hybrid_rerank`.
3. Report the 5-fold rates, not the in-sample ones.
4. Any change to retrieval (new statute, parser change, reranker) can move the scores: recalibrate.

**Calibrate the award threshold** (A6): needs gold v2 award items; the same budget rule on award scores, then 5-fold. Until then 0.2 is provisional.

**Add a statute**
1. Add it to `corpus.documents` with `jurisdiction_label`, `source_version`, `source_url`, `short_name`.
2. Parser tests for its layout.
3. Pipeline, then validation, then a manual audit sample (`scripts/make_audit_sample.py`).
4. `src.indexing.build` (only new chunks are embedded).
5. `retrieval_eval` and compare: BM25 statistics change, so the ranking can move for other questions.
6. Recalibrate the threshold.
7. Update the frontend's statutes-held text if needed.

**Fix chunk metadata only** (status, links): pipeline, then build (0 embedded), then `retrieval_eval` + `compare_retrieval_runs`. Only `final` should change. Example: the Sarawak fix, 2026-11-27.

**Change the reranker or the embedding model**: change `config.yaml`; for the embedding model run `build --reembed`; then `retrieval_eval`, recalibrate all thresholds, rerun the answer set. It is a new configuration: report it as a comparison, not a silent swap.

**Change the prompt**
1. Edit `SYSTEM_RULES` or the block format in `prompt.py`.
2. **Bump `PROMPT_VERSION`**.
3. Update `tests/unit/test_prompt.py`.
4. Rerun the gold answer set and `answer_run_summary`, and compare with the previous version on the **same retrieval file**.

**Switch the generator**
1. Change the `generation` block in `config.yaml` (comment has the HPC values) and `.env`.
2. Run `python -m src.generation.check`, then the generation smoke.
3. Rerun the gold answers.
4. Label every result with the model name; never mix generators in one table.

**Add an award**
1. Add it to `config.yaml` `awards.documents` with its hand-checked header.
2. `python -m src.ingestion.awards`, then the audit sample (`scripts/make_award_audit_sample.py`), then `build`.
3. Check the region rule: `statutes_applied` must name statutes the corpus holds.

**Change a frontend field**: change the Pydantic schema, then `scripts.dump_openapi`, then `npm run gen:types`; fix the type errors; add a fixture-based test.

**After any change**: full backend tests, the relevant smoke, frontend tests if the API changed, a devlog entry, and CLAUDE.md status if a decision changed.

---

## 9. Known limits (say these in the report)

- **Long scenario questions** score low on the reranker even when retrieval is right, so some are declined (5-fold 11% in scope wrongly declined). Tried and not adopted:
  - a two-signal gate (2026-10-10);
  - an LLM query rewrite (2026-10-21).
- **Dismissal / notice questions** miss EA s.12 / s.13: the reranker prefers text saying "dismiss ... without notice" (2026-11-12).
- **s.2 definitions are not expanded** (JTKSM-16; plan 2026-11-27).
- **Award-only topics** (constructive dismissal) are declined, because the award lane runs only after the statute gate passes.
- **Corpus currency:** the Sarawak principal text is amended to 2006 only, plus A1754. P.U. (A) 92/11 (termination benefits) status is unknown. Sabah / Sarawak overtime and termination regulations are not held.
- **DeepSeek is not deterministic** (Section 6.8), and questions plus context go to an external API.
- **Out-of-scope declined is 60%:** the gate is a safety net, not a guarantee. The model's own `INSUFFICIENT_CONTEXT` catches more (18/20 not answered overall).
- **Answer latency (thinking on):** DeepSeek reasons before answering; median 13.6 s, P95 35 s, max 59 s on gold v2 (2026-12-01). Thinking off is about 2 s but follows the grounding rules less (devlog `2026-12-01_generator-thinking.md`); kept on by the author's decision: reliability before speed.
- **Occasional empty reply (thinking on):** 1 in 77 gold v2 calls on 2026-12-01. It fails closed: the API returns 502 `generator_error`, nothing ungrounded is shown, and the user must resend (not retried automatically). An empty resolver reply becomes UNCLEAR.
- **Gate alternatives tested 2026-12-01 (`docs/investigations/2026-12-01_gate-and-reranker.md`):** a coarse gate calibrated from the out-of-scope side (B, 0.00157) newly answered 11 questions: 4 to 5 useful, 1 legally wrong (SWK-145) and 1 out-of-scope question answered about the wrong licence (NOISY-SBH-010). Not adopted; no gate (C) rejected on that evidence. bge-reranker-v2-m3 on the same candidate pools: no gain on everyday wording (AUC 0.87 raw, 0.930 vs 0.973 after understanding). Not adopted.
- **Near-domain out-of-scope questions** (shutdown wages, EPF on leaving, how to complain, a Minister's decision) score inside the in-scope range; no threshold separates them. Only the model's own INSUFFICIENT_CONTEXT check stops them.
- **Rewrite wording varies near the threshold:** the same EPF question passed the gate in one set and not the other on 2026-12-02 (0.050 vs 0.028); both were refused by the model.
- **A qualified rule can be stated without its exceptions** when the exception is a sibling subsection that was not retrieved (2026-12-02: EA s.24(8) 50% deduction limit given without s.24(9) for a broad deductions question; a narrower follow-up retrieved s.24(9)). Expansion adds amendments and definitions, not sibling subsections.
- **A chosen meaning carries over only if the browser history includes the clarification** (a clarify turn sends its options as its answer, 2026-12-02). Resolver probes: 20/20 kept the chosen meaning with it, 1/10 to 20/20 flipped without the full fix.
- **Clarification depends on the resolver noticing the ambiguity.** CLARIFY was never produced on gold v2 or the noisy set (0/117), only on the development case; an ambiguous question it misses is searched as one meaning, which `interpreted_as` shows.
- **Query understanding (2026-12-01):** the noisy everyday set is synthetic and small (30 / 10). Rewritten questions make retrieval non-deterministic (32/40 identical text when repeated). The number check is literal ("x1.5", "10:00 p.m."), so some rewrites are rejected; inside a conversation that gives a clarification request (2/77 standalone questions in the independence test). Malay is still declined.
- **Gate 0.01 (final, 2026-12-05) has one known wrong answer: GH-IS-09** ("serving my notice, last pay on payday or my last day?"). EA s.20 (wages by the day the contract ends) is dense rank 1 but reranker rank 13 (0.00045), so the context holds only s.19 (the seven-day rule). The top score 0.0297 is below 0.0325, so A declined the question; B answers it, wrongly (2/2 experiment runs, and the validation run).
  - The answer states a negative ("final wages need not come on the last day"), breaking prompt rule 10.
  - Kept as a known-failing regression case (`GATE_B_REGRESSION` in `scripts/query_understanding_eval.py`) and not fixed. Possible fixes for future work: always keep the dense top-1 chunk; an s.19 to s.20 link in the metadata; legal-wording rewrite in the resolver.
- **Out-of-scope safety at 0.01 rests more on the generator:** B passes twice as many fresh out-of-scope questions through the gate (8 vs 4 of 20), and the model refused all 8. The fresh set has only 20 out-of-scope items.
- **Faithfulness, not legal correctness:** a correctly cited answer can still misread the law; that is checked by reading, not measured automatically.

---

## 10. Where each decision is recorded

| Topic | Plan | Devlog |
|---|---|---|
| Ingestion, chunking, audit | `2026-10-07-toc-inventory.md` | `2026-10-07_08_m1-ingestion.md` |
| Embedding, store, BM25 | `2026-10-08-m2-indexing.md` | `2026-10-08_m2-indexing.md`, `2026-10-09_retrieval-exploration.md` |
| Retrieval pipeline, RRF, reranker, gate rule | `2026-10-10-m3-retrieval.md` | `2026-10-10_m3-retrieval.md` |
| Gold set v1, metrics, threshold 0.0325, 5-fold | | `2026-10-10_gold-set-and-retrieval-eval.md` |
| EA regulations | `2026-10-16-ea-regulations.md` | `2026-10-16_ea-regulations.md` |
| Generation, prompt m4-v1/v2, citations | `2026-10-21-m4-generation.md` | `2026-10-21_m4-generation.md` |
| Query rewrite experiment | `2026-10-21-query-rewrite-experiment.md` | `2026-10-21_query-rewrite-experiment.md` |
| API | `2026-10-28-m5-api.md` | `2026-10-28_m5-api.md` |
| Frontend, m4-v3 | `2026-11-01-m6-frontend.md`, `2026-11-12-answer-structure-and-source-panel.md` | `2026-11-04` to `2026-11-13` devlogs |
| Awards design | `docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md` | |
| Awards A1 to A5 | `2026-11-13-a1-...`, `2026-11-13-a2-a3-...`, `2026-11-24-a4-a5-...` | `2026-11-24_a2-a3-...`, `2026-11-24_a4-a5-...` |
| DeepSeek decision, gold v1 on DeepSeek | | `2026-11-26_generator-decision-deepseek.md` |
| Sarawak fix, repeat run | | `2026-11-27_sarawak-superseded-fix-and-repeat-run.md` |
| Code cleanup R1 to R5 | | `2026-11-27_code-simplification-r1-r5.md` |
| Next: s.2 definitions, gold v2 | `2026-11-27-s2-definition-expansion.md`, `2026-11-27-gold-set-v2.md` | |
| Script map | `scripts/README.md` | |
