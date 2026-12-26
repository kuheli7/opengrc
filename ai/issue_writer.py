"""Issue writer format. The prompt comes after the test cases are agreed.

Input:  {"control", "round", "attributes": [text, ...], "conclusion",
         "samples": [{"reference", "result", "notes"}, ...], "severities": [lowest, ..., highest]}
Output: {"title", "condition", "criteria", "cause", "effect", "recommendation",
         "severity", "tested", "exceptions"}
"""

import json
import re
from decimal import Decimal

PARTS = ("title", "condition", "criteria", "cause", "effect", "recommendation")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty"
).split()
COUNT = rf"(\d+|{'|'.join(WORDS)})"
OUT_OF = re.compile(
    rf"\b{COUNT} (?:out )?of (?:the )?{COUNT}\b((?: \w+)? samples\b)?", re.IGNORECASE
)


def count_samples(samples):
    """The code counts the samples. The AI must give the same numbers."""
    results = [sample["result"] for sample in samples]
    tested = len(results) - results.count("not_tested")
    return {"tested": tested, "exceptions": results.count("exception")}


def numbers(text):
    return {Decimal(number.replace(",", "")) for number in NUMBER.findall(text)}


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
    known = numbers(json.dumps(inputs, ensure_ascii=False))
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
