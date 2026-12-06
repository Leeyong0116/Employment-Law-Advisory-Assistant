"""Experiment B, paid stage: the production resolver prompt (rendered offline by prepare.py, byte-identical for every
model) sent to Claude Sonnet 5.5, GPT-6.2 Sol and Gemini 4 Hydrogen; 20 frozen items x 2 runs. DeepSeek is not called
(its baseline is reused). Settings as the 2026-12-06 translation supplement: lowest documented reasoning, no temperature,
max output 1024 (production resolver max_tokens). Keys are read from .env and never written.

Guards: each item goes to all three models (rotated order) before the next; after every item the cumulative provider
spend (this run plus PRIOR, the earlier 2026-12-06 spending) is checked against USD 3.50 and the whole run stops after
that item; at most 2 retries per call; any failure on the first item of run 1 stops everything.
Run (repo root): python3 -I data/eval/runs/2026-12-06_query_rewriting/run_rewriting.py
"""
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent

OUT, CONFIGS = HERE / "results_raw.jsonl", HERE / "model_configs.json"
STOP_USD = 3.50
MAX_OUT = 1024
PRIOR = {"anthropic": 0.074084, "openai": 0.046786, "gemini": 0.215625}  # translation supplement, cost_breakdown.json


# --- copied from 2026-12-06_translation_supplement/run_supplement.py (system prompt passed in) ---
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


def request(name, system, text):
    m = MODELS[name]
    k = env(m["key_env"])
    if m["provider"] == "anthropic":
        body = {"model": name, "system": system, "messages": [{"role": "user", "content": text}], **m["body"]}
        headers = {"x-api-key": k, **m["headers"]}
    else:
        body = {"model": name, "messages": [{"role": m.get("system_role", "system"), "content": system}, {"role": "user", "content": text}], **m["body"]}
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


def call(name, system, text):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(request(name, system, text), timeout=180) as r:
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
    sel = json.loads((HERE / "selection.json").read_text())
    items = [json.loads(l) for l in open(HERE / "selected_queries.jsonl", encoding="utf-8")]
    assert [i["id"] for i in items] == sel["ids"] and len(items) == 20
    assert len({i["system"] for i in items}) == 1, "one system prompt for every item"
    assert not OUT.exists(), "results are never overwritten"
    CONFIGS.write_text(json.dumps({"selection": sel, "system_prompt_sha256": hashlib.sha256(items[0]["system"].encode()).hexdigest(),
                                   "runs": 2, "stop_usd_per_provider_cumulative": STOP_USD, "prior_spend_usd": PRIOR,
                                   "deepseek": "not called: baseline reused (2026-12-05_normalise_e2e_run{1,2}.jsonl, arm A, set noisy_v1)",
                                   "models": {n: {k: v for k, v in m.items() if k != "key_env"} | {"key_env_name": m["key_env"]} for n, m in MODELS.items()}}, indent=1))
    names = list(MODELS)
    spent = {MODELS[n]["provider"]: 0.0 for n in names}
    stopped = None
    with open(OUT, "w", encoding="utf-8") as f:
        for run in (1, 2):
            for n, it in enumerate(items):
                for name in names[n % 3:] + names[:n % 3]:
                    attempts = []
                    for _ in range(3):
                        r = call(name, it["system"], it["user"])
                        attempts.append(r)
                        if r["ok"] or (r.get("http") and 400 <= r["http"] < 500 and r["http"] != 429):
                            break
                        time.sleep(3)
                    final = attempts[-1]
                    if final["ok"]:
                        spent[MODELS[name]["provider"]] += final["cost_usd"]
                    row = {"run": run, "id": it["id"], "model": name, "attempts": len(attempts),
                           "failed_attempts": [a["error"] for a in attempts if not a["ok"]], **final}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    print(run, it["id"], name, "ok" if final["ok"] else "FAIL " + final["error"][:150], final["ms"], "ms", flush=True)
                    if not final["ok"] and run == 1 and n == 0 and final.get("http") != 429:
                        stopped = f"error on the first call of {name}: {final['error'][:200]}"
                print("   USD this run: " + ", ".join(f"{p} {v:.4f}" for p, v in spent.items()), flush=True)
                if not stopped and any(PRIOR[p] + v >= STOP_USD for p, v in spent.items()):
                    stopped = f"spend guard after run {run} item {it['id']}"
                if stopped:
                    break
            if stopped:
                break
    (HERE / "run_status.json").write_text(json.dumps({"stopped": stopped, "spent_usd_this_run": spent,
                                                       "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1))
    print("STOPPED: " + stopped if stopped else "COMPLETE", spent)


main()
