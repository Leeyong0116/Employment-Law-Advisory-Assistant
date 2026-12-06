# ILMU translation benchmark (2026-12-05)

**Isolated evaluation; nothing integrated.**
- No production file, the RAG pipeline, the resolver, the gate (0.01) or the answer prompt was changed. Nothing committed.
- **Scoring:** Claude's reading of every output against its original. This is not a human, bilingual or legal review.
- **Data:** synthetic. The 40 queries were written by Claude for this benchmark, and the set is small. No claim of legal translation accuracy.

## Setup (verified)
- **Docs:** [ILMU models](https://docs.ilmu.ai/docs/models/overview), [OpenAI compatibility](https://docs.ilmu.ai/docs/developer-tools/openai-compatibility), [pricing](https://console.ilmu.ai/pricing).
- **Endpoint:** `POST https://api.ilmu.ai/v1/chat/completions`, Bearer key. The key is read from `.env` and never written to any file; the results contain no `sk-` string.
- **Model IDs:** `GET /v1/models` with this key listed both `ilmu-v3.1` and `ilmu-mini-v3.3`, and every response echoed the requested model.
  - The only other text models listed are `ilmu-glm-5.3` and `ilmu-glm-5.3-flash`, which the docs class as coding models. Not added.
- **Request (identical for both):** the author's system instruction verbatim, the query as the user message, `temperature: 0`, `max_tokens: 1024`.
  - The docs name no reasoning switch, so none was sent. Reported reasoning tokens were **0 for every call** on both models.
- **Runs:** two, with the model order alternated per item.
- **Dataset:** `translation_set_v1.jsonl`, sha256 `d8116665…`. 12 Malay, 8 Manglish, 10 Simplified Chinese, 5 Traditional Chinese, 5 English controls; 5 out of scope (EPF ×2, SOCSO, tax ×2).
- **Files** (this folder):
  - `build_dataset.py`, `run_benchmark.py`;
  - `results_raw.jsonl` (160 calls);
  - `scores.py` (every score below 5, with its reason);
  - `summary.json`.

## Comparison (run 1 scored; scores are the mean over 40 items, 1 to 5)
| Metric | ILMU v3.1 | ILMU Mini v3.3 |
|---|---:|---:|
| Meaning preservation | **4.85** | 4.72 |
| Factual preservation | **4.95** | 4.88 |
| Intent preservation | **4.95** | 4.85 |
| Uncertainty preservation | **4.95** | 4.92 |
| Completeness | 4.90 | **4.97** |
| English fluency | **4.85** | 4.65 |
| Overall mean | **4.91** | 4.83 |
| Items with any score below 5 | 9 | 13 |
| Items with a score of 3 or less | 2 | 6 |
| **Meaning-changing errors** (action, subject or sentence type changed) | **2** (MG-07; BM-04 minor) | **3** (BM-01, BM-04, MG-07) |
| Untranslated output | **1** (MG-06) | 0 |
| By language: Malay / Manglish / zh-Hans / zh-Hant / English | **4.92** / 4.69 / **5.00** / **4.97** / 5.00 | 4.69 / **4.71** / 4.97 / 4.93 / 5.00 |
| English controls returned exactly | 5/5 | 4/5 (one "I've" expanded to "I have") |
| Identical text in both runs | 39/40 | 38/40 |
| Requests (successful / failed attempts) | 80 / 0 | 80 / 0 |
| Latency mean / median / P95 | 295 / 270 / 455 ms | 255 / 219 / 438 ms |
| Tokens in / out (80 calls) | 12,786 / 2,085 | 12,386 / 1,987 |
| Cost, 80 calls (before SST / with 8% SST) | RM 0.0845 / 0.0913 | RM 0.0049 / 0.0053 |
| Cost per 1,000 queries (with SST) | RM 1.14 | RM 0.07 |

Every `ilmu-v3.1` reply starts with a newline. It is harmless, but integration code must strip it.

## Side-by-side examples (every item scoring 3 or less, and every disagreement that matters)
| Original | ILMU v3.1 | ILMU Mini v3.3 | Evaluation |
|---|---|---|---|
| BM-01 Saya dah hantar surat berhenti kerja minggu lepas, notis sebulan. Boleh tak majikan suruh saya berhenti serta-merta tanpa bayar gaji sebulan tu? | ...Can my employer make me quit immediately without paying me for that one month's salary? | ...Can the employer **ask me to resign** immediately without paying that month's salary? | Mini changed the action: the user already resigned, and the question is about being told to stop working now. v3.1 correct. |
| BM-04 Syarikat nak buang pekerja sebab tak cukup projek. Saya dah kerja 6 tahun, rasanya dapat pampasan berapa ya? | The company wants to **lay me off**... I wonder how much compensation I would get? | The company wants to **fire the employee**... I think I get how much compensation, right? | Original: the company wants to cut staff. v3.1 narrows it to "me" (minor). Mini turns a layoff into firing, and the question is garbled. |
| MG-06 Boss potong gaji RM300 because I MC 2 days, can he do that one? | *(returned unchanged)* Boss potong gaji RM300 because I MC 2 days, can he do that one? | Boss cut my salary by RM300 because I took MC for 2 days, can he do that? | v3.1 failed to translate. Mini is correct, though "cut" leaves deduction or reduction open. |
| MG-07 Chinese New Year also must work, got triple pay or not? | **Do I have to work** on Chinese New Year, and is there triple pay? | **Do I have to work** during Chinese New Year, and do I get triple pay? | Both turn the statement "I have to work even on CNY" into a question. |
| MG-04 ...must use before 31 Dec, if not burn. Like that also can ah? | ...otherwise it will be forfeited. Is that allowed? | ...otherwise it will be **burned**. | Mini is literal; v3.1 natural and correct. |
| MG-05 I think I kena retrench next month, rumours only lah... | I think I will be retrenched next month, it's just a rumour... | ...it's just rumours only **lah**, ...what should I claim **ah**? | Both keep the uncertainty; Mini leaves Manglish particles in. |
| BM-08 Majikan potong gaji saya RM200... Boleh ke dia potong? | My employer **deducted RM200 from** my salary... Can they do that? | My employer **cut my salary by RM200**... Is it allowed for him to cut? | v3.1 resolves "potong" to a deduction, which the context supports. Mini is ambiguous and awkward. |
| ZT-05 我離職後可以馬上領出公積金嗎？ | ...my provident fund immediately after I resign? | ...the **EPF** immediately after resigning? | Both narrow 離職 (leave a job) to "resign". Mini infers "EPF" (correct for Malaysia, but an inference). |
| ZH-05 老板叫我明天不用来了，这算是被开除吗？ | My boss told me I don't need to come in tomorrow, does this count as being fired? | My boss told me not to come in tomorrow; does this count as being fired? | Both keep the ambiguity as a question. Good. |
| ZH-09 我好像没有签过正式的合约... | I don't think I've ever signed a formal contract... | I don't seem to have signed a formal contract... | Both keep the uncertainty in 好像. |

- No model added an Act, a section or a legal interpretation.
- No date or amount changed: RM50, RM200, RM300, RM500, RM5k, 15 November, 31 December, 3 March 2025 and 11pm all survived.
- Both models handled Chinese almost perfectly.

## Recommendation
1. **Best translator: `ilmu-v3.1`.**
   - It made fewer meaning-changing errors (Mini changed resignation to "asked to resign" and a layoff to "fire the employee").
   - It is clearly better on Malay (4.92 vs 4.69). It is equal on Chinese and Manglish.
   - Its one serious defect: it returned one Manglish query untranslated.
2. **Best quality-to-cost ratio:** Mini is about 17 times cheaper per query. At this project's scale both costs are negligible (RM 1.14 vs RM 0.07 per 1,000 queries), so the quality difference decides it, and that favours v3.1.
3. **Is Mini sufficient?** For Chinese and English, yes. For Malay, not reliably: it changed the action in 2 of 12 Malay queries, which is the error type most likely to produce a confident answer to the wrong question.
4. **Does the flagship improve meaningfully?** Yes, for Malay and for avoiding changed actions. No, for Chinese, English and latency (both under 0.5 s P95).
5. **Is either reliable enough for a translation-only layer?** `ilmu-v3.1` is usable for an FYP prototype only with safeguards, and neither is error-free:
   - run the existing language gate on the *translated* text, and treat a still-non-English result as a failure (this catches the MG-06 case);
   - show the translation to the user, as `interpreted_as` already does;
   - strip whitespace;
   - before any claim in the report, have a bilingual human review a larger set of real (not synthetic) queries.

## Limits
- 40 synthetic queries and one scorer (Claude), so the 0.08 gap in mean score is small. The error counts are the more telling signal.
- Bahasa Malaysia support is listed in `CLAUDE.md` as future work, so integrating it is a scope decision for the author.
- A translation layer would send every non-English question to a second external provider (ILMU), beside DeepSeek. That is a privacy statement for the report.

## Addendum: DeepSeek (the project's current model) on the same benchmark
**Setup.** `deepseek-flash` (official pricing page: served by DeepSeek-V4.1-Flash-1017), called through the project's `.env` endpoint.
- **Same as the ILMU arms:** the system prompt (parsed byte-for-byte from `run_benchmark.py`), the frozen dataset, temperature 0, `max_tokens` 1024, two runs.
- **Two variants:**
  - thinking **off**, as the production resolver uses it;
  - thinking **on**, as production answers use it.
- **Files:** `run_deepseek.py`, `results_raw_deepseek.jsonl`, `summary_with_deepseek.json`, and the DeepSeek scores in `scores.py`.
- **Prices:** [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing), in USD per 1M tokens, off-peak: cache hit 0.003, cache miss 0.15, output 0.60. Peak rates are double. The runs took place on Saturday at 15:51 to 15:54 UTC, which is off-peak.

| Metric | ILMU v3.1 | ILMU Mini v3.3 | DeepSeek, thinking off | DeepSeek, thinking on |
|---|---:|---:|---:|---:|
| Meaning preservation | 4.85 | 4.72 | 4.85 | **4.92** |
| Factual preservation | 4.95 | 4.88 | 4.95 | **4.97** |
| Intent preservation | 4.95 | 4.85 | 4.92 | **4.97** |
| Uncertainty preservation | 4.95 | 4.92 | **4.97** | 4.95 |
| Completeness | 4.90 | 4.97 | **5.00** | **5.00** |
| English fluency | **4.85** | 4.65 | 4.65 | **4.85** |
| Overall mean | 4.91 | 4.83 | 4.89 | **4.94** |
| Malay / Manglish | 4.92 / 4.69 | 4.69 / 4.71 | 4.92 / 4.62 | **4.94 / 4.83** |
| Items with a score of 3 or less | 2 | 6 | 3 | 2 |
| Meaning-changing errors | 2 | 3 | 1 (MG-07, subject became "you") | 1 (MG-07, became "if") |
| Left (nearly) untranslated | 1 (MG-06) | 0 | 1 (MG-02; MG-07 in run 2) | 0 |
| English controls returned exactly | 5/5 | 4/5 | 4/5 | 5/5 |
| Identical text in both runs | 39/40 | 38/40 | 27/40 | 14/40 |
| Latency mean / median / P95 | 295 / 270 / 455 ms | 255 / 219 / 438 ms | 723 / 742 / 1,113 ms | 1,198 / 1,190 / 1,802 ms |
| Reasoning tokens (80 calls) | 0 | 0 | 0 | 9,312 |
| Cost of 80 calls | RM 0.091 | RM 0.005 | USD 0.003 off-peak | USD 0.009 off-peak |
| Cost per 1,000 queries | RM 1.14 | RM 0.07 | USD 0.04 (peak 0.07) | USD 0.11 (peak 0.22) |
| Failed requests | 0 | 0 | 0 | 0 |

ILMU costs include 8% SST. The DeepSeek costs are before any tax, and no currency conversion was applied.

**Observations**
- **The two tricky Malay items:** DeepSeek translated both correctly in both modes.
  - BM-01 became "tell / ask me to stop immediately"; Mini wrote "resign".
  - BM-04 became "lay off workers"; v3.1 wrote "lay me off" and Mini wrote "fire the employee".
- **Manglish is the weak point for every model.** DeepSeek with thinking off sometimes barely translates it (MG-02, and MG-07 in run 2). With thinking on it is best on Manglish, but it still turned MG-07 into a hypothetical.
- **Stability:** DeepSeek varies far more between runs at temperature 0 (27/40 and 14/40 identical, against 39/40 and 38/40 for ILMU). This matches the project's earlier finding that DeepSeek is not deterministic. The run-2 variants were read: none added a new meaning change beyond those listed.
- **Speed:** ILMU is about 2.5 to 4 times faster, but all four models stay under 2 s at P95. The answer step already takes 10 to 30 s.

**Updated recommendation**
- **Quality:** the top three are within one scorer's noise: DeepSeek thinking on 4.94, ILMU v3.1 4.91, DeepSeek thinking off 4.89. ILMU Mini is last.
  - DeepSeek with thinking on made the fewest errors and nothing left untranslated.
- **Architecture favours DeepSeek.** It is already the project's only external provider. A DeepSeek translation call adds no new provider, key, privacy statement or failure mode, and it costs about USD 0.1 per 1,000 queries.
- **If a translation layer is adopted:** DeepSeek `deepseek-flash` with thinking on is my pick. It costs about 1.2 s more latency and its wording varies between runs, so the `interpreted_as` display matters.
  - ILMU v3.1 is the alternative if speed or a Malaysian provider is preferred.
  - ILMU Mini is not recommended for Malay.
- **The same safeguards apply to any model:**
  - run the language gate again on the output;
  - show the translation to the user;
  - have a bilingual human review real queries before any report claim.
