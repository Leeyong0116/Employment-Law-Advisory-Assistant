"""DeepSeek arm of the translation benchmark (2026-12-05). Isolated: production code and config are not imported or changed.

Model `deepseek-flash` (the project's generator; official page: served by DeepSeek-V4.1-Flash-1017), endpoint from .env
DEEPSEEK_BASE_URL + /chat/completions, key DEEPSEEK_API_KEY read from .env and never written. Same request as the ILMU
arms: the SYSTEM text parsed from run_benchmark.py (identical bytes), the frozen dataset, temperature 0, max_tokens 1024.
Two variants: thinking disabled (as the production resolver; primary) and thinking enabled (as production answers).
Two runs; the variants alternate per item. Failed calls retried at most twice, every failure recorded.
Run: python3 -I data/eval/runs/2026-12-05_ilmu_translation/run_deepseek.py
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
DATA, DATA_SHA = HERE / "translation_set_v1.jsonl", "d81166651248bcfd3313e05f9d68c3f53b30bc41502939e6fff145da2c67ed18"
OUT = HERE / "results_raw_deepseek.jsonl"
SYSTEM = next(ast.literal_eval(n.value) for n in ast.parse((HERE / "run_benchmark.py").read_text()).body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "SYSTEM")
VARIANTS = {"deepseek-flash (thinking off)": {"type": "disabled"}, "deepseek-flash (thinking on)": {"type": "enabled"}}


def env(name):
    return next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(".env") if "=" in l and l.split("=", 1)[0].strip() == name)


def call(url, k, thinking, text):
    body = json.dumps({"model": "deepseek-flash", "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
                       "temperature": 0, "max_tokens": 1024, "thinking": thinking}).encode()
    req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"}, method="POST")
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read())
        ms = round((time.perf_counter() - t) * 1000)
        msg, u = data["choices"][0]["message"], data.get("usage") or {}
        return {"ok": True, "ms": ms, "model_returned": data.get("model"), "content": msg.get("content"),
                "reasoning_content_chars": len(msg.get("reasoning_content") or ""), "finish_reason": data["choices"][0].get("finish_reason"),
                "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                "cache_hit_tokens": u.get("prompt_cache_hit_tokens"), "cache_miss_tokens": u.get("prompt_cache_miss_tokens"),
                "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}"}
    except Exception as e:
        return {"ok": False, "ms": round((time.perf_counter() - t) * 1000), "error": f"{type(e).__name__}: {e}"[:300]}


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == DATA_SHA and SYSTEM.startswith("You are a translation engine.")
    assert not OUT.exists(), "results are never overwritten"
    url, k = env("DEEPSEEK_BASE_URL").rstrip("/") + "/chat/completions", env("DEEPSEEK_API_KEY")
    items = [json.loads(l) for l in open(DATA, encoding="utf-8") if l.strip()]
    names = list(VARIANTS)
    with open(OUT, "w", encoding="utf-8") as f:
        for run in (1, 2):
            for n, it in enumerate(items):
                for name in (names if n % 2 == 0 else names[::-1]):
                    attempts = []
                    for _ in range(3):
                        r = call(url, k, VARIANTS[name], it["text"])
                        attempts.append(r)
                        if r["ok"]:
                            break
                        time.sleep(2)
                    row = {"run": run, "id": it["id"], "model": name, "attempts": len(attempts),
                           "failed_attempts": [a["error"] for a in attempts if not a["ok"]], **attempts[-1]}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    print(run, it["id"], name, "ok" if row["ok"] else "FAIL", row["ms"], "ms", flush=True)


main()
