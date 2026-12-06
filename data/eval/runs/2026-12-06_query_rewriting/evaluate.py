"""Experiment B, offline stage (no API call): production parser + production retrieval for every arm.

Arms: original (the user's text), DeepSeek baseline (2026-12-05 normalise arm A, runs 1-2, reused), and the three new
models (results_raw.jsonl). Each reply goes through condense.parse_resolution (the production parser and checks, as
production does); KEEP or a failed check searches the user's own text; CLARIFY / UNCLEAR search nothing (as deployed).
Every searched text goes through the same function: Engine.retrieve (gate 0.01) and the ungated Retriever.retrieve for
the reranked top 5 (as the 2026-12-05 baseline). Metrics at K=5 against noisy_set_v1 expected_chunk_ids (in scope only).
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_query_rewriting/evaluate.py
"""
import json
import math
from pathlib import Path

from src.api.engine import Engine
from src.generation.condense import parse_resolution

HERE = Path("/app/data/eval/runs/2026-12-06_query_rewriting")
RUNS = HERE.parent
T, K = 0.01, 5
FORMS = ("KEEP", "REWRITE:", "CLARIFY:", "UNCLEAR")


def metrics(top, rel):
    hits = [c in rel for c in top[:K]]
    first = next((n for n, h in enumerate(hits, 1) if h), None)
    dcg = sum(1 / math.log2(n + 1) for n, h in enumerate(hits, 1) if h)
    idcg = sum(1 / math.log2(n + 1) for n in range(1, min(len(rel), K) + 1))
    return {"recall": sum(hits) / len(rel), "precision": sum(hits) / K, "mrr": 1 / first if first else 0.0,
            "ndcg": dcg / idcg, "hit": float(any(hits))}


def main():
    items = {i["id"]: i for i in map(json.loads, open(HERE / "selected_queries.jsonl", encoding="utf-8"))}
    engine = Engine.from_config()
    r = engine.retriever
    assert r._threshold("hybrid_rerank") == T

    def retrieve(text, region):
        g = engine.retrieve(text, region)
        u = r.retrieve(text, region, "hybrid_rerank", gate=False)
        assert (u.gate_score >= T) == (not g.abstained), (text, u.gate_score)
        return {"top5": [c.chunk_id for c in u.chunks if c.added_because == "retrieved"][:K], "gate_score": round(u.gate_score, 6), "gate_pass": not g.abstained}

    rows = []
    for i in items.values():
        for run in (1, 2):
            rows.append({"arm": "original", "run": run, "id": i["id"], "decision": "original", "query": i["question"], "reply": None, "format_ok": None})
    for run in (1, 2):
        base = {x["id"]: x["A"] for x in map(json.loads, open(RUNS / f"2026-12-05_normalise_e2e_run{run}.jsonl")) if x["set"] == "noisy_v1"}
        for iid in items:
            a = base[iid]
            rows.append({"arm": "deepseek-flash (thinking off, reused)", "run": run, "id": iid, "decision": a["decision"], "query": a["query"],
                         "options": a.get("options") or [], "reply": a["reply"], "format_ok": (a["reply"] or "").upper().startswith(FORMS),
                         "baseline_top5": a.get("top5"), "baseline_gate_score": a.get("gate_score")})
    for x in map(json.loads, open(HERE / "results_raw.jsonl", encoding="utf-8")):
        q = items[x["id"]]["question"]
        if not x["ok"]:
            rows.append({"arm": x["model"], "run": x["run"], "id": x["id"], "decision": "failed", "query": None, "reply": None, "format_ok": False})
            continue
        text = x["content"] or ""
        res = parse_resolution(text, q, [])
        lines = [l for l in text.strip().splitlines() if l.strip()]
        rows.append({"arm": x["model"], "run": x["run"], "id": x["id"], "decision": res.decision, "query": res.query, "options": list(res.options),
                     "reply": text, "format_ok": len(lines) == 1 and lines[0].strip().upper().startswith(FORMS),
                     "check_rejected": lines[0].strip().upper().startswith(("REWRITE:", "CLARIFY:")) and res.decision == "keep" if lines else False})
    cache = {}
    for row in rows:
        it = items[row["id"]]
        if row["decision"] in ("clarify", "unclear", "failed"):
            row |= {"searched": False, "top5": [], "gate_pass": False, "gate_score": None}
        else:
            key = (row["query"], it["region"])
            cache[key] = cache.get(key) or retrieve(*key)
            row |= {"searched": True, **cache[key]}
        if it["in_scope"]:
            row["metrics"] = metrics(row["top5"], set(it["expected_chunk_ids"]))
    (HERE / "evaluated.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")

    summary = {}
    for arm in dict.fromkeys(x["arm"] for x in rows):
        for run in (1, 2):
            rs = [x for x in rows if x["arm"] == arm and x["run"] == run]
            ins = [x for x in rs if items[x["id"]]["in_scope"]]
            outs = [x for x in rs if not items[x["id"]]["in_scope"]]
            summary[f"{arm} | run {run}"] = {
                "decisions": {d: sum(x["decision"] == d for x in rs) for d in ("original", "keep", "rewrite", "clarify", "unclear", "failed")},
                **{f"{m}@5": round(sum(x["metrics"][m] for x in ins) / len(ins), 3) for m in ("recall", "precision", "ndcg", "hit")},
                "mrr@5": round(sum(x["metrics"]["mrr"] for x in ins) / len(ins), 3),
                "in_scope_gate_pass": f"{sum(x['gate_pass'] for x in ins)}/{len(ins)}",
                "out_of_scope_gate_pass": f"{sum(x['gate_pass'] for x in outs)}/{len(outs)}",
                "format_ok": None if arm == "original" else f"{sum(bool(x['format_ok']) for x in rs)}/{len(rs)}",
                "check_rejected_rewrites": sum(bool(x.get("check_rejected")) for x in rs)}
    recheck = [x for x in rows if x.get("baseline_top5") is not None and x["searched"]]
    summary["deepseek_baseline_retrieval_recheck"] = {"rows": len(recheck), "top5_identical_to_2026_12_05": sum(x["top5"] == x["baseline_top5"] for x in recheck)}
    (HERE / "retrieval_metrics.json").write_text(json.dumps(summary, indent=1))
    for k, v in summary.items():
        print(k, json.dumps(v))


main()
