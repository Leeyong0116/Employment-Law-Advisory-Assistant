# Plan: unified Query Understanding Module (2026-12-01)

Author's request: every incoming query, including the first question of a conversation, goes through query understanding and rewriting before retrieval. Reuse the existing follow-up resolver with thinking off, and keep the user's intent and facts. Evaluate on gold v2 and on a new everyday-language (noisy) set. Keep it simple.

Status: **approved 2026-12-01** with the author's decisions in Section 7, which override anything above them.

## 1. Why

On 2026-12-01, 6 of 8 everyday-worded questions were declined by the gate, and their formal versions were all answered:
- "can my emplyer cut my salery": 0.003 vs 0.986;
- "kena fired without notis, can or not": 0.017 vs 0.975;
- "my maid also need minimum wage?": 0.022 vs 0.925;
- "mc how many days": 0.018 vs 0.850.

Retrieval usually found the right provision; the reranker gate scores everyday words low against statutory wording (`docs/investigations/2026-12-01_over-abstention.md`, M2). Gold v1 and v2 never measured this: their questions are formal FAQ text.

## 2. Design (one call, the existing resolver)

**The same call, reply format and checks as the follow-up resolver** (`src/generation/condense.py`): `KEEP` / `REWRITE: <question>` / `UNCLEAR`, thinking off (`resolver_overrides`).

The prompt rules gain one job, **normalise the wording**:
- fix spelling;
- expand abbreviations (MC = medical certificate / sick leave, OT = overtime);
- use the plain English words of employment law for everyday ones (boss to employer, salary to wages, fired / sacked to dismissed, maid to domestic servant);
- drop filler ("can or not", "lah").

Every fact, number, condition and negation the user stated is kept. Nothing is added. KEEP when the question is already clear English.

**Code decides, as today:**
- KEEP searches the user's exact text, so clean questions retrieve exactly as evaluated.
- A REWRITE that adds a number, Act or section becomes UNCLEAR (existing check).
- **New check:** a REWRITE that **drops** a number the user wrote is rejected (it loses a fact).
- At most 300 characters (existing).

**A first question** (no history) has nothing to be unclear about. UNCLEAR, an unreadable reply, a rejected rewrite or a generator error all mean **search the user's exact text**, which is today's behaviour. **A follow-up** keeps today's rules (UNCLEAR asks for the full question).

**Order:**
1. language gate on the raw text (unchanged);
2. query understanding;
3. retrieval, rerank and gate on the understood query;
4. generation;
5. `interpreted_as` shown whenever the searched text differs from what the user typed (exists already).

**Switch:** `query_understanding: true | false` in config, needed to evaluate both ways and to fall back.

**Not built:** a glossary, several searches per question, query expansion, a second model, any agent.

**Costs:**
- one extra call per first question (about 0.4 s median, thinking off);
- retrieval is no longer purely deterministic for rewritten questions (DeepSeek varies); every answer records what was searched (`interpreted_as`);
- the earlier invariant "no history means no model call" is deliberately dropped.

## 3. Noisy everyday-language set (`data/eval/noisy_set_v1.jsonl`)

About 40 items, each an everyday rewording of one gold v2 item. The id, region, scope, expected chunks and reference answer are inherited from that item, plus `source_id` and `noise_types`:
- 30 in scope, across the 5 topics and the 3 regions;
- 10 out of scope, so we can measure whether understanding makes out-of-scope questions look in scope.

**Noise types, fixed before any run:**
- typos;
- abbreviations (MC, OT, EPF, HR);
- everyday words (boss, salary, maid, fired, sacked, quit);
- Manglish particles and short Malay words inside an English sentence ("kena", "can or not", "lah");
- lowercase with no punctuation;
- short fragments ("annual leave how many days").

**Rule:** each item must keep every fact and condition of its source question. The author reads the whole set before any run. It is reported as a synthetic perturbation set, never mixed into gold.

## 4. Evaluation (decided before running)

Retrieval, gate threshold 0.0325 unchanged, the same index:

| | Gold v2: off vs on | Noisy: off vs on (and clean gold for the same items) |
|---|---|---|
| hit@5, MRR, recall_final | must not fall by more than 1 item | the gap to clean should shrink |
| In scope wrongly declined | must not rise | the main target |
| Out of scope declined | must not fall | must not fall |
| Items understood as KEEP | reported (want most) | reported |

**Intent preservation:**
- the automatic checks above;
- a facts check (every number and negation in the original appears in the rewrite);
- reading every rewrite of the noisy set and every changed gold v2 question by hand: 0 changed facts is required.

**Answers:**
- gold v2 and noisy, DeepSeek m4-v5 (thinking on), only the items whose search text changed (the rest are identical by construction);
- grounding checks as in `scripts/answer_run_summary.py`: no new leaks, invalid markers or section names; expected provision cited.

**Stability:** run understanding twice on both sets and report how often the decision and the text agree.

**Latency:** the median and P95 of the extra call.

**Adopt** only if every gold v2 condition holds, the noisy wrongful declines fall clearly and the manual read finds 0 changed facts. Otherwise record it as evidence and keep the switch off.

## 5. Steps (TDD)

1. Noisy set written, then **the author reviews it** (stop).
2. `condense.py`: the normalisation rule, the dropped-number check, the no-history path. Unit tests: KEEP passes the exact text; a dropped or added number is rejected; a first question never becomes UNCLEAR; follow-up behaviour unchanged.
3. `Engine.resolve` runs for every query when the switch is on; the existing API and stream tests are updated for one call per first question.
4. `scripts/query_understanding_eval.py`: the Section 4 tables, off vs on, both sets.
5. Runs, manual read, devlog, then the author's decision. If adopted, a new freeze tag later (after the abstention and answer-experience work).

## 6. Decisions for the author

1. **Malay-heavy text** ("boss suruh kerja OT tapi tak bayar"): **keep the language gate on the raw text (recommended)**: Bahasa Malaysia stays future work (CLAUDE.md scope). English sentences with a few Malay words already pass the gate and are normalised. The alternative, letting understanding translate, opens the BM scope that the evaluation does not cover.
2. **Noisy set source:** **synthetic rewordings of gold v2 items under the fixed rules above, reviewed by the author (recommended)**: labels are inherited, so it is cheap and exact. The alternative is real forum posts, which are more realistic but each needs new expected provisions and reference answers.
3. **Gate threshold:** **keep 0.0325 (recommended).** Recalibrating on understood queries would be a post hoc change; if wanted, report it as a secondary result only.
4. **Adoption criteria** as in Section 4: approve, or change them now, before the runs.

## 7. Author's decisions (2026-12-01; these override Sections 1 to 6)

1. **Scope:** English only. Informal English, typos, abbreviations and common Malaysian English expressions are supported; no general Malay translation. The language gate stays on the raw text.
2. **Noisy set:** 30 in scope, 10 out of scope, synthetic rewordings that keep the legal intent, jurisdiction, reference answers and expected provisions. **Frozen before any run:** `data/eval/noisy_set_v1.jsonl`, sha256 prefix `6226cd0679fa4b81`, committed on its own. Every number in each source question is kept (checked by script).
3. **Gate:** 0.0325 unchanged; no two-signal gate in this experiment.
4. **Every English query** goes through the module, the first question included: the existing resolver, thinking off, KEEP / REWRITE / UNCLEAR kept.
5. **Generation receives both** the user's original question and the optimised one; **retrieval uses the optimised one.**
   - The prompt version is bumped (m4-v6), because the human message changes.
   - Only when the two differ is the original added: "The user's own words: ...".
6. **Fallbacks:**
   - **A standalone question** (no history) falls back to the original text on any failure: an error, an unreadable reply, UNCLEAR, or a rejected rewrite.
   - **A context-dependent question** that cannot be resolved safely gets the clarification request (today's UNCLEAR).
7. **Adoption criteria, fixed before running.** Counts are reported beside percentages, and the samples are small (gold v2: 60 in scope, 14 out of scope; noisy: 30 / 10).
   - **Gold v2 retrieval:** no material regression; hit@5 falls by at most 2 percentage points (at most 1 of 60 items).
   - **Noisy set:** wrongly declined in-scope questions fall by at least 50% relative.
   - **Out of scope answered:** no increase, on gold v2 and on the noisy set.
   - **Manual review:** no material change of intent or facts in any reviewed rewrite.
   - **Unsupported legal claims:** no increase (grounding checks, plus reading every changed answer).
   - **Follow-ups:** no material regression (the independence test of 77 and the 12 conversations).
   - **Latency:** less than 1 s of added median.
8. **No repeated tuning against the test sets.** The prompt wording is developed only on the 8 everyday probe questions from 2026-12-01 (`scripts/query_understanding_eval.py`, `DEV`), which are not in the noisy set. After the first full run, only bug fixes are allowed, and each is recorded.
