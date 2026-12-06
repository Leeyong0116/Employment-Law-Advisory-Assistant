# Devlog 2026-12-06: supplementary translation benchmark (isolated)

**Status:** done. Not integrated, no production change, not committed. Query Rewriting (Experiment B) has not been started.

- **Task:** Claude Sonnet 5.5, GPT-6.2 Sol and Gemini 4 Hydrogen, 40 items x 2 runs each, on the frozen translation set with the author's prompt.
  - The DeepSeek thinking-on and ILMU v3.1 baselines from 2026-12-05 were reused, not rerun.
  - Report: `data/eval/runs/2026-12-06_translation_supplement/REPORT.md`.
- **Settings:** each model at its lowest documented reasoning setting, no temperature (unsupported):
  - Claude: `between_tools` thinking with effort `low`;
  - GPT: `reasoning_effort: low`;
  - Gemini: OpenAI-compatible endpoint with `reasoning_effort: low`.
- **Run:**
  - The first attempt was aborted after item 1. The `.env` key names had been corrected since the audit, and the runner still used the old ones. It is kept as a record.
  - Rerun: 240/240 calls succeeded, with no retries.
- **Scores** (Claude's manual method, not human):

  | Model | Mean |
  |---|---:|
  | Gemini 4 Hydrogen | 4.99 |
  | GPT-6.2 Sol | 4.96 |
  | Claude Sonnet 5.5 | 4.95 |
  | DeepSeek thinking on (reused) | 4.94 |
  | ILMU v3.1 (reused) | 4.91 |

  - Gemini is the only model that kept MG-07 a statement.
  - Claude added commentary to all 5 English controls in both runs, which fails "return only the translation".
- **Spending:** USD 0.3365 in total: Anthropic 0.0741, OpenAI 0.0468, Gemini 0.2156 (including 0.0034 from the aborted attempt). DeepSeek and ILMU: 0.
- **Cost per 1,000 queries:**

  | Model | Cost |
  |---|---:|
  | Gemini | USD 2.65 |
  | Claude | USD 0.93 |
  | GPT | USD 0.58 |
  | DeepSeek | USD 0.11 |

- **P95 latency:**

  | Model | P95 |
  |---|---:|
  | Gemini | 4.5 s |
  | GPT | 1.9 s |
  | Claude | 1.8 s |

- **Waiting for the author:** whether to adopt any translation layer, which model, and whether to start Experiment B.
