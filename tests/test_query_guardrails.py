
import pytest
from pydantic import ValidationError

from agents.query_understanding_agent import (
    QueryCriteria,
    understand_query,
    MAX_QUERY_LENGTH,
)


def test_empty_query_rejected():
    with pytest.raises(ValueError):
        understand_query("   ")


def test_non_string_query_rejected():
    with pytest.raises(ValueError):
        understand_query(None)


def test_oversized_query_rejected():
    with pytest.raises(ValueError):
        understand_query("Python " * 500)


def test_negative_experience_rejected():
    with pytest.raises(ValidationError):
        QueryCriteria(
            intent="search_associates",
            min_experience=-5
        )


def test_invalid_experience_range_rejected():
    with pytest.raises(ValidationError):
        QueryCriteria(
            intent="search_associates",
            min_experience=8,
            max_experience=3
        )


def test_result_limit_above_maximum_rejected():
    with pytest.raises(ValidationError):
        QueryCriteria(
            intent="search_associates",
            result_limit=101
        )


def test_unexpected_fields_rejected():
    with pytest.raises(ValidationError):
        QueryCriteria(
            intent="search_associates",
            unexpected_field="not_allowed"
        )


def test_valid_criteria_accepted():
    criteria = QueryCriteria(
        intent="search_associates",
        skills=["Python", "React"],
        skill_match_type="OR",
        min_experience=3,
        max_experience=8,
        result_limit=10
    )

    assert criteria.minimum_experience == 3
    assert criteria.maximum_experience == 8
    assert criteria.skill_match_type == "OR"


def test_query_length_limit():
    assert MAX_QUERY_LENGTH == 2000
