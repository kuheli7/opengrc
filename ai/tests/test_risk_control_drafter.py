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
        "risks": [
            {
                "title": "Unauthorized payments",
                "description": "Payments may be processed without approval.",
                "rating": "High",
                "controls": [
                    {
                        "title": "Payment approval",
                        "description": "A manager reviews and approves payments.",
                    }
                ],
            },
            {
                "title": "Duplicate payments",
                "description": "The same invoice may be paid more than once.",
                "rating": "Medium",
                "controls": [
                    {
                        "title": "Duplicate invoice checks",
                        "description": "Invoices are checked before payment.",
                    }
                ],
            },
        ],
    }
    return {**output, **changes}


def control_reply(**changes):
    output = {
        "type": "control",
        "title": "Payment approval",
        "description": "A manager reviews and approves payments.",
    }
    return {**output, **changes}


def test_valid_multiple_risks_pass():
    check_output(risk_reply(), RISK_INPUTS)


def test_valid_control_passes():
    check_output(control_reply(), CONTROL_INPUTS)


def test_invalid_risk_rating_fails():
    output = risk_reply()
    output["risks"][0]["rating"] = "Extreme"

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_missing_risk_title_fails():
    output = risk_reply()
    output["risks"][0]["title"] = ""

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_duplicate_risks_fail():
    output = risk_reply()
    output["risks"][1]["title"] = " unauthorized payments "

    with pytest.raises(ValueError, match="Duplicate risk"):
        check_output(output, RISK_INPUTS)


def test_missing_controls_fail():
    output = risk_reply()
    output["risks"][0]["controls"] = []

    with pytest.raises(ValueError, match="at least one control"):
        check_output(output, RISK_INPUTS)


def test_invalid_control_structure_fails():
    output = risk_reply()
    output["risks"][0]["controls"][0]["extra"] = "unexpected"

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_wrong_type_fails():
    output = risk_reply(type="control")

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_extra_risk_field_fails():
    output = risk_reply()
    output["risks"][0]["objective_id"] = 123

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_missing_control_description_fails():
    with pytest.raises(ValueError):
        check_output(
            control_reply(description=""),
            CONTROL_INPUTS,
        )


def test_invalid_requested_type_fails():
    with pytest.raises(ValueError):
        check_output(
            control_reply(),
            {"type": "objective"},
        )


def test_empty_risk_list_fails():
    with pytest.raises(ValueError, match="At least one risk"):
        check_output(risk_reply(risks=[]), RISK_INPUTS)


def test_risks_not_a_list_fails():
    with pytest.raises(ValueError):
        check_output(risk_reply(risks="invalid"), RISK_INPUTS)


def test_missing_risk_description_fails():
    output = risk_reply()
    output["risks"][0]["description"] = ""

    with pytest.raises(ValueError):
        check_output(output, RISK_INPUTS)


def test_risk_title_over_200_characters_fails():
    output = risk_reply()
    output["risks"][0]["title"] = "A" * 201

    with pytest.raises(ValueError, match="200 characters"):
        check_output(output, RISK_INPUTS)


def test_missing_control_title_fails():
    with pytest.raises(ValueError):
        check_output(
            control_reply(title=""),
            CONTROL_INPUTS,
        )


def test_control_title_over_200_characters_fails():
    with pytest.raises(ValueError, match="200 characters"):
        check_output(
            control_reply(title="A" * 201),
            CONTROL_INPUTS,
        )


def test_invalid_control_object_fails():
    output = risk_reply()
    output["risks"][0]["controls"][0] = "invalid"

    with pytest.raises(ValueError, match="JSON object"):
        check_output(output, RISK_INPUTS)


def test_missing_project_risk_ratings_fails():
    with pytest.raises(ValueError, match="Project risk ratings"):
        check_output(
            risk_reply(),
            {"type": "risk", "context": "Payment risks"},
        )


def test_invalid_project_risk_ratings_fails():
    with pytest.raises(ValueError, match="Project risk ratings"):
        check_output(
            risk_reply(),
            {
                "type": "risk",
                "context": "Payment risks",
                "risk_ratings": "High",
            },
        )
