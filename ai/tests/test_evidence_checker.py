import json
from pathlib import Path

import pytest

from ai.evidence_checker import RESULTS, check_output

FOLDER = Path(__file__).parent / "evidence_checker"
INPUTS = {"attributes": ["Approved"], "evidence": "Approved by E05"}


def reply(result="pass", quote="Approved by E05"):
    row = {"attribute": "Approved", "result": result, "quote": quote, "reason": "x"}
    return {"results": [row]}


def test_good_replies_pass():
    check_output(reply(), INPUTS)
    check_output(reply("not_found", ""), INPUTS)


@pytest.mark.parametrize(
    "bad",
    [reply(quote="Approved by E06"), reply(quote=""), reply("maybe"), {"results": []}],
)
def test_bad_replies_fail(bad):
    with pytest.raises(ValueError):
        check_output(bad, INPUTS)


def test_cases_match_answers():
    def read(name):
        return [json.loads(x) for x in (FOLDER / name).read_text().splitlines()]

    for case, answer in zip(read("cases.jsonl"), read("answers.jsonl"), strict=True):
        assert case["id"] == answer["id"]
        assert len(case["attributes"]) == len(answer["expected"])
        assert set(answer["expected"]) <= set(RESULTS)
