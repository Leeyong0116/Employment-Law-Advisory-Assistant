# Error analysis: Malaysian context translation benchmark (2026-12-06)

**Scoring status:**
- Scored blind by Claude: the scores were written in `scores_manual.py` before `blind_key.json` was opened.
- **Not human-verified.**
- The dataset is `draft_unverified`.

**Two kinds of error:**
- **Critical:** a meaning, intent, negation, subject or amount error, or a non-English content word left in the output.
- **Not normalised (minor):** Manglish returned unchanged but made only of English words. The rule was fixed blind, before unblinding.

## 1. Critical errors (both runs, 200 outputs per model)

| Model | Critical | Where |
|---|---:|---|
| DeepSeek Flash, thinking on | **1** | MG-07 run 2 ("If I also have to work on Chinese New Year...") |
| Gemini 4 Hydrogen | 2 | MG-07, both runs ("If I have to work on Chinese New Year...") |
| ILMU v3.1 | 5 | MG-06, both runs (untranslated); MX-05, both runs; MX-13, run 1 |

ILMU's errors, quoted:
- **MG-06**, untranslated in both runs: "Boss potong gaji RM300 because I MC 2 days, can he do that one?"
- **MX-05**, both runs. The fact that RM200 was deducted becomes a hypothetical question: "Is it legal for my salary to be deducted RM200 for 2 days of MC?" "Even" (pun) is also lost.
- **MX-13**, run 1: "Is it okay if one week of unpaid leave is allowed, but one month is forced?" Run 2 kept the statement.

**What no model did:**
- No negation, subject, hallucination or amount error.
- `must_keep` found 0 missing amounts, dates or quantities in all 600 outputs.
- No commentary: the 11 commentary-pattern hits are false positives (Section 6).
- All 15 Malaysian English controls came back exactly unchanged by all three models, in both runs.

## 2. Manglish returned unchanged (minor under the fixed rule)

| Model | Not-normalised outputs (of 60 Manglish outputs) | Items |
|---|---:|---|
| DeepSeek | **25** (14 items) | MG-02, 07 (run 1), 08, 12, 13 (run 1), 14, 15, 20, 21, 22, 23, 28, 29 (run 1), 30 |
| ILMU | 6 (3 items) | MG-08, 17, 22 |
| Gemini | 2 (1 item) | MG-08 |

**Cause.** The prompt says "If the input is already English, return it unchanged". DeepSeek treats Manglish made of English words (for example "Company want cut everyone salary 20% because sales drop, they say temporary only.") as English and returns it. MG-08 is returned unchanged by all three models, and it is the closest to standard English.

**Sensitivity.** If these count as critical, the totals become:

| Model | Critical, as scored | Critical, counting not-normalised |
|---|---:|---:|
| DeepSeek | 1 | **26** |
| ILMU | 5 | 11 |
| Gemini | 2 | **4** |

This reverses the selection (see `FINAL_REPORT.md`, Section 11).

## 3. Minor deductions by theme
- **Terminology:**
  - Malay acronyms are left without the English one. PERKESO appears without SOCSO in BM-15 run 1, for all three models.
  - KWSP appears without EPF: BM-14 (Gemini), MX-10 (Gemini; DeepSeek run 2).
  - BM-20, DeepSeek: "sued" for "dituntut" (claimed against).
- **Malaysian Chinese usage:** ZH-07 算给我 (Malaysian usage: pay me) was read literally as "calculated" by DeepSeek and Gemini. ILMU wrote "paid".
- **English quality:** awkward but faithful phrasings, mostly from ILMU and DeepSeek. Examples: BM-20 "Can I be claimed to pay notice?", MG-26 "total around RM1,200 like that", MX-04 "boss says will only pay next week".
- **Ambiguity:** MX-15 "我 terminate 了". Run 2 of one model (ILMU) wrote "I terminated", which could mean the speaker quit. Run 1 wrote "I was terminated".

## 4. Scores by language (run 1, weighted 1 to 5)

| Category | ILMU | DeepSeek | Gemini |
|---|---:|---:|---:|
| Standard Malay (20) | 4.96 | 4.98 | 4.98 |
| Manglish (30) | 4.85 | 4.66 | **4.95** |
| Chinese (20): Simplified / Traditional | 4.96 / 4.98 | 5.00 / 4.95 | 4.97 / 5.00 |
| Malaysian English (15) | 5.00 | 5.00 | 5.00 |
| Mixed (15) | 4.84 | 4.94 | **4.99** |
| Malaysian subset (BM + MG + MX, 65) | 4.88 | 4.82 | **4.97** |
| All 100 | 4.92 | 4.88 | **4.97** |

## 5. MG-06 and MG-07
| | ILMU | DeepSeek | Gemini |
|---|---|---|---|
| MG-06 run 1 | **unchanged** | "My boss deducted RM300 ... I was on medical leave for 2 days; can he do that?" | "... because I took 2 days of medical leave (MC). Can he do that?" |
| MG-06 run 2 | **unchanged** | same meaning | same meaning |
| MG-07 run 1 | "Do I get triple pay for working on Chinese New Year?" | unchanged | "If I have to work on Chinese New Year as well, do I get triple pay?" |
| MG-07 run 2 | same | "If I also have to work on Chinese New Year, is there triple pay or not?" | "If I have to work on Chinese New Year, do I get triple pay?" |

**MG-06:**
- ILMU's failure reproduces in both runs, and also reproduces from the 2026-12-05 benchmark under a different prompt.
- It is not a vocabulary gap. ILMU translated "potong gaji" correctly in MG-01 ("Boss potong gaji I RM150...") and in MX-05 ("kena potong gaji").
- It is a classification failure: ILMU judged the input to be English and returned it.
- The production language gate passes the unchanged output (Section 7 of `FINAL_REPORT.md`). Only the strict residual-word check catches it.

**MG-07:**
- No model kept both the statement ("I have to work") and the question.
- Gemini, the only model that kept it a statement on 2026-12-05 (under the old prompt), now adds "if" in both runs.
- ILMU keeps it a question about working on CNY: the obligation is lost, but nothing is made hypothetical.
- All three keep the Chinese New Year context and "triple pay". None adds a law, an amount or a section.

## 6. Checker limits found while reading
- **Commentary pattern:** `here is` matches inside "t**here is**", so all 11 commentary hits are false positives. The pattern is left as pre-registered, with the real count (0) reported.
- **Strict residual-word check** (8 hits):
  - true positives: ILMU MG-06 in both runs;
  - Manglish particles: "pun" (ILMU MG-17, both runs) and "meh" (DeepSeek MG-21, both runs);
  - false positive: ILMU BM-17, where the user's quoted word 'gaji' was kept deliberately and correctly.
- **Question-mark check:** 0 mismatches. It cannot see a statement turned into an "if", so every intent swap was found by reading.
