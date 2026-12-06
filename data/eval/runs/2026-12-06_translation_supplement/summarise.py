"""Builds summary.json, cost_breakdown.json and failures.json from the raw results and the scores. Offline.
Run: python3 -I data/eval/runs/2026-12-06_translation_supplement/summarise.py"""
import json, statistics as st, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from scores_supplement import DEVIATIONS, FULL
items = [json.loads(l) for l in open(HERE.parent / "2026-12-05_ilmu_translation/translation_set_v1.jsonl", encoding="utf-8")]
rows = [json.loads(l) for l in open(HERE / "results_raw.jsonl", encoding="utf-8")]
aborted = [json.loads(l) for l in open(HERE / "aborted_attempt1_results_raw.jsonl", encoding="utf-8")]
old = json.loads((HERE.parent / "2026-12-05_ilmu_translation/summary_with_deepseek.json").read_text())
summary, costs = {}, {}
for m in DEVIATIONS:
    sc = [DEVIATIONS[m].get(i["id"], (FULL, ""))[0] for i in items]
    avg = [round(st.mean(s[k] for s in sc), 2) for k in range(6)]
    by = {}
    for i, s in zip(items, sc):
        by.setdefault(i["lang"], []).append(st.mean(s))
    rr = [r for r in rows if r["model"] == m]
    ok = [r for r in rr if r["ok"]]
    lat = sorted(r["ms"] for r in ok)
    r1 = {r["id"]: r["content"] for r in ok if r["run"] == 1}
    r2 = {r["id"]: r["content"] for r in ok if r["run"] == 2}
    en = [i["id"] for i in items if i["lang"] == "en"]
    thoughts = sum(r["output_tokens"] - (r["usage_raw"].get("completion_tokens") or r["output_tokens"]) for r in ok) if m.startswith("gemini") else None
    summary[m] = dict(scores=avg, overall=round(st.mean(avg), 2), by_lang={k: round(st.mean(v), 2) for k, v in by.items()},
                      below5=sum(min(s) < 5 for s in sc), le3=sum(min(s) <= 3 for s in sc), ok=f"{len(ok)}/{len(rr)}",
                      failed_attempts=sum(len(r["failed_attempts"]) for r in rr),
                      lat_mean_med_p95=(round(st.mean(lat)), round(st.median(lat)), lat[round(.95 * (len(lat) - 1))]),
                      tok_in_out=(sum(r["input_tokens"] for r in ok), sum(r["output_tokens"] for r in ok)),
                      reasoning_reported=sum(r["reasoning_tokens"] or 0 for r in ok), gemini_hidden_thought_tokens=thoughts,
                      identical_runs=sum(r1[k] == r2[k] for k in r1),
                      en_exact_run1=sum((r1[i] or "").strip() == next(x["text"] for x in items if x["id"] == i) for i in en),
                      en_exact_run2=sum((r2[i] or "").strip() == next(x["text"] for x in items if x["id"] == i) for i in en),
                      leading_or_trailing_whitespace=sum((r["content"] or "") != (r["content"] or "").strip() for r in ok))
    usd = sum(r["cost_usd"] for r in ok)
    costs[m] = {"calls": len(ok), "usd": round(usd, 6), "usd_per_1000_queries": round(usd / len(ok) * 1000, 3),
                "input_tokens": summary[m]["tok_in_out"][0], "output_tokens_billed": summary[m]["tok_in_out"][1]}
ab = sum(r.get("cost_usd", 0) for r in aborted if r["ok"])
costs["aborted_attempt1"] = {"calls_billed": sum(r["ok"] for r in aborted), "usd_gemini": round(ab, 6),
                             "note": "first attempt stopped: the old .env key names no longer existed, so Claude and GPT sent nothing; one Gemini call was billed"}
costs["provider_totals_usd"] = {"anthropic": costs["claude-sonnet-5-5"]["usd"], "openai": costs["gpt-6.2-sol"]["usd"],
                                "gemini": round(costs["gemini-4-hydrogen"]["usd"] + ab, 6), "deepseek": 0, "ilmu": 0}
costs["estimate_before_run"] = {"anthropic": [0.28, 0.87], "openai": [0.20, 0.87], "gemini": [0.17, 0.65], "note": "expected / worst from the 2026-12-06 budget audit"}
costs["pricing_usd_per_1M"] = {"claude-sonnet-5-5": "input 2.00, output 10.00", "gpt-6.2-sol": "input 2.00 (cached 0.10), output 10.00",
                               "gemini-4-hydrogen": "input 1.50, output incl. thinking 7.50 (billed output = total_tokens - prompt_tokens)"}
summary["reused_baselines"] = {k: old[k] for k in ("deepseek-flash (thinking on)", "ilmu-v3.1")}
(HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
(HERE / "cost_breakdown.json").write_text(json.dumps(costs, indent=1))
(HERE / "failures.json").write_text(json.dumps({"main_run": [{"run": r["run"], "id": r["id"], "model": r["model"], "errors": r["failed_attempts"]} for r in rows if r["failed_attempts"] or not r["ok"]],
                                                "aborted_attempt1": [{"run": r["run"], "id": r["id"], "model": r["model"], "ok": r["ok"], "error": r.get("error")} for r in aborted],
                                                "note": "Main run: 240/240 succeeded on the first attempt. The aborted first attempt (4 rows) is kept: Claude and GPT failed before sending (key names), the runner was stopped by hand after item 1; its first-call stop rule only covered HTTP errors and was widened before the rerun."}, indent=1))
for m, s in summary.items():
    print(m, json.dumps(s, ensure_ascii=False)[:700])
print(json.dumps(costs["provider_totals_usd"]))
