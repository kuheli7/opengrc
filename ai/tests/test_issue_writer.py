import json
from pathlib import Path

import pytest

from ai.issue_writer import PARTS, check_output, count_samples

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


def test_good_reply_passes():
    check_output(reply(), INPUTS)


@pytest.mark.parametrize(
    "bad",
    [
        {"tested": 3},
        {"exceptions": 0},
        {"severity": "Critical"},
        {"cause": " "},
        {"effect": "The company lost 99000."},
        {"condition": "2 of 2 samples failed."},
        {"extra": "x"},
    ],
)
def test_bad_replies_fail(bad):
    with pytest.raises(ValueError):
        check_output(reply(**bad), INPUTS)


def test_answers_match_the_cases():
    for case, answer in zip(read("cases.jsonl"), read("answers.jsonl"), strict=True):
        assert case["id"] == answer["id"]
        assert answer["severity"] in case["severities"]
        counts = count_samples(case["samples"])
        assert counts == {"tested": answer["tested"], "exceptions": answer["exceptions"]}
        assert counts["exceptions"] > 0
