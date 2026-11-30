"""Tests for src/generation/condense.py: the follow-up resolver (plan 2026-11-30, Section 8)."""
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from src.generation.condense import (RESOLVE_PROMPT, RESOLVE_RULES, Resolution, Turn, format_history,
                                     parse_resolution, resolve)

LEAVE = Turn(question="How many days of annual leave do I get?",
             answer="You get 8, 12 or 16 days a year depending on your length of service [1].",
             citations=("[1] Employment Act 1955, s. 60E(1)",))
SOURCES = Turn(question="When must my employer pay my wages?",
               answer="Wages must be paid within seven days after the wage period [1]. Overtime is paid later [2].",
               citations=("[1] Employment Act 1955, s. 19(1)", "[2] Employment Act 1955, s. 19(1A)"))


def test_keep_uses_the_exact_original_question():
    question = "can my employer deduct  money for uniforms??"
    assert parse_resolution("KEEP", question, [LEAVE]) == Resolution("keep", question)
    assert parse_resolution("keep.", question, [LEAVE]) == Resolution("keep", question)


def test_a_valid_rewrite_is_used():
    text = "REWRITE: How many days of annual leave do I get if I have worked for my employer for 6 years?"
    result = parse_resolution(text, "What if I've worked there for 6 years?", [LEAVE])
    assert result == Resolution("rewrite", "How many days of annual leave do I get if I have worked for my employer for 6 years?")


def test_a_rewrite_may_use_what_the_previous_answer_and_its_sources_name():
    text = "REWRITE: What does Employment Act 1955, s. 19(1A) say about when overtime is paid?"
    assert parse_resolution(text, "Can you explain the second one?", [SOURCES]).decision == "rewrite"


def test_unclear_is_never_guessed():
    assert parse_resolution("UNCLEAR", "Can you explain the second one?", [LEAVE]) == Resolution(
        "unclear", "Can you explain the second one?")


def test_a_rewrite_adding_a_number_nobody_stated_is_unclear():
    text = "REWRITE: How many days of annual leave do I get after 10 years?"
    assert parse_resolution(text, "What if I've worked longer?", [LEAVE]).decision == "unclear"


def test_a_rewrite_adding_an_act_nobody_named_is_unclear():
    text = "REWRITE: How many days of annual leave does the Industrial Relations Act give?"
    assert parse_resolution(text, "And under the other law?", [LEAVE]).decision == "unclear"


def test_a_rewrite_that_is_too_long_or_empty_is_unclear():
    assert parse_resolution("REWRITE: " + "very " * 80 + "long?", "What if?", [LEAVE]).decision == "unclear"
    assert parse_resolution("REWRITE:", "What if?", [LEAVE]).decision == "unclear"


def test_an_unreadable_reply_is_unclear_never_a_guess():
    # Final review 2026-11-30: a follow-up whose meaning was not established is not searched.
    for reply in ("", "Sure! Here is the question.", "I think the user means leave.", "KEEP it as it is"):
        assert parse_resolution(reply, "Is it paid?", [LEAVE]) == Resolution("unclear", "Is it paid?")


def test_history_shows_questions_answers_and_source_labels_marked_as_not_sources():
    text = format_history([LEAVE, SOURCES])
    assert text.index("How many days of annual leave") < text.index("When must my employer pay")
    assert "[2] Employment Act 1955, s. 19(1A)" in text
    assert "not a legal source" in text


def test_rules_put_the_latest_question_first_and_forbid_answers_as_evidence():
    assert "the latest question wins" in RESOLVE_RULES
    # independence (2026-11-30 test: "this amendment" after an unrelated turn picked up that turn's Act)
    assert "on a different topic" in RESOLVE_RULES and "Never add the name of an Act" in RESOLVE_RULES
    assert "Do not answer the question" in RESOLVE_RULES
    assert "UNCLEAR" in RESOLVE_RULES and "KEEP" in RESOLVE_RULES


def test_resolve_calls_the_model_once_with_the_conversation():
    message = AIMessage(content="REWRITE: How many days of annual leave do I get if I have worked for 6 years?",
                        response_metadata={"finish_reason": "stop", "model_name": "fake"})
    chain = RESOLVE_PROMPT | GenericFakeChatModel(messages=iter([message]))
    result = resolve(chain, "What if I have worked for 6 years?", [LEAVE], retries=0)
    assert result == Resolution("rewrite", "How many days of annual leave do I get if I have worked for 6 years?")
