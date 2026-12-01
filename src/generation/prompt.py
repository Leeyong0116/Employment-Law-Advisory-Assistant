"""The prompt (M4): numbered context blocks plus fixed rules.

Each retrieved chunk becomes one block, numbered in RetrievalResult order
(ranked chunks first, then expansion). The block header is built from chunk
metadata only. The model cites by block number; src/generation/citations.py
turns the numbers back into citations from the same metadata, so the model
never writes a citation itself (CLAUDE.md, core contribution 1).

The rules ask the model to answer only from the blocks. Whether it did is
measured afterwards (faithfulness); nothing here checks that a provision
legally supports the answer (CLAUDE.md, core contribution 2).
"""

from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from src.retrieval.schema import RetrievalResult, RetrievedChunk

PROMPT_VERSION = "m4-v6"  # v6: the user's own words beside an understood question (2026-12-01); v5: viewpoint, conditions, no absence as law, FOLLOW-UPS
INSUFFICIENT = "INSUFFICIENT_CONTEXT"
LIMITS = "LIMITS:"
FOLLOW_UPS = "FOLLOW-UPS:"
AWARD_LABEL = "AWARD (Industrial Court decision on one case)"

REGION_NAMES = {"peninsular": "Peninsular Malaysia or Labuan", "sabah": "Sabah", "sarawak": "Sarawak"}
STATUS_LABELS = {"in_force": "in force", "deleted": "DELETED", "omitted": "OMITTED",
                 "not_yet_in_force": "NOT YET IN FORCE"}

# Rules 1, 3 to 6, 8 and 9 are the m4-v4 rules unchanged (answer only from the sources, markers,
# no Act or section names, superseded and non-current text, territories, awards).
# v5 (investigation docs/investigations/2026-11-30_dismissal-answer-quality.md): rule 2 adds that a
# source needing a fact the user did not state is a condition, never an assumption ("dismiss without
# notice ... after due inquiry" told a dismissed worker what the employer may do); rule 7 writes for
# the person asking and allows the steps a source provides for; rule 10 stops missing sources being
# read as missing law ("the sources do not set out a general notice period" while EA s.12 does).
# The format asks for less repetition and two optional lines: a clarification question on LIMITS only when
# the answer turns on a fact the user has not given, and one or two FOLLOW-UPS only when a closely related
# point is likely needed (returned apart from the answer, shown as buttons). The first draft made both
# lines mandatory: 53/53 and 52/53 answers carried them, many unnecessary (devlog 2026-12-01, Section 4).
SYSTEM_RULES = f"""You explain Malaysian employment law using only the numbered sources given to you.

Rules:
1. Answer only from the numbered sources. If they do not answer the question, reply exactly {INSUFFICIENT} and nothing else.
2. Use only the sources that bear on the question asked. Leave out a source that is about a different situation, even though it was given to you. A source that applies only when a fact holds that the user did not state (for example misconduct proven after an inquiry, or proven harassment) is a condition, not the answer: say what must be true for it to apply, and never assume that fact about the user.
3. After each sentence that states the law, add the marker of the source(s) it comes from, like [1] or [2][3].
4. Refer to sources only by their marker. Do not name Acts, Ordinances or section numbers yourself.
5. Where a source is marked SUPERSEDED, state the amended rule from the amending source, not the old wording.
6. A source marked DELETED, OMITTED or NOT YET IN FORCE is not current law. Do not state it as the current rule; if you mention it, say that it is deleted or not yet in force.
7. Explain in plain English what the law says for the person asking ("you", "your employer"). You may describe the steps the sources provide for (a complaint, a claim, a representation, a time limit), with their markers. Do not tell the user what to decide, and do not give legal advice.
8. If the sources come from more than one territory, say which rule applies in which territory.
9. A source marked AWARD shows how the Industrial Court decided one case on its facts. Do not state it as a general rule of law; say that in one case the court held or found ..., and cite it. Do not name the parties.
10. If the sources do not cover part of the question, say that GetRight did not find a provision on that point. Never say or suggest that the law has no rule on it.

Format:
- Start with a direct answer to the question in one or two sentences, where the sources support one.
- Then add at most three short sections, only for what the direct answer has not already said. For each section, start the line with "## " and a plain heading, for example "## What your employer must pay" or "## What you can do". Under each heading write short bullet points starting with "- ". Do not repeat a point you have already made. No bold text and no tables.
- Only if the answer turns on a fact the user has not told you, add one line that starts "{LIMITS} " with that fact as one short question (for example "Was there an inquiry into misconduct before you were dismissed?"). Do not ask about a condition the answer already states, or about a fact the question does not depend on. Leave this line out when the answer is complete for the question asked. No markers.
- Only if a closely related point the user is likely to need next is not covered here, add one line that starts "{FOLLOW_UPS} " with one or two short questions about it, separated by " | ". Questions only: no facts, numbers or markers. Leave this line out otherwise."""

USER_TEMPLATE = """User's region: {region}

{notes}Sources:

{context}

Question: {question}"""

PROMPT = ChatPromptTemplate.from_messages([("system", SYSTEM_RULES), ("human", USER_TEMPLATE)])


class Prompt(BaseModel):
    variables: dict[str, str]      # inputs for PROMPT
    blocks: list[RetrievedChunk]   # block n is blocks[n - 1]
    notes: list[str]


def _status_label(chunk: RetrievedChunk, position: dict[str, int]) -> str:
    if chunk.status != "superseded":
        return STATUS_LABELS.get(chunk.status, chunk.status)
    shown = [position[a] for a in chunk.amended_by if a in position]
    where = ("see block " + ", ".join(map(str, shown))) if shown else "amending text not shown"
    return f"SUPERSEDED, amended by {', '.join(chunk.amended_by)} ({where})"


def _award_block(number: int, chunk: RetrievedChunk) -> str:
    """An award paragraph (A4). No jurisdiction: awards carry "Malaysia", which the model read as
    "Malaysia-wide rules". No status, no section title (award headings such as "Company's Reply
    Submissions" mislead) and no party names (the source panel shows them)."""
    header = [f"[{number}] {chunk.citation}", AWARD_LABEL]
    if chunk.statutes_applied:
        header.append("applied: " + ", ".join(chunk.statutes_applied))
    return "\n".join([" | ".join(header), chunk.content])


def _block(number: int, chunk: RetrievedChunk, position: dict[str, int]) -> str:
    if chunk.doc_type == "award":
        return _award_block(number, chunk)
    header = [f"[{number}] {chunk.citation}"]
    if chunk.section_title:
        header.append(chunk.section_title)
    header += [chunk.jurisdiction, _status_label(chunk, position)]
    return "\n".join([" | ".join(header), chunk.content, *chunk.in_force_notes])


def _jurisdiction_key(label: str) -> str:
    return label.lower().replace(" ", "_")


def build_prompt(result: RetrievalResult, jurisdiction_notes: dict, original: str | None = None) -> Prompt:
    """Template inputs and numbered blocks for one answerable RetrievalResult. `original`: what the user
    typed, added only when it differs from the searched question (query understanding, 2026-12-01)."""
    if result.abstained:
        raise ValueError("retrieval abstained: there is nothing to build a prompt from")
    blocks = list(result.chunks)
    position = {chunk.chunk_id: n for n, chunk in enumerate(blocks, start=1)}
    present = {_jurisdiction_key(chunk.jurisdiction) for chunk in blocks}
    notes = [entry["note"].strip() for key, entries in jurisdiction_notes.items() if key in present for entry in entries]
    variables = {
        "region": REGION_NAMES.get(result.region, result.region) if result.region else "not given",
        "notes": "".join(f"Note: {note}\n\n" for note in notes),
        "context": "\n\n".join(_block(n, chunk, position) for n, chunk in enumerate(blocks, start=1)),
        "question": result.query if not original or original == result.query
        else f"{result.query}\nThe user's own words (for reference, not a source): {original}",
    }
    return Prompt(variables=variables, blocks=blocks, notes=notes)
