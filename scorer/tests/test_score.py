import json

from ai import pipeline
from scorer import score


def test_scores_and_saves(tmp_path, monkeypatch):
    monkeypatch.setattr(score, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(score, "PAUSE", 0)
    monkeypatch.setitem(score.FEATURES, "demo", score.FEATURES["action_checker"])
    monkeypatch.setitem(pipeline.FEATURES, "demo", pipeline.Feature("Judge.", lambda o, i: None))
    cases = [{"id": "1", "fix": "a"}, {"id": "2", "fix": "b"}]
    answers = [{"id": "1", "expected": "accept"}, {"id": "2", "expected": "reject"}]
    for name, rows in (("cases", cases), ("answers", answers)):
        (tmp_path / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))

    result = score.score("demo", tmp_path, lambda messages: '{"verdict": "accept"}')
    assert result == (1, 2, ["2"])
    # The second run uses saved replies only.
    assert score.score("demo", tmp_path, call=None) == result
    path = tmp_path / "SCORES.md"
    score.save("demo", *result, path=path)
    score.save("demo", *result, path=path)
    assert path.read_text().count("| demo |") == 1
