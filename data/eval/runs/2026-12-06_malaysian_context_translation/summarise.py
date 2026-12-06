"""Unblind the manual scores and write evaluation_results.csv, consistency_analysis.csv and summary.json.
Decision rules are applied exactly as in PREREGISTRATION.md.
Run: python3 -I data/eval/runs/2026-12-06_malaysian_context_translation/summarise.py
"""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from scores_manual import S  # noqa: E402

W = {"M": .20, "C": .20, "I": .20, "T": .15, "E": .10, "P": .10, "S": .05}
MALAYSIAN = ("ms", "manglish", "mixed")


def p95(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(0.95 * (len(xs) - 1)))]


def main():
    items = {r["id"]: r for r in map(json.loads, open(HERE / "dataset_draft.jsonl", encoding="utf-8"))}
    rows = [json.loads(l) for l in open(HERE / "translation_outputs.jsonl", encoding="utf-8")]
    auto = {(r["run"], r["id"], r["model"]): r for r in map(json.loads, open(HERE / "automated_checks.jsonl", encoding="utf-8"))}
    gate = {(r["run"], r["id"], r["model"]): r for r in json.load(open(HERE / "gate_results.json"))["cases"]["real_outputs"]}
    key = json.load(open(HERE / "blind_key.json"))
    out = {(r["run"], r["id"], r["model"]): r for r in rows}
    models = sorted({r["model"] for r in rows})
    assert all(r["ok"] for r in rows) and len(rows) == 600

    ev, cons = [], []
    for iid, labels in key.items():
        it = items[iid]
        for lab, m in labels.items():
            s = S.get(iid, {}).get(lab, {})
            d = {k: s.get("d", {}).get(k, (5, ""))[0] for k in "MCITEP"}
            d["S"] = s.get("S", (5, ""))[0]
            same = out[(1, iid, m)]["content"] == out[(2, iid, m)]["content"]
            f1 = s.get("f1", [])
            f2 = f1 if same else s.get("f2", [])
            crit = lambda fs: [f for f in fs if f[1] == "critical"]
            a1, a2 = auto[(1, iid, m)], auto[(2, iid, m)]
            ev.append({"id": iid, "category": it["category"], "script": it["script"], "model": m, "blind_label": lab,
                       **{k: d[k] for k in "MCITEPS"}, "weighted": round(sum(W[k] * d[k] for k in W), 3),
                       "critical_run1": len(crit(f1)), "critical_run2": len(crit(f2)),
                       "flags_run1": "; ".join(f"{t}/{sev}: {why}" for t, sev, why in f1),
                       "flags_run2": "; ".join(f"{t}/{sev}: {why}" for t, sev, why in f2),
                       "deductions": "; ".join(f"{k}{v[0]}: {v[1]}" for k, v in s.get("d", {}).items()),
                       "missing_keep_run1": json.dumps(a1["missing_keep"], ensure_ascii=False),
                       "missing_keep_run2": json.dumps(a2["missing_keep"], ensure_ascii=False),
                       "strict_fail_run1": a1["strict_fail"], "strict_fail_run2": a2["strict_fail"],
                       "gate_pass_run1": gate[(1, iid, m)]["passed"], "gate_pass_run2": gate[(2, iid, m)]["passed"],
                       "unchanged_run1": a1["unchanged_from_input"], "unchanged_run2": a2["unchanged_from_input"],
                       "qmark_mismatch_run1": a1["qmark_mismatch"], "commentary_pattern_run1": a1["commentary_pattern"],
                       "output_run1": out[(1, iid, m)]["content"], "output_run2": out[(2, iid, m)]["content"]})
            cons.append({"id": iid, "category": it["category"], "model": m, "exact_match": same, "semantic_consistency": d["S"],
                         "reason": s.get("S", (5, ""))[1], "critical_run1": len(crit(f1)), "critical_run2": len(crit(f2)),
                         "output_run1": out[(1, iid, m)]["content"], "output_run2": out[(2, iid, m)]["content"]})

    for name, data in (("evaluation_results.csv", ev), ("consistency_analysis.csv", cons)):
        with open(HERE / name, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(sorted(data, key=lambda r: (r["model"], r["id"])))

    summ = {}
    for m in models:
        e = [r for r in ev if r["model"] == m]
        rr = [r for r in rows if r["model"] == m]
        sub = lambda cats: [r for r in e if r["category"] in cats]
        crit = lambda es: sum(r["critical_run1"] + r["critical_run2"] for r in es)
        mean = lambda es: round(statistics.mean(r["weighted"] for r in es), 3)
        non_en = [r for r in e if r["category"] != "en-my"]
        summ[m] = {
            "weighted_mean_run1": mean(e),
            "dimension_means": {k: round(statistics.mean(r[k] for r in e), 3) for k in "MCITEPS"},
            "weighted_by_category": {c: mean(sub((c,))) for c in ("ms", "manglish", "zh", "en-my", "mixed")},
            "weighted_malaysian_65": mean(sub(MALAYSIAN)),
            "weighted_zh_hans_hant": [mean([r for r in e if r["script"] == s]) for s in ("hans", "hant")],
            "critical_errors_both_runs": crit(e),
            "critical_by_category": {c: crit(sub((c,))) for c in ("ms", "manglish", "zh", "en-my", "mixed")},
            "critical_malaysian_65": crit(sub(MALAYSIAN)),
            "critical_types": dict(sorted(((t, sum(1 for r in e for f in (r["flags_run1"], r["flags_run2"]) if f.startswith(t) or f"; {t}/" in f))
                                           for t in ("untranslated", "intent_swap", "meaning", "negation", "subject", "hallucination", "missing_amount", "commentary")))),
            "items_with_any_deduction": sum(1 for r in e if any(r[k] < 5 for k in "MCITEPS")),
            "items_at_3_or_less": sum(1 for r in e if min(r[k] for k in "MCITEPS") <= 3),
            "not_normalised_outputs_both_runs": sum(r["flags_run1"].count("not_normalised") + r["flags_run2"].count("not_normalised") for r in e),
            "unchanged_non_english_outputs_both_runs": sum(r["unchanged_run1"] + r["unchanged_run2"] for r in non_en),
            "strict_fail_outputs_both_runs": sum(r["strict_fail_run1"] + r["strict_fail_run2"] for r in non_en),
            "gate_fail_outputs_both_runs": sum((not r["gate_pass_run1"]) + (not r["gate_pass_run2"]) for r in e),
            "missing_keep_outputs_both_runs": sum((r["missing_keep_run1"] != "[]") + (r["missing_keep_run2"] != "[]") for r in e),
            "qmark_mismatch_run1": sum(r["qmark_mismatch_run1"] for r in e),
            "commentary_pattern_run1": sum(r["commentary_pattern_run1"] for r in e),
            "en_controls_exact": [sum(1 for r in e if r["category"] == "en-my" and r[f"unchanged_run{k}"]) for k in (1, 2)],
            "exact_match_runs": sum(1 for c in cons if c["model"] == m and c["exact_match"]),
            "semantic_consistent_runs": sum(1 for c in cons if c["model"] == m and c["semantic_consistency"] == 5),
            "calls": len(rr), "failed_calls": sum(not r["ok"] for r in rr), "retries": sum(r["retries"] for r in rr),
            "finish_reasons": dict((k, sum(1 for r in rr if r["finish_reason"] == k)) for k in {r["finish_reason"] for r in rr}),
            "model_returned": sorted({r["model_returned"] for r in rr}),
            "leading_or_trailing_whitespace_raw": sum((r["content_raw"] or "") != (r["content_raw"] or "").strip() for r in rr),
            "latency_ms": {"mean": round(statistics.mean(r["ms"] for r in rr)), "median": round(statistics.median(r["ms"] for r in rr)),
                           "p95": p95([r["ms"] for r in rr])},
            "tokens": {"prompt": sum(r["prompt_tokens"] or 0 for r in rr), "completion": sum(r["completion_tokens"] or 0 for r in rr),
                       "total": sum(r["total_tokens"] or 0 for r in rr), "reasoning_reported": sum(r["reasoning_tokens"] or 0 for r in rr)},
            "cost": round(sum(r["cost"] for r in rr), 4), "currency": rr[0]["currency"],
            "cost_per_1000_queries": round(sum(r["cost"] for r in rr) / len(rr) * 1000, 3),
        }

    # decision rules, as pre-registered
    I, D, G = "ilmu-v3.1", "deepseek-flash (thinking on)", "gemini-4-hydrogen"
    def advantage(cmp_key, wkey, margin):
        a = [summ[o][cmp_key] - summ[I][cmp_key] for o in (D, G)]  # errors others minus ILMU (positive = ILMU fewer)
        b = [summ[I][wkey] - summ[o][wkey] for o in (D, G)]
        if all(x > margin for x in a) and all(x >= 0.10 for x in b):
            return "advantage"
        if any(x < -margin for x in a) and any(x <= -0.10 for x in b):
            return "disadvantage"
        return "no measurable advantage"
    for m in models:
        summ[m]["critical_manglish_30"] = summ[m]["critical_by_category"]["manglish"]
        summ[m]["weighted_manglish_30"] = summ[m]["weighted_by_category"]["manglish"]
    ranked = sorted(models, key=lambda m: summ[m]["critical_errors_both_runs"])
    best = summ[ranked[0]]["critical_errors_both_runs"]
    within = [m for m in models if summ[m]["critical_errors_both_runs"] - best <= 3]
    usd = lambda m: summ[m]["cost_per_1000_queries"] / (4.20 if summ[m]["currency"] == "RM" else 1)
    pick = ranked[0] if len(within) == 1 else sorted(within, key=lambda m: (m != D, usd(m), summ[m]["latency_ms"]["p95"]))[0]
    decisions = {
        "Q1_malaysian_65": advantage("critical_malaysian_65", "weighted_malaysian_65", 3),
        "Q2_manglish_30": advantage("critical_manglish_30", "weighted_manglish_30", 2),
        "Q5_gemini_justifies_cost": all(summ[o]["critical_errors_both_runs"] - summ[G]["critical_errors_both_runs"] > 3 for o in (I, D)),
        "Q6_selected": pick, "Q6_within_margin_of_best": within, "Q6_decided_by": "quality" if len(within) == 1 else "pre-registered tie-break",
        "Q7_architecture_change": "not sufficient (draft_unverified data, Claude-only scoring, no human review)",
        "usd_per_rm_assumed": 4.20,
    }
    (HERE / "summary.json").write_text(json.dumps({"models": summ, "decisions": decisions}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"decisions": decisions, **{m: {k: summ[m][k] for k in ("weighted_mean_run1", "weighted_malaysian_65", "weighted_by_category",
          "critical_errors_both_runs", "critical_by_category", "critical_types", "not_normalised_outputs_both_runs",
          "unchanged_non_english_outputs_both_runs", "strict_fail_outputs_both_runs", "gate_fail_outputs_both_runs",
          "missing_keep_outputs_both_runs", "exact_match_runs", "semantic_consistent_runs", "latency_ms", "cost", "currency",
          "cost_per_1000_queries", "items_with_any_deduction", "items_at_3_or_less", "en_controls_exact", "finish_reasons",
          "model_returned", "leading_or_trailing_whitespace_raw", "tokens", "dimension_means", "weighted_zh_hans_hant", "qmark_mismatch_run1", "commentary_pattern_run1")} for m in models}}, indent=1))


main()
