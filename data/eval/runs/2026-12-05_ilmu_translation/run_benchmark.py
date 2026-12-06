"""ILMU translation benchmark (2026-12-05). Isolated: no production code, config or pipeline is touched or imported.

Models (verified via GET /v1/models on 2026-12-05): ilmu-v3.1, ilmu-mini-v3.3. Endpoint https://api.ilmu.ai/v1/chat/completions,
Bearer key read from .env (ILMU_API_KEY) and never written anywhere. Identical request for both models: the author's
system instruction verbatim, the item text as the user message, temperature 0, max_tokens 1024 (documented params only;
no reasoning parameter is documented, so none is sent; usage.completion_tokens_details.reasoning_tokens is recorded).
Two runs; within a run the two models alternate per item. A failed call is retried at most twice and every failed
attempt is recorded; no other model is ever substituted.
Run: python3 -I data/eval/runs/2026-12-05_ilmu_translation/run_benchmark.py
"""
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
DATA, DATA_SHA = HERE / "translation_set_v1.jsonl", "d81166651248bcfd3313e05f9d68c3f53b30bc41502939e6fff145da2c67ed18"
OUT = HERE / "results_raw.jsonl"
URL = "https://api.ilmu.ai/v1/chat/completions"
MODELS = ("ilmu-v3.1", "ilmu-mini-v3.3")
SYSTEM = """You are a translation engine. Translate the user's input into natural, accurate English.

Your task is translation only.

Do not:
- Rewrite the question into legal terminology.
- Interpret the user's legal rights.
- Add Malaysian Acts, Sections or Regulations.
- Infer the user's intended legal claim.
- Summarise or expand the question.
- Remove facts, dates, amounts, names or conditions.
- Change uncertainty into certainty.
- Change a question into a statement.
- Add explanations or commentary.

Preserve the original meaning, intent, tone, facts and uncertainty as faithfully as possible.

Return only the English translation."""
PARAMS = {"temperature": 0, "max_tokens": 1024}


def key():
    return next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(".env") if l.startswith("ILMU_API_KEY="))


def call(k, model, text):
    body = json.dumps({"model": model, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}], **PARAMS}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"}, method="POST")
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read())
        ms = round((time.perf_counter() - t) * 1000)
        msg = data["choices"][0]["message"]
        u = data.get("usage") or {}
        return {"ok": True, "ms": ms, "model_returned": data.get("model"), "content": msg.get("content"),
                "reasoning_content_chars": len(msg.get("reasoning_content") or ""), "finish_reason": data["choices"][0].get("finish_reason"),
                "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}"}
    except Exception as e:  # timeouts, network
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "error": f"{type(e).__name__}: {e}"[:300]}


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == DATA_SHA
    assert not OUT.exists(), "results are never overwritten"
    k = key()
    items = [json.loads(l) for l in open(DATA, encoding="utf-8") if l.strip()]
    with open(OUT, "w", encoding="utf-8") as f:
        for run in (1, 2):
            for n, it in enumerate(items):
                for model in (MODELS if n % 2 == 0 else MODELS[::-1]):  # alternate order per item
                    attempts = []
                    for _ in range(3):
                        r = call(k, model, it["text"])
                        attempts.append(r)
                        if r["ok"]:
                            break
                        time.sleep(2)
                    final = attempts[-1]
                    row = {"run": run, "id": it["id"], "model": model, "attempts": len(attempts),
                           "failed_attempts": [a["error"] for a in attempts if not a["ok"]], **final}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    print(run, it["id"], model, "ok" if final["ok"] else "FAIL", final["ms"], "ms", flush=True)


main()
