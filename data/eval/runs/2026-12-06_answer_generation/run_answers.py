"""Experiment C, paid stage (approved 2026-12-06): the 20 rendered m4-v6-layout prompts (items.jsonl, byte-identical
for every model) sent to Claude Sonnet 5.5, GPT-6.2 Sol and Gemini 4 Hydrogen at high reasoning, 2 runs. DeepSeek is not
called (baseline reused). Output limit 8,192 tokens including reasoning; no temperature (unsupported). Keys from .env,
never written. Within an item the three models run in parallel; the next item starts only when all three are done.
Guards: cumulative provider spend (PRIOR = earlier 2026-12-06 spending) checked after every item against USD 3.50, the
whole run stops after that item; at most 2 retries per call; any failure on the first item of run 1 stops everything.
Run (repo root): python3 -I data/eval/runs/2026-12-06_answer_generation/run_answers.py
"""
import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
OUT, CONFIGS = HERE / "results_raw.jsonl", HERE / "model_configs.json"
STOP_USD, MAX_OUT = 3.50, 8192
PRIOR = {"anthropic": 0.1982, "openai": 0.1297, "gemini": 0.3441}  # translation + rewriting (incl. aborted calls)
MODELS = {
    "claude-sonnet-5-5": {"provider": "anthropic", "url": "https://api.anthropic.com/v1/messages", "key_env": "ANTHROPIC_API_KEY",
                          "body": {"max_tokens": MAX_OUT, "output_config": {"effort": "high"}},
                          "why": "No thinking field: adaptive thinking (the Sonnet 5.5 default); effort high (the default, set explicitly). temperature returns 400."},
    "gpt-6.2-sol": {"provider": "openai", "url": "https://api.openai.com/v1/chat/completions", "key_env": "OPENAI_API_KEY",
                    "body": {"max_completion_tokens": MAX_OUT, "reasoning_effort": "high"},
                    "why": "reasoning_effort high (GPT-6.2 default not documented: set explicitly). temperature must be omitted; system text sent as 'developer'."},
    "gemini-4-hydrogen": {"provider": "gemini", "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "key_env": "GEMINI_API_KEY",
                          "body": {"max_tokens": MAX_OUT, "reasoning_effort": "high"},
                          "why": "reasoning_effort high (= thinking level high, the Hydrogen default). temperature ignored on Gemini 4: not sent."},
}
PRICE = {"anthropic": (2.00, 10.00), "openai": (2.00, 10.00), "gemini": (1.50, 7.50)}
FINISH = {"end_turn": "stop", "max_tokens": "length", "stop": "stop", "length": "length"}


def env(name):
    return next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(".env") if "=" in l and l.split("=", 1)[0].strip() == name)


def request(name, messages):
    m = MODELS[name]
    system = "\n\n".join(x["content"] for x in messages if x["role"] == "system")
    turns = [{"role": "user" if x["role"] == "human" else "assistant", "content": x["content"]} for x in messages if x["role"] != "system"]
    if m["provider"] == "anthropic":
        body, headers = {"model": name, "system": system, "messages": turns, **m["body"]}, {"x-api-key": env(m["key_env"]), "anthropic-version": "2026-10-21"}
    else:
        role = "developer" if m["provider"] == "openai" else "system"
        body, headers = {"model": name, "messages": [{"role": role, "content": system}] + turns, **m["body"]}, {"Authorization": f"Bearer {env(m['key_env'])}"}
    return urllib.request.Request(m["url"], data=json.dumps(body).encode(), headers={**headers, "Content-Type": "application/json"}, method="POST")


def parse(name, data):
    p = MODELS[name]["provider"]
    u = data.get("usage") or {}
    if p == "anthropic":
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        inp, out = u.get("input_tokens", 0), u.get("output_tokens", 0)
        reasoning = (u.get("output_tokens_details") or {}).get("thinking_tokens")
        finish, cached = data.get("stop_reason"), u.get("cache_read_input_tokens", 0)
        cost = (inp * 2.00 + u.get("cache_creation_input_tokens", 0) * 2.50 + cached * 0.10 + out * 10.00) / 1e6
    else:
        ch = data["choices"][0]
        text, inp = ch["message"].get("content") or "", u.get("prompt_tokens", 0)
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        out = max(u.get("completion_tokens", 0), (u.get("total_tokens") or 0) - inp)  # Gemini: hidden thoughts are billed
        reasoning = (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or (out - u.get("completion_tokens", 0) or None)
        finish = ch.get("finish_reason")
        rin, rout = PRICE[p]
        cost = ((inp - cached) * rin + cached * rin * 0.05 + out * rout) / 1e6
    return {"content": text, "model_returned": data.get("model"), "finish_reason": FINISH.get(finish, finish), "finish_reason_raw": finish,
            "input_tokens": inp, "output_tokens": out, "reasoning_tokens": reasoning, "cached_tokens": cached, "cost_usd": cost, "usage_raw": u}


def call(name, messages):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(request(name, messages), timeout=300) as r:
            data = json.loads(r.read())
        return {"ok": True, "ms": round((time.perf_counter() - t) * 1000), **parse(name, data), "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": e.code, "error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}"}
    except Exception as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": None, "error": f"{type(e).__name__}: {e}"[:400]}


def attempt(name, messages):
    tries = []
    for _ in range(3):
        r = call(name, messages)
        tries.append(r)
        if r["ok"] or (r.get("http") and 400 <= r["http"] < 500 and r["http"] != 429):
            break
        time.sleep(5)
    return tries


def main():
    items = [json.loads(l) for l in open(HERE / "items.jsonl", encoding="utf-8")]
    assert len(items) == 20 and not OUT.exists(), "results are never overwritten"
    CONFIGS.write_text(json.dumps({"items": [i["id"] for i in items], "prompt_sha256": {i["id"]: i["prompt_sha256"] for i in items},
                                   "prompt_version": "m4-v6-layout", "runs": 2, "max_output_tokens": MAX_OUT, "stop_usd_cumulative": STOP_USD,
                                   "prior_spend_usd": PRIOR, "deepseek": "not called: 2026-12-02_prompt_gold-v2_answers_m4-v6-layout{,_run2}.jsonl reused",
                                   "models": {n: {k: v for k, v in m.items() if k != "key_env"} | {"key_env_name": m["key_env"]} for n, m in MODELS.items()}}, indent=1))
    spent = {m["provider"]: 0.0 for m in MODELS.values()}
    stopped = None
    with open(OUT, "w", encoding="utf-8") as f, ThreadPoolExecutor(3) as pool:
        for run in (1, 2):
            for n, it in enumerate(items):
                results = dict(zip(MODELS, pool.map(lambda name: attempt(name, it["messages"]), MODELS)))
                for name, tries in results.items():
                    final = tries[-1]
                    if final["ok"]:
                        spent[MODELS[name]["provider"]] += final["cost_usd"]
                    f.write(json.dumps({"run": run, "id": it["id"], "model": name, "prompt_sha256": it["prompt_sha256"], "attempts": len(tries),
                                        "failed_attempts": [t["error"] for t in tries if not t["ok"]], **final}, ensure_ascii=False) + "\n")
                    print(run, it["id"], name, "ok " + str(final.get("finish_reason")) if final["ok"] else "FAIL " + final["error"][:150], final["ms"], "ms", flush=True)
                    if not final["ok"] and run == 1 and n == 0 and final.get("http") != 429:
                        stopped = f"error on the first call of {name}: {final['error'][:200]}"
                f.flush()
                print("   USD cumulative incl. prior: " + ", ".join(f"{p} {PRIOR[p] + v:.4f}" for p, v in spent.items()), flush=True)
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
