# Cost, latency and reliability (2026-12-06)

200 calls per model: 100 items x 2 runs. Every call succeeded on the first attempt, with no retries. Every reply ended with `stop`, and the returned model ID always matched the one requested.

| | ILMU v3.1 | DeepSeek Flash, thinking on | Gemini 4 Hydrogen |
|---|---:|---:|---:|
| Latency mean / median / P95 | **280 / 258 / 406 ms** | 748 / 687 / 1,228 ms | 2,660 / 2,529 / 4,036 ms |
| Prompt / completion tokens | 50,490 / 4,269 | 54,076 / 20,206 (16,141 reasoning) | 59,540 / 4,145 (+ about 43,100 hidden reasoning, billed) |
| Cost of 200 calls (list price) | RM 0.292 incl. 8% SST | USD 0.037 at peak rates; **actual about USD 0.018** (CNY 0.13 off the balance; Sunday is off-peak) | USD 0.444 |
| Cost per 1,000 queries | RM 1.46 (about USD 0.35) | USD 0.18 peak / 0.09 off-peak | **USD 2.22** |
| Failed calls / retries | 0 / 0 | 0 / 0 | 0 / 0 |
| Leading or trailing whitespace in the raw reply | **200 / 200** (stripped with `.strip()` before every check) | 0 | 0 |
| Run 1 = run 2, exact text | **88 / 100** | 39 / 100 | 52 / 100 |
| Run 1 = run 2, same meaning | 98 / 100 | 95 / 100 | 99 / 100 |

Notes:
- **Prices:**
  - ILMU: RM 4 in / RM 16 out per 1M tokens, plus 8% SST;
  - DeepSeek, peak: USD 0.30 miss / 0.006 hit / 1.20 out per 1M;
  - Gemini: USD 1.50 in / 7.50 out per 1M, thinking included.
  - RM is converted to USD at the assumed rate of 4.20. Confirm all costs against the provider consoles.
- **Gemini hidden reasoning** = total tokens minus prompt and completion tokens.
- **Spend against the guards:** ILMU RM 0.29 of 3.00, DeepSeek USD 0.037 of 0.40, Gemini USD 0.44 of 2.00.
- **DeepSeek balance after the run:** CNY 13.31 + USD 0.10, about USD 1.97.
- **Earlier benchmark (2026-12-05, old prompt):** DeepSeek's median was 1,190 ms. It is 687 ms now, with fewer reasoning tokens per call (81 vs 116).
- **Latency in context:** the answer step already takes 10 to 30 s, so all three models add little latency. Gemini adds the most, about 4 s at P95.
