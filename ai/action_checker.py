from ai.pipeline import check_quotes, register

PROMPT = (
    "You check whether a submitted fix really completes an audit action. "
    "Accept only if the evidence proves the work is done. Plans, requests and "
    "claims without proof are rejected. Return JSON with verdict (accept or reject), "
    "reason (one sentence) and quotes (exact text copied from the evidence)."
)


def check_output(output, inputs):
    if set(output) != {"verdict", "reason", "quotes"}:
        raise ValueError("Reply must have verdict, reason and quotes")
    if output["verdict"] not in ("accept", "reject"):
        raise ValueError("Verdict must be accept or reject")
    if not isinstance(output["reason"], str) or not output["reason"].strip():
        raise ValueError("Reason is missing")
    if not isinstance(output["quotes"], list):
        raise ValueError("Quotes must be a list")
    if output["verdict"] == "accept" and not output["quotes"]:
        raise ValueError("Accept needs at least one quote")
    check_quotes(output["quotes"], inputs["evidence"])


register("action_checker", PROMPT, check_output)
