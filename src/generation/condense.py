"""Follow-up questions: resolve a question that depends on the earlier conversation (2026-11-30).

Plan: docs/plans/2026-11-30-follow-up-questions.md, Section 8.

Only called when the request carries history (a later question in a conversation).
A first question, and every request without history, never comes here, so the
single-turn path stays exactly as evaluated.

One model call decides:
    KEEP                  the question stands on its own: the backend uses the user's exact text
    REWRITE: <question>   one standalone question replacing references ("it", "the second one")
    UNCLEAR               it depends on the conversation but what it refers to is not clear:
                          nothing is searched, the user is asked for the full question

Rules on the model's reply, never trusted blindly:
- KEEP uses the user's exact text (decided here, not by comparing the model's echo);
- a reply in any other form is UNCLEAR: a follow-up whose meaning was not established is never
  searched (final review 2026-11-30; it was KEEP before, which could search "Is it paid?" bare);
- a REWRITE that adds a number, or an Act or section, that appears nowhere in what
  the user wrote or in the history sent becomes UNCLEAR (the 2026-10-21 rewrite
  experiment invented both: "Minimum Wages Act 1961").

Previous answers and their source labels are given only so references can be
resolved. They never reach the answer prompt, which still sees only the resolved
question and the retrieved provisions, so an earlier answer can never be cited.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal, Sequence

from langchain_core.prompts import ChatPromptTemplate

from src.generation.citations import SECTION_MENTION, STATUTE_MENTION
from src.generation.llm import invoke_with_retry

MAX_REWRITE_CHARS = 300

RESOLVE_RULES = """You help a Malaysian employment-law search tool understand the user's latest question in a conversation.

Reply with exactly one line, in one of these three forms:
KEEP
REWRITE: <the latest question as one standalone question in English>
UNCLEAR

Rules:
1. KEEP if the latest question can be understood on its own, even when it is on the same topic as earlier turns. KEEP also when it is on a different topic from the earlier turns: then nothing in the earlier turns can complete it.
2. REWRITE only when the latest question clearly continues the earlier conversation ("it", "that", "the second one", "what if ...", "and in my case?", "and on a public holiday?"). Replace only those references with what they refer to, and keep the user's own words otherwise. Words such as "this amendment", "this Act" or "this" in a question about a different topic do not refer to the earlier turns: KEEP. Never add the name of an Act, Order or Ordinance from an earlier turn to a question about a different topic.
3. If the latest question states something that differs from earlier turns, the latest question wins.
4. Earlier answers and their sources are shown only so that you can tell what the user refers to. They are not a legal source: do not add their legal content, conclusions or numbers unless the latest question refers to them.
5. Do not answer the question. Do not add facts, numbers, Acts or sections that the user did not state or refer to.
6. UNCLEAR if the latest question depends on the earlier conversation but you cannot tell what it refers to."""

RESOLVE_PROMPT = ChatPromptTemplate.from_messages(
    [("system", RESOLVE_RULES), ("human", "{conversation}\n\nLatest question: {question}")])

# Kept from the 2026-10-21 rewrite experiment (moved here from src/evaluation/rewrite.py).
LABEL = re.compile(r"^(?:rewritten|formal|rephrased)?\s*(?:question|query)\s*:\s*", re.IGNORECASE)
UNITS = "one|two|three|four|five|six|seven|eight|nine"
TEENS = "ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen"
TENS = "twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
NUMBER = re.compile(rf"\b(?:\d+(?:\.\d+)?|(?:{TENS})(?:-(?:{UNITS}))?|{TEENS}|{UNITS}|hundred|thousand)\b", re.IGNORECASE)


def clean_rewrite(text: str) -> str:
    """The rewritten sentence alone: first non-empty line, no label, no surrounding quotes."""
    for line in text.splitlines():
        line = LABEL.sub("", line.strip()).strip().strip("\"'“”").strip()
        if line:
            return line
    raise ValueError("empty rewrite")


def added_numbers(original: str, rewrite: str) -> list[str]:
    """Numbers (digits or words) in the rewrite that the original does not contain."""
    present = {n.lower() for n in NUMBER.findall(original)}
    return list(dict.fromkeys(n for n in NUMBER.findall(rewrite) if n.lower() not in present))


@dataclass(frozen=True)
class Turn:
    """One earlier turn, as the browser sends it (src/api/schema.py HistoryTurn has the same fields)."""
    question: str
    answer: str | None = None
    citations: Sequence[str] = field(default_factory=tuple)


@dataclass(frozen=True)
class Resolution:
    decision: Literal["keep", "rewrite", "unclear"]
    query: str  # what is searched: the user's exact text for keep and unclear


def format_history(turns: Sequence[Turn]) -> str:
    lines = ["Earlier conversation, oldest first:"]
    for n, turn in enumerate(turns, start=1):
        lines.append(f"Turn {n} question: {turn.question}")
        if turn.answer:
            lines.append(f"Turn {n} answer (for reference only, not a legal source): {turn.answer}")
        if turn.citations:
            lines.append(f"Turn {n} sources: " + "; ".join(turn.citations))
    return "\n".join(lines)


def _unsupported(rewrite: str, question: str, turns: Sequence[Turn]) -> list[str]:
    """Numbers, Acts or sections in the rewrite that nothing in the conversation mentions."""
    seen = " ".join([question] + [t.question for t in turns] + [t.answer or "" for t in turns]
                    + [c for t in turns for c in t.citations])
    names = " ".join([question] + [t.question for t in turns] + [c for t in turns for c in t.citations]).lower()
    mentions = [m.group() for pattern in (SECTION_MENTION, STATUTE_MENTION) for m in pattern.finditer(rewrite)]
    return added_numbers(seen, rewrite) + [m for m in mentions if " ".join(m.lower().split()) not in names]


def parse_resolution(text: str, question: str, turns: Sequence[Turn]) -> Resolution:
    """The decision from the model's reply; the checks above decide whether a rewrite is used."""
    first = next((line.strip() for line in text.splitlines() if line.strip()), "")
    if re.fullmatch(r"UNCLEAR\W*", first, re.IGNORECASE):
        return Resolution("unclear", question)
    if re.fullmatch(r"KEEP\W*", first, re.IGNORECASE):
        return Resolution("keep", question)
    match = re.match(r"REWRITE\s*:\s*(.*)", first, re.IGNORECASE)
    if match is None:
        return Resolution("unclear", question)  # an unreadable reply: never guess what a follow-up means
    try:
        rewrite = clean_rewrite(match.group(1))
    except ValueError:
        return Resolution("unclear", question)
    if len(rewrite) > MAX_REWRITE_CHARS or _unsupported(rewrite, question, turns):
        return Resolution("unclear", question)
    return Resolution("rewrite", rewrite)


def resolve(chain, question: str, turns: Sequence[Turn], retries: int = 3) -> Resolution:
    """One call through RESOLVE_PROMPT | model, then parse_resolution."""
    reply = invoke_with_retry(chain, {"conversation": format_history(turns), "question": question}, retries=retries)
    return parse_resolution(reply.text, question, turns)
