"""Budget audit cost model (2026-12-06). Offline: reads saved results and the measured token counts; calls nothing.

Inputs: token_measurements.json (this folder: prompts rendered offline from the saved contexts and counted with
tiktoken o200k and Anthropic's free count_tokens endpoint) and the saved DeepSeek / ILMU usage records.
Output: cost_estimates.json. Run: python3 -I data/eval/runs/2026-12-06_budget_audit/compute_costs.py
"""
import json
import statistics as st
from pathlib import Path

HERE = Path(__file__).parent
RUNS = HERE.parent
M = json.loads((HERE / "token_measurements.json").read_text())

USD_PER_MYR = 1 / 4.20   # ASSUMPTION (not looked up): 1 USD = RM 4.20; verify before relying on ILMU figures
SST = 1.08               # ILMU prices are before 8% SST
# USD per 1M tokens: (input cache miss, output). Expected uses the stated rate; worst uses the highest standard rate.
PRICE = {
    "deepseek": {"expected": (0.30, 1.20), "worst": (0.30, 1.20), "note": "peak rate used for both (off-peak is half)"},
    "anthropic": {"expected": (2.00, 10.00), "worst": (2.00, 10.00), "note": "claude-sonnet-5-5 standard; no long-context step"},
    "openai": {"expected": (2.00, 10.00), "worst": (2.00, 10.00), "note": "gpt-6.2-sol Standard, <=272K context"},
    "gemini": {"expected": (1.50, 7.50), "worst": (1.50, 7.50), "note": "gemini-4-hydrogen paid tier (free tier also exists)"},
    "ilmu": {"expected": (4.00 * SST * USD_PER_MYR, 16.00 * SST * USD_PER_MYR), "worst": (4.00 * SST * USD_PER_MYR, 16.00 * SST * USD_PER_MYR),
             "note": "ilmu-v3.1 RM 4 / RM 16 per 1M + 8% SST, converted at the assumed rate"},
}
# Tokenizer factor against DeepSeek: anthropic measured (count_tokens, 57 answer prompts, mean 1.418);
# openai: o200k_base proxy measured 0.98 (GPT-6.2 tokenizer itself not verified); gemini: ASSUMED 1.15 (not measurable for free).
TOK = {"deepseek": 1.0, "anthropic": 1.42, "openai": 1.0, "gemini": 1.15, "ilmu": 1.0}
REASONING_UNCERTAINTY = 1.5   # unmeasured models may reason longer than DeepSeek: expected output x1.5
CAP = {"translation": 1024, "rewrite": 1024, "answer": 8192}   # proposed max output tokens (reasoning included)


def load(path, model=None):
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    return [r for r in rows if model is None or r.get("model") == model]


def mean(xs):
    return st.mean(xs)


# --- measured bases (DeepSeek tokens) ---
tr_on = load(RUNS / "2026-12-05_ilmu_translation/results_raw_deepseek.jsonl", "deepseek-flash (thinking on)")
tr_il = load(RUNS / "2026-12-05_ilmu_translation/results_raw.jsonl", "ilmu-v3.1")
ans = [r["answer"]["generator"] for f in ("", "_run2") for r in load(RUNS / f"2026-12-02_prompt_gold-v2_answers_m4-v6-layout{f}.jsonl")]
res_replies = [r["A"]["reply"] or "" for f in (1, 2) for r in load(RUNS / f"2026-12-05_normalise_e2e_run{f}.jsonl") if r["set"] == "noisy_v1"]

base = {
    "translation": {"in_mean": mean(r["prompt_tokens"] for r in tr_on), "in_max": max(r["prompt_tokens"] for r in tr_on),
                    "out_mean": mean(r["completion_tokens"] for r in tr_on), "out_max": max(r["completion_tokens"] for r in tr_on),
                    "reasoning_mean": mean(r["reasoning_tokens"] or 0 for r in tr_on)},
    "rewrite": {"in_mean": M["resolver_o200k"]["mean"], "in_max": M["resolver_o200k"]["max"],
                # reply length (chars / 4) plus the reasoning DeepSeek spent on the similar translation task
                "out_mean": mean(len(x) for x in res_replies) / 4 + mean(r["reasoning_tokens"] or 0 for r in tr_on),
                "out_max": max(len(x) for x in res_replies) / 4 + max(r["reasoning_tokens"] or 0 for r in tr_on),
                "reasoning_mean": mean(r["reasoning_tokens"] or 0 for r in tr_on)},
    "answer": {"in_mean": mean(g["prompt_tokens"] for g in ans), "in_max": max(g["prompt_tokens"] for g in ans),
               "out_mean": mean(g["completion_tokens"] for g in ans), "out_max": max(g["completion_tokens"] for g in ans),
               "reasoning_mean": mean(g["reasoning_tokens"] or 0 for g in ans)},
}
# Measured Anthropic inputs replace the factor where available.
ANTH_IN = {"translation": (M["anthropic"]["translation"]["mean"], M["anthropic"]["translation"]["max"]),
           "rewrite": (M["anthropic"]["resolver"]["mean"], M["anthropic"]["resolver"]["max"]),
           "answer": (M["anthropic"]["answer"]["mean"], M["anthropic"]["answer"]["max"])}
WORST_IN_FACTOR = 1.1   # worst input = heaviest measured tokenizer (Anthropic) x1.1 for providers not measured


def per_request(provider, stage):
    b = base[stage]
    f = TOK[provider]
    if provider == "anthropic":
        in_mean, in_max = ANTH_IN[stage]
    elif provider in ("deepseek", "ilmu"):
        in_mean, in_max = b["in_mean"], b["in_max"]
    else:
        in_mean, in_max = b["in_mean"] * f, ANTH_IN[stage][1] * WORST_IN_FACTOR
    measured = provider == "deepseek" or (provider == "ilmu" and stage == "translation")
    if provider == "ilmu":
        out_mean = mean(r["completion_tokens"] for r in tr_il)
    elif provider == "deepseek" and stage == "rewrite":
        out_mean = mean(len(x) for x in res_replies) / 4   # production resolver: thinking off
    else:
        out_mean = b["out_mean"] * f * (1 if measured else REASONING_UNCERTAINTY)
    pe, pw = PRICE[provider]["expected"], PRICE[provider]["worst"]
    cap = CAP[stage]
    return {"in_mean": round(in_mean), "in_max": round(in_max), "out_mean": round(out_mean), "out_max_cap": cap,
            "reasoning_mean_est": round(b["reasoning_mean"] * f * (1 if measured else REASONING_UNCERTAINTY)) if provider != "ilmu" else 0,
            "cached_tokens_assumed": 0,
            "usd_expected": (in_mean * pe[0] + out_mean * pe[1]) / 1e6,
            "usd_worst": (in_max * pw[0] + cap * pw[1]) / 1e6,
            "basis": "measured" if measured else "estimated"}


NEW = ("anthropic", "openai", "gemini")
EXPERIMENTS = {
    "A_translation": {"stage": "translation", "queries": 40, "runs": 2, "new": NEW,
                      "reused": {"deepseek": "deepseek-flash thinking on, 2 runs, results_raw_deepseek.jsonl",
                                 "ilmu": "ilmu-v3.1, 2 runs, results_raw.jsonl"}},
    "B_rewrite": {"stage": "rewrite", "queries": 20, "runs": 2, "new": NEW,
                  "reused": {"deepseek": "production resolver (thinking off), 2 runs: 2026-12-05_normalise_e2e_run{1,2}.jsonl arm A (gold_v2, noisy_v1, fresh)"}},
    "C_answer": {"stage": "answer", "queries": 20, "runs": 2, "new": NEW,
                 "reused": {"deepseek": "m4-v6-layout thinking on, 2 runs on the saved contexts: 2026-12-02_prompt_gold-v2_answers_m4-v6-layout{,_run2}.jsonl"}},
}


def experiment_cost(e, queries=None, runs=None):
    q, r = queries or e["queries"], runs or e["runs"]
    out = {}
    for p in e["new"]:
        pr = per_request(p, e["stage"])
        out[p] = {**pr, "requests": q * r, "total_expected": round(pr["usd_expected"] * q * r, 4), "total_worst": round(pr["usd_worst"] * q * r, 4)}
    return out


# D: one configuration = one provider runs every LLM stage it is in. Translation only for non-English queries;
# generation only when the gate passes and the resolver does not stop (CLARIFY / UNCLEAR).
D = {"queries": 15, "runs": 1, "expected": {"translated": 9, "resolved": 15, "generated": 12},
     "worst": {"translated": 15, "resolved": 15, "generated": 15}}


def d_config(provider):
    stages = {"ilmu": ["translation"]}.get(provider, ["translation", "rewrite", "answer"])
    key = {"translation": "translated", "rewrite": "resolved", "answer": "generated"}
    exp = sum(per_request(provider, s)["usd_expected"] * D["expected"][key[s]] for s in stages)
    worst = sum(per_request(provider, s)["usd_worst"] * D["worst"][key[s]] for s in stages)
    calls_exp = sum(D["expected"][key[s]] for s in stages)
    calls_worst = sum(D["worst"][key[s]] for s in stages)
    return {"stages": stages, "calls_expected": calls_exp, "calls_worst": calls_worst,
            "total_expected": round(exp, 4), "total_worst": round(worst, 4)}


def plan(sizes, d_configs):
    """Per-provider totals for a plan: sizes = {exp: (queries, runs)}, d_configs = configurations per provider in D."""
    tot = {p: {"expected": 0.0, "worst": 0.0} for p in PRICE}
    for name, e in EXPERIMENTS.items():
        q, r = sizes[name]
        for p, c in experiment_cost(e, q, r).items():
            tot[p]["expected"] += c["total_expected"]
            tot[p]["worst"] += c["total_worst"]
    for p in PRICE:
        dc = d_config(p)
        tot[p]["expected"] += dc["total_expected"] * d_configs.get(p, 0)
        tot[p]["worst"] += dc["total_worst"] * d_configs.get(p, 0)
    return {p: {k: round(v, 3) for k, v in t.items()} | {"under_4_expected": t["expected"] <= 4, "under_4_worst": t["worst"] <= 4}
            for p, t in tot.items()}


FULL = {"A_translation": (40, 2), "B_rewrite": (20, 2), "C_answer": (20, 2)}
ONE_D = {p: 1 for p in PRICE}
STRICT = {"A_translation": (40, 2), "B_rewrite": (20, 2), "C_answer": (20, 1)}

result = {
    "generated": "2026-12-06", "paid_requests_made": 0,
    "assumptions": {"usd_per_myr": USD_PER_MYR, "tokenizer_factor_vs_deepseek": TOK, "reasoning_uncertainty_for_unmeasured": REASONING_UNCERTAINTY,
                    "output_caps_proposed": CAP, "worst_input_factor_unmeasured": WORST_IN_FACTOR, "cached_input": "not assumed (conservative)",
                    "worst_case_definition": "every request at the largest measured input and at the full output cap",
                    "D_mix": D, "prices_usd_per_1M": {p: v for p, v in PRICE.items()}},
    "measured_bases_deepseek_tokens": {k: {kk: round(vv) for kk, vv in v.items()} for k, v in base.items()},
    "per_request": {s: {p: per_request(p, s) for p in PRICE} for s in ("translation", "rewrite", "answer")},
    "experiments": {n: {"stage": e["stage"], "queries": e["queries"], "runs": e["runs"], "reused_no_cost": e["reused"],
                        "new": experiment_cost(e)} for n, e in EXPERIMENTS.items()},
    "D_end_to_end_per_configuration": {p: d_config(p) for p in PRICE},
    "plans": {
        "full_plan_one_D_config_each": {"sizes": FULL, "d_configs": ONE_D, "per_provider": plan(FULL, ONE_D)},
        "full_plan_no_D": {"sizes": FULL, "d_configs": {}, "per_provider": plan(FULL, {})},
        "strict_worst_case_C_one_run_D_one_config": {"sizes": STRICT, "d_configs": ONE_D, "per_provider": plan(STRICT, ONE_D)},
        "strict_safe_A40x2_B20x2_C14x2_no_D": {"sizes": {**FULL, "C_answer": (14, 2)}, "d_configs": {},
                                              "per_provider": plan({**FULL, "C_answer": (14, 2)}, {})},
    },
}
# Sensitivity: unmeasured models reason 2.5x DeepSeek's length instead of 1.5x (expected cost only).
REASONING_UNCERTAINTY = 2.5
result["sensitivity_expected_reasoning_x2.5"] = plan(FULL, ONE_D)
REASONING_UNCERTAINTY = 1.5
(HERE / "cost_estimates.json").write_text(json.dumps(result, indent=1))
for name, pl in result["plans"].items():
    print(name)
    for p, t in pl["per_provider"].items():
        print(f"   {p:10s} expected {t['expected']:.3f}  worst {t['worst']:.3f}")
for p, d in result["D_end_to_end_per_configuration"].items():
    print("D", p, d)
assert result["paid_requests_made"] == 0
