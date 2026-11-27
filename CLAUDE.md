

Claude · MD
# CLAUDE.md: GetRight (Malaysian Employment Law RAG Chatbot)
 
## What this project is
 

Title: "AI-Powered Employment Rights Advisory Chatbot Using Retrieval-Augmented Generation (RAG)". Frontend app name: GetRight.
 
The system answers English questions about Malaysian employment law. Every answer is grounded in retrieved statutory text and cites the exact provision (Act, Part, Section, Subsection) so the user can check the source.
 

## Core contribution (protect this in every design choice)
 
1. **Citation traceability.** Every substantive statement links to a specific provision. Citations come from **chunk metadata**, never from text the LLM generates.
2. **Traceability, not verification.** We do not prove the cited provision legally supports the claim. We measure faithfulness, not legal correctness. Keep this distinction in code comments, docs, and report wording.
3. **Abstention gate.** If no retrieved chunk passes a calibrated reranker score threshold, do NOT generate. Return an "out of scope" notice listing the statutes we hold. A confident answer with wrong citations is the worst failure mode.
4. **Jurisdiction awareness.** EA 1955 does not apply in Sabah or Sarawak. Citing EA to a Sabah user is wrong even if the entitlement is the same.
## Corpus (official English PDFs only)
 
| Instrument | Territory | Source | Text state |
|---|---|---|---|
| Employment Act 1955 (Act 265) | Peninsular Malaysia and Labuan | AGC (lom.agc.gov.my) | Consolidated as at 1 Jan 2023 |
| Industrial Relations Act 1967 (Act 177) | Whole of Malaysia | AGC | Consolidated as at 1 Nov 2021 |
| Labour Ordinance Sabah Cap. 67 | Sabah | Sabah SAGC | Consolidated incl. 2025 amendments |
| Labour Ordinance Sarawak Cap. 76 | Sarawak | Sarawak LawNet | Principal text only (1958 ed., amended to 2006) |
| Labour Ordinance of Sarawak (Amendment) Act 2025 (Act A1754) | Sarawak | Sarawak Labour Dept | Amending instrument, in force 1 May 2025 |
| Employment (Limitation of Overtime Work) Regulations 1980 | Peninsular Malaysia and Labuan | JTKSM | Revised P.U. (A) 339/1983, amended to 1991. Added 2026-10-16 |
| Employment (Termination and Lay-Off Benefits) Regulations 1980 | Peninsular Malaysia and Labuan | JTKSM | Revised P.U. (A) 338/1983, amendments to 1999 (P.U. (A) 92/11 status unknown). Added 2026-10-16 |
 
Rules:
- Sarawak principal text and Act A1754 are indexed as **separate documents**, linked in metadata, so an amended provision is retrieved with its amendment. Do NOT build a merged consolidated text. Example: Sarawak s.84 says 60 days maternity leave, but A1754 changed it to 98.
- Every chunk stores its consolidation date and source page/URL.
- Out of scope for the corpus: Minimum Wages Order, EPF Act, SOCSO Act, Minimum Retirement Age Act, Workmen's Compensation Act, Children and Young Persons Act, higher-court judgments (High Court, Court of Appeal, Federal Court), Labour Court decisions.
- **Changed (agreed with Dr Azam, recorded 2026-10-16):** Industrial Court awards are now IN scope, about 20 to 40 awards chosen by topic (dismissal, constructive dismissal, wages, termination benefits, misconduct / domestic inquiry), across regions. Design pending (brainstorm, then spec in `docs/superpowers/specs/`). Source PDFs: `data/raw/court case/`, 35 unique awards (4 byte-identical `AWARD_429xx` copies removed 2026-11-01). Rules agreed so far: gold-set questions still come from the Q&A sources, never written from an award (no leakage); a gold item may expect an award paragraph as its citation; this makes gold set v2, with v1 kept as the statute-only baseline and thresholds recalibrated on v2. **Design approved 2026-11-13** (`docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md`); **A1 done 2026-11-13** (plan `docs/plans/2026-11-13-a1-award-ingestion.md`): `python -m src.ingestion.awards` -> `data/processed/award_chunks.jsonl`, 19 English awards with numbered paragraphs, 1,143 reasoning-paragraph chunks (`ICA2025_<no>_p<para>`), validation clean, registry `awards:` in config.yaml, author's audit of `data/eval/award_audit_sample.csv` (38 chunks, 2 per award, seed 42): **38/38 correct** on content, boundaries and pages. Award chunks stay out of chunks.jsonl. **A2 + A3 done 2026-11-24** (plan `docs/plans/2026-11-13-a2-a3-award-index-and-lane.md`, devlog `docs/devlog/2026-11-24_a2-a3-award-index-and-lane.md`): index `cdc071fb7d34` = 1,897 statute + 1,143 award rows in one table (`doc_type` column; `dense_search` is statute-only by default), awards in their own BM25 (`indexing.award_bm25_dir`; a shared BM25 moved the statute top 20 for 76 of 77 gold v1 questions), statute vectors reused (1,897 reused, 1,143 embedded; statute rows byte-identical). Award lane in `pipeline.py` (`retrieval.award_lane`): after the statute gate, hybrid_rerank only, dense + award BM25 -> RRF -> reranker, max 2 at >= threshold, after statutes and expansion and outside `max_chunks`, `added_because: "award"`, rank null; region rule from the statute chunks' jurisdictions (awards 1821 and 1942 apply the EA: not for Sabah / Sarawak). **Lane switched ON 2026-11-24 (author's decision, before A4, to see results; prompt still m4-v3, so the model can state award reasoning as general law: demo `python -m scripts.award_lane_demo`, devlog Section 9)**; award threshold 0.2 is PROVISIONAL (never report; A6 calibrates on gold v2). Gold v1 records identical item by item (231/231) after A2, after A3 lane off and lane on (`python -m scripts.compare_retrieval_runs <before> <after>`); probe `scripts/award_lane_probe.py`: lane adds median 234 ms. **A4 + A5 done 2026-11-24** (plan `docs/plans/2026-11-24-a4-a5-award-answers-and-frontend.md`, devlog `docs/devlog/2026-11-24_a4-a5-award-answers-and-frontend.md`): prompt **m4-v4** (award block header `AWARD (Industrial Court decision on one case)` + statutes applied, no jurisdiction / status / heading / parties; rule 9: an award is one case, say "in one case the court held ..."); `Citation` (`doc_type`, `case_name`, `award_number`, `award_date`, `paragraph`) and `Provision` award fields; check `award_rule_sentences` (evaluation only); frontend: award badge, case name on Sources cards, award source panel (details list, one-case note). Demo (DeepSeek, never report): award-as-rule sentences 23 (m4-v3) -> 0 (m4-v4). Backend 617 tests, frontend 61. Next: A6. Design choices: author chose reasoning paragraphs only, a separate award lane after the statute gate (max 2 award paragraphs, statutes never pushed out), citation "Award No. N of 2025, para P" with case names as published. Of 35 PDFs: 9 Malay and 7 unnumbered English are out; the file named 1912 holds Award 1895 of 2025; English venues KL 12, Perak 2, Johor, Penang, Kedah, Sabah, Sarawak 1 each. Privacy: author accepts names as published for a local FYP (mention in the report). Needs Dr Azam: privacy rule (DB would hold published award paragraphs, not only statutory text), thin Sabah/Sarawak spread.
## Architecture (deterministic Advanced RAG)
 
Offline indexing:
1. **Ingestion**: PyMuPDF text extraction, keep headings, numbering, page numbers.
2. **Chunking**: custom rule-based section parser. Boundary = subsection (smallest complete legal rule). Short undivided section = one chunk. No fixed-length splitters.
3. **Embedding**: bge-m3 (8192 token limit, dense + sparse, multilingual).
4. **Storage**: PostgreSQL + pgvector. Text, metadata and vector in one record.
Online query:
5. **Hybrid retrieval**: dense (bge-m3) + sparse (BM25), with metadata filter on jurisdiction and statute inside the SQL query.
6. **Reranking**: bge-reranker-large cross-encoder.
7. **Abstention gate**: reranker score threshold.
8. **Prompt + generation**: top chunks + query + fixed rules (advisory tone, answer only from context, no recommendations). Model: **DeepSeek hosted API (`deepseek-flash`) since 2026-11-26** (author's decision, for the remaining work and the final presentation); Qwen3-14B 4-bit on the HPC produced the earlier M4 results. No fine-tuning.
9. **Response**: answer and citations are **separate typed fields**. Citations built from chunk metadata.
 
Not allowed: agentic RAG, GraphRAG, Modular RAG, self-RAG. They make retrieval non-deterministic, which breaks citation traceability and makes RAGAS comparisons invalid. Cross-references are handled as metadata instead of a graph.
 
## Chunk schema (from CP1 Listing 1, field names are canonical)
 
```json
{
  "chunk_id": "EA1955_s59_1",
  "statute": "Employment Act 1955",
  "act_number": "Act 265",
  "part": "Part XII",
  "part_title": "Rest Day, Hours of Work, Holidays and Other Conditions of Service",
  "section": "59",
  "section_title": "Rest day",
  "subsection": "(1)",
  "citation": "Employment Act 1955, s. 59(1)",
  "content": "Every employee shall be allowed ... (embedded text, provisos kept)",
  "cross_references_internal": ["s. 37", "s. 60F"],
  "cross_references_external": ["Workmen's Compensation Act 1952 [Act 273]"],
  "jurisdiction": "Peninsular Malaysia and Labuan",
  "source_version": "as at 1 January 2023",
  "source_page": 53,
  "source_url": "https://lom.agc.gov.my/..."
}
```
 
Only `content` is embedded. Everything else is for filtering and citation.
 
Additional locked decisions:
- Use `cross_references_internal` exactly. No shorthand like `cross_refs`.
- Jurisdiction strings must be precise (EA = "Peninsular Malaysia and Labuan", never "Malaysia").
- Deleted/repealed sections stay as real chunks with `status: "deleted"`, `deleted_by`, `deleted_at`.
- Definition chunks (`'term' means ...`) get `chunk_type: "definition"` and are co-retrieved with parent context.
- `in_force_notes[]` holds verbatim footnote text for pending-amendment notes (IRA style).
- External cross-references are recorded so the system can say when an answer depends on a statute it does not hold.
- BM25 gets zero overlap on non-English input, so language detection at query entry is a required gate.
## Parser gotchas (high risk of silent failure)
 
- Provisos must stay attached to the subsection above them. A chunk that loses its proviso still produces a fluent, correctly cited, wrong answer.
- Omitted/deleted sections appear only as placeholders.
- EA 1955 First Schedule is a two-column table, not numbered sections.
- Page furniture detection must be **positional**, not frequency only (Sabah has 142 deleted-section lines that frequency detection would strip).
- Sarawak has a three-line header, needs a wider page-number detection window.
- Validation script: every section in the source's ARRANGEMENT OF SECTIONS must appear in at least one chunk. Hand-fix rare chunks where no rule fits.
## Tech stack
 
| Layer | Choice |
|---|---|
| PDF extraction | PyMuPDF |
| Chunking | Custom rule-based parser |
| Embedding | bge-m3 |
| Vector store | PostgreSQL + pgvector |
| Sparse | BM25 (bge-m3 learned sparse as alt config) |
| Reranker | bge-reranker-large |
| Generator | **DeepSeek hosted API (`deepseek-flash`)**, author's decision 2026-11-26 for remaining work and the final presentation. Earlier: Qwen3-14B AWQ 4-bit via vLLM on the Sunway HPC (Open OnDemand), still a config switch away |
| Orchestration | LangChain LCEL chain for generation (prompt, ChatOpenAI), not agents; retrieval is plain Python (M3) |
| Backend | FastAPI, typed Pydantic schemas, streaming of pipeline stages (not tokens) over server-sent events |
| Frontend | React + TypeScript (+ Tailwind, shadcn/ui) |
| Evaluation | RAGAS |
 
Hardware rules: the development GPU is an RTX 3070 Ti with 8 GB. Retrieval keeps bge-m3 and the reranker on it together (about 2.5 GB); never load the generator locally beside them. Generator is called through **one interface** so local / HPC / hosted API is a config switch, not a rewrite.
 
## Evaluation plan
 
- Gold set: 60 to 80 items (minimum 40 in-scope + 20 out-of-scope). Each item = question, reference answer, expected citations.
- Questions sourced externally (Dept of Labour FAQs, forums, HR sites), not written while reading the statute.
- Stratified by topic (wages, hours, leave, termination, dismissal), difficulty (single vs multi-provision), and scope (in vs out).
- RAGAS metrics reported separately: faithfulness, answer relevancy, context precision, context recall. Same judge model and prompts across all configs.
- Abstention: report % out-of-scope correctly declined and % in-scope wrongly declined.
- Manual citation inspection on a sample: displayed citation matches retrieved chunk and the real Act page.
- Config comparison: dense only vs hybrid vs hybrid + rerank; generators compared on identical retrieval.
## Frontend (after the response schema is stable)
 
- Landing: single query box, 4 suggested topics, sidebar with history stored in the **browser only**.
- Answer view: plain-language prose with inline numbered markers + Sources block (Act, section, heading).
- Source panel: full provision text including provisos, fetched live from the corpus.
- Abstention state: informational notice, not an error. Lists covered statutes, points to Dept of Labour.
- Help/FAQ: states which statutes apply to which territory.
- Disclaimer: legal information, not legal advice.
- **Simplified 2026-11-04 (author's decision):** M6 builds one page only: region dropdown, question box, answer with markers, Sources, single-chunk source panel, abstention / error states, disclaimer. Uses `POST /api/ask` (not the stream). **Deferred, not removed:** suggested topics, Help/FAQ page, full-section source view. **History sidebar and chat layout restored 2026-11-11 (author's decision).** Plan amendment at the end of `docs/plans/2026-11-01-m6-frontend.md`.
## Privacy and ethics
 
No accounts, no personal data, no server-side conversation storage. DB holds only statutory text. Prompt forbids recommending a course of action.
 

## Scope discipline
 
Deferred to future work: Bahasa Malaysia, case law beyond Industrial Court awards, extra statutes, agentic/graph retrieval, production deployment. Do not add features quietly.
- **Decisions (changed 2026-11-26):** the author makes all remaining design and finalisation decisions; no supervisor approval is needed. Items marked "needs Dr Azam" / "tell Dr Azam" elsewhere in this file and in `docs/` are now the author's decisions. Bring them to the author with a recommendation; the author may still choose to inform Dr Azam.
 
## Current status (update as work progresses)
 
- **Code simplification R1 to R5 (2026-11-27, branch `cleanup-r1-r5`, devlog `docs/devlog/2026-11-27_code-simplification-r1-r5.md`):** docs and comments corrected, unused config keys removed (`follow_amendment_links`, `prefer_in_force_wording`, `normalise_section_case`, `sections_path`, `evaluation.metrics`; expansion always runs), `scripts/README.md` map, experiment-only modules marked (option B: not moved), 4 unused npm packages removed, `src/chunk_text.py` is the one text BM25 and the reranker read. Behaviour unchanged: gold v1 records 231/231 identical to `2026-11-27_retrieval_records_baseline-pre-cleanup.jsonl`; backend 642 tests, frontend 61. Kept on purpose: old-index compatibility code (finding 9), no config helper (15). Next: R6 (award lane reuses the query vector; measure latency, check award equivalence), R7 later. Files waiting for the author to delete: listed in the devlog Section 4.
- Phase: M1 ingestion, M2 indexing, M3 retrieval, M4 generation and M5 API **complete** (2026-10-29). M5 is on `main` by fast-forward (no merge commit; `main` = `origin/m5-api` at `4d4e24e`), Reviewed 2026-11-01 (branch `m5-review-fixes`, devlog Section 12): 7 of 10 findings fixed (query text in logs, abstention needing generator settings, JSON 500 with CORS, missing setting = 503, `Provision` gains `chapter`/`commencement` fields); tests 482, live smoke 7/7 on Linux. Next: M6 frontend, **scope simplified 2026-11-04** (one page over `POST /api/ask`, no SSE, routing or history; see the plan's "Amendment 2026-11-04", which replaces Tasks 3 to 11; tell Dr Azam about the deferred history / topics / Help items). Original plan `docs/plans/2026-11-01-m6-frontend.md` (approved 2026-11-01: shadcn/ui + Tailwind 4 on Vite/React, GPT-style layout; **interface only, no extra frontend features**; no follow-ups, one question per history entry; region required via dropdown; debug details only with `?debug=1`). RAGAS answer metrics when Dr Azam names the judge model.
- **DeepSeek is the generator for all remaining work and the final presentation (author's decision 2026-11-26, devlog `docs/devlog/2026-11-26_generator-decision-deepseek.md`).** Consequences: every reported answer-level result must come from DeepSeek runs (re-run gold v1 answers on m4-v4; A6 on DeepSeek); the Qwen3-14B m4-v2 results stay as the earlier baseline, labelled by generator, never mixed into DeepSeek tables; record model name and run date with every run (a hosted model can change server-side); queries and context go to an external API (say so in the report); RAGAS judge should not be DeepSeek itself. **Repeat run 2026-11-27** (same retrieval and prompt): status 76/77 the same, answer text identical in 0/45, cited set the same in 33/45, so DeepSeek is not deterministic at temperature 0 / seed 0 (report this; devlog `2026-11-27_sarawak-superseded-fix-and-repeat-run.md`). Gold v1 DeepSeek m4-v4: in scope answered 43/54 (repeat 44/54), out of scope not answered 18/20, expected provision cited 42/43. Plans waiting for the author: `docs/plans/2026-11-27-s2-definition-expansion.md` (JTKSM-16), `docs/plans/2026-11-27-gold-set-v2.md`. Earlier note: **Generator switched to DeepSeek (2026-11-06, frontend development only):** `config.yaml` `generation` now points at the DeepSeek API (`DEEPSEEK_BASE_URL`, `DEEPSEEK_API_KEY` in `.env`, `cookie_env: null`, `model: deepseek-flash`); switch-back values are in a config comment. All reported M4 numbers are Qwen3-14B on the HPC; never mix DeepSeek answers into results without Dr Azam's agreement. `llm.py` fix: the OOD login hook runs only when a cookie is set, and `list_models` sends the Bearer key. M6 progress (2026-11-11): one-page app done (answer view, notices, source panel with status banners), then the author brought back the history sidebar and chat layout (plan "Amendment 2026-11-11"); 29 frontend tests. Devlogs `2026-11-06_m6-frontend-and-hosted-generator.md`, `2026-11-11_m6-answer-view-and-source-panel.md`.
- **2026-11-12 (plan `docs/plans/2026-11-12-answer-structure-and-source-panel.md`, devlog `docs/devlog/2026-11-12_answer-structure-and-retrieval-relevance.md`):** prompt **m4-v3** (direct answer, `## ` sections, only sources that bear on the question, `LIMITS:` line -> new field `GeneratedAnswer.limits`); frontend renders headings/lists, limits callout, side-by-side source panel (>= 1024 px, sheet below) with sentence highlight and previous/next, chips with section reference. Retrieval investigation: dismissal/notice questions miss EA s.12/s.13 because the reranker prefers text saying "dismiss ... without notice" (s.14(1), s.81C); no tested deterministic change fixes it; `retrieval.context_min_ratio` cut-off exists but is off (hit@5 0.926 -> 0.852). M4 numbers remain m4-v2; m4-v3 not run on the gold set. Options for Dr Azam in the devlog Section 4.
- **M6 wrapped up (2026-11-13, devlog `docs/devlog/2026-11-13_m6-wrap-up.md`):** final run of 8 demo questions through the real API (`python -m scripts.frontend_demo_run`, 8/8: no region leak, markers and citations match, provisions open), responses rendered in `DemoRun.test.tsx`; frontend 55 tests; README "Frontend" updated; unused `getMeta` removed. Left: the author's visual check and report screenshots. `m6-frontend` merged into `main` (both at `3807428`, 2026-11-16).
- M5 (2026-10-28/29, plan `docs/plans/2026-10-28-m5-api.md`, devlog `docs/devlog/2026-10-28_m5-api.md`): `src/api/` = FastAPI over `Engine` (Retriever + answerer built on first use, lock around retrieval, one worker). Endpoints `/api/health`, `/api/meta`, `POST /api/ask` (returns `GeneratedAnswer` unchanged), `POST /api/ask/stream` (SSE stages: stage, retrieval, stage, answer or error; not tokens), `/api/provisions/{chunk_id}` (full chunk + `section_chunk_ids`). Fixed config `hybrid_rerank`, gate on; no mode/threshold in the API. Abstention is 200; expired OOD cookie 503, other generator error 502, fixed public messages. Never logs query or answer text. CORS `http://localhost:5173` only. Run: `docker compose run --rm -p 127.0.0.1:8000:8000 ml uvicorn src.api.app:build --factory --host 0.0.0.0 --port 8000 --workers 1`. Smoke: `python -m src.api.smoke` (7/7). Cookie refresh steps in the devlog Section 7 (replace only `OOD_COOKIE_SECRET=`, keep `GENERATOR_BASE_URL=`).
- M4 (2026-10-21, plan `docs/plans/2026-10-21-m4-generation.md`, devlog `docs/devlog/2026-10-21_m4-generation.md`): `src/generation/` = `Answerer.answer(RetrievalResult) -> GeneratedAnswer`. Fixed LangChain chain `PROMPT | ChatOpenAI`; numbered blocks with metadata headers; model cites only `[n]`, `citations.py` copies citation fields from block metadata; gate abstention makes no model call; model may reply `INSUFFICIENT_CONTEXT` (status `insufficient_context`). Generator: vLLM `Qwen/Qwen3-14B-AWQ` on Sunway HPC via Open OnDemand proxy, auth by session cookie (`.env`: `GENERATOR_BASE_URL` ending `/v1`, `OOD_COOKIE_SECRET`); expired cookie = 302 -> `SessionExpired`, batch run resumes. Temperature 0, seed 0, thinking off. Check: `python -m src.generation.check`; smoke `python -m src.generation.smoke` (7/7); batch `python -m src.generation.run <retrieval.jsonl> <answers.jsonl>`. Prompt `m4-v2` (rule 5: DELETED / NOT YET IN FORCE is not current law; `non_current_citations` check), added after a code review also found the sentinel-after-text bug. Gold v1 run (m4-v2): 49 answered / 21 gate abstained / 7 model refused; out of scope not answered 18/20 (gate 13 + model 5), in scope 8/54; 0 invalid markers, 0 region leaks, 0 answered without citation; model names sections in prose in 9/49 (rule 3); non-current law cited in 4 (SWK-184 and SWK-152 still wrong). Manual read of 10 on m4-v1: citations 10/10 match, content wrong or partly wrong in 3; under m4-v2 JPPM-003 still wrong. First run kept as `data/eval/runs/2026-10-21_answers_m4-v1.jsonl`. Deferred minor review findings: devlog Section 5.
- EA regulations added 2026-10-16 (author's decision; report to Dr Azam). Overtime Regulations (2 chunks, `OT1980_r2` = 104 hours) and Termination and Lay-Off Benefits Regulations (43 chunks, `TLB1980_r6_1` = rates). Registry: `doc_type: subsidiary`, `parent`, `provision_label: reg.`, `inline_titles`, `page_numbers: pdf_index` (no printed pages), `declared_sections` (overtime regs have no contents page). Corpus 1,897 chunks, index `459843bf28ba`; existing chunks unchanged except `A1754_s1` lost a self-reference in `cross_references_external` (bug fix). Re-run on gold v1: hybrid + rerank hit@5 0.926, MRR 0.793, AUC 0.918, **5-fold 60% out-of-scope declined** (was 70%) / 11% in-scope wrongly declined; JPPM-013 and RDT-009 now pass the gate on near-miss matches with TLB reg. 15(3) and 11(1). Threshold unchanged (0.0325). Gold v1 has no in-scope Peninsular regulation question, so it shows the cost, not the benefit. Sabah / Sarawak equivalents not held (SBH-073, SWK-033 stay external). Devlog `docs/devlog/2026-10-16_ea-regulations.md`, plan `docs/plans/2026-10-16-ea-regulations.md`.
- Gold set v1: `data/eval/gold_set.jsonl`, 77 items (54 in scope: Peninsular 19, IRA 6, Sarawak 13, Sabah 11, no region 5; 3 external; 20 out of scope), from official JTKSM / JPPM / JTK Sarawak / JTK Sabah FAQs and Reddit posts. Per-item corpus check in `data/eval/gold_review.json`; candidates in `data/eval/faq_candidates_all.csv`. 15 reference answers were rewritten by Claude and still need the author's reading. Do not edit v1 after seeing answer-level results except for documented errors.
- Retrieval evaluation: `python -m src.evaluation.retrieval_eval` (results in `data/eval/runs/`). Hybrid + rerank best: hit@5 0.926, MRR 0.802, recall 0.837; abstention AUC 0.936, 5-fold 70% out-of-scope declined / 11% in-scope wrongly declined (report the 5-fold figures). Thresholds in config calibrated on the gold set (rerank 0.0325). Devlog: `docs/devlog/2026-10-10_gold-set-and-retrieval-eval.md`.
- Pending decision (author thinking, then Dr Azam): two-signal abstention gate. Long scenario questions get low cross-encoder scores even when retrieval is right (median 0.117 for >25 words vs 0.908 for <=15). Rule "answer if reranker >= threshold OR dense cosine above the highest out-of-scope training score" cut 5-fold wrong declines from 11% to 6% with out-of-scope declines unchanged at 70%. Not adopted: CLAUDE.md defines the gate on the reranker score, and 20 out-of-scope items is thin evidence. Devlog `2026-10-10_gold-set-and-retrieval-eval.md` Section 9; script `scripts/exp_gate_amendments.py`. **Query rewrite experiment (2026-10-21, offline, devlog `docs/devlog/2026-10-21_query-rewrite-experiment.md`, plan `docs/plans/2026-10-21-query-rewrite-experiment.md`, branch `exp-query-rewrite`):** Qwen3 rewrites the question before retrieval (author's prompt plus "Write the rewritten question in English"; without that line 82/97 rewrites came out in Malay). 5 gate rules tuned 5-fold with out-of-scope declined >= 70%. In-scope wrongly declined: baseline 16.7%, rewrite-only 3.7% (informal 60% -> 20%, official-Malay 100% -> 10.5%) but rewrite hit@5 0.833 vs 0.926; max, or_strict and band made identical decisions (tuned rewrite threshold = original threshold in every fold) and differ only in chunk source: "original first, else rewrite" 13.0% with 45/54 passes on an expected chunk (2 without) vs max 42/54. Out-of-scope passes mostly end as INSUFFICIENT_CONTEXT; SWK-064 (rewrite), SWK-069 and SWK-092 (original wording) were answered from wrong provisions; external SWK-033 is answered wrongly on the original wording and correctly ("not in the sources") on the rewrite. 21/97 rewrites add Act names the user did not state. **Prompt v3 (author agreed):** added "Do NOT name an Act or section that the user did not state" (Act additions 21 -> 0, number flags 17 -> 8, rewrite hit@5 0.852); re-run: rewrite-only 7.4% wrongly declined (75% out-of-scope declined, but worse out-of-scope answers: SWK-089 wrong, SWK-092 answered), original-first 11.1% (6/54), same out-of-scope passes as baseline, but rescued JTKSM-07 is a confident wrong answer (high earners "eligible" for overtime; First Schedule not retrieved). v2 run files kept with suffix `_prompt-v2`. **Author's preference: "original first, else rewrite" with prompt v3.** Not adopted: needs Dr Azam (changes retrieval and the language gate); if adopted, report rescued questions separately.
- **Sarawak superseded marking FIXED 2026-11-27** (devlog `docs/devlog/2026-11-27_sarawak-superseded-fix-and-repeat-run.md`, note `docs/investigations/2026-11-24_sarawak-superseded-chunks.md`): an unsplit A1754 chunk now links only the subsections its instructions name (`named_targets`; quoted new wording ignored; "inserting after subsection (N)" and marginal-note-only changes link nothing; a named subsection the section lacks falls back to the whole section). Superseded 138 -> 74, deleted by A1754 29 -> 32, no content change; index `f31a260399bd` (all 3,040 vectors reused); gold v1 ranked lists and gate identical, only Sarawak `final` contexts changed (21 records), context precision up (hybrid_rerank 0.210 -> 0.216), hit@5 / MRR / recall unchanged. Committed processed files keep CRLF line endings (written on Windows); the pipeline on Linux writes LF, so convert before committing or the whole file shows as changed.
- Data issues found (to fix): citation label names a whole subsection after a mid-sentence definition (EA s.37(1)); EA s.1(2) says Peninsular only (Labuan basis not in corpus); termination-benefit rates and the overtime limit: Peninsular regulations now held (2026-10-16), Sabah and Sarawak equivalents not held, and the empowering sections still have empty `cross_references_external`.
- M3 (2026-10-10, plan `docs/plans/2026-10-10-m3-retrieval.md`, devlog `docs/devlog/2026-10-10_m3-retrieval.md`): `src/retrieval/pipeline.py` `Retriever.retrieve(query, region, mode, gate)` = language gate (word share, mixed English/Malay passes) -> dense (placeholders excluded) + BM25 -> RRF -> reranker (citation + title + content, sliding window) -> per-mode abstention gate -> expansion (amendment links both ways, same-section definitions except s.2, cap 12). Modes `dense` / `hybrid` / `hybrid_rerank` for the config comparison. Smoke: `python -m src.retrieval.smoke` (12/12). Batch: `python -m src.retrieval.run`. Thresholds in config are PROVISIONAL (dev list, never report); calibrate on the gold set with `scripts/calibrate.py`, same rule for every mode (plan Section 7a). Finding: on full sentences dense separated in/out of scope as well as the reranker (AUC 0.967 vs 0.960, n = 25), so the earlier "only the reranker can gate" note is not supported.
- M2 indexing: `docker compose up -d` (PostgreSQL + pgvector; host port 5433 since 2026-11-24, `GETRIGHT_DB_PORT`, because another project uses 5432), then `docker compose run --rm ml python -m src.indexing.build` and `... src.indexing.smoke`. 1,852 chunks, bge-m3 1,024-dim, exact cosine search filtered in SQL, BM25 over citation + title + content. Smoke checks 7/7. All Python runs in the `ml` container (originally because Windows Smart App Control blocked native DLLs; kept on Linux so local and HPC share one image). `COMPOSE_PROJECT_NAME=fyp-employment-law-chatbot` in `.env` keeps the existing volume names. `data/processed/chunks.jsonl`, `toc_inventory.jsonl` and `ingestion_report.json` are tracked in git (since 2026-11-01); recovery steps in README "Recovery". Devlog: `docs/devlog/2026-10-08_m2-indexing.md`.
- Hand tools: `scripts/search.py`, `scripts/compare.py` (web page, 4 methods side by side; not the M3 pipeline), `scripts/ask.py` (M4 dev console on port 8001: Ask tab = live retrieval + generation with sources and checks; Gold run tab = saved answers beside the gold reference; `docker compose run --rm -p 127.0.0.1:8001:8001 ml python scripts/ask.py`). Devlog: `docs/devlog/2026-10-09_retrieval-exploration.md`.
- Run it: `python -m src.ingestion.pipeline` writes `data/processed/chunks.jsonl`, `toc_inventory.jsonl` and `ingestion_report.json`; exits 1 if validation finds problems.
- Result: 1,852 chunks (EA 370, IRA 273, Sabah 627, Sarawak 435, A1754 147). All 721 listed sections and every schedule have chunks; validation clean. Formula fractions are rebuilt from drawn bars (`monthly rate of pay / 26`).
- Manual audit done 2026-10-08: 60 chunks (seed 42, stratified) checked against the PDFs, 60/60 on content, boundaries and page numbers (`data/eval/chunk_audit_sample.csv`, devlog Section 14).
- Act A1753 (Sabah amendment) checked and deliberately not indexed: the Sabah text already includes it (config.yaml, devlog Section 13).
- Modules: `extract.py` (pages, furniture incl. three-line headers, footnotes), `toc.py` (inventory), `sections.py` (subsection chunks, definitions per term, placeholders), `schedules.py` (coverage tables from coordinates), `amendments.py` (A1754 chunks + links to Cap. 76), `validate.py`, `pipeline.py`.
- Sarawak: Cap. 76 chunks amended by A1754 are `superseded` with `amended_by` links (74 since the 2026-11-27 fix, was 138); deleted by A1754 are `deleted` (32, was 29). A1754 s.52 (Part IVa) is `not_yet_in_force`.
- Check by hand once: the 8 inferred section titles in `ingestion_report.json` (all verified 2026-10-08), and a sample of A1754 links.
- Open items: ask Dr Azam about k-fold threshold calibration and the 10% in-scope budget, the RAGAS judge model, the termination-benefit and overtime regulations now indexed (and whether to find the Sabah / Sarawak equivalents), find P.U. (A) 92/11 to confirm the termination text's currency, the Labuan basis, and keeping gold item JTKSM-68 (inference); check IRA s.33B chunking against the PDF; confirm Act A1754 commencement against the P.U. gazette; settle Sarawak handling with Dr Azam; Sarawak has no Part III anywhere in the 2006 text (source fact, worth mentioning).
- Deferred (in `docs/chunk_schema.md`): LIST OF AMENDMENTS provenance tables; EA Second Schedule is a three-column table chunked as plain text.
- Other context docs: **`docs/system-guide.md`** (2026-11-27: every stage, setting, threshold and metric, how to run and change it; update it when a number or stage changes), `docs/chunk_schema.md`, `docs/plans/`, `docs/devlog/` (one English log per working session, written as source material for the CP2 report: decisions, problems and fixes, evidence, numbers).
## How to work with me
 
- Plan first, then TDD (Superpowers workflow).
- Plain, concise explanations. No em dashes.
- When a decision changes, update this file or `docs/` so the next session knows. 
## File safety
- Never delete files or folders. If something needs removing, tell me the exact path and I'll delete it myself.
- Never use wildcards (*) in any command that moves or deletes files.
- Development moved to Linux (WSL 2) on 2026-11-01; the repo is at `/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant`. Prefer `./` relative paths.