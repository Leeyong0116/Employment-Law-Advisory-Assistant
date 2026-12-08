# Plan: DeepSeek translation layer (2026-12-06)

**Decision (author, 2026-12-06):** add a translation layer with DeepSeek, from the Malaysian context translation benchmark (`data/eval/runs/2026-12-06_malaysian_context_translation/FINAL_REPORT.md`).

**Choices made by the author:**
- **Where:** branch `translation-layer`. Merged into `main` only after the checks below and the author's approval. `main` stays frozen until then.
- **Which questions:** only those the language gate stops (Malay, Chinese, Tamil). English and Manglish questions pass the gate and follow the existing path unchanged, so every recorded English result stays valid. This also avoids DeepSeek's Manglish pass-through seen in the benchmark.
- **Answer language:** English. The English translation is shown as "Interpreted as", so the user can check it.

## Flow

```
question
  -> language gate on the raw text
       passes  -> existing path (resolver, retrieval, answer), unchanged
       stopped -> api.translation off: language decline (as today)
                  api.translation on:  DeepSeek translation (benchmark prompt, thinking on)
                     -> check the translation
                          fails -> language decline (as today)
                          passes -> resolver on the English text (with history for a follow-up)
                                    -> retrieval -> answer in English
```

- **Prompt:** the benchmark prompt, verbatim (sha256 `3d95d6be...`), as the system message; the question as the user message.
- **Model settings:** the answer model's settings (`deepseek-flash`, thinking on, temperature 0, max_tokens 1024), the configuration the benchmark selected.
- **Translation check (fail closed):** the translation is refused if it is empty, contains any CJK character, or contains a word from the benchmark's residual Malay lexicon. A refused or failed translation gives the existing language decline: nothing is searched on a guess. Known cost: a correctly quoted Malay word (BM-17 'gaji') is refused.
- **What the answer model sees:** the English translation (or the resolver's rewrite of it) only, never the raw Malay or Chinese text, so the answer stays English.
- **What the user sees:** their own question, with "Interpreted as: <English>".
- **Switch:** `api.translation`. False, or missing, is the frozen path. The live checks ran with true; committed as **false by default** (author, 2026-12-07); merged into `main` and switched **on** (author, 2026-12-08).
- **Logs:** no question or translation text, as for the resolver.

## Not changed
Embeddings, index, retrieval, gate thresholds, reranker, the resolver prompt, the answer prompt, the citation system, the frontend.

## Tests (TDD)
- Unit: the translation check (empty, CJK, Malay word, clean English, whitespace stripped).
- Engine:
  - an English question never calls the translator;
  - a stopped question is translated, resolved, searched in English, answered from the English text, shown with "Interpreted as";
  - a failed or refused translation gives the language decline with no resolver call and no search;
  - with `api.translation` off, nothing changes;
  - a non-English follow-up is translated, then resolved with its history.
- Smoke: the Malay smoke question is now translated instead of declined.

## Checks before merge (fixed now, before any run)
1. All backend and frontend tests pass.
2. **English path unchanged:** the language gate passes every question of gold v2, the noisy set and the unseen set, so none of them is ever translated (a local check, no API call). If any is stopped, the merge waits for the author.
3. **Live check, 2 runs:** the 40 Malay and Chinese items of the benchmark dataset (seen, `draft_unverified`, no expected provisions) through the full API path. DeepSeek cap USD 0.40. Reported, not scored against a gold standard:
   - translated / refused / declined / answered counts;
   - every number in the question present in "Interpreted as" (`must_keep`);
   - 0 answers in a language other than English; 0 invalid markers; 0 region leaks.
   - Pass: 0 dropped numbers, 0 non-English answers, 0 invalid markers, 0 leaks.

## Risks
- Translation adds one DeepSeek call (median about 0.7 s) to non-English questions only.
- The translation is Claude-checked, not human-verified (benchmark limit).
- The benchmark's MG-07 problem (a statement turned into an "if") cannot be detected automatically.
- Bahasa Malaysia was listed as future work in CLAUDE.md; this change brings part of it in (English answers only).

## Addendum (author, 2026-12-07): Manglish check (option 1)
Manglish passes the language gate, so it never reaches the translator; it goes to the existing resolver. Before deciding whether Manglish should also be translated, measure what the current branch does with it. No code change.

- **Set:** the 30 Manglish items of the benchmark dataset (seen, `draft_unverified`), 2 runs, region peninsular, through `Engine.ask`. DeepSeek guard USD 0.40.
- **Reported (descriptive, fixed before the run):**
  - gate passes (expected 30/30), translator calls (expected 0);
  - resolver decision (KEEP / REWRITE / CLARIFY); the searched text;
  - **Malay words left in the searched text** (benchmark lexicon), the main measure;
  - numbers missing from the searched text (`must_keep`);
  - answered / INSUFFICIENT_CONTEXT / declined, in and out of scope; non-English answers, invalid markers, leaks.
- **Reading:** if Malay words stay in the searched text for many of the 15 items that contain them, or those items decline more often than the others, option 2 (translate Manglish that contains a Malay word, falling back to today's path) is worth building. Otherwise the resolver is enough and Manglish stays as it is.
