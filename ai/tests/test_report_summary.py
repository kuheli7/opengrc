import json
from pathlib import Path

import pytest

from ai.pipeline import build_messages
from ai.report_summary import NUMBER, PARTS, check_output, count_facts, fill, most_serious

FOLDER = Path(__file__).parent / "report_summary"


def action(reference, issue, due, status):
    return {"reference": reference, "issue": issue, "title": "x", "due": due, "status": status}


INPUTS = {
    "project": "Payables 2026",
    "objectives": ["Invoices are paid once"],
    "today": "2026-10-01",
    "severities": ["Low", "High"],
    "tests": [
        {"reference": "T1", "control": "Match", "round": "Initial", "result": "failed"},
        {"reference": "T2", "control": "Approve", "round": "Initial", "result": "passed"},
        {"reference": "T3", "control": "Review", "round": "Initial", "result": "not_concluded"},
    ],
    "issues": [
        {"reference": "I1", "title": "a", "severity": "High", "status": "open", "effect": ""},
        {"reference": "I2", "title": "b", "severity": "Low", "status": "open", "effect": ""},
        {"reference": "I3", "title": "c", "severity": "High", "status": "closed", "effect": ""},
    ],
    "actions": [
        action("A1", "I1", "2026-09-30", "open"),
        action("A2", "I2", "2026-10-01", "open"),
        action("A3", "I2", "2026-09-01", "submitted"),
    ],
}


def reply(**changes):
    good = {
        "overview": "In Payables 2026, {tests_failed} of {tests_finished} finished tests failed.",
        "main_issues": "The most serious open issue is that invoices were paid twice [I1].",
        "next_steps": "{actions_late} action is late [A1].",
    }
    return good | changes


def read(name):
    return [json.loads(line) for line in (FOLDER / name).read_text().splitlines()]


def test_the_code_counts_the_facts():
    assert count_facts(INPUTS) == {
        "tests_finished": 2,
        "tests_passed": 1,
        "tests_failed": 1,
        "tests_not_finished": 1,
        "issues": 3,
        "issues_open": 2,
        "issues_closed": 1,
        "actions": 3,
        "actions_open": 2,
        "actions_late": 1,
        "actions_waiting_for_review": 1,
        "actions_done": 0,
        "severity_Low": 1,
        "severity_Low_open": 1,
        "severity_High": 2,
        "severity_High_open": 1,
    }


def test_good_reply_passes_and_gets_the_real_numbers():
    check_output(reply(), INPUTS)
    text = fill(reply()["overview"], count_facts(INPUTS))
    assert text == "In Payables 2026, 1 of 2 finished tests failed."


@pytest.mark.parametrize(
    "text",
    ["See [I1, I2].", "No one checked the invoices [I1].", "[I1] has no action and needs one."],
)
def test_other_good_replies_pass(text):
    check_output(reply(main_issues=text), INPUTS)


@pytest.mark.parametrize(
    "bad",
    [
        {"overview": "1 test failed."},
        {"overview": "Two tests failed."},
        {"overview": "{tests_broken} tests failed."},
        {"overview": "{tests_failed tests failed."},
        {"next_steps": "Finish [A9]."},
        {"next_steps": "Finish A9."},
        {"next_steps": "[I2] needs one action."},
        {"overview": "All tests but one passed."},
        {"next_steps": "Finish [A1."},
        {"next_steps": " "},
        {"next_steps": ["Finish it"]},
        {"main_issues": "There are no serious issues."},
        {"main_issues": "The worst one is small [I2]."},
        {"extra": "x"},
    ],
)
def test_bad_replies_fail(bad):
    with pytest.raises(ValueError):
        check_output(reply(**bad), INPUTS)


@pytest.mark.parametrize(
    "bad",
    [
        {"overview": "{tests_passed} tests failed."},
        {"overview": "{tests_failed} tests passed."},
        {"overview": "{tests_passed} control test FAILED."},
        {"overview": "{tests_failed} passed."},
        {"main_issues": "{issues_closed} issues are open [I1]."},
        {"main_issues": "{issues_open} closed issues [I1]."},
        {"next_steps": "{actions_done} actions are late."},
        {"main_issues": "{issues_closed} issues remain open [I1]."},
        {"overview": "{tests_failed} tests have passed."},
        {"next_steps": "{actions_late} action is done."},
    ],
)
def test_a_count_cannot_say_the_opposite(bad):
    with pytest.raises(ValueError):
        check_output(reply(**bad), INPUTS)


def test_a_count_with_the_project_label_cannot_say_the_opposite():
    inputs = INPUTS | {"labels": {"issue": {"one": "Finding", "many": "Findings"}}}
    with pytest.raises(ValueError):
        check_output(reply(main_issues="{issues_closed} Findings are open [I1]."), inputs)


def test_each_count_goes_with_its_own_word():
    output = reply(
        overview="{tests_passed} tests passed and {tests_failed} failed.",
        main_issues="{issues_open} issues are open [I1] and {issues_closed} is closed.",
        next_steps="{actions_late} action is late and needs to be done [A1].",
    )
    check_output(output, INPUTS)


def test_an_open_issue_can_have_closed_actions():
    check_output(reply(main_issues="{issues_open} issues have closed actions [I1]."), INPUTS)


def test_the_code_adds_missing_brackets():
    title = "Form A1 is not used"
    inputs = INPUTS | {"issues": [INPUTS["issues"][0] | {"title": title}, *INPUTS["issues"][1:]]}
    output = reply(main_issues=f"I1 is open: {title}.", next_steps="Finish A2, then [A1, A3].")
    check_output(output, inputs)
    assert output["main_issues"] == f"[I1] is open: {title}."
    assert output["next_steps"] == "Finish [A2], then [A1, A3]."


def test_a_project_without_records():
    output = {part: "It is too early to be sure." for part in PARTS}
    check_output(output, INPUTS | {"tests": [], "issues": [], "actions": []})
    assert output["overview"] == "It is too early to be sure."


def test_a_copied_title_may_have_a_number():
    issue = INPUTS["issues"][0] | {"title": "12 people share a password"}
    inputs = INPUTS | {"issues": [issue]}
    check_output(reply(main_issues="In short, 12 People share a password [I1]."), inputs)
    with pytest.raises(ValueError):
        check_output(reply(main_issues="13 people share a password [I1]."), inputs)


def test_the_prompt_names_every_part():
    system, _ = build_messages("report_summary", INPUTS)
    for part in PARTS:
        assert f"{part}: " in system["content"]


def test_answers_match_the_cases():
    for case, answer in zip(read("cases.jsonl"), read("answers.jsonl"), strict=True):
        assert case["id"] == answer["id"]
        assert case["facts"] == count_facts(case)
        assert set(answer["must_cite"]) == most_serious(case)
        assert set(case["labels"]) == {"objective", "control", "test", "issue", "action"}
        assert answer["message"] and not NUMBER.search(answer["message"])
        assert {issue["severity"] for issue in case["issues"]} <= set(case["severities"])
        assert {a["issue"] for a in case["actions"]} <= {i["reference"] for i in case["issues"]}
