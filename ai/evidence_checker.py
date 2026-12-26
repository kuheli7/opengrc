"""Evidence checker format. The prompt comes after the test cases are agreed.

Input:  {"attributes": [text, ...], "evidence": text}  (one sample)
Output: {"results": [{"attribute", "result", "quote", "reason"}, ...]}
result is "pass", "fail" (the evidence shows it was not met) or
"not_found" (the evidence does not say).
"""

from ai.pipeline import check_quotes

RESULTS = ("pass", "fail", "not_found")


def check_output(output, inputs):
    results = output.get("results")
    if set(output) != {"results"} or not isinstance(results, list):
        raise ValueError("Reply must be a list called results")
    if [r.get("attribute") for r in results if isinstance(r, dict)] != inputs["attributes"]:
        raise ValueError("Every attribute needs one result, in the same order")
    for row in results:
        if set(row) != {"attribute", "result", "quote", "reason"}:
            raise ValueError("Each result needs attribute, result, quote and reason")
        if row["result"] not in RESULTS:
            raise ValueError("Unknown result")
        if row["result"] == "not_found":
            if row["quote"] != "":
                raise ValueError("not_found cannot have a quote")
        else:
            check_quotes([row["quote"]], inputs["evidence"])
