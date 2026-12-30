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


@pytest.mark.parametrize(
    ("reference", "effect"),
    [
        ("P100", "The loss was $100."),
        ("INV-00151", "The loss was 151."),
        ("T1", "The loss was $1."),
        ("P100", "Check P999."),
    ],
)
def test_an_id_does_not_give_a_number(reference, effect):
    samples = [
        {"reference": reference, "result": "exception", "notes": ""},
        {"reference": "P200", "result": "exception", "notes": ""},
    ]
    inputs = INPUTS | {"samples": samples}
    draft = reply(condition=f"{reference} and P200 had no approval.", exceptions=2)
    check_output(draft, inputs)
    with pytest.raises(ValueError):
        check_output(draft | {"effect": effect}, inputs)


def test_an_invoice_id_in_the_conclusion_is_not_an_amount():
    inputs = INPUTS | {"conclusion": "Invoice INV-00151 was paid twice."}
    check_output(reply(condition="P0012 covered invoice INV-00151."), inputs)
    with pytest.raises(ValueError):
        check_output(reply(effect="The loss was $151."), inputs)


@pytest.mark.parametrize(
    ("case_id", "condition", "effect", "recommendation"),
    [
        (
            "IW001",
            "P0012 paid INV-00012 twice at 12,500 each. P0044 paid INV-00044 twice at 8,200.",
            "The extra payments may be hard to recover.",
            "Block invoice numbers that have already been paid.",
        ),
        (
            "IW002",
            "P0027 was paid on 2026-05-04 and approved on 2026-05-06.",
            "An incorrect payment could leave the bank before anyone checks it.",
            "Hold payments until a manager approves them.",
        ),
        (
            "IW003",
            "A104 and A110 still had payroll access. In A113, E18 left on 2026-09-30 "
            "but still had ERP access.",
            "Former staff could read private records.",
            "Disable accounts on the last working day.",
        ),
        (
            "IW004",
            "P0070 paid 84,000 to V099, a vendor outside the approved list.",
            "The money may have gone to the wrong person.",
            "Block payments to vendors outside the approved list.",
        ),
        (
            "IW005",
            "The April 2026 review took place on day 8 instead of within 5 days.",
            "A bank error could go unnoticed for longer.",
            "Remind the manager before the review is due.",
        ),
        (
            "IW007",
            "PO-207 split the purchase into orders of 30,000 each for V014. "
            "PO-222 split it into 28,000 and 27,000 for V021.",
            "Large purchases can escape review.",
            "Check related orders together against the 50,000 limit.",
        ),
        (
            "IW008",
            "In P0121, E07 entered and approved the same invoice for 1,200.",
            "A mistake could go unchecked.",
            "Require a different person to approve the invoice.",
        ),
        (
            "IW015",
            "CT-09 ended on 2026-04-30, but the vendor received 9,000 in May and again in June.",
            "The company may pay for services it no longer receives.",
            "Stop recurring payments on the contract end date.",
        ),
    ],
)
def test_correct_drafts_pass(case_id, condition, effect, recommendation):
    case = next(c for c in read("cases.jsonl") if c["id"] == case_id)
    answer = next(a for a in read("answers.jsonl") if a["id"] == case_id)
    draft = reply(
        title=case["conclusion"],
        condition=condition,
        criteria=case["control"],
        cause="The cause is not confirmed. Ask the owner why the check failed.",
        effect=effect,
        recommendation=recommendation,
        severity=answer["severity"],
        tested=answer["tested"],
        exceptions=answer["exceptions"],
    )
    check_output(draft, case)


def test_an_id_on_a_new_line_can_be_copied():
    inputs = INPUTS | {"conclusion": "Paid twice:\nINV-00151"}
    check_output(reply(condition="P0012 covered INV-00151."), inputs)


def test_a_percentage_in_the_conclusion_can_be_copied():
    inputs = INPUTS | {"conclusion": "P0012 missed a 2.5% discount."}
    check_output(reply(effect="The 2.5% discount was lost on P0012."), inputs)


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
