import pytest

from ai.test_step_drafter import check_output


def reply(**changes):
    output = {
        "steps": "Review payment records and verify manager approval.",
        "attributes": [
            "Payment was approved by an authorized manager",
            "Approval occurred before payment",
        ],
    }
    return {**output, **changes}


def test_valid_reply_passes():
    check_output(reply(), {})


def test_empty_steps_fail():
    with pytest.raises(ValueError):
        check_output(reply(steps=""), {})


def test_missing_steps_fail():
    with pytest.raises(ValueError):
        check_output({"attributes": ["Approval exists"]}, {})


def test_empty_attributes_fail():
    with pytest.raises(ValueError):
        check_output(reply(attributes=[]), {})


def test_empty_attribute_fails():
    with pytest.raises(ValueError):
        check_output(reply(attributes=["Approval exists", ""]), {})


def test_non_string_attribute_fails():
    with pytest.raises(ValueError):
        check_output(reply(attributes=["Approval exists", 123]), {})


def test_duplicate_attributes_fail():
    with pytest.raises(ValueError):
        check_output(
            reply(attributes=["Approval exists", "Approval exists"]),
            {},
        )


def test_unexpected_field_fails():
    with pytest.raises(ValueError):
        check_output(reply(result="passed"), {})


def test_attributes_must_be_a_list():
    with pytest.raises(ValueError):
        check_output(reply(attributes="Approval exists"), {})
