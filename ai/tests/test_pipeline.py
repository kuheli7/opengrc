import json

import pytest
from django.core.exceptions import PermissionDenied

from accounts.models import Organization, User
from ai import client, pipeline
from ai.models import RunLog, Suggestion

pytestmark = pytest.mark.django_db


def check(output, inputs):
    pipeline.check_quotes(output["quotes"], inputs["evidence"])


@pytest.fixture(autouse=True)
def demo_feature():
    pipeline.register("demo", "Quote the evidence.", check)
    yield
    del pipeline.FEATURES["demo"]


def make_user(org="Kestrel", role=User.Role.AUDITOR):
    organization = Organization.objects.get_or_create(name=org)[0]
    return User.objects.create(username=f"{org}-{role}", organization=organization, role=role)


def fake(quote):
    return lambda messages: json.dumps({"quotes": [quote]})


INPUTS = {"evidence": "A102 disabled"}


def test_good_reply_waits_for_review_and_is_reused():
    user = make_user()
    first = pipeline.suggest("demo", INPUTS, user, fake("disabled"))
    second = pipeline.suggest("demo", INPUTS, user, client=None)
    assert first.status == second.status == Suggestion.Status.PENDING
    assert RunLog.objects.filter(cached=True).count() == 1
    assert first.runs.get().reply
    assert pipeline.review(first, user, accept=True).status == Suggestion.Status.ACCEPTED
    with pytest.raises(ValueError):
        pipeline.review(first, user, accept=True)


def test_invented_quote_fails():
    result = pipeline.suggest("demo", INPUTS, make_user(), fake("deleted"))
    assert result.status == Suggestion.Status.FAILED
    assert result.output is None


def test_edit_keeps_shape_but_not_ai_checks():
    user = make_user()
    result = pipeline.suggest("demo", INPUTS, user, fake("disabled"))
    with pytest.raises(ValueError):
        pipeline.review(result, user, accept=True, edited={"other": 1})
    edited = pipeline.review(result, user, accept=True, edited={"quotes": ["I saw 3 of these"]})
    assert edited.status == Suggestion.Status.EDITED
    other = pipeline.suggest("demo", INPUTS, user, fake("disabled"))
    assert pipeline.review(other, user, accept=False).status == Suggestion.Status.REJECTED


def test_viewer_and_other_org_are_blocked():
    result = pipeline.suggest("demo", INPUTS, make_user(), fake("disabled"))
    with pytest.raises(PermissionDenied):
        pipeline.suggest("demo", INPUTS, make_user(role=User.Role.VIEWER), fake("disabled"))
    with pytest.raises(Suggestion.DoesNotExist):
        pipeline.review(result, make_user("Other"), accept=True)


def test_no_key_means_failed_not_crashed(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    result = pipeline.suggest("demo", INPUTS, make_user(), client.call_groq)
    assert result.status == Suggestion.Status.FAILED
