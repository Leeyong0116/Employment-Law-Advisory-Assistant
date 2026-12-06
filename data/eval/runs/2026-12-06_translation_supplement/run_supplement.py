"""Supplementary translation benchmark (2026-12-06): Claude Sonnet 5.5, GPT-6.2 Sol, Gemini 4 Hydrogen.

Isolated: no production code or config is imported or changed. Same frozen dataset and the author's translation prompt
(parsed byte-for-byte from the 2026-12-05 run_benchmark.py), same query order, 2 runs, max output 1024 tokens (here it
includes reasoning). Each model at its documented lowest practical reasoning setting; temperature is not sent (rejected or
ignored by all three). Keys are read from .env and never written.

Guards: within a run every item goes to all three models (order rotated per item) before the next item. After each item
the cumulative cost per provider is computed from the returned usage at list price; at USD 3.50 for any provider the whole
benchmark stops after that item. A failed call is retried at most twice and recorded. An HTTP 4xx (not 429) on the very
first item of run 1 is a configuration error: everything stops (4xx calls are not billed).
Run: python3 -I data/eval/runs/2026-12-06_translation_supplement/run_supplement.py
"""
import ast
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
OLD = HERE.parent / "2026-12-05_ilmu_translation"
DATA, DATA_SHA = OLD / "translation_set_v1.jsonl", "d81166651248bcfd3313e05f9d68c3f53b30bc41502939e6fff145da2c67ed18"
SYSTEM = next(ast.literal_eval(n.value) for n in ast.parse((OLD / "run_benchmark.py").read_text()).body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "SYSTEM")
SYSTEM_SHA = "4a81e9c32e8c8f6f428ca07c3c4324ab80349b4d66ccbaf82f367630f111f2d7"
OUT, CONFIGS = HERE / "results_raw.jsonl", HERE / "model_configs.json"
STOP_USD = 3.50
MAX_OUT = 1024


def env(name):
    return next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(".env") if "=" in l and l.split("=", 1)[0].strip() == name)


MODELS = {
    "claude-sonnet-5-5": {
        "provider": "anthropic", "url": "https://api.anthropic.com/v1/messages", "key_env": "ANTHROPIC_API_KEY",
        "headers": {"anthropic-version": "2026-10-21"},
        "body": {"max_tokens": MAX_OUT, "thinking": {"type": "between_tools"}, "output_config": {"effort": "low"}},
        "price_usd_per_1M": {"input": 2.00, "cache_read": 0.10, "output": 10.00},
        "why": "Thinking cannot be disabled on Sonnet 5.5 ('disabled' returns 400); 'between_tools' turns off up-front thinking "
               "(no tools here) and effort 'low' is the lowest effort. temperature returns 400 on this model: not sent.",
    },
    "gpt-6.2-sol": {
        "provider": "openai", "url": "https://api.openai.com/v1/chat/completions", "key_env": "OPENAI_API_KEY",
        "headers": {}, "system_role": "developer",
        "body": {"max_completion_tokens": MAX_OUT, "reasoning_effort": "low"},
        "price_usd_per_1M": {"input": 2.00, "cached_input": 0.10, "output": 10.00},
        "why": "Chat Completions supported; 'none' is rejected, 'low' is the lowest listed effort. temperature/top_p must be "
               "omitted on GPT-6.2. 'developer' replaces 'system' for o1 and newer models (same prompt text).",
    },
    "gemini-4-hydrogen": {
        "provider": "gemini", "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "key_env": "GEMINI_API_KEY",
        "headers": {},
        "body": {"max_tokens": MAX_OUT, "reasoning_effort": "low"},
        "price_usd_per_1M": {"input": 1.50, "cache": 0.075, "output_including_thinking": 7.50},
        "why": "Reasoning cannot be turned off on Gemini 4; documented OpenAI-compatible endpoint, reasoning_effort 'low' maps to "
               "thinking level low (the lowest). temperature is ignored by Gemini 4: not sent.",
    },
}


def request(name, text):
    m = MODELS[name]
    k = env(m["key_env"])
    if m["provider"] == "anthropic":
        body = {"model": name, "system": SYSTEM, "messages": [{"role": "user", "content": text}], **m["body"]}
        headers = {"x-api-key": k, **m["headers"]}
    else:
        body = {"model": name, "messages": [{"role": m.get("system_role", "system"), "content": SYSTEM}, {"role": "user", "content": text}], **m["body"]}
        headers = {"Authorization": f"Bearer {k}", **m["headers"]}
    return urllib.request.Request(m["url"], data=json.dumps(body).encode(), headers={**headers, "Content-Type": "application/json"}, method="POST")


def parse(name, data):
    p = MODELS[name]["provider"]
    if p == "anthropic":
        u = data.get("usage") or {}
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        inp, out = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0), u.get("output_tokens", 0)
        reasoning = (u.get("output_tokens_details") or {}).get("thinking_tokens")
        cost = ((u.get("input_tokens", 0) * 2.00 + u.get("cache_creation_input_tokens", 0) * 2.50
                 + u.get("cache_read_input_tokens", 0) * 0.10 + out * 10.00) / 1e6)
        return text, data.get("model"), data.get("stop_reason"), inp, out, reasoning, cost, u
    u = data.get("usage") or {}
    ch = data["choices"][0]
    inp = u.get("prompt_tokens", 0)
    cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    # Output billed = everything generated: total - prompt covers thinking even if completion_tokens leaves it out.
    out = max(u.get("completion_tokens", 0), (u.get("total_tokens") or 0) - inp)
    reasoning = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
    rate_in, rate_cache, rate_out = (2.00, 0.10, 10.00) if p == "openai" else (1.50, 0.075, 7.50)
    cost = ((inp - cached) * rate_in + cached * rate_cache + out * rate_out) / 1e6
    return ch["message"].get("content"), data.get("model"), ch.get("finish_reason"), inp, out, reasoning, cost, u


def call(name, text):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(request(name, text), timeout=180) as r:
            data = json.loads(r.read())
        ms = round((time.perf_counter() - t) * 1000)
        content, model, finish, inp, out, reasoning, cost, usage = parse(name, data)
        return {"ok": True, "ms": ms, "model_returned": model, "content": content, "finish_reason": finish, "input_tokens": inp,
                "output_tokens": out, "reasoning_tokens": reasoning, "cost_usd": cost, "usage_raw": usage,
                "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": e.code, "error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}"}
    except Exception as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": None, "error": f"{type(e).__name__}: {e}"[:400]}


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == DATA_SHA
    assert hashlib.sha256(SYSTEM.encode()).hexdigest() == SYSTEM_SHA
    assert not OUT.exists(), "results are never overwritten"
    CONFIGS.write_text(json.dumps({"dataset": str(DATA), "dataset_sha256": DATA_SHA, "system_prompt_sha256": SYSTEM_SHA, "runs": 2,
                                   "stop_usd_per_provider": STOP_USD, "models": {n: {k: v for k, v in m.items() if k != "key_env"} | {"key_env_name": m["key_env"]}
                                                                                 for n, m in MODELS.items()}}, indent=1))
    items = [json.loads(l) for l in open(DATA, encoding="utf-8") if l.strip()]
    names = list(MODELS)
    spent = {MODELS[n]["provider"]: 0.0 for n in names}
    stopped = None
    with open(OUT, "w", encoding="utf-8") as f:
        for run in (1, 2):
            for n, it in enumerate(items):
                order = names[n % 3:] + names[:n % 3]
                for name in order:
                    attempts = []
                    for _ in range(3):
                        r = call(name, it["text"])
                        attempts.append(r)
                        if r["ok"] or (r.get("http") and 400 <= r["http"] < 500 and r["http"] != 429):
                            break  # success, or a client error that a retry would not fix
                        time.sleep(3)
                    final = attempts[-1]
                    if final["ok"]:
                        spent[MODELS[name]["provider"]] += final["cost_usd"]
                    row = {"run": run, "id": it["id"], "model": name, "attempts": len(attempts),
                           "failed_attempts": [a["error"] for a in attempts if not a["ok"]], **final}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    print(run, it["id"], name, "ok" if final["ok"] else "FAIL " + final["error"][:120], final["ms"], "ms", flush=True)
                    if not final["ok"] and run == 1 and n == 0 and final.get("http") != 429:
                        stopped = f"configuration error on the first call of {name}: {final['error'][:200]}"
                print(f"   cumulative USD: " + ", ".join(f"{p} {v:.4f}" for p, v in spent.items()), flush=True)
                if stopped:
                    break
                if any(v >= STOP_USD for v in spent.values()):
                    stopped = f"spend guard: a provider reached USD {STOP_USD} after run {run} item {it['id']}"
                    break
            if stopped:
                break
    (HERE / "run_status.json").write_text(json.dumps({"stopped": stopped, "spent_usd": spent,
                                                       "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1))
    print("STOPPED: " + stopped if stopped else "COMPLETE", spent)


main()
