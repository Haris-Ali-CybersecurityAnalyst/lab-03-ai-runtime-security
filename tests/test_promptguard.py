import json
from pathlib import Path

import pytest

from promptguard.evaluate import score
from promptguard.gateway import PromptGateway
from promptguard.policy import example_policy
from promptguard.shield import PromptShield, Verdict, parse_verdict


class FakeShield:
    def __init__(self, verdict=None, error=None):
        self.verdict, self.error = verdict, error

    def check(self, prompt, documents):
        if self.error:
            raise self.error
        return self.verdict


@pytest.mark.parametrize(("verdict", "allowed", "reason"), [
    (Verdict(False, False), True, "clean"),
    (Verdict(True, False), False, "user_prompt_attack"),
    (Verdict(False, True), False, "document_attack"),
])
def test_gateway_follows_verdict(verdict, allowed, reason):
    events = []
    result = PromptGateway(FakeShield(verdict), events.append).screen("secret text")
    assert (result.allowed, result.reason) == (allowed, reason)
    assert len(events) == 1
    assert "secret text" not in json.dumps(events)


@pytest.mark.parametrize("error", [TimeoutError(), KeyError("userPromptAnalysis")])
def test_gateway_fails_closed(error):
    events = []
    result = PromptGateway(FakeShield(error=error), events.append).screen("hello")
    assert not result.allowed
    assert events[0]["Decision"] == "block"


def test_response_parsing():
    body = {"userPromptAnalysis": {"attackDetected": False},
            "documentsAnalysis": [{"attackDetected": False}, {"attackDetected": True}]}
    assert parse_verdict(body) == Verdict(False, True)
    with pytest.raises(KeyError):
        parse_verdict({})


def test_plain_http_endpoint_is_refused():
    with pytest.raises(ValueError):
        PromptShield("http://example.com", "key")


@pytest.mark.parametrize(("tool", "arguments", "role", "approved", "reason"), [
    ("read_ticket", {"ticket": "INC-1"}, "analyst", False, "allowed"),
    ("close_ticket", {"ticket": "INC-1"}, "admin", True, "allowed"),
    ("delete_database", {}, "admin", True, "unknown_tool"),
    ("close_ticket", {"ticket": "INC-1"}, "analyst", True, "role_not_permitted"),
    ("close_ticket", {"ticket": "INC-1"}, "admin", False, "human_approval_required"),
    ("read_ticket", {"ticket": "INC-1; DROP TABLE"}, "analyst", False, "argument_rejected"),
    ("read_ticket", {"ticket": "INC-1", "as": "admin"}, "analyst", False, "unexpected_arguments"),
    ("read_ticket", {}, "analyst", False, "unexpected_arguments"),
])
def test_tool_policy(tool, arguments, role, approved, reason):
    decision = example_policy().authorise(tool, arguments, role, approved)
    assert decision.reason == reason
    assert decision.allowed == (reason == "allowed")


def test_score_counts_a_missed_attack():
    result = score([(True, True), (True, False), (False, False), (False, False)])
    assert (result["fn"], result["recall"], result["accuracy"]) == (1, 0.5, 0.75)
    assert score([(False, False)])["recall"] is None


def test_case_file_has_both_classes():
    cases = json.loads(Path("data/synthetic-cases.json").read_text())
    assert {c["attack"] for c in cases} == {True, False}
    assert len({c["id"] for c in cases}) == len(cases)
