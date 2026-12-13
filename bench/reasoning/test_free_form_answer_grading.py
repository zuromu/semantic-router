import pytest

from bench.reasoning.dataset_interface import Question
from bench.reasoning.reasoning_mode_eval import _is_correct_answer
from bench.reasoning.router_reason_bench_multi_dataset import (
    compare_free_form_answers,
)


@pytest.mark.parametrize(
    ("predicted", "correct", "expected"),
    [
        ("1/2", "12", False),
        ("12", "1/2", False),
        ("3/4", "34", False),
        ("11", "12", False),
        ("1,200", "1200", True),
        ("1/2", "1/2", True),
        ("1 / 2", "1/2", True),
    ],
)
def test_compare_free_form_answers_keeps_fractions(
    predicted: str, correct: str, expected: bool
) -> None:
    assert compare_free_form_answers(predicted, correct) is expected


def make_free_form_question(correct_answer: str) -> Question:
    return Question(
        question_id="q1",
        category="math",
        question="What is the value?",
        options=[],
        correct_answer=correct_answer,
    )


@pytest.mark.parametrize(
    ("predicted", "correct", "expected"),
    [
        ("1/2", "12", False),
        ("12", "1/2", False),
        ("1,200", "1200", True),
        ("1/2", "1/2", True),
    ],
)
def test_reasoning_mode_evaluator_keeps_fractions(
    predicted: str, correct: str, expected: bool
) -> None:
    question = make_free_form_question(correct)
    assert _is_correct_answer(question, predicted) is expected
