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
OUT_OF = re.compile(r"(\d+) (?:out )?of (?:the )?(\d+)")


def count_samples(samples):
    """The code counts the samples. The AI must give the same numbers."""
    results = [sample["result"] for sample in samples]
    tested = len(results) - results.count("not_tested")
    return {"tested": tested, "exceptions": results.count("exception")}


def numbers(text):
    return {Decimal(number.replace(",", "")) for number in NUMBER.findall(text)}


def check_output(output, inputs):
    if set(output) != {*PARTS, "severity", "tested", "exceptions"}:
        raise ValueError("Reply must have exactly the agreed parts")
    if output["severity"] not in inputs["severities"]:
        raise ValueError("Severity must be one of the project's levels")
    counts = count_samples(inputs["samples"])
    for name, count in counts.items():
        if output[name] != count:
            raise ValueError(f"Wrong count: {name} should be {count}")

    tested, exceptions = counts["tested"], counts["exceptions"]
    known = numbers(json.dumps(inputs)) | {Decimal(tested), Decimal(exceptions)}
    for part in PARTS:
        text = output[part]
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{part} is missing")
        if numbers(text) - known:
            raise ValueError(f"{part} has a number that is not in the test")
        for some, total in OUT_OF.findall(text):
            if int(total) != tested or int(some) not in (exceptions, tested - exceptions):
                raise ValueError(f"{part} has a wrong count: {some} of {total}")
