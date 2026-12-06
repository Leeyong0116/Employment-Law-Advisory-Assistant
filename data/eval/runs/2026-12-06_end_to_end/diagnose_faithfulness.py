"""Experiment D, J0 diagnosis (author's approval 2026-12-06): why did RAGAS faithfulness score SWK-165 0.00 and RDT-006 0.14
when their claims are in the context? Faithfulness only, the same two items and inputs as judge_trial.py retry, at
reasoning_effort "low" (as the retry) and "medium". Every request's messages and every reply are saved, so the judge's
statements and verdicts can be read. Same compatibility rewrite as the retry. Guard: USD 0.15 for this diagnosis.
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_end_to_end/diagnose_faithfulness.py [labelled]

Finding of the first run: the judge marked statements 0 because "the context does not identify Sarawak": it was given bare
chunk content, while the generator sees each chunk under a header (citation, section title, jurisdiction, status).
`labelled`: the contexts are built by production's own src.generation.prompt._block, i.e. the numbered blocks exactly as
the generator saw them (jurisdiction notes, instructions and question not included); effort "low" only; written to
judge_faithfulness_diagnosis_labelled.json. Limit USD 0.10 (the diagnosis total stays under 0.15).
"""
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

import sys

import httpx
from openai import AsyncOpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

from src.generation.citations import MARKER
from src.generation.prompt import _block
from src.retrieval.schema import RetrievedChunk

HERE = Path("/app/data/eval/runs/2026-12-06_end_to_end")
LABELLED = sys.argv[1:] == ["labelled"]
OUT = HERE / ("judge_faithfulness_diagnosis_labelled.json" if LABELLED else "judge_faithfulness_diagnosis.json")
MODEL, PRICE = "gpt-6.2-sol", (2.00, 10.00)
LIMIT, OPENAI_CAP, PRIOR = (0.10, 3.50, 0.5402) if LABELLED else (0.15, 3.50, 0.4912)  # PRIOR: OpenAI spend on 2026-12-06 before this run
ITEMS = ["SWK-165", "RDT-006"]
calls, effort = [], {"now": None}
spent = lambda: sum(c.get("usd", 0) for c in calls)


class Guarded(httpx.AsyncHTTPTransport):
    async def handle_async_request(self, req):
        if spent() >= LIMIT or PRIOR + spent() >= OPENAI_CAP:
            raise RuntimeError(f"judge guard: diagnosis spend {spent():.4f} reached the limit")
        body = json.loads(req.content or b"{}")
        if "max_tokens" in body:
            body["max_completion_tokens"] = body.pop("max_tokens")
        body.pop("temperature", None)
        body.pop("top_p", None)
        body["reasoning_effort"] = effort["now"]
        calls.append({"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "effort": effort["now"],
                      "messages": body.get("messages"), "response_format": bool(body.get("response_format") or body.get("tools"))})
        headers = [(k, v) for k, v in req.headers.items() if k.lower() != "content-length"]
        return await super().handle_async_request(httpx.Request(req.method, req.url, headers=headers, content=json.dumps(body).encode()))


async def on_response(resp):
    await resp.aread()
    call, data = calls[-1], resp.json()
    call["status"] = resp.status_code
    msg = ((data.get("choices") or [{}])[0].get("message") or {})
    call["reply"] = msg.get("content") or json.dumps(msg.get("tool_calls"))
    u = data.get("usage") or {}
    call["input"], call["output"] = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    call["reasoning"] = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
    call["usd"] = (call["input"] * PRICE[0] + call["output"] * PRICE[1]) / 1e6
    if resp.status_code != 200:
        call["error"] = json.dumps(data.get("error") or data)[:600]


def inputs():
    store = {c["chunk_id"]: c for f in ("chunks", "award_chunks") for c in map(json.loads, open(f"/app/data/processed/{f}.jsonl", encoding="utf-8"))}
    rows = {r["id"]: r for r in map(json.loads, open(HERE / "records_run1.jsonl", encoding="utf-8")) if r["id"] in ITEMS and r["set"] == "gold_v2"}

    def contexts(chunks):
        if not LABELLED:
            return [store[c]["content"] for c, _ in chunks]
        objs = [RetrievedChunk(**store[c], added_because=why) for c, why in chunks]
        position = {o.chunk_id: n for n, o in enumerate(objs, start=1)}
        return [_block(n, o, position) for n, o in enumerate(objs, start=1)]

    return [{"id": i, "user_input": rows[i]["question"], "response": MARKER.sub("", rows[i]["answer"]["answer"]),
             "retrieved_contexts": contexts(rows[i]["retrieval"]["chunks"])} for i in ITEMS]


async def main():
    assert not OUT.exists(), "never overwritten"
    key = next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open("/app/.env") if l.split("=", 1)[0].strip() == "OPENAI_API_KEY")
    client = AsyncOpenAI(api_key=key, max_retries=2, http_client=httpx.AsyncClient(timeout=300, transport=Guarded(), event_hooks={"response": [on_response]}))
    metric = Faithfulness(llm=llm_factory(MODEL, client=client, max_tokens=8192))
    results, stopped = [], None
    for level in (("low",) if LABELLED else ("low", "medium")):
        effort["now"] = level
        for it in inputs():
            n0 = len(calls)
            try:
                score = (await metric.ascore(user_input=it["user_input"], response=it["response"], retrieved_contexts=it["retrieved_contexts"])).value
            except Exception as e:  # recorded; the diagnosis stops
                score, stopped = None, f"{it['id']} {level}: {type(e).__name__}: {str(e)[:300]}"
            results.append({"id": it["id"], "effort": level, "faithfulness": score, "calls": len(calls) - n0,
                            "usd": round(sum(c.get("usd", 0) for c in calls[n0:]), 5)})
            print(it["id"], level, score, f"USD {spent():.4f}", flush=True)
            if stopped:
                break
        if stopped:
            break
    OUT.write_text(json.dumps({"model": MODEL, "stopped": stopped, "usd": round(spent(), 5), "openai_cumulative_usd": round(PRIOR + spent(), 4),
                               "results": results, "calls": calls}, indent=1, ensure_ascii=False))
    print(json.dumps({"stopped": stopped, "usd": round(spent(), 5), "results": results}, indent=1))


asyncio.run(main())
