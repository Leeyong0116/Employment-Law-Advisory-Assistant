"""Experiment D: run 1 vs run 2 repeatability (plan Section 5, measure C "repeatability between runs"). Offline, no API.
Reads records_run<A>/<B>.jsonl and eval_run<A>/<B>.json (evaluate.py); writes compare_run<A>_run<B>.json.
Run (repo root): python3 -I data/eval/runs/2026-12-06_end_to_end/compare_runs.py [A B]   (default 1 2; stage 2: 3 4)
"""
import json
import sys
from pathlib import Path

HERE = Path("data/eval/runs/2026-12-06_end_to_end")
WATCH = ["SWK-106", "JTKSM-68", "JPPM-013", "SBH-078"]
DEFECTS = ["NOISY-JTKSM-74", "JPPM-013", "SWK-069", "NOISY-SWK-069", "SWK-033", "RO-14", "REG-12"]
load = lambda n: {r["id"]: r for r in map(json.loads, open(HERE / f"records_run{n}.jsonl", encoding="utf-8"))}
A, B = sys.argv[1:3] if len(sys.argv) > 2 else ("1", "2")
r1, r2 = load(A), load(B)
e1, e2 = (json.load(open(HERE / f"eval_run{n}.json")) for n in (A, B))
assert r1.keys() == r2.keys() and len(r1) in (189, 30)


def outcome(r):
    a = r["answer"]
    return "error" if a is None else (a["abstention"]["reason"] if a.get("abstention") else a["status"])


cited = lambda r: sorted(c["chunk_id"] for c in (r["answer"] or {}).get("citations", []))
ret = lambda r, k: (r["retrieval"] or {}).get(k)
ctx = lambda r: sorted(i for i, _ in (r["retrieval"] or {}).get("chunks", []))


def block(ids):
    both = [i for i in ids if outcome(r1[i]) == outcome(r2[i]) == "answered"]
    return {"items": len(ids),
            "outcome_same": f"{sum(outcome(r1[i]) == outcome(r2[i]) for i in ids)}/{len(ids)}",
            "outcome_flips": {i: f"{outcome(r1[i])} -> {outcome(r2[i])}" for i in ids if outcome(r1[i]) != outcome(r2[i])},
            "resolver_query_same": f"{sum(ret(r1[i], 'searched') == ret(r2[i], 'searched') for i in ids)}/{len(ids)}",
            "top5_same": f"{sum(ret(r1[i], 'top5') == ret(r2[i], 'top5') for i in ids)}/{len(ids)}",
            "context_same": f"{sum(ctx(r1[i]) == ctx(r2[i]) for i in ids)}/{len(ids)}",
            "top5_differs_with_same_query": [i for i in ids if ret(r1[i], "searched") == ret(r2[i], "searched") and ret(r1[i], "top5") != ret(r2[i], "top5")],
            "answered_both": len(both),
            "cited_set_same (answered both)": f"{sum(cited(r1[i]) == cited(r2[i]) for i in both)}/{len(both)}",
            "answer_text_same (answered both)": f"{sum(r1[i]['answer']['answer'] == r2[i]['answer']['answer'] for i in both)}/{len(both)}"}


def summary(e, s):
    a, b, c = e[s]["A_abstention"], e[s]["B_retrieval"], e[s]["C_generation"]
    lat = next(v for k, v in c.items() if k.startswith("latency_ms"))
    return {"in_scope_answered": f"{a['in_scope_answered']}/{a['in_scope']}", "out_of_scope_answered": a["out_of_scope_answered"],
            "in_scope_not_answered_by_where": a["in_scope_not_answered_by_where"], "hit@5": b["hit@5"], "mrr@5": b["mrr@5"],
            "recall@5": b["recall@5"], "expected_cited": c["expected_cited (answered items with expected ids)"],
            "invalid_markers": c["invalid_markers"], "region_leaks": c["region_leaks"], "truncated": c["truncated"],
            "uncited_per_answer": c["uncited_per_answer"], "words_median": c["words_median"],
            "latency_median_total_ms": lat["total"]["median"], "latency_p95_total_ms": lat["total"]["p95"],
            "answer_stage_median_ms": lat["answer"]["median"], "usd_peak_per_answered_median": c["usd_peak_per_answered_item_median"]}


def main():
    sets = list(dict.fromkeys(r["set"] for r in r1.values()))
    out = {"runs": [A, B], "cost_usd_peak": {"run1": e1["usd_peak_total"], "run2": e2["usd_peak_total"]}, "errors": {"run1": e1["errors"], "run2": e2["errors"]}}
    for s in sets:
        ids = [i for i in r1 if r1[i]["set"] == s]
        out[s] = {"repeatability": block(ids)}
        if s == "regression":
            out[s] |= {"run1": e1[s]["passed"], "run2": e2[s]["passed"], "failed_run2": e2[s]["failed"]}
        else:
            out[s] |= {"run1": summary(e1, s), "run2": summary(e2, s)}
    out["all"] = block(list(r1))
    if "NOISY-JTKSM-74" in r1:  # stage 1 only (in the outputs, "run1" / "run2" mean runs A and B)
        out["known_defects_and_watch"] = {
            i: {"run1": outcome(r1[i]), "run2": outcome(r2[i]), "cited_run1": cited(r1[i]), "cited_run2": cited(r2[i])} for i in WATCH + DEFECTS}
        out["known_defects_and_watch"]["NOISY-JTKSM-74"]["written_contract_sentence_run2"] = [
            s for s in (r2["NOISY-JTKSM-74"]["answer"] or {}).get("answer", "").split("\n") if "writing" in s or "written" in s]
    out["material_defect_candidates_run2"] = e2["material_defect_candidates"]
    (HERE / f"compare_run{A}_run{B}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False)[:15000])


main()
