import json
from pathlib import Path

import pytest

from ai.issue_writer import PARTS, check_output, count_samples
from ai.pipeline import build_messages

FOLDER = Path(__file__).parent / "issue_writer"
INPUTS = {
    "control": "Invoices are matched before payment",
    "samples": [
        {"reference": "P0007", "result": "passed", "notes": ""},
        {"reference": "P0012", "result": "exception", "notes": "Paid 12500.00 twice"},
        {"reference": "P0031", "result": "not_tested", "notes": ""},
    ],
    "severities": ["Low", "High"],
}


def reply(**changes):
    good = dict.fromkeys(PARTS, "Text") | {"severity": "High", "tested": 2, "exceptions": 1}
    return good | {"condition": "1 of 2 samples failed: P0012 was paid 12,500 twice."} | changes


def read(name):
    return [json.loads(line) for line in (FOLDER / name).read_text().splitlines()]


@pytest.mark.parametrize(
    "condition",
    [
        "1 of 2 samples failed: P0012 was paid 12,500 twice.",
        "One of the two tested samples failed.",
        "2 of the 3 samples could be tested.",
        "One of the three samples was not tested.",
        "One of the four payments was late.",
    ],
)
def test_good_replies_pass(condition):
    check_output(reply(condition=condition), INPUTS)


@pytest.mark.parametrize(
    "bad",
    [
        {"tested": 3},
        {"exceptions": 0},
        {"severity": "Critical"},
        {"cause": " "},
        {"effect": "The company lost 99000."},
        {"condition": "2 of 2 samples failed."},
        {"condition": "Two of the two samples failed."},
        {"condition": "Three of the four samples failed."},
        {"extra": "x"},
    ],
)
def test_bad_replies_fail(bad):
    with pytest.raises(ValueError):
        check_output(reply(**bad), INPUTS)


def test_the_passed_count_is_allowed_in_every_case():
    for case in read("cases.jsonl"):
        counts = count_samples(case["samples"])
        tested, passed = counts["tested"], counts["tested"] - counts["exceptions"]
        text = f"{passed} of the {tested} samples passed."
        check_output(reply(condition=text, severity=case["severities"][0], **counts), case)


def test_an_apostrophe_does_not_add_a_number():
    inputs = INPUTS | {"conclusion": "The vendor\u2019s invoice was paid twice"}
    with pytest.raises(ValueError):
        check_output(reply(effect="The company lost 2019."), inputs)


def test_the_prompt_names_every_part():
    system, _ = build_messages("issue_writer", INPUTS)
    for part in (*PARTS, "severity", "tested", "exceptions"):
        assert f"{part}: " in system["content"]


def test_answers_match_the_cases():
    for case, answer in zip(read("cases.jsonl"), read("answers.jsonl"), strict=True):
        assert case["id"] == answer["id"]
        assert answer["severity"] in case["severities"]
        counts = count_samples(case["samples"])
        assert counts == {"tested": answer["tested"], "exceptions": answer["exceptions"]}
        assert counts["exceptions"] > 0
        assert set(case["labels"]) == {"control", "test", "sample", "issue"}
