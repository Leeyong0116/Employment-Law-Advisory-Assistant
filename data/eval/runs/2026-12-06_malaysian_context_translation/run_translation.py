"""Malaysian context translation benchmark (2026-12-06): ilmu-v3.1, deepseek-flash (thinking on), gemini-4-hydrogen.

Isolated: no production code or config is imported or changed. Request settings are copied from the verified earlier runs:
- ilmu-v3.1: 2026-12-05_ilmu_translation/run_benchmark.py (temperature 0, max_tokens 1024, no reasoning parameter);
- deepseek-flash thinking on: 2026-12-05_ilmu_translation/run_deepseek.py (thinking enabled, temperature 0, max_tokens 1024);
- gemini-4-hydrogen: 2026-12-06_translation_supplement/run_supplement.py (reasoning_effort low, max_tokens 1024, no
  temperature: ignored by Gemini 4).
Prompt: the author's brief, section 4, verbatim (SYSTEM below; sha256 asserted). Plain-text output, as in the earlier runs.

Guards: within a run every item goes to all three models (order rotated per item) before the next item. Cost is worked out
from the returned usage at list price after each item; a provider at its stop limit stops everything. A failed call is
retried at most twice; no other model is ever substituted. An HTTP 4xx (not 429) on the very first item stops everything.
Keys are read from .env and never written.
Run: python3 -I data/eval/runs/2026-12-06_malaysian_context_translation/run_translation.py
"""
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "dataset_draft.jsonl"
DATA_SHA = "813051a5be228a3b14863a28ce26296fbf8d0aa045fbdfcf0caeae216705fb14"
V1 = HERE.parent / "2026-12-05_ilmu_translation" / "translation_set_v1.jsonl"
OUT, CONFIGS, STATUS = HERE / "translation_outputs.jsonl", HERE / "model_configs.json", HERE / "run_status.json"

SYSTEM = """You are a Malaysian multilingual query translation assistant for an Employment Law Advisory System.

Translate the user's query into clear, natural English suitable for downstream legal information retrieval.

The input may contain Bahasa Melayu, Manglish, Malaysian English, Simplified Chinese, Traditional Chinese, or mixed-language expressions.

Requirements:

1. Preserve the exact original meaning.
2. Preserve the speaker's intent.
3. Do not convert statements into questions or questions into statements.
4. Preserve negation, uncertainty, conditions and hypothetical expressions.
5. Preserve legal subjects, including employer, employee and third parties.
6. Preserve all monetary amounts, dates, durations and quantities.
7. Interpret Malaysian workplace abbreviations and expressions accurately.
8. Preserve important Malaysian legal terminology.
9. Do not add legal advice or legal conclusions.
10. Do not answer the user's question.
11. Do not add explanations, commentary or reasoning.
12. Do not omit information.
13. If the meaning is genuinely ambiguous, do not invent an interpretation.

If the input is already English, return it unchanged.

Return only the translated query."""
SYSTEM_SHA = hashlib.sha256(SYSTEM.encode()).hexdigest()

MAX_OUT = 1024
MODELS = {
    "ilmu-v3.1": {"provider": "ilmu", "url": "https://api.ilmu.ai/v1/chat/completions", "key_env": "ILMU_API_KEY",
                  "body": {"temperature": 0, "max_tokens": MAX_OUT},
                  "price": "RM 4.00 in / RM 16.00 out per 1M tokens, plus 8% SST (budget audit 2026-12-06)",
                  "stop": 3.00, "currency": "RM"},
    "deepseek-flash (thinking on)": {"provider": "deepseek", "model_id": "deepseek-flash", "url": None, "key_env": "DEEPSEEK_API_KEY",
                                     "body": {"temperature": 0, "max_tokens": MAX_OUT, "thinking": {"type": "enabled"}},
                                     "price": "USD peak 0.30 miss / 0.006 hit / 1.20 out per 1M; off-peak half (peak used here)",
                                     "stop": 0.40, "currency": "USD"},
    "gemini-4-hydrogen": {"provider": "gemini", "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                          "key_env": "GEMINI_API_KEY", "body": {"max_tokens": MAX_OUT, "reasoning_effort": "low"},
                          "price": "USD 1.50 in / 0.075 cached / 7.50 out incl. thinking per 1M", "stop": 2.00, "currency": "USD"},
}


def env(name):
    return next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(".env") if "=" in l and l.split("=", 1)[0].strip() == name)


def cost(provider, u):
    inp = u.get("prompt_tokens", 0)
    out = max(u.get("completion_tokens", 0), (u.get("total_tokens") or 0) - inp)  # covers hidden thinking (Gemini)
    if provider == "ilmu":
        return (inp * 4.00 + out * 16.00) / 1e6 * 1.08
    if provider == "deepseek":
        hit = u.get("prompt_cache_hit_tokens") or 0
        return (hit * 0.006 + (inp - hit) * 0.30 + out * 1.20) / 1e6
    cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    return ((inp - cached) * 1.50 + cached * 0.075 + out * 7.50) / 1e6


def call(name, text):
    m = MODELS[name]
    url = m["url"] or env("DEEPSEEK_BASE_URL").rstrip("/") + "/chat/completions"
    body = {"model": m.get("model_id", name), "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}], **m["body"]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {env(m['key_env'])}", "Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read())
        ms = round((time.perf_counter() - t) * 1000)
        ch, u = data["choices"][0], data.get("usage") or {}
        return {"ok": True, "ms": ms, "model_returned": data.get("model"), "content_raw": ch["message"].get("content"),
                "finish_reason": ch.get("finish_reason"), "prompt_tokens": u.get("prompt_tokens"),
                "completion_tokens": u.get("completion_tokens"), "total_tokens": u.get("total_tokens"),
                "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                "reasoning_content_chars": len(ch["message"].get("reasoning_content") or ""),
                "cost": cost(m["provider"], u), "currency": m["currency"], "usage_raw": u,
                "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": e.code, "error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}"}
    except Exception as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "http": None, "error": f"{type(e).__name__}: {e}"[:400]}


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == DATA_SHA, "dataset changed after pre-registration"
    assert SYSTEM_SHA == "3d95d6beb61c66f8f5085dd4d9444191b19bca8c4dbc5168dceebc0698fc1c60", SYSTEM_SHA
    assert not OUT.exists(), "results are never overwritten"
    items = [json.loads(l) for l in open(DATA, encoding="utf-8")]
    v1 = {r["id"]: r["text"] for r in map(json.loads, open(V1, encoding="utf-8"))}
    assert all(r["text"] == v1[r["id"]] for r in items if r["from_v1"]), "MG-06 / MG-07 must be verbatim from v1"
    CONFIGS.write_text(json.dumps({"dataset_sha256": DATA_SHA, "system_prompt_sha256": SYSTEM_SHA, "system_prompt": SYSTEM, "runs": 2,
                                   "models": {n: {k: v for k, v in m.items() if k != "key_env"} | {"key_env_name": m["key_env"]}
                                              for n, m in MODELS.items()}}, indent=1, ensure_ascii=False))
    names = list(MODELS)
    spent = {n: 0.0 for n in names}
    stopped = None
    with open(OUT, "w", encoding="utf-8") as f:
        for run in (1, 2):
            for n, it in enumerate(items):
                for name in names[n % 3:] + names[:n % 3]:
                    attempts = []
                    for _ in range(3):
                        r = call(name, it["text"])
                        attempts.append(r)
                        if r["ok"] or (r.get("http") and 400 <= r["http"] < 500 and r["http"] != 429):
                            break
                        time.sleep(3)
                    final = attempts[-1]
                    if final["ok"]:
                        spent[name] += final["cost"]
                        final["content"] = (final["content_raw"] or "").strip()  # the brief: normalise with .strip()
                    row = {"run": run, "id": it["id"], "model": name, "provider": MODELS[name]["provider"],
                           "request_params": MODELS[name]["body"], "attempts": len(attempts), "retries": len(attempts) - 1,
                           "failed_attempts": [a["error"] for a in attempts if not a["ok"]], **final}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    print(run, it["id"], name, "ok" if final["ok"] else "FAIL " + final["error"][:120], final["ms"], "ms", flush=True)
                    if not final["ok"] and run == 1 and n == 0 and final.get("http") != 429:
                        stopped = f"configuration error on the first call of {name}: {final['error'][:200]}"
                print("   spent: " + ", ".join(f"{k} {MODELS[k]['currency']} {v:.4f}" for k, v in spent.items()), flush=True)
                over = [k for k, v in spent.items() if v >= MODELS[k]["stop"]]
                if over and not stopped:
                    stopped = f"spend guard after run {run} item {it['id']}: {over}"
                if stopped:
                    break
            if stopped:
                break
    STATUS.write_text(json.dumps({"stopped": stopped, "spent": spent, "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1))
    print("STOPPED: " + stopped if stopped else "COMPLETE", spent)


main()
