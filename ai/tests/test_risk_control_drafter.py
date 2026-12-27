import pytest

from ai.risk_control_drafter import check_output


RISK_INPUTS = {
    "type": "risk",
    "context": "Unauthorized payments may be processed.",
    "risk_ratings": ["Low", "Medium", "High", "Critical"],
}

CONTROL_INPUTS = {
    "type": "control",
    "context": "Payments require manager approval.",
}


def risk_reply(**changes):
    output = {
        "type": "risk",
        "title": "Unauthorized payments",
        "description": "Payments may be processed without proper approval.",
        "rating": "High",
    }
    return {**output, **changes}


def control_reply(**changes):
    output = {
        "type": "control",
        "title": "Payment approval",
        "description": "A manager reviews and approves payments.",
    }
    return {**output, **changes}


def test_valid_risk_passes():
    check_output(risk_reply(), RISK_INPUTS)


def test_valid_control_passes():
    check_output(control_reply(), CONTROL_INPUTS)


def test_invalid_risk_rating_fails():
    with pytest.raises(ValueError):
        check_output(risk_reply(rating="Extreme"), RISK_INPUTS)


def test_missing_title_fails():
    with pytest.raises(ValueError):
        check_output(risk_reply(title=""), RISK_INPUTS)


def test_title_over_200_characters_fails():
    with pytest.raises(ValueError):
        check_output(risk_reply(title="A" * 201), RISK_INPUTS)


def test_wrong_type_fails():
    with pytest.raises(ValueError):
        check_output(risk_reply(type="control"), RISK_INPUTS)


def test_extra_field_fails():
    with pytest.raises(ValueError):
        check_output(
            risk_reply(objective_id=123),
            RISK_INPUTS,
        )


def test_missing_description_fails():
    with pytest.raises(ValueError):
        check_output(control_reply(description=""), CONTROL_INPUTS)


def test_invalid_requested_type_fails():
    with pytest.raises(ValueError):
        check_output(
            control_reply(),
            {"type": "objective"},
        )
