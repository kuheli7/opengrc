from ai.pipeline import check_quotes, register

PROMPT = (
    "You check whether a submitted fix really completes an audit action. "
    "Accept only if the evidence proves the agreed action is done. Plans, requests "
    "and claims without proof are rejected. A system test, system record or bank "
    "record showing the result counts as proof. Making one exception allowed does "
    "not put a control in place. "
    "Return JSON with exactly three keys: verdict, reason and quotes. "
    'verdict is "accept" or "reject". reason is one sentence. '
    "quotes is always a JSON list of strings, even when there is only one. "
    "Copy each quote character for character from the evidence field only, never "
    "from the issue, action or submitted_fix."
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
