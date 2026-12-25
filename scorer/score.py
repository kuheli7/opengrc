"""Score an AI feature on its test cases: python -m scorer.score action_checker"""

import hashlib
import importlib
import json
import os
import sys
import time
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "opengrc.settings")
django.setup()

from ai import client, pipeline  # noqa: E402

# feature: (pass mark in percent, is this output right for this answer?)
FEATURES = {
    "action_checker": (85, lambda output, answer: output["verdict"] == answer["expected"]),
}
CACHE = Path("scorer/cache")
# Seconds between real calls, to stay under 10 requests a minute.
PAUSE = 7


def read_jsonl(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def ask(messages, call):
    """Return the saved reply if there is one, so a rerun costs nothing."""
    digest = hashlib.sha256(json.dumps([client.MODEL, messages]).encode()).hexdigest()
    saved = CACHE / f"{digest}.txt"
    if saved.exists():
        return saved.read_text(encoding="utf-8")
    reply = call(messages)
    CACHE.mkdir(parents=True, exist_ok=True)
    saved.write_text(reply, encoding="utf-8")
    time.sleep(PAUSE)
    return reply


def score(name, folder, call=client.call_groq):
    """Return (number right, total, ids that were wrong)."""
    _, is_right = FEATURES[name]
    answers = {a["id"]: a for a in read_jsonl(Path(folder) / "answers.jsonl")}
    cases = read_jsonl(Path(folder) / "cases.jsonl")
    wrong = []
    for case in cases:
        case_id = case.pop("id")
        reply = ask(pipeline.build_messages(name, case), call)
        try:
            output = json.loads(reply)
            pipeline.FEATURES[name].check(output, case)
            right = is_right(output, answers[case_id])
        except (ValueError, KeyError, TypeError):
            right = False
        if not right:
            wrong.append(case_id)
    return len(cases) - len(wrong), len(cases), wrong


def save(name, right, total, wrong, path="ai/SCORES.md"):
    mark = FEATURES[name][0]
    percent = 100 * right / total
    result = "PASS" if percent >= mark else "FAIL"
    missed = ", ".join(wrong) or "none"
    row = f"| {name} | {right}/{total} ({percent:.0f}%) | {mark}% | {result} | {missed} |"
    path = Path(path)
    head = ["# AI scores", "", "| Feature | Score | Pass mark | Result | Wrong |", "|-|-|-|-|-|"]
    old = path.read_text(encoding="utf-8").splitlines()[4:] if path.exists() else []
    rows = [line for line in old if not line.startswith(f"| {name} |")]
    path.write_text("\n".join(head + rows + [row]) + "\n", encoding="utf-8")
    return row


def main():
    name = sys.argv[1]
    importlib.import_module(f"ai.{name}")
    try:
        result = score(name, f"ai/tests/{name}")
    except Exception as exc:  # for example a rate limit
        sys.exit(f"Stopped: {exc}. Run it again later; finished cases are saved.")
    print(save(name, *result))


if __name__ == "__main__":
    main()
