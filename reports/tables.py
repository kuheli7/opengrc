"""The content of the exports, using the project type's labels and custom fields.

Everything is read through the service layer, so an export never holds more than the user may see.
"""

from typing import NamedTuple

from accounts.services import visible
from audits.models import Control, ControlTest, Risk, Sample
from issues.models import Action, Issue

LETTERS = {ControlTest: "T", Issue: "I", Action: "A"}


def ref(record):
    """A short name such as I12, so the summary can point to a record. It never changes."""
    return f"{LETTERS[type(record)]}{record.pk}"


class Table(NamedTuple):
    title: str
    headings: list[str]
    rows: list[list]


def all_tables(user, project):
    settings = project.settings
    label = {key: value.one for key, value in settings.labels.items()}
    many = {key: value.many for key, value in settings.labels.items()}

    def records(model, *related):
        rows = visible(user, model).filter(**{model.PROJECT_PATH: project.pk})
        return rows.select_related(*related)

    def fields(kind):
        return [field for field in settings.custom_fields if field.applies_to == kind]

    def custom(kind, record):
        return [record.custom.get(field.key) if record else None for field in fields(kind)]

    def matrix_row(risk, control):
        return [
            risk.objective.title if risk else None,
            risk.title if risk else f"No {label['risk'].lower()}",
            risk.rating if risk else None,
            *custom("risk", risk),
            control.title if control else f"No {label['control'].lower()}",
            control.description if control else None,
            person(control.owner) if control else None,
            *custom("control", control),
        ]

    # One row for each risk and control pair. Gaps are shown, not hidden.
    matrix = []
    for risk in records(Risk, "objective").prefetch_related("controls__owner"):
        matrix += [matrix_row(risk, control) for control in risk.controls.all() or [None]]
    matrix += [matrix_row(None, c) for c in records(Control, "owner").filter(risks=None)]

    test_ref = label["test"] + " ref"
    headings = {
        "project": [label["project"], "Description", label["project"] + " type", "Status", "Dates"],
        "risk": [label["objective"], label["risk"], "Rating"],
        "control": [label["control"], "Description", "Owner"],
        "issue": [
            "Ref",
            label["issue"],
            "Severity",
            "Status",
            "Condition",
            "Criteria",
            "Cause",
            "Effect",
            "Recommendation",
            test_ref,
        ],
    }
    for field in settings.custom_fields:
        kind = field.applies_to
        names = headings[kind]
        if kind in ("risk", "control"):
            # Risks and controls share one sheet.
            names = headings["risk"] + headings["control"]
        name = field.label
        if name in names:
            name += " (custom)"
        headings[kind].append(name)

    dates = " to ".join(str(d) for d in (project.start_date, project.end_date) if d)
    return {
        "project": Table(
            label["project"],
            headings["project"],
            [
                [
                    project.name,
                    project.description,
                    project.type_name,
                    project.get_status_display(),
                    dates,
                    *custom("project", project),
                ]
            ],
        ),
        "matrix": Table(
            f"{label['risk']} and {label['control'].lower()} matrix",
            headings["risk"] + headings["control"],
            matrix,
        ),
        "tests": Table(
            many["test"],
            [
                "Ref",
                label["control"],
                "Round",
                "Tester",
                "Result",
                "Conclusion",
                f"Why no {label['issue'].lower()}",
                "Sign-off",
            ],
            [
                [
                    ref(t),
                    t.control.title,
                    t.round,
                    person(t.tester),
                    t.get_result_display(),
                    t.conclusion,
                    t.no_issue_reason,
                    signed(t),
                ]
                for t in records(ControlTest, "control", "tester").prefetch_related(
                    "sign_offs__signed_by"
                )
            ],
        ),
        "samples": Table(
            many["sample"],
            [
                label["control"],
                "Round",
                label["sample"],
                "Description",
                "Result",
                "Notes",
                test_ref,
            ],
            [
                [
                    s.test.control.title,
                    s.test.round,
                    s.reference,
                    s.description,
                    s.get_result_display(),
                    s.notes,
                    ref(s.test),
                ]
                for s in records(Sample, "test__control")
            ],
        ),
        "issues": Table(
            many["issue"],
            headings["issue"],
            [
                [
                    ref(i),
                    i.title,
                    i.severity,
                    i.get_status_display(),
                    i.condition,
                    i.criteria,
                    i.cause,
                    i.effect,
                    i.recommendation,
                    ref(i.test) if i.test_id else None,
                    *custom("issue", i),
                ]
                for i in _worst_first(records(Issue, "test"), settings.severities)
            ],
        ),
        "actions": Table(
            many["action"],
            ["Ref", label["issue"], label["action"], "Owner", "Due", "Status"],
            [
                [
                    ref(a),
                    a.issue.title,
                    a.title,
                    person(a.owner),
                    a.due_date,
                    a.get_status_display(),
                ]
                for a in records(Action, "issue", "owner")
            ],
        ),
    }


def _worst_first(issues, severities):
    order = {name: place for place, name in enumerate(severities)}
    return sorted(issues, key=lambda issue: -order.get(issue.severity, -1))


def signed(test):
    for sign_off in test.sign_offs.all():
        if sign_off.invalidated_at is None:
            override = " (Admin override)" if sign_off.admin_override else ""
            return f"{person(sign_off.signed_by)}, {sign_off.signed_at:%Y-%m-%d}{override}"
    return "Not signed off"


def person(user):
    return (user.get_full_name() or user.username) if user else None
