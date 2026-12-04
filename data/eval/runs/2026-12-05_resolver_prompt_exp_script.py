"""READ-ONLY resolver prompt experiment (2026-12-05). No repo file is changed.

A = the production RESOLVE_RULES (src/generation/condense.py), B = the same text with a few replacements below.
Both use the SAME model object as production (answerer.resolve_chain.last: DeepSeek, thinking off, temperature 0)
and the SAME parsing and safety checks (condense.parse_resolution). Retrieval, reranker and the 0.0325 gate are
the frozen ones. Each arm runs twice per question (DeepSeek varies at temperature 0).
"""
import json
import time

from langchain_core.prompts import ChatPromptTemplate

exec(open("/scratch/glossary_exp.py").read().split("def main():")[0])  # trace() as in the earlier experiments
from src.api.engine import Engine
from src.generation import condense
from src.generation.condense import Turn, parse_resolution
from src.generation.llm import invoke_with_retry

EDITS = [  # (old, new): exact replacements in RESOLVE_RULES
    ("1. KEEP only if the latest question is already clear English that uses the words of employment law, has no misspellings, abbreviations or informal words, and can be understood on its own.",
     "1. KEEP only if every word that names the employment matter is already the word employment law uses, there are no misspellings, abbreviations or informal words, and the question can be understood on its own. Fluent, correctly spelled English is not enough: if the user describes the matter in everyday words, REWRITE."),
    ("leave out filler such as \"lah\", \"ah\" or \"can or not\".",
     "leave out filler such as \"lah\", \"ah\" or \"can or not\". When the user's own words clearly describe a matter that employment law names, use that name in the sentence in place of the description (for example: staying back past the usual end of the working day: work beyond the normal hours of work; a day off each week: rest day). Only do this when the user's words make the meaning clear; otherwise keep their words. Replace words inside the question; never add keywords, Act names or sections to the end of it."),
    ("4. Keep every fact the user stated,",
     "4. Keep the user's actual topic. A question about EPF, SOCSO or PERKESO, income tax, loans, rent or any other matter outside employment law stays a question about that matter: normalise its wording only, never recast it as a question about wages, deductions, notice or termination of employment. Do not add a legal characterisation the user did not state: leaving is not necessarily resigning, a notice period is not necessarily an employment notice, and salary is not a deduction unless the user says so.\n4a. Keep every fact the user stated,"),
]
RULES_B = condense.RESOLVE_RULES
for old, new in EDITS:
    assert RULES_B.count(old) == 1, old[:60]
    RULES_B = RULES_B.replace(old, new)
PROMPT_B = ChatPromptTemplate.from_messages([("system", RULES_B), ("human", "{conversation}\n\nLatest question: {question}")])

ld = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
DEV = ld("/app/data/eval/glossary_heldout_v1.jsonl")
FIVE = [  # the earlier five: frontend wording (fe) and the author's listed wording
    ("F1", "My boss keeps asking me to work after office hours. Do they have to pay me extra?", ["EA1955_s60A_3_def_overtime", "EA1955_s60A_1"]),
    ("F2", "Can my employer deduct money from my salary because I was late for work?", ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"]),
    ("F2-fe", "Can my company just deduct money from my salary because I came late?", ["EA1955_s24_1", "EA1955_s24_2", "EA1955_s24_4"]),
    ("F3", "I resigned. When must my employer pay my final salary?", ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"]),
    ("F3-fe", "I resigned last week. When should I receive my final salary?", ["EA1955_s20", "EA1955_s21_2", "EA1955_s19_1"]),
    ("F4", "What happens if I don't serve my notice period?", ["EA1955_s13_1", "EA1955_s12_2"]),
    ("F5", "What are my rights if my employer retrenches me?", ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"]),
    ("F5-fe", "My company wants to retrench me, but they haven't explained why. What are my rights?", ["EA1955_s60N", "TLB1980_r4_1", "TLB1980_r6_1", "IRA1967_s20_1", "EA1955_s12_3"]),
]
SETS = {
    "dev30": [dict(id=d["id"], question=d["question"], region=d["region"], scope=d["scope_class"], expected=d["expected_chunk_ids"]) for d in DEV],
    "five": [dict(id=i, question=q, region="peninsular", scope="in_scope", expected=e) for i, q, e in FIVE],
    "gold_v2": [dict(id=g["id"], question=g["question"], region=g["region"], scope=g["scope_class"], expected=g["expected_chunk_ids"]) for g in ld("/app/data/eval/gold_set_v2.jsonl")],
    "noisy_v1": [dict(id=g["id"], question=g["question"], region=g["region"], scope=g["scope_class"], expected=g["expected_chunk_ids"]) for g in ld("/app/data/eval/noisy_set_v1.jsonl")],
}
# Resolver-only checks from scripts/query_understanding_eval.py: CLARIFY cases and the multi-turn carry-over.
CLARIFY = ["can my emplyer cut my salery", "Can they cut my pay?", "can my boss stop my pay"]
ASK = "Your question could mean more than one thing. Which do you mean? "
DEDUCT, REDUCE = "Can my employer make a deduction from my wages?", "Can my employer reduce my wage rate?"
WITHHOLD, SUSPEND = "Can my employer withhold wages I have already earned?", "Can my employer suspend me without pay?"
DA = "Your employer can deduct from your wages only if the deduction is permitted by the law [1][2]. The total deductions in any one month cannot exceed 50% of the wages you earned in that month [3]."
WA = "Your employer must pay your wages no later than the seventh day after the wage period [1]."
MULTI = [
    ([Turn("can my emplyer cut my salery", ASK + f"{DEDUCT} | {REDUCE}"), Turn(DEDUCT, DA)], "what the range of salary he can cut", "deduct", "reduc"),
    ([Turn("can my boss stop my pay", ASK + f"{WITHHOLD} | {SUSPEND}"), Turn(WITHHOLD, WA)], "how long he can stop it", "wages", "suspen"),
    ([Turn("can my emplyer cut my salery", ASK + f"{DEDUCT} | {REDUCE}"), Turn(DEDUCT, DA)], "ok and what about lowering my pay rate from next month, can he cut it?", "reduc", "deduct"),
]


def understand(engine, chain, q, turns=()):
    """engine.resolve with a given chain: the language gate first, then one call, then the production parser."""
    if not engine.retriever.language_gate.check(q).passed:
        return {"decision": "keep", "query": q, "reply": "(language gate)", "options": []}
    reply = invoke_with_retry(chain, {"conversation": condense.format_history(list(turns)), "question": q}, retries=3)
    res = parse_resolution(reply.text, q, list(turns))
    return {"decision": res.decision, "query": res.query, "reply": reply.text.strip().splitlines()[0] if reply.text.strip() else "", "options": list(res.options)}


def main():
    engine = Engine.from_config()
    r = engine.retriever
    assert r.settings["abstention_threshold"]["hybrid_rerank"] == 0.0325
    model = engine._get_answerer().resolve_chain.last
    chains = {"A": engine._get_answerer().resolve_chain, "B": PROMPT_B | model}
    out = {"rules_B": RULES_B, "edits": EDITS, "sets": {}, "clarify": [], "multi": []}
    for name, items in SETS.items():
        rows = []
        for it in items:
            row = dict(it)
            for arm in ("A", "B"):
                for run in (1, 2):
                    u = understand(engine, chains[arm], it["question"])
                    if u["decision"] in ("clarify", "unclear"):
                        u["retrieval"] = {"passes": False, "searched": False}
                    else:
                        u["retrieval"] = trace(r, u["query"], it["region"], it["expected"])
                    row[f"{arm}{run}"] = u
            rows.append(row)
            print(name, it["id"], it["scope"], *[f"{k}:{row[k]['decision'][:4]}/{row[k]['retrieval'].get('gate_score')}/{row[k]['retrieval']['passes']}" for k in ("A1", "B1")], flush=True)
        out["sets"][name] = rows
    for q in CLARIFY:
        for arm in ("A", "B"):
            for _ in range(3):
                u = understand(engine, chains[arm], q); out["clarify"].append({"arm": arm, "question": q, **u})
    for turns, q, must, never in MULTI:
        for arm in ("A", "B"):
            for _ in range(3):
                u = understand(engine, chains[arm], q, turns)
                ok = u["decision"] == "rewrite" and must in u["query"].lower() and never not in u["query"].lower()
                out["multi"].append({"arm": arm, "question": q, "ok": ok, **u})
    json.dump(out, open("/scratch/resolver_exp_results.json", "w"), indent=1, ensure_ascii=False)
    print("done")


main()
