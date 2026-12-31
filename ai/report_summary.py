"""Writes the first draft of the summary at the top of the audit report.

Input:  {"labels": {"objective", "control", "test", "issue", "action"}, each with "one" and "many",
         "project", "objectives": [text, ...], "today", "severities": [lowest, ..., highest],
         "tests":   [{"reference", "control", "round", "result"}, ...],
         "issues":  [{"reference", "title", "severity", "status", "effect"}, ...],
         "actions": [{"reference", "issue", "title", "due", "status"}, ...],
         "facts":   the counts from count_facts()}
Output: {"overview", "main_issues", "next_steps"}

The AI never writes a number. It writes {tests_failed}, and fill() puts in the real count.
It points to a record with its reference, such as [I1].
"""

import re

from django.utils import timezone

from accounts.services import visible
from ai.issue_writer import WORDS
from ai.pipeline import register
from audits.models import ControlTest, Objective
from issues.models import Action, Issue
from reports.tables import ref

PROMPT = (
    "You write the summary at the top of an audit report, for a manager who reads nothing else. "
    "Return JSON with exactly three keys: overview, main_issues and next_steps. Each is a text "
    "of one to four short sentences in plain words. "
    "labels gives the project's own words for things: use them instead of objective, control, "
    "test, issue and action. "
    "Never write a number yourself, in digits or in words. This includes one, zero and dates. "
    "Write a, no or several instead. To give a count, write the name of a fact in curly "
    "brackets, such as {tests_failed}, and the code puts the number in. Use only names that are "
    "in facts. Read the value of the fact to choose between singular and plural, and leave out "
    "facts that are 0. Put counts in a natural sentence, such as: {tests_failed} of "
    "{tests_finished} finished tests failed. "
    "Facts about tests count the tests of all rounds, not the controls. "
    "A fact that ends in _open counts only what is still open: use it for the situation today. "
    "To point to a record, write its reference in square brackets, such as [T3]. Use only "
    "references that are in tests, issues or actions. A reference always has its brackets, also "
    "in the middle of a sentence: write [T3], never T3. "
    "overview: start with the main message, which is how well the controls work. If tests are "
    "not finished, say that it is too early to be sure. "
    "main_issues: what the most serious open issues are and why they matter. Name the reference "
    "of every open issue at the highest severity that still has an open issue. severities goes "
    "from the lowest level to the highest. Never describe a closed issue as open. If no issue "
    "is open, say so. "
    "next_steps: what still has to be done, with the references of the actions. An action is "
    "late if its status is open and due is before today. Say so when an open issue has no action."
)
PARTS = ("overview", "main_issues", "next_steps")
PLACEHOLDER = re.compile(r"\{([^{}]*)\}")
REFERENCE = re.compile(r"\[([^\[\]]*)\]")
OPPOSITE = {
    "tests_passed": "failed",
    "tests_failed": "passed",
    "issues_open": "closed",
    "issues_closed": "open",
    "actions_done": "late",
    "actions_late": "done",
}
# "No one" is not a number.
NUMBER = re.compile(rf"\d+|(?<!\bno )\b(?:{'|'.join(WORDS)})\b", re.IGNORECASE)
# Also not a number: "one" at the end of "Issue [I1] has no action and needs one."
PRONOUN = re.compile(r"\bneeds? one(?=\s*(?:[.,;]|$))", re.IGNORECASE)


def inputs_for(user, project):
    """What the AI gets about a project, read from the saved records."""

    def records(model, *related):
        rows = visible(user, model).filter(**{model.PROJECT_PATH: project.pk})
        return rows.select_related(*related).order_by("pk")

    settings = project.settings
    inputs = {
        "labels": {
            key: settings.labels[key].model_dump()
            for key in ("objective", "control", "test", "issue", "action")
        },
        "project": project.name,
        "objectives": [objective.title for objective in records(Objective)],
        "today": timezone.localdate().isoformat(),
        "severities": settings.severities,
        "tests": [
            {"reference": ref(t), "control": t.control.title, "round": t.round, "result": t.result}
            for t in records(ControlTest, "control")
        ],
        "issues": [
            {
                "reference": ref(issue),
                "title": issue.title,
                "severity": issue.severity,
                "status": issue.status,
                "effect": issue.effect,
            }
            for issue in records(Issue)
        ],
        "actions": [
            {
                "reference": ref(action),
                "issue": ref(action.issue),
                "title": action.title,
                "due": action.due_date.isoformat(),
                "status": action.status,
            }
            for action in records(Action, "issue")
        ],
    }
    return {**inputs, "facts": count_facts(inputs)}


def count_facts(inputs):
    """Every number the summary may use. The code counts them, not the AI."""

    def count(name, key, value):
        return sum(record[key] == value for record in inputs[name])

    passed, failed = count("tests", "result", "passed"), count("tests", "result", "failed")
    late = [a for a in inputs["actions"] if a["status"] == "open" and a["due"] < inputs["today"]]
    facts = {
        "tests_finished": passed + failed,
        "tests_passed": passed,
        "tests_failed": failed,
        "tests_not_finished": count("tests", "result", "not_concluded"),
        "issues": len(inputs["issues"]),
        "issues_open": count("issues", "status", "open"),
        "issues_closed": count("issues", "status", "closed"),
        "actions": len(inputs["actions"]),
        "actions_open": count("actions", "status", "open"),
        "actions_late": len(late),
        "actions_waiting_for_review": count("actions", "status", "submitted"),
        "actions_done": count("actions", "status", "done"),
    }
    # The levels come from the project, so they can have any name.
    for level in inputs["severities"]:
        statuses = [i["status"] for i in inputs["issues"] if i["severity"] == level]
        facts[f"severity_{level}"] = len(statuses)
        facts[f"severity_{level}_open"] = statuses.count("open")
    return facts


def references(text):
    return {name.strip() for group in REFERENCE.findall(text) for name in group.split(",")}


def known_references(inputs):
    records = (*inputs["tests"], *inputs["issues"], *inputs["actions"])
    return {record["reference"] for record in records}


def names_in(inputs):
    """The names the AI may copy, the longest first."""
    names = [inputs["project"], *(test["control"] for test in inputs["tests"])]
    names += [record["title"] for record in (*inputs["issues"], *inputs["actions"])]
    return sorted(filter(None, names), key=len, reverse=True)


def without_names(text, inputs):
    """A copied name may have a number in it, such as "Payables 2026"."""
    for name in names_in(inputs):
        text = re.sub(re.escape(name), "", text, flags=re.IGNORECASE)
    return text


def add_brackets(text, inputs):
    """The AI sometimes writes I1 instead of [I1]. If that record exists, add the brackets."""
    known = known_references(inputs)
    if not known:
        return text
    names = "|".join(map(re.escape, names_in(inputs))) or "(?!)"
    leave = rf"\[[^\[\]]*\]|\{{[^{{}}]*\}}|(?i:{names})"
    pattern = rf"({leave})|\b({'|'.join(map(re.escape, known))})\b"
    return re.sub(pattern, lambda match: match.group(1) or f"[{match.group(2)}]", text)


def most_serious(inputs):
    """The open issues at the highest level. A summary may not leave these out."""
    still_open = [issue for issue in inputs["issues"] if issue["status"] == "open"]
    for level in reversed(inputs["severities"]):
        if found := {i["reference"] for i in still_open if i["severity"] == level}:
            return found
    return set()


def check_output(output, inputs):
    if set(output) != set(PARTS):
        raise ValueError("Reply must have overview, main_issues and next_steps")
    facts = count_facts(inputs)
    known = known_references(inputs)
    for part in PARTS:
        text = output[part]
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{part} is missing")
        text = output[part] = add_brackets(text, inputs)
        if unknown := set(PLACEHOLDER.findall(text)) - set(facts):
            raise ValueError(f"{part} uses a fact that does not exist: {min(unknown)}")
        for match in PLACEHOLDER.finditer(text):
            fact = match.group(1)
            if fact not in OPPOSITE:
                continue
            name = fact.split("_")[0].removesuffix("s")
            labels = inputs.get("labels", {}).get(name, {})
            names = [name + "s?", *map(re.escape, labels.values())]
            # Tests can "have passed", but open issues can "have closed actions".
            verb = "is|are|remains?"
            if name == "test":
                names.append(r"control\s+tests?")
                verb = "has|have"
            noun = rf"(?:(?:{'|'.join(names)})\s+)?"
            pattern = rf"\s+{noun}(?:(?:{verb})\s+)?{OPPOSITE[fact]}\b"
            if re.match(pattern, text[match.end() :], re.IGNORECASE):
                raise ValueError(f"{part} uses {fact} for {OPPOSITE[fact]}")
        if unknown := references(text) - known:
            raise ValueError(f"{part} has a wrong reference: {min(unknown)}")
        rest = REFERENCE.sub("", PLACEHOLDER.sub("", without_names(text, inputs)))
        if re.search(r"[{}\[\]]", rest):
            raise ValueError(f"{part} has a bracket that is not closed")
        if number := NUMBER.search(PRONOUN.sub("", rest)):
            raise ValueError(f"{part} has a number the AI wrote itself: {number.group()}")
    if missing := most_serious(inputs) - references(output["main_issues"]):
        raise ValueError(f"main_issues leaves out a serious open issue: {min(missing)}")


def fill(text, facts):
    """Puts the real counts into a checked text."""
    return PLACEHOLDER.sub(lambda match: str(facts[match.group(1)]), text)


register("report_summary", PROMPT, check_output)
