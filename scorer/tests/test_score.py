import json

from ai import pipeline
from scorer import score


def test_scores_saves_and_reuses(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(score, "PAUSE", 0)
    monkeypatch.setitem(score.FEATURES, "demo", score.action_checker)
    monkeypatch.setitem(pipeline.FEATURES, "demo", pipeline.Feature("Judge.", lambda o, i: None))
    cases = [{"id": "1", "fix": "a"}, {"id": "2", "fix": "b"}]
    answers = [{"id": "1", "expected": "accept"}, {"id": "2", "expected": "reject"}]
    for name, rows in (("cases", cases), ("answers", answers)):
        (tmp_path / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))

    result = score.score("demo", tmp_path, lambda messages, model: '{"verdict": "accept"}')
    assert result == ("1/2 (50%)", "85%", False, ["2"])
    # The second run uses saved replies only.
    assert score.score("demo", tmp_path, call=None) == result
    path = tmp_path / "SCORES.md"
    score.save("demo", *result, path=path)
    score.save("demo", *result, path=path)
    assert path.read_text().count("| demo |") == 1


def test_missed_exception_and_judged_drafts(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "CACHE", tmp_path)
    monkeypatch.setattr(score, "PAUSE", 0)
    output = {"results": [{"result": "pass"}]}
    item = ("1", {"evidence": "x"}, output, {"expected": ["fail"]})
    assert "1 missed" in score.evidence_checker([item], None)[0]

    def marks(messages, model):
        keys = ["title", "condition", "criteria", "cause", "effect", "recommendation"]
        return json.dumps(dict.fromkeys([*keys, "readability"], 4))

    levels = {"severities": ["Low", "High"]}
    issue = ("1", levels, {"severity": "High"}, {"severity": "Low"})
    assert score.issue_writer([issue], marks)[2]


def test_summary_is_judged_with_real_numbers(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "CACHE", tmp_path)
    monkeypatch.setattr(score, "PAUSE", 0)
    seen = []

    def judge(messages, model):
        seen.append(messages[1]["content"])
        return '{"readability": 4}'

    inputs = {"tests": [], "issues": [], "actions": [], "severities": [], "today": "2027-01-01"}
    output = {"overview": "{issues} issues, see [I1, I2]"}
    item = ("1", inputs, output, {"must_cite": ["I2"]})
    assert score.report_summary([item], judge)[2]
    assert "0 issues" in seen[0]


def test_drafter_scoring(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "CACHE", tmp_path)
    monkeypatch.setattr(score, "PAUSE", 0)

    def judge(messages, model):
        return (
            '{"found": {"1": true, "2": false}, "duplicates": false, '
            '"good": {"1": true}, "covered": true}'
        )

    risk = ("1", {}, {"risks": []}, {"key_risks": ["a", "b"]})
    assert score.risk_control_drafter([risk], judge)[0].startswith("50%")
    step = ("1", {}, {"attributes": ["x"]}, {"must_have": "x"})
    assert score.test_step_drafter([step], judge)[2]
