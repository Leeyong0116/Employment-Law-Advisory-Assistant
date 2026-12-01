"""Tests for src/generation/prompt.py."""
import pytest

from src.generation.prompt import INSUFFICIENT, PROMPT, PROMPT_VERSION, build_prompt
from src.retrieval.schema import RetrievalResult, RetrievedChunk

EA, SWK, MY = "Peninsular Malaysia and Labuan", "Sarawak", "Malaysia"

NOTES = {"sarawak": [{"source": "sarawak_amendment_act_2025", "note": "Act A1754 section 2 substituted worker with employee."}]}


def _chunk(chunk_id, jurisdiction=EA, status="in_force", **fields):
    defaults = {
        "chunk_id": chunk_id, "citation": f"{chunk_id} citation", "statute": "Statute", "section_title": f"{chunk_id} title",
        "chunk_type": "provision", "jurisdiction": jurisdiction, "status": status, "content": f"{chunk_id} text",
        "added_because": "retrieved",
    }
    defaults.update(fields)
    return RetrievedChunk(**defaults)


def _result(chunks, region="peninsular", abstained=False, multiple=False):
    return RetrievalResult(
        query="How many days of annual leave?", region=region, mode="hybrid_rerank", gate_enabled=True,
        jurisdictions_searched=None, jurisdictions_found=sorted({c.jurisdiction for c in chunks}),
        multiple_jurisdictions=multiple, abstained=abstained, abstain_reason="low_score" if abstained else None,
        detected_language="english", gate_score=0.9, threshold=0.0325, statutes_held=["Employment Act 1955"],
        chunks=chunks, expansions_dropped=0, index_version="459843bf28ba",
    )


def _render(prompt):
    system, user = PROMPT.format_messages(**prompt.variables)
    return system.content, user.content


def test_prompt_version_and_sentinel():
    assert PROMPT_VERSION == "m4-v7"
    assert INSUFFICIENT == "INSUFFICIENT_CONTEXT"


def test_blocks_follow_result_order():
    chunks = [_chunk("EA1955_s60E_1"), _chunk("IRA1967_s20_1", MY), _chunk("EA1955_s2_def_wages", added_because="definition_for",
                                                                            linked_from="EA1955_s60E_1")]
    prompt = build_prompt(_result(chunks), NOTES)
    assert [b.chunk_id for b in prompt.blocks] == ["EA1955_s60E_1", "IRA1967_s20_1", "EA1955_s2_def_wages"]
    _, user = _render(prompt)
    assert user.index("[1] EA1955_s60E_1") < user.index("[2] IRA1967_s20_1") < user.index("[3] EA1955_s2_def_wages")


def test_header_built_from_metadata_only():
    chunk = _chunk("EA1955_s60E_1", citation="Employment Act 1955, s. 60E(1)", section_title="Annual leave",
                   content="An employee shall be entitled to paid annual leave of eight days.")
    _, user = _render(build_prompt(_result([chunk]), NOTES))
    assert "[1] Employment Act 1955, s. 60E(1) | Annual leave | Peninsular Malaysia and Labuan | in force\n" \
           "An employee shall be entitled to paid annual leave of eight days." in user


def test_header_without_section_title():
    _, user = _render(build_prompt(_result([_chunk("X_1", section_title=None)]), NOTES))
    assert "[1] X_1 citation | Peninsular Malaysia and Labuan | in force\n" in user


def test_superseded_points_to_amending_block():
    chunks = [_chunk("SWK76_s84_1", SWK, "superseded", amended_by=["A1754_s24"]),
              _chunk("A1754_s24", SWK, added_because="amendment_of", linked_from="SWK76_s84_1")]
    _, user = _render(build_prompt(_result(chunks, "sarawak"), NOTES))
    assert "| Sarawak | SUPERSEDED, amended by A1754_s24 (see block 2)\n" in user


def test_superseded_without_amending_chunk_says_not_shown():
    chunks = [_chunk("SWK76_s84_1", SWK, "superseded", amended_by=["A1754_s24"])]
    _, user = _render(build_prompt(_result(chunks, "sarawak"), NOTES))
    assert "| Sarawak | SUPERSEDED, amended by A1754_s24 (amending text not shown)\n" in user


@pytest.mark.parametrize("status, label", [
    ("deleted", "DELETED"), ("omitted", "OMITTED"), ("not_yet_in_force", "NOT YET IN FORCE"), ("in_force", "in force"),
])
def test_status_labels(status, label):
    _, user = _render(build_prompt(_result([_chunk("X_1", status=status)]), NOTES))
    assert f"| Peninsular Malaysia and Labuan | {label}\n" in user


def test_sarawak_note_only_when_sarawak_chunk():
    note = "Act A1754 section 2 substituted worker with employee."
    with_swk = build_prompt(_result([_chunk("SWK76_s8_1", SWK)], "sarawak"), NOTES)
    without = build_prompt(_result([_chunk("EA1955_s60E_1")]), NOTES)
    assert with_swk.notes == [note] and note in _render(with_swk)[1]
    assert without.notes == [] and note not in _render(without)[1]


def test_in_force_notes_included_verbatim():
    footnote = "*NOTE: section 12A not yet in force."
    _, user = _render(build_prompt(_result([_chunk("IRA1967_s12A", MY, in_force_notes=[footnote])]), NOTES))
    assert footnote in user


def test_region_line():
    assert "User's region: Sabah" in _render(build_prompt(_result([_chunk("X_1")], "sabah"), NOTES))[1]
    assert "User's region: not given" in _render(build_prompt(_result([_chunk("X_1")], None), NOTES))[1]


def test_question_is_last():
    _, user = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert user.rstrip().endswith("Question: How many days of annual leave?")


def test_rules_forbid_advice_and_section_names():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "Do not name Acts, Ordinances or section numbers yourself." in system
    assert "Do not tell the user what to decide, and do not give legal advice." in system
    assert "reply exactly INSUFFICIENT_CONTEXT" in system


def test_rules_say_non_current_sources_are_not_current_law():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert ("A source marked DELETED, OMITTED or NOT YET IN FORCE is not current law. "
            "Do not state it as the current rule; if you mention it, say that it is deleted, omitted or not yet in force.") in system


def test_braces_in_content_do_not_break_the_template():
    _, user = _render(build_prompt(_result([_chunk("X_1", content="rate = {monthly rate of pay} / 26")]), NOTES))
    assert "rate = {monthly rate of pay} / 26" in user


def test_abstained_result_raises():
    with pytest.raises(ValueError):
        build_prompt(_result([], abstained=True), NOTES)


def test_rules_ask_for_direct_answer_sections_and_limits_line():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "Start with a direct answer to the question in one or two sentences" in system
    assert 'start the line with "## "' in system
    assert 'add one line that starts "LIMITS: "' in system
    assert "No markers." in system  # the LIMITS line carries no citation (m4-v5 wording)


def test_rules_use_only_sources_that_bear_on_the_question():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "Use only the sources that bear on the question asked" in system
    assert "Answer only from the numbered sources." in system


# A4 (prompt m4-v4): award blocks


def _award(chunk_id="ICA2025_1806_p17", **fields):
    from tests.unit.test_retrieval_schema import AWARD
    return RetrievedChunk(**{**AWARD, "chunk_id": chunk_id, "added_because": "award", "rank": None, **fields})


def test_award_header_says_one_case_and_the_statute_applied():
    _, user = _render(build_prompt(_result([_chunk("IRA1967_s20_1", MY), _award()]), NOTES))
    assert ("[2] Award No. 1806 of 2025, para 17 | AWARD (Industrial Court decision on one case) | "
            "applied: Industrial Relations Act 1967\n"
            "On the issue of whether the Claimant's dismissal was with just cause or excuse ...") in user


def test_award_header_has_no_jurisdiction_status_title_or_parties():
    _, user = _render(build_prompt(_result([_award()]), NOTES))
    header = user.split("Sources:\n\n", 1)[1].splitlines()[0]
    for absent in ("Malaysia |", "in force", "Evaluation of Evidence", "Siti Azmah", "Trapia"):
        assert absent not in header


def test_award_header_without_statutes_applied():
    _, user = _render(build_prompt(_result([_award(statutes_applied=[])]), NOTES))
    assert "[1] Award No. 1806 of 2025, para 17 | AWARD (Industrial Court decision on one case)\n" in user


def test_statute_header_unchanged_beside_an_award():
    chunk = _chunk("EA1955_s60E_1", citation="Employment Act 1955, s. 60E(1)", section_title="Annual leave")
    _, user = _render(build_prompt(_result([chunk, _award()]), NOTES))
    assert "[1] Employment Act 1955, s. 60E(1) | Annual leave | Peninsular Malaysia and Labuan | in force\n" in user


def test_rules_say_an_award_is_one_case_not_a_general_rule():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert ("A source marked AWARD shows how the Industrial Court decided one case on its facts. "
            "Do not state it as a general rule of law; say that in one case the court held or found ..., and cite it. "
            "Do not name the parties.") in system



# Prompt m4-v5 (2026-11-30, investigation 2026-11-30_dismissal-answer-quality.md)

def test_m4_v5_writes_for_the_user_and_states_conditions_as_conditions():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert 'Explain in plain English what the law says for the person asking ("you", "your employer").' in system
    assert "is a condition, not the answer" in system and "never assume that fact" in system


def test_m4_v5_never_turns_missing_sources_into_missing_law():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "say that GetRight did not find a provision on that point" in system
    assert "Never say or suggest that the law has no rule on it." in system


def test_m4_v5_allows_steps_the_sources_provide_for():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "You may describe the steps the sources provide for" in system


def test_m4_v5_asks_for_clarification_and_follow_up_lines():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert 'add one line that starts "LIMITS: "' in system and "Leave this line out when the answer is complete" in system
    assert "Do not ask about a condition the answer already states" in system
    assert 'add one line that starts "FOLLOW-UPS: "' in system and "Leave this line out otherwise." in system
    assert "Do not repeat a point" in system


# Query understanding (plan 2026-12-01): retrieval uses the understood question, generation sees both.

def test_the_users_own_words_go_along_only_when_the_search_differs():
    chunks = [_chunk("EA1955_s60E_1")]
    result = _result(chunks)
    same = build_prompt(result, NOTES, original=result.query)
    assert same.variables == build_prompt(result, NOTES).variables  # a KEEP prompt is unchanged
    differs = build_prompt(result, NOTES, original="how many day annual leve i get")
    assert differs.variables["question"].startswith(result.query)
    assert "The user's own words (for reference, not a source): how many day annual leve i get" in differs.variables["question"]


# Prompt m4-v7 (2026-12-02, the author's draft, reviewed)

def test_m4_v7_adds_the_authors_approach_and_safeguards():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert system.startswith("You are GetRight, a Malaysian employment law information assistant.")
    assert "Understand the user's underlying concern before answering." in system
    assert "If the amending text is not among the sources, do not present the superseded wording as current law." in system
    assert "do not apply a provision from another territory to the user's situation" in system


def test_m4_v7_asks_only_for_what_the_display_shows_and_the_sources_support():
    system, _ = _render(build_prompt(_result([_chunk("X_1")]), NOTES))
    assert "No bold text and no tables" in system  # answerText.ts renders headings, bullets and paragraphs only
    assert "at most three short sections" in system
    assert "calculation" not in system.lower()  # no uncitable worked examples (core contribution 1)
