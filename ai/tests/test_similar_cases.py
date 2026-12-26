"""Format: search text in, up to 3 past issue ids out, best first."""

import json
from pathlib import Path

FOLDER = Path(__file__).parent / "similar_issues"


def read(name):
    return [json.loads(x) for x in (FOLDER / name).read_text().splitlines()]


def test_every_query_points_to_a_past_issue():
    ids = {issue["id"] for issue in read("issues.jsonl")}
    for case, answer in zip(read("cases.jsonl"), read("answers.jsonl"), strict=True):
        assert case["id"] == answer["id"]
        assert answer["expected"] in ids
