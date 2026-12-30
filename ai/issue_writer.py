"""Writes the first draft of an issue from a failed control test.

Input:  {"labels": {"control", "test", "sample", "issue"}, each with "one" and "many",
         "control", "round", "attributes": [text, ...], "conclusion",
         "samples": [{"reference", "result", "notes"}, ...], "severities": [lowest, ..., highest]}
Output: {"title", "condition", "criteria", "cause", "effect", "recommendation",
         "severity", "tested", "exceptions"}
"""

import json
import re
from decimal import Decimal

from accounts.services import visible
from ai.pipeline import register
from audits.models import Sample

PROMPT = (
    "You write the first draft of an audit issue from a failed control test. "
    "Return JSON with exactly these keys: title, condition, criteria, cause, effect, "
    "recommendation, severity, tested and exceptions. "
    "Use plain words, and one to three short sentences for each text. "
    "labels gives the project's own words for things: use them instead of control, test, "
    "sample and issue. "
    "title: the problem in at most ten words. "
    "condition: what was found, naming the references of the samples that failed. "
    "criteria: what should happen, based on the control and the attributes. "
    "cause: why it happened, only if the notes or the conclusion say so. Otherwise write that "
    "the cause is not confirmed yet and what to ask. "
    "effect: what this can lead to. Do not claim a loss that the test does not show. "
    "recommendation: a practical step that stops it from happening again. "
    "tested: a whole number, the samples whose result is not not_tested. "
    "exceptions: a whole number, the samples whose result is exception. "
    "When you give a count in a text, write it as exceptions of tested, in digits. "
    "Every other number, amount and date must be copied from the input. Never add amounts up, "
    "and never write a percentage, a new deadline or a numbered list. "
    "severity: copy one value from severities, which goes from the lowest level to the highest. "
    "The highest level is for a large loss or fraud that may already have happened. The level "
    "below it is for money that was lost, or an important control that does not work. The lowest "
    "level is for a small or late step with little effect. Use a level in between when the "
    "control failed sometimes and no loss is shown."
)
PARTS = ("title", "condition", "criteria", "cause", "effect", "recommendation")
NUMBER = re.compile(r"\b[A-Za-z]+-?\d+\b(?![.,]\d)|\d[\d,]*(?:\.\d+)?")
WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty"
).split()
COUNT = rf"(\d+|{'|'.join(WORDS)})"
OUT_OF = re.compile(
    rf"\b{COUNT} (?:out )?of (?:the )?{COUNT}\b((?: \w+)? samples\b)?", re.IGNORECASE
)


def inputs_for(user, test):
    """What the AI gets about a test, read from the saved records."""
    settings = test.project.settings
    samples = visible(user, Sample).filter(test=test).order_by("pk")
    return {
        "labels": {
            key: settings.labels[key].model_dump() for key in ("control", "test", "sample", "issue")
        },
        "control": test.control.title,
        "round": test.round,
        "attributes": test.attributes,
        "samples": [
            {"reference": s.reference, "result": s.result, "notes": s.notes} for s in samples
        ],
        "conclusion": test.conclusion,
        "severities": settings.severities,
    }


def count_samples(samples):
    """The code counts the samples. The AI must give the same numbers."""
    results = [sample["result"] for sample in samples]
    tested = len(results) - results.count("not_tested")
    return {"tested": tested, "exceptions": results.count("exception")}


def numbers(text):
    # Keep IDs like P100 and INV-00151 whole. Only amounts and counts lose their formatting.
    return {
        number if number[0].isalpha() else Decimal(number.replace(",", ""))
        for number in NUMBER.findall(text)
    }


def to_int(count):
    return int(count) if count.isdigit() else WORDS.index(count.lower())


def wrong_counts(text, samples):
    """Finds phrases like "3 of 5" or "three of the five samples" that are not true."""
    counts, everything = count_samples(samples), len(samples)
    tested, exceptions = counts["tested"], counts["exceptions"]
    right = {(exceptions, tested), (tested - exceptions, tested)}
    if tested != everything:
        right |= {(tested, everything), (everything - tested, everything)}
    wrong = []
    for match in OUT_OF.finditer(text):
        some, total, about_samples = match.groups()
        pair = (to_int(some), to_int(total))
        # "one of the two payments" is not about the samples, so it is left alone.
        in_digits = some.isdigit() and total.isdigit()
        if not (in_digits or about_samples or pair[1] in (tested, everything)):
            continue
        if pair not in right:
            wrong.append(match.group())
    return wrong


def check_output(output, inputs):
    if set(output) != {*PARTS, "severity", "tested", "exceptions"}:
        raise ValueError("Reply must have exactly the agreed parts")
    if output["severity"] not in inputs["severities"]:
        raise ValueError("Severity must be one of the project's levels")
    counts = count_samples(inputs["samples"])
    for name, count in counts.items():
        if output[name] != count:
            raise ValueError(f"Wrong count: {name} should be {count}")

    tested, exceptions, everything = *counts.values(), len(inputs["samples"])
    # JSON writes a line break as \n. Without this, the n would stick to an ID after it.
    known = numbers(json.dumps(inputs, ensure_ascii=False).replace("\\n", " "))
    known |= {Decimal(n) for n in (tested, exceptions, tested - exceptions)}
    known |= {Decimal(n) for n in (everything, everything - tested)}
    for part in PARTS:
        text = output[part]
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{part} is missing")
        if numbers(text) - known:
            raise ValueError(f"{part} has a number that is not in the test")
        if wrong := wrong_counts(text, inputs["samples"]):
            raise ValueError(f"{part} has a wrong count: {wrong[0]}")


register("issue_writer", PROMPT, check_output)
