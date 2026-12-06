"""Experiment D, J0: GPT-6.2 Sol judge trial on 3 answered gold v2 items from R1 (plan Section 7). Evaluation only.
Items: answered in-scope gold v2 items of records_run1.jsonl with the fewest, the median and the most context chunks.
Metrics (RAGAS 0.4.3 collections, unchanged): faithfulness, answer relevancy (local bge-m3 embeddings), context precision
with reference, context recall. RAGAS's own settings are kept except max_tokens (8192, as RAGAS advises for GPT-5+ models
and as in Experiment C). No wrapper changes any request: an httpx hook only records each request's sampling parameters and
each response's token usage, and refuses to send once the trial reaches USD 0.50 (or the OpenAI cap of 3.50 cumulative).
A rejected request is recorded and the trial stops; nothing is retried with other settings and no model is substituted.
Run: docker compose run --rm -T -e PYTHONPATH=/app ml python data/eval/runs/2026-12-06_end_to_end/judge_trial.py [retry]

J0 retry (author's approval 2026-12-06), written to judge_trial_retry.json; judge_trial.json (the failed first try) is kept.
GPT-6.2 Sol rejects max_tokens (first try: HTTP 400) and temperature / top_p (Experiment C), so an evaluation-only transport
rewrites each request RAGAS builds: max_tokens -> max_completion_tokens, temperature and top_p dropped, reasoning_effort
"low" set explicitly (the model's default is not documented; low keeps the judge inside the budget). Both the parameters
RAGAS asked for and those sent are recorded. Prompts, metrics and items are unchanged from the first try.
"""
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
from openai import AsyncOpenAI
from ragas.embeddings.base import BaseRagasEmbedding
from ragas.llms import llm_factory
from ragas.metrics.collections import AnswerRelevancy, ContextPrecisionWithReference, ContextRecall, Faithfulness

from src.generation.citations import MARKER
from src.indexing.embed import BgeM3Embedder

HERE = Path("/app/data/eval/runs/2026-12-06_end_to_end")
RETRY = sys.argv[1:] == ["retry"]
OUT = HERE / ("judge_trial_retry.json" if RETRY else "judge_trial.json")
KEYS = ("model", "temperature", "top_p", "max_tokens", "max_completion_tokens", "reasoning_effort", "n")
MODEL, PRICE = "gpt-6.2-sol", (2.00, 10.00)  # USD per 1M tokens in / out, as in Experiment C
TRIAL_MAX, OPENAI_CAP, PRIOR = 0.50, 3.50, 0.3531  # PRIOR: OpenAI spend on 2026-12-06 before Experiment D
calls = []


def spent():
    return sum(c.get("usd", 0) for c in calls)


class Guarded(httpx.AsyncHTTPTransport):
    """Refuses to send once the limit is reached; on the retry, applies the compatibility rewrite (module docstring)."""

    async def handle_async_request(self, req):
        if spent() >= TRIAL_MAX or PRIOR + spent() >= OPENAI_CAP:
            raise RuntimeError(f"judge guard: trial spend {spent():.4f} reached the limit")
        body = json.loads(req.content or b"{}")
        call = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "requested_by_ragas": {k: body.get(k) for k in KEYS}}
        if RETRY:
            if "max_tokens" in body:
                body["max_completion_tokens"] = body.pop("max_tokens")
            body.pop("temperature", None)
            body.pop("top_p", None)
            body["reasoning_effort"] = "low"
            headers = [(k, v) for k, v in req.headers.items() if k.lower() != "content-length"]
            req = httpx.Request(req.method, req.url, headers=headers, content=json.dumps(body).encode())
        call["sent"] = {k: body.get(k) for k in KEYS}
        calls.append(call)
        return await super().handle_async_request(req)


async def on_response(resp):
    await resp.aread()
    call = calls[-1]
    call["status"] = resp.status_code
    data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
    if resp.status_code != 200:
        call["error"] = json.dumps(data.get("error") or data)[:600]
    u = data.get("usage") or {}
    call["input"], call["output"] = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    call["reasoning"] = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
    call["usd"] = (call["input"] * PRICE[0] + call["output"] * PRICE[1]) / 1e6


class Bge(BaseRagasEmbedding):
    """Local bge-m3 dense vectors (no cost), the project's own embedder."""

    def __init__(self):
        super().__init__()
        self.model = BgeM3Embedder()

    def embed_text(self, text, **kw):
        return self.model.encode([text])[0][0]

    async def aembed_text(self, text, **kw):
        return self.embed_text(text)


def pick():
    texts = {c["chunk_id"]: c["content"] for c in map(json.loads, open("/app/data/processed/chunks.jsonl", encoding="utf-8"))}
    texts |= {c["chunk_id"]: c["content"] for c in map(json.loads, open("/app/data/processed/award_chunks.jsonl", encoding="utf-8"))}
    rows = [r for r in map(json.loads, open(HERE / "records_run1.jsonl", encoding="utf-8"))
            if r["set"] == "gold_v2" and r["scope"] == "in_scope" and r["reference_answer"] and (r["answer"] or {}).get("status") == "answered"]
    rows.sort(key=lambda r: (len(r["retrieval"]["chunks"]), r["order"]))
    chosen = [rows[0], rows[len(rows) // 2], rows[-1]]
    return [{"id": r["id"], "n_context": len(r["retrieval"]["chunks"]), "user_input": r["question"], "reference": r["reference_answer"],
             "response": MARKER.sub("", r["answer"]["answer"]), "retrieved_contexts": [texts[i] for i, _ in r["retrieval"]["chunks"]]}
            for r in chosen]


async def main():
    assert not OUT.exists(), "never overwritten"
    key = next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open("/app/.env") if l.split("=", 1)[0].strip() == "OPENAI_API_KEY")
    client = AsyncOpenAI(api_key=key, max_retries=2,
                         http_client=httpx.AsyncClient(timeout=300, transport=Guarded(), event_hooks={"response": [on_response]}))
    llm = llm_factory(MODEL, client=client, max_tokens=8192)
    metrics = [Faithfulness(llm=llm), AnswerRelevancy(llm=llm, embeddings=Bge()), ContextPrecisionWithReference(llm=llm), ContextRecall(llm=llm)]
    items, stopped = pick(), None
    for it in items:
        it["scores"] = {}
        for m in metrics:
            n0 = len(calls)
            args = {k: it[k] for k in ("user_input", "response", "retrieved_contexts", "reference") if k in m.ascore.__code__.co_varnames}
            try:
                it["scores"][m.name] = (await m.ascore(**args)).value
            except Exception as e:  # recorded; the trial stops, nothing is substituted
                it["scores"][m.name] = None
                stopped = f"{m.name} on {it['id']}: {type(e).__name__}: {str(e)[:400]}"
            it.setdefault("usd_by_metric", {})[m.name] = round(sum(c.get("usd", 0) for c in calls[n0:]), 5)
            it.setdefault("calls_by_metric", {})[m.name] = len(calls) - n0
            print(it["id"], m.name, it["scores"][m.name], f"trial USD {spent():.4f}", flush=True)
            if stopped:
                break
        it["usd"] = round(sum(it["usd_by_metric"].values()), 5)
        if stopped:
            break
    sent = {json.dumps(c["sent"], sort_keys=True) for c in calls}
    result = {"model": MODEL, "ragas": "0.4.3", "price_per_1m": PRICE, "stopped": stopped, "compat_rewrite": RETRY,
              "temperature_compatibility": {"parameters_sent": [json.loads(s) for s in sent],
                                            "rejected": [c for c in calls if c.get("status") not in (200, None) or "error" in c]},
              "calls": len(calls), "trial_usd": round(spent(), 5), "openai_cumulative_usd": round(PRIOR + spent(), 4),
              "per_question_usd": [it.get("usd") for it in items if "usd" in it],
              "items": [{k: v for k, v in it.items() if k not in ("retrieved_contexts",)} for it in items], "raw_calls": calls}
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in result.items() if k not in ("items", "raw_calls")}, indent=1))


asyncio.run(main())
