"""Look at award lane scores on the gold v1 questions, to choose a PROVISIONAL award threshold (A3).

    python -m scripts.award_lane_probe

Runs every gold question through the real pipeline (hybrid_rerank, gate on)
with the award lane switched on for this run only (config.yaml keeps it off)
and no award threshold, so the best award scores are visible. For each
question that passes the statute gate it records the top award paragraphs
and their reranker scores, and times the statute pipeline with and without
the lane. It also checks the region rule on real data: no award applying the
EA for a Sabah or Sarawak question.

Gold v1 is used only to look at score ranges. The award threshold is
calibrated on gold set v2 in A6; the value chosen from this probe is marked
PROVISIONAL in config and is never reported as a result.

Writes data/eval/runs/<date>_award_lane_probe.json.
"""

from __future__ import annotations

import json
import tempfile
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

import yaml

CANDIDATES = [0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5]
TOP = 3  # award paragraphs kept per question in the probe (the lane itself adds at most 2)
OUT_DIR = Path("data/eval/runs")


def main() -> None:
    from src.retrieval.pipeline import Retriever

    config = yaml.safe_load(Path("config/config.yaml").read_text(encoding="utf-8"))
    config["retrieval"]["award_lane"] = {**config["retrieval"]["award_lane"], "enabled": True, "threshold": 0.0,
                                         "max_awards": TOP}
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False, encoding="utf-8") as handle:
        yaml.safe_dump(config, handle, allow_unicode=True)
    retriever = Retriever.from_config(handle.name)
    lane = retriever.award_lane
    gold = [json.loads(line) for line in Path("data/eval/gold_set.jsonl").open(encoding="utf-8") if line.strip()]
    ea_awards = {d for d in retriever.award_docs[None] if d not in retriever.award_docs["sabah"]}

    retriever.retrieve("warm up the models", None)
    rows = []
    for item in gold:
        retriever.award_lane = None
        start = time.perf_counter()
        statute_only = retriever.retrieve(item["question"], item["region"])
        statute_ms = (time.perf_counter() - start) * 1000
        retriever.award_lane = lane
        start = time.perf_counter()
        result = retriever.retrieve(item["question"], item["region"])
        lane_ms = (time.perf_counter() - start) * 1000
        awards = [c for c in result.chunks if c.added_because == "award"]
        assert [c.chunk_id for c in result.chunks if c.added_because != "award"] == \
            [c.chunk_id for c in statute_only.chunks], f"statute chunks moved for {item['id']}"
        rows.append({
            "id": item["id"], "topic": item.get("topic"), "region": item["region"],
            "scope": item["scope_class"], "answered": not result.abstained,
            "statute_ms": round(statute_ms), "lane_ms": round(lane_ms),
            "awards": [{"chunk_id": c.chunk_id, "citation": c.citation, "score": round(c.score, 4),
                        "section_title": c.section_title, "text": c.content[:300]} for c in awards],
            "region_leak": [c.chunk_id for c in awards
                            if item["region"] in ("sabah", "sarawak") and c.chunk_id.rsplit("_p", 1)[0] in ea_awards],
        })

    answered = [r for r in rows if r["answered"]]
    best = lambda r: r["awards"][0]["score"] if r["awards"] else 0.0  # noqa: E731
    by_topic = defaultdict(list)
    for r in answered:
        by_topic[f"{r['scope']} / {r['topic']}"].append(r)
    table = {f"{t:g}": {group: f"{sum(best(r) >= t for r in rs)}/{len(rs)}" for group, rs in sorted(by_topic.items())}
             for t in CANDIDATES}
    timing = [r["lane_ms"] - r["statute_ms"] for r in answered]
    report = {
        "date": date.today().isoformat(), "index_version": retriever.index_version, "lane": {**lane, "threshold": None},
        "questions": len(rows), "answered": len(answered),
        "region_leaks": [r["id"] for r in rows if r["region_leak"]],
        "questions_with_an_award_at_threshold": table,
        "extra_ms_median": sorted(timing)[len(timing) // 2] if timing else None,
        "extra_ms_max": max(timing, default=None),
        "rows": rows,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{date.today().isoformat()}_award_lane_probe.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{len(answered)}/{len(rows)} questions pass the statute gate; region leaks: {report['region_leaks'] or 'none'}")
    print(f"extra time for the award lane: median {report['extra_ms_median']} ms, max {report['extra_ms_max']} ms")
    print("\nquestions (answered) whose best award scores at or above the threshold, by scope / topic")
    groups = sorted(by_topic)
    print(f"{'threshold':>10}  " + "  ".join(f"{g[:22]:>22}" for g in groups))
    for t in CANDIDATES:
        print(f"{t:>10g}  " + "  ".join(f"{table[f'{t:g}'][g]:>22}" for g in groups))
    print("\nbest award per answered question")
    for r in answered:
        top = r["awards"][0] if r["awards"] else None
        print(f"  {r['id']:12} {r['scope'][:8]:8} {str(r['topic'])[:14]:14} "
              + (f"{top['score']:.4f}  {top['citation']}" if top else "-"))
    print(f"\nreport: {out}")


if __name__ == "__main__":
    main()
