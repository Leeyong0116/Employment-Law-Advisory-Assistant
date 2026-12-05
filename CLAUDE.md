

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
| National Wages Consultative Council Act 2011 (Act 732) | Whole of Malaysia | JTKSM (reprint) | Reprint as at 1 Aug 2015, no amendments listed (text identical to 2011). Added 2026-11-30 |
| National Wages Consultative Council (Amendment) Act 2025 (Act A1748) | Whole of Malaysia | AGC | Amending instrument, in force 1 Aug 2025 (Ministry statement; P.U. (B) not located). Added 2026-11-30 |
| Minimum Wages Order 2024 (P.U. (A) 376) | Whole of Malaysia | AGC | As gazetted 4 Dec 2024; para 4 (RM1,500, 1 Feb to 31 Jul 2025) superseded by para 5; verified 30 Nov 2026. Added 2026-11-30 |
 
Rules:
- Sarawak principal text and Act A1754 are indexed as **separate documents**, linked in metadata, so an amended provision is retrieved with its amendment. Do NOT build a merged consolidated text. Example: Sarawak s.84 says 60 days maternity leave, but A1754 changed it to 98.
- Every chunk stores its consolidation date and source page/URL.
- Out of scope for the corpus: older Minimum Wages Orders (the 2024 Order is in, added 2026-11-30 by the author's decision), EPF Act, SOCSO Act, Minimum Retirement Age Act, Workmen's Compensation Act, Children and Young Persons Act, higher-court judgments (High Court, Court of Appeal, Federal Court), Labour Court decisions.
- **Changed (agreed with Dr Azam, recorded 2026-10-16):** Industrial Court awards are IN scope. 19 English awards with numbered paragraphs (of 35 PDFs in `data/raw/court case/`; 9 Malay and 7 unnumbered left out), 1,143 reasoning-paragraph chunks in `data/processed/award_chunks.jsonl` (`ICA2025_<no>_p<para>`, cited "Award No. N of 2025, para P", case names as published), never in `chunks.jsonl`. Design `docs/superpowers/specs/2026-11-13-industrial-court-awards-design.md`; built A1 to A5 (history in `docs/status-history.md`). Rules: gold questions come from Q&A sources, never written from an award; a gold item may expect an award paragraph (gold v2; v1 stays the statute-only baseline). Separate award lane after the statute gate, max 2 paragraphs, statutes never pushed out; awards applying the EA (1821, 1942) never shown for Sabah / Sarawak.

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
 
No accounts, no personal data, no server-side conversation storage. The DB holds statutory text and published Industrial Court award paragraphs (party names as published; the author accepted this for a local FYP, to be stated in the report). Questions and retrieved context are sent to the DeepSeek API. The API never logs query or answer text. Prompt forbids recommending a course of action.
 

## Scope discipline
 
Deferred to future work: Bahasa Malaysia, case law beyond Industrial Court awards, extra statutes, agentic/graph retrieval, production deployment. Do not add features quietly.
- **Decisions (changed 2026-11-26):** the author makes all remaining design and finalisation decisions; no supervisor approval is needed. Items marked "needs Dr Azam" / "tell Dr Azam" elsewhere in this file and in `docs/` are now the author's decisions. Bring them to the author with a recommendation; the author may still choose to inform Dr Azam.
 
## Current status (update as work progresses)

Full milestone history: `docs/status-history.md`. How everything works, every number and command: `docs/system-guide.md`. Per-session detail: `docs/devlog/`.

- **Branches:** **`main` is frozen at tag `rag-freeze-final-2026-12-02`** (2026-12-02): the prompt branches `prompt-m4-v7` -> `prompt-m4-v6-fmt` -> `prompt-m4-v6-layout` were fast-forwarded into `main`. The deployed prompt is m4-v6-layout (the author's explicit decision, overriding the pre-registered rule). Earlier freeze tags kept: `rag-freeze-2026-12-02` (`89f4272`, retrieval architecture) and `rag-freeze-2026-11-30` (`d4b8b0f`). **No changes except evaluation and the report** (no prompt optimisation, no architecture change unless the evaluation finds a material defect). Fresh session: read `docs/HANDOVER.md` first.
- **Follow-up questions (2026-11-30, plan `docs/plans/2026-11-30-follow-up-questions.md`, devlog `docs/devlog/2026-11-30_follow-up-questions.md`, with a review guide):** conversations in the browser; a follow-up carries at most 2 earlier turns (question, answer cut to 1,000 characters, citation labels), used **only** to resolve references. One resolver call (`src/generation/condense.py`): KEEP (the exact text, decided by code), REWRITE (rule-based checks: no added number, Act or section; at most 300 characters) or UNCLEAR (nothing searched, "please ask the full question"). No history means no call: the single-turn path is unchanged (77/77 gold v2 retrieval identical, 0 resolver calls). The language gate runs on the raw text. `interpreted_as` is shown. A territory named in a follow-up gives a notice, not a search. Independence test 75/77 KEEP (97.4%). Live 12 conversations: 5 answered as intended, 3 as designed (KEEP, language, UNCLEAR), 3 correctly interpreted but gate-declined, 1 out of scope (EPF). Final review: an unreadable resolver reply is UNCLEAR (never searched); a turn without an answer is still sent as history. Backend 682, frontend 72.
- **Prompt m4-v5 (2026-12-01, merged into `main`; devlog `docs/devlog/2026-12-01_prompt-m4-v5.md`, from `docs/investigations/2026-11-30_dismissal-answer-quality.md`):** the user's viewpoint, conditions as conditions, rule 10 (a missing source is never missing law: "GetRight did not find"), steps the sources provide for, a `LIMITS:` clarification question and a `FOLLOW-UPS:` line, both **only when needed** (revised 2026-12-01 after the mandatory draft asked in 53/53), giving `follow_up_questions` (at most 3) shown as `QuestionChips` that fill the question box. Gold v2 vs m4-v4 on the same retrieval: in scope 49/60 vs 49/60, out of scope not answered 13/14 vs 13/14, expected cited 48/49 vs 48/49, 0 leaks / invalid markers; 165 vs 196 words; "you" 34 vs 4; clarification 9/50, suggestions 16/50. m4-v4 stays the recorded baseline. Backend 689, frontend 75.
- **Generator thinking (2026-12-01, merged into `main`, devlog `docs/devlog/2026-12-01_generator-thinking.md`):** DeepSeek thinks by default; the old `enable_thinking: false` was a Qwen switch DeepSeek ignores, so **every DeepSeek run so far had thinking on**. Now `generation.extra_body` (provider body from config) and `resolver_overrides`; every answer records `extra_body`, `reasoning_tokens`, `latency_ms`. Gold v2 m4-v5, same retrieval: thinking off median 13.6 s to 2.0 s, P95 35 s to 4 s, cost about 35%, but 6 more answers instead of INSUFFICIENT_CONTEXT, section names in prose 8 vs 0, LIMITS 52/58 vs 6/58: **answers keep thinking on**. Resolver: same accuracy (74/77 KEEP both), median 649 to 426 ms: **resolver thinking off** (author approved 2026-12-01: reliability before speed). Known limits: answer latency 10 to 30 s; an occasional empty reply fails closed (502, user resends; not retried). Backend 694, frontend 75.
- **Query understanding (2026-12-01, merged into `main` 2026-12-02; plan `docs/plans/2026-12-01-query-understanding.md`, devlog `docs/devlog/2026-12-01_query-understanding.md`):** every English query, the first included, goes through the resolver (thinking off) before retrieval: spelling, abbreviations (MC, OT), everyday words to the words of employment law, references in follow-ups; every fact kept, no number dropped or added. Switch `api.query_understanding` (**true**; false = the frozen single-turn path). Retrieval uses the understood question; generation gets both (prompt **m4-v6**, the user's own words added only when they differ). Noisy everyday set `data/eval/noisy_set_v1.jsonl` (30 in / 10 out of scope, synthetic, frozen `ccd409b`). Results at gate 0.0325: gold v2 hit@5 0.900 to 0.900, wrongly declined 7/60 to 7/60, out of scope accepted 4/14 to 4/14; noisy hit@5 0.833 to 0.933, wrongly declined 6/30 to 2/30, out of scope 2/10 to 2/10; 34 rewrites read, 0 changed facts; answers no worse on any check; follow-up conversations 11/11 the same, but 2/77 standalone questions inside a conversation now get a clarification request (literal number check); added median 0.7 s. All pre-fixed criteria met: adopted. Backend 706, frontend 75.
- **Clarification, honest declines, freeze (2026-12-01 / 12-02, devlog `docs/devlog/2026-12-02_final-abstention-and-freeze.md`, investigation `docs/investigations/2026-12-01_gate-and-reranker.md`):** resolver KEEP only for legal wording (salary to wages even when spelled right); new CLARIFY (two materially different legal meanings, e.g. "cut my salary": options as QuestionChips, nothing searched, reason `clarify`); decline message "No matching provision found" with the statutes in a collapsible list. A recovery retry was built and **removed** (author 2026-12-02). Approach B (gate 0.00157) not adopted (1 wrong answer, 1 off-topic out-of-scope answer in 11); bge-reranker-v2-m3 not adopted (no everyday-language gain). Final check: regression cases 11/11 (twice); gold v2 hit@5 0.900, wrongly declined 7/60, out of scope passing 3/14; noisy hit@5 0.933, wrongly declined 1/30, out of scope passing 3/10 (refused by the model); CLARIFY 0/117. Backend 699, frontend 76. **Post-freeze fix 2026-12-02** (same devlog, Section 9): a meaning picked from a clarification flipped in the next follow-up ("cut" deduction became reduction); fixed by sending the clarify options as that turn's history answer (frontend `historyFor`) and resolver rules (the earlier conversation decides; a chosen meaning carries over). Multi-turn regression 15/15; independence leaks unchanged (3 to 4, variance). EA s.24(8) 50% limit has exceptions in s.24(9), which a broad answer can omit (limit recorded). Backend 700, frontend 77.
- **Answer readability experiment (2026-12-02, branch `prompt-m4-v7`, plan `docs/plans/2026-12-02-answer-readability-two-shot.md`, devlog `docs/devlog/2026-12-02_answer-readability-two-shot.md`):**
  - **Built:** the frontend renders bold and tables (citation chips per cell); the uncited count checks each table value cell; prompts m4-v8.2 and m4-v8.2-2shot (`generation.few_shot`), after two recorded revisions.
  - **Selected on the dev set** against m4-v7: **m4-v8.2-2shot**, with `few_shot: true` on the branch. The preference read was AI-assisted, not human (ChatGPT 10/15, Claude 15/20) and not truly blind. Record: `data/eval/runs/2026-12-02_prompt_dev_decision.md`.
  - **Gold v2 final run against m4-v6** (2 runs, identical contexts, `data/eval/runs/2026-12-02_prompt_gold-v2_final_report.md`):
    - statuses identical between runs;
    - expected cited 98/104 vs 94/104; latency 6.5 vs 11.4 s;
    - but JPPM-013 is answered off-topic in 2/2 two-shot runs (out of scope 4/28 vs 2/28);
    - words +53% with more repetition.
  - **Claude's recommendation (after seeing gold v2):** keep m4-v6 on `main`; merge only the rendering and the checker (`7de423f`).
  - **Waiting:** the author's merge decision.
  - Backend 737, frontend 83.
- **Prompt formatting experiments, closed (2026-12-02; devlogs `docs/devlog/2026-12-02_answer-readability-two-shot.md` and `docs/devlog/2026-12-02_m4-v6-formatting-only.md`):**
  - **m4-v8.2-2shot:** gold v2, JPPM-013 answered off-topic in 2/2 runs, +53% words.
  - **m4-v6-fmt:** 2 dropped conditions, 1 status flip.
  - **m4-v6-layout, the final experiment** (`data/eval/runs/2026-12-02_prompt_dev3_report.md`): no lost conditions, +12% words, appropriate tables, preferred. But an out-of-scope question (medical insurance) is answered in 2/2 runs where m4-v6 declines it.
  - **Outcome under the rules:** every arm failed its criteria. Looser formatting consistently moved the model from INSUFFICIENT_CONTEXT towards answering (a limitation for the report).
  - **Author's decision 2026-12-02:** **m4-v6-layout is deployed**, explicitly overriding the pre-registered rule (it did **not** pass all criteria: the medical-insurance out-of-scope answer, 2/2 runs). Record: `data/eval/runs/2026-12-02_prompt_final_decision.md`. Merged into `main` and frozen. No further prompt optimisation.
  - **Infrastructure kept on the branches:**
    - the frontend renders bold and tables (`7de423f`);
    - `generation.prompt_version` selects the served arm;
    - `scripts/prompt_experiment.py`.
- **Done:** M1 ingestion, M2 indexing, M3 retrieval, M4 generation, M5 API, M6 frontend, awards A1 to A5, Sarawak superseded fix (2026-11-27), cleanup R1 to R5 (2026-11-27, behaviour unchanged, 231/231 gold records identical), **minimum wages corpus (2026-11-30**, devlog `docs/devlog/2026-11-30_minimum-wages-corpus.md`): Act 732 (150 chunks, `NWCC2011_`), A1748 (2, supersedes only the s.2 "contract of service" definition), Minimum Wages Order 2024 (6, one per paragraph, `MWO2024_p<n>`, rate tables placed by position, para 4 superseded by para 5 with its dates as an in-force note); all 1,897 existing chunks byte-identical; registry options `wage_tables`, `split_subsections: false`, `status_overrides`.
- **Running configuration:** index `043b2e106d76` (2,055 statute + 1,143 award chunks; award BM25 byte-identical to before), mode `hybrid_rerank`, statute gate **0.01** (final FYP value, author's decision 2026-12-05, from the pre-registered A/B/C rescue-gate experiment; the calibrated value 0.0325 is the recorded A arm and the revert value; dense / hybrid 0.5598), award lane ON with threshold 0.2 (PROVISIONAL, never report), prompt **`m4-v6-layout`** (deployed 2026-12-02 by the author's explicit decision; `generation.prompt_version`; m4-v6 is the previous prompt, `m4-v4` the earlier recorded baseline), query understanding on (KEEP / REWRITE / CLARIFY / UNCLEAR, no recovery retry), generator DeepSeek `deepseek-flash` (thinking on for answers, off for the resolver since 2026-12-01) (author's decision 2026-11-26 for all remaining work and the presentation; Qwen3-14B on the HPC is one config switch away).
- **Retrieval (hybrid + rerank), index `043b2e106d76`, 2026-11-30:** gold v2 (`data/eval/gold_set_v2.jsonl` = v1 with the 6 minimum-wage items in scope, SWK-089 corrected for A1748): hit@5 0.900, MRR 0.766, recall_final 0.794, AUC 0.949, **5-fold 71% out of scope declined / 10% in scope wrongly declined**. Gold v1 labels on the same index: hit@5 0.907 (one regression: SBH-078, Act 732 s.43 outranks Sabah s.130J), AUC 0.802. Before the corpus change (index `f31a260399bd`, gold v1): hit@5 0.926, MRR 0.793, AUC 0.918, 5-fold 60% / 11%.
- **Thinking setting of every recorded run (checked 2026-12-01 from tokens per word):** all DeepSeek runs before 2026-12-01 (m4-v4 2026-11-26 / 11-27 / 11-30, m4-v5, the follow-up checks) ran with **thinking ON** (DeepSeek's default; the old Qwen switch was ignored). All Qwen3-14B runs (2026-10-21) ran with thinking **off**. Baseline files unchanged; label tables accordingly.
- **Answer baseline for the next change: gold v2, DeepSeek m4-v4 (thinking on), index `043b2e106d76` (2026-11-30):** in scope answered 49/60, out of scope not answered 13/14, expected provision cited 48/49, 0 region leaks / invalid markers; minimum-wage checks correct (RM1,700, RM8.72, para 4 never stated as current); SBH-078 now INSUFFICIENT_CONTEXT (recorded regression); apprentice question incomplete (A1748 not retrieved). Devlog `2026-11-30_minimum-wages-corpus.md` Sections 8 to 10.
- **Answers, gold v1, DeepSeek m4-v4 (2026-11-26, repeat 2026-11-27):** in scope answered 43/54 (repeat 44/54), out of scope not answered 18/20, expected provision cited 42/43, 0 region leaks, 0 invalid markers. Run before the Sarawak fix. Repeatability: status 76/77 the same, answer text identical 0/45, cited set the same 33/45 (DeepSeek is not deterministic at temperature 0 / seed 0; say so in the report). Qwen3-14B m4-v2 results (2026-10-21) are the earlier baseline: label by generator, never mix into DeepSeek tables.
- **Tests:** backend 700, frontend 77 (`main`, 2026-12-02); smokes index 9/9, retrieval 16/16, API 6/7 on 2026-12-02, twice: the stream check compares the citations of two separate DeepSeek calls (the stream answer also cited Sarawak s.84 beside A1754 s.24; both correct). Known flake, not a defect.
- **Waiting for the author:**
  - review `docs/plans/2026-11-27-s2-definition-expansion.md` (JTKSM-16: s.2 definitions are never added to the context);
  - the 4 decisions in `docs/plans/2026-11-27-gold-set-v2.md` (A6: gold v2, award threshold calibration);
  - the RAGAS judge model (not DeepSeek);
  - R6 (award lane reuses the query vector).
  - **Next phase (author, 2026-12-02):** final RAGAS evaluation (judge model to choose), manual legal answer review, usability testing, demo preparation, then the report. See `docs/HANDOVER.md`. The two-signal gate is not in scope.
  - demo laptop (16 GB RAM, no NVIDIA GPU): `docker-compose.yml` reserves an NVIDIA GPU for `ml`, so a CPU-only run needs an override file; CPU speed not measured.
  - After the s.2 change, re-run gold v1 answers once (covers the Sarawak fix too).
- **Final gate decision (author, 2026-12-05, plan `docs/plans/2026-12-05-rescue-gate.md`, devlog `docs/devlog/2026-12-05_rescue-gate-fresh-set.md`):** threshold 0.01 (B) adopted as the final FYP configuration; rescue check (C) rejected. Fresh set `data/eval/rescue_fresh_v1.jsonl` (frozen): in scope not answered 12/14 to 9/10, out of scope answered unchanged; gold v2 in scope answered 49 to 54. **Known limitation: GH-IS-09** answered wrongly (EA s.20 at reranker rank 13; generator states a negative), kept as a failing regression case, not fixed. **No further threshold tuning, gate experiments, retrieval or generator changes.** Applied on branch `gate-b-0.01`, not committed or pushed.
- **Not adopted (kept as evidence):** two-signal gate, query rewrite (author's preference: "original first, else rewrite"), `context_min_ratio` (off), always-normalise resolver (no KEEP, 2026-12-05, plan `docs/plans/2026-12-05-always-normalise.md`, devlog `docs/devlog/2026-12-05_always-normalise.md`: failed criteria 1, 2 and 6, with facts dropped, a reference removed and RO-10 out of scope answered; F5-fe gained, F4 still declined; not adopted by the author), Gemini query rewrite (`gemini-3.5-flash-lite`, 2026-12-05, exploratory on previously seen sets, closed by the author: devlog `docs/devlog/2026-12-05_gemini-query-rewrite.md`). Limits for the report: `docs/system-guide.md` Section 9.
- **Open data issues:**
  - `cross_references_external` lists every other statute a provision names, held or not (chunk metadata unchanged). **Fixed at answer time 2026-11-30:** `answer.py` drops a reference that exactly matches a registry `short_name` (optionally with its "[act_number]"), so held statutes no longer get "which GetRight does not hold";
  - EA s.37(1) citation label names the whole subsection after a mid-sentence definition;
  - empowering sections for the EA regulations have empty `cross_references_external`;
  - the Labuan basis is not in the corpus (EA s.1(2) says Peninsular only);
  - P.U. (A) 92/11 status unknown;
  - Sabah / Sarawak overtime and termination regulations not held;
  - check IRA s.33B chunking against the PDF;
  - confirm A1754 commencement against the gazette;
  - JTKSM-68 is an inference item;
  - 15 gold v1 reference answers rewritten by Claude still need the author's reading.
- **Gotchas:**
  - Everything Python runs in the `ml` container (`docker compose run --rm ml ...`). The database host port is 5433 (5432 belongs to another project).
  - The committed `data/processed/` files have CRLF line endings; the Linux pipeline writes LF, so convert before committing or every line shows as changed.
  - Files the container writes are root-owned: `chown 1000:1000` them.
- **Files waiting for the author to delete:**
  - `scripts/_tmp_flags.py`
  - `scripts/answer_check.py`
  - `frontend/src/components/ui/scroll-area.tsx`
  - `notebooks/.gitkeep`, `tests/integration/__init__.py`, `scripts/.gitkeep`, `frontend/.gitkeep`
  - `data/eval/runs/2026-11-24_retrieval_records.jsonl` and `2026-11-24_retrieval_report.json` (copies)

## How to work with me
 
- Plan first, then TDD (Superpowers workflow).
- Plain, concise explanations. No em dashes.
- When a decision changes, update this file or `docs/` so the next session knows. 
## File safety
- Never delete files or folders. If something needs removing, tell me the exact path and I'll delete it myself.
- Never use wildcards (*) in any command that moves or deletes files.
- Development moved to Linux (WSL 2) on 2026-11-01; the repo is at `/home/leeyong/projects/employment-chatbot/Employment-Law-Advisory-Assistant`. Prefer `./` relative paths.