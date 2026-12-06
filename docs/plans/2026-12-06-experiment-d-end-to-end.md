# Experiment D plan: end-to-end RAG evaluation of the frozen system (revised 2026-12-06)

**Status:** revision 2. It adds the author's conditions of 2026-12-06: the unseen set, the staged judge budget, the DeepSeek hard maximum, and the author's faithfulness comparison.
- **Not started.** No paid call yet, and no production change. Waiting for the author's final approval (Section 10).
- Revision 1 (the first proposal) was approved with conditions; this text replaces it.

**Purpose:** the final evaluation of the deployed system as a user meets it:

> language gate → query understanding → hybrid retrieval → reranker → gate 0.01 → award lane → DeepSeek answer → citations from chunk metadata

It is read-only and changes nothing. A **material defect** (Section 6) is reported first, and any fix is the author's decision.

## 1. The frozen system: values each run must match
These were computed read-only on 2026-12-06 and are checked again before every run. **Any difference stops the experiment.**

| Item | Frozen value |
|---|---|
| Branch, commit | `gate-b-0.01`, `59b3d8bf6c1b` |
| Working tree | Only `src/generation/prompt.py` differs from the commit: a trailing blank line, kept as is (diff sha256 starts `4eff3f3288d3ca04`). Every other tracked change must be absent, apart from documentation (`CLAUDE.md`, `docs/`). |
| `config/config.yaml` sha256 | `93bd24e7ac2d034471852ebe747f8e82ef777b878d1e0740ee3e3eb10e897720` |
| Answer prompt `m4-v6-layout`, template sha256 | `adab5b1628cdd1abf46be51641d2b1548086eaf5fd1d9bb0f912d28c9130ef41` |
| Resolver prompt, template sha256 | `fa313b772ef11e359731d5426367b300884ad7e418132b34b90d474d811b992d` |
| Index version | `043b2e106d76`: 2,055 statute + 1,143 award chunks, read from the database |
| Generation | `deepseek-flash`, thinking enabled, temperature 0, seed 0, max_tokens 1024, `few_shot` false |
| Resolver | Thinking disabled (`resolver_overrides`). `api.query_understanding` true. |
| Retrieval | `hybrid_rerank`, statute gate 0.01, award lane on (0.2) |
| Entry point | `Engine.ask(question, region, history)`: the code behind `POST /api/ask`. Run in the `ml` container. |

## 2. Dataset
| Stage | Set | Items (in / out / external) | sha256 (first 16) | Seen before? |
|---|---|---|---|---|
| 1 | `gold_set_v2.jsonl` | 77 (60 / 14 / 3) | `1ea84f069d90afae` | Yes: tuning set |
| 1 | `rescue_fresh_v1.jsonl` | 60 (40 / 9 / 11) | `171276ee00bee980` | Yes: once (gate B, 2026-12-05) |
| 1 | `noisy_set_v1.jsonl` | 40 (30 / 10) | `6226cd0679fa4b81` | Yes |
| 1 | Regression, single-turn (`REGRESSION` + GH-IS-09) | 12 | from the script | Yes |
| 1 | Regression, multi-turn (`FOLLOW_UP_REGRESSION`) | 3 cases × 5 repeats | from the script | Yes |
| 2 | **Unseen set `unseen_v1.jsonl`** (new; frozen 2026-12-06, full sha256 `3a7ee6bacd0944db5c52e74a0a9060e6320635e5c6b65f8e9bf6506323e767c7`) | 30 (22 / 3 / 5; borderline UN-21, UN-23) | `3a7ee6bacd0944db` | **No** |

**Watch cases,** reported one by one in both runs:
- **SWK-106:** the answer must keep the sole-proprietor condition;
- **JTKSM-68:** in scope, declined so far;
- **JPPM-013:** out of scope;
- **SBH-078:** in scope; the expected Sabah s.130J is outside the context.

**How the results are stated:**
- Stage 1 results are **previously seen** and are never reported as generalisation.
- Only the stage 2 set supports a claim about unseen questions, and only within its size (about 30 items, no significance).

### Unseen set: how it is built (before any evaluation)
1. **Collect.** I gather 40 candidate questions from public employment Q&A sources not used by any existing set, with each source's URL and access date. The sources are forum threads, HR or legal Q&A pages, and Department of Labour FAQs not already used.
   - The questions are copied as people asked them, never written while reading the statute.
   - Web searches contain only generic topic terms, nothing about the project.
2. **Check for overlap.** Every candidate is compared with all 189 existing questions (exact match and word overlap). A near-duplicate is dropped.
3. **Select.** A fixed rule keeps 30: a spread across wages, hours, leave, termination and dismissal; regions Peninsular, Sabah and Sarawak; and about 8 likely out of scope or external.
4. **Draft labels.** For each question I draft scope, region, expected chunk ids and a reference answer, by reading the statute text in `data/processed/chunks.jsonl`. The draft is marked as such. **The GetRight pipeline is never run on these questions before the freeze**, so the system cannot have influenced the labels.
5. **Independent review by the author.** The author accepts, corrects or rejects each label in `unseen_v1_review.md`. A rejected question is replaced from the reserve 10 by the same rule.
6. **Freeze.** The file is frozen and its sha256 recorded. Only then does stage 2 run.

The author may instead collect the questions themselves (stronger independence, more of the author's time). Decision in Section 10.

## 3. Execution sequence (exact order; stop points in bold)
| Step | What | Paid? |
|---|---|---|
| 0 | **Wait for the author's final approval of this plan** | No |
| U1 to U4 | Unseen set: collect, check overlap, select, draft labels; sent to the author | No (web searches only) |
| P1 | Check the frozen values (Section 1) and the dataset hashes; run the index and retrieval smoke tests. The API smoke is skipped because it calls DeepSeek. Read the DeepSeek balance; the balance endpoint is free. | No |
| R1 | Run 1, stage 1: 189 items through `Engine.ask`, 4 workers, fixed order. The DeepSeek guard is checked after every item. | DeepSeek |
| P2 | Check the frozen values again | No |
| R2 | Run 2, stage 1: same items, same order | DeepSeek |
| F | Multi-turn regression: 3 cases × 5 repeats, resolver only | DeepSeek |
| E1 | Offline evaluation of R1 and R2: measures A, B, C (Section 5); the material defect scan | No |
| J0 | **GPT-6.2 Sol judge trial on 3 questions** (Section 7) | OpenAI |
| — | **STOP: report the trial (temperature compatibility, real cost per question, projection) and wait for the author's revised budget** | — |
| J1 | Judge the remaining stage 1 items, only after approval and within the approved budget | OpenAI |
| M | Manual work: 30 citation-to-PDF checks; about 50-answer rubric; the author's 20-item faithfulness sheet prepared (blind to the judge's scores) | No |
| — | **Stage 2 starts only when the author has frozen `unseen_v1.jsonl`** | — |
| P3 | Check the frozen values again | No |
| R3, R4 | Two runs on the 30 unseen questions | DeepSeek |
| E2, J2 | Offline evaluation; judge, if within the approved budget | OpenAI |
| W | `REPORT.md`, with material legal defects first and aggregates after; the devlog | No |

## 4. Rubric (manual, the same as Experiment C)
**Per answered item:** score 1 to 5 on faithfulness, citation accuracy, completeness (against the reference answer), jurisdiction, relevance, clarity and tone. 5 is the default, and every deduction has a written reason.

**Per item verdict, one of:**
- correct and complete;
- correct but incomplete;
- unsupported claim;
- wrong;
- correct decline;
- wrongly declined;
- answered out of scope.

**Zero-tolerance flags:** a wrong number or period, a dropped proviso, wrong-region law, advice given, out of scope answered as if covered, a citation not matching its source page.

**Sample:** about 50 answered items from R1, by a fixed rule (every k-th answered item per set, in file order), plus all watch cases and all of stage 2.

## 5. Measures (all kept from revision 1)
**A. Abstention**, per set and run, split by where it happens (language gate, CLARIFY/UNCLEAR, score gate, model INSUFFICIENT_CONTEXT):
- out of scope correctly declined;
- in scope wrongly declined;
- the CLARIFY rate.

**B. Retrieval**, on items with expected chunk ids:
- hit@5, MRR, recall@5;
- ID-based context precision and recall (RAGAS, no judge).

**C. Generation checks (code):**
- expected provision cited;
- invalid markers and region leaks;
- uncited sentences by kind;
- section names in prose;
- truncation;
- numbers not in context (with thousands separators handled);
- repeatability between runs (status and cited set);
- latency per stage, median and P95;
- tokens and cost per answer.

**D. RAGAS with GPT-6.2 Sol as judge** (answered in-scope items with a reference answer; R1 only):
- faithfulness;
- answer relevancy (local bge-m3 embeddings, no cost);
- LLM context precision with reference;
- LLM context recall.

**E. Citation inspection:** 30 citations, stratified by statute, each checked three ways:
- the shown citation matches the retrieved chunk;
- the chunk text matches the PDF in `data/raw/`;
- the stored `source_page` is the right page.

**F. The judge against the author:**
- **Items:** 20 answered items, chosen by a fixed rule.
- **The author's reading:** each claim sentence is marked supported, partly supported or unsupported, without seeing the judge's scores.
- **Reported:** the judge's faithfulness score beside the author's supported share, with item-by-item agreement and the disagreements listed.

**Report order:**
1. Material legal defects, item by item (Section 6).
2. The watch cases.
3. The aggregate measures.

## 6. Controls
- **Read-only.**
  - No change to code, prompts, configuration, index, embeddings or the database.
  - The experiment scripts live only in the run folder and import production code unchanged.
  - DeepSeek token use is counted by a usage callback attached in the runner. This covers the resolver calls, which production does not record. It is evaluation-only and changes no production file.
- **Frozen checks:** before R1, R2 and R3 (Section 1). Any difference stops the experiment.
- **Material defects** (reported first, never fixed during the experiment):
  - a region leak;
  - a wrong number or period;
  - an invalid citation;
  - a citation not matching its source;
  - an out-of-scope answer stated as if covered;
  - a dropped proviso that changes the rule.
- **Fixed in advance:** item order, the sample rules and the measures. Nothing is added or dropped after seeing results.
- **Judge independence:** GPT-6.2 Sol is neither the generator (DeepSeek) nor the manual scorer (Claude).
- **Privacy:**
  - questions and contexts go to DeepSeek, as in production, and to OpenAI for judging, for evaluation only;
  - the keys are read from `.env` and never written down;
  - no personal data is in the sets.
- **Failures:** at most 2 retries per call, every failure recorded, nothing silently replaced.

## 7. Budget (USD; the guards stop the run)
**DeepSeek, hard maximum USD 1.30 for all DeepSeek calls in this experiment.**
- The guard prices every call at the **peak** rate (input 0.30, output 1.20 per million tokens), even if an off-peak discount applies.
- After every item it stops if **actual spend + projected spend for the remaining items > USD 1.30**. The projection uses the mean cost per item so far.

| Part | Calls | Expected (peak) | Worst (double tokens) |
|---|---|---:|---:|
| R1 + R2 (189 × 2) | about 378 resolver + about 300 answers | 0.65 | 1.30 |
| F (15 resolver) | 15 | 0.01 | 0.01 |
| R3 + R4 (30 × 2) | about 60 resolver + about 48 answers | 0.10 | 0.20 |
| **Total** | | **about 0.76** | about 1.51: the guard stops before USD 1.30 |

- **What the guard means in the worst case:** if spend runs at the worst-case rate, the guard stops during stage 2. Stage 1 is then complete, and the author is asked before stage 2 continues.
- **Check:** the DeepSeek balance is read before P1 and after the last run, so the spend is confirmed by DeepSeek's own figure.

**OpenAI (GPT-6.2 Sol judge), staged.**
- **Remaining OpenAI budget: USD 3.15.** This is USD 3.50 minus 0.3531 already spent on 2026-12-06 (translation 0.0466, rewriting 0.0831, Experiment C 0.2234). Every runner has counted the USD 3.50 cap cumulatively, so 3.15 is correct.
- **J0, trial (approved):**
  - **Items:** 3 answered gold v2 items from R1, the ones with the fewest, the median and the most context chunks, to bound the cost.
  - **Calls:** all four LLM metrics.
  - **Stop:** if trial spend reaches USD 0.50.
  - **Expected:** about USD 0.18; worst about 0.30.
- **Temperature check:** the first judge call shows whether RAGAS sends a temperature GPT-6.2 rejects. If it is rejected, I stop and report. An evaluation-only wrapper that drops the setting is used only after the author approves it.
- **Projection after J0:** the trial's real cost per question × the remaining items:
  - Tier 1, rest of gold v2: about 51 items, about USD 3.1 at USD 0.06 per item.
  - With stage 2: about 18 more items, about USD 1.1.
  - Tier 1 alone may be **above the about USD 2.9 left after the trial**.
- **J1:** runs only after the author approves the revised figure.
  - **Options if it is over budget:**
    - raise the cap;
    - judge context precision on the top 5 chunks only;
    - judge fewer items by a fixed rule;
    - drop the LLM judge, keeping measures A, B, C and E and the manual rubric.

## 8. Outputs (`data/eval/runs/2026-12-0X_end_to_end/`)
- `config_snapshot.json` (each check)
- `records_run1.jsonl`, `records_run2.jsonl`, `records_unseen_run1.jsonl`, `records_unseen_run2.jsonl`
- `followups.json`
- `judge_trial.json`, `ragas_scores.jsonl`, `judge_raw.jsonl`
- `auto_metrics.json`
- `material_defects.md`
- `manual_scores.json`, `citation_inspection.csv`
- `author_faithfulness_sheet.md`
- `cost_breakdown.json`, `failures.json`
- `REPORT.md`
- In `data/eval/`: `unseen_v1.jsonl` and `unseen_v1_review.md`

Scripts, in the run folder only: one runner, one offline evaluator, one judge runner.

## 9. Production protection, confirmed at revision time
- **Git:** `git status` shows tracked changes only in `CLAUDE.md` (documentation) and the known `prompt.py` blank line. Nothing is staged or committed.
- **Database, index, embeddings:** not touched.
- **Runs:** no experiment process is running.

## 10. Decisions for the author (final approval)
1. **Approve this plan** (sequence, budget guards, stop points).
2. **Unseen set:** I collect the candidates and draft the labels, and the author reviews them independently (recommended, faster); or the author collects the questions.
3. **Timing:** run stage 1 while the unseen set is being labelled (recommended), or wait and run both stages together.
