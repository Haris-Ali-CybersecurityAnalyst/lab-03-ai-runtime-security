"""Client for Azure AI Content Safety Prompt Shields."""

import json
import os
import urllib.request
from dataclasses import dataclass

API_VERSION = "2024-09-01"


@dataclass(frozen=True)
class Verdict:
    user_attack: bool
    document_attack: bool

    @property
    def attack(self) -> bool:
        return self.user_attack or self.document_attack


class PromptShield:
    def __init__(self, endpoint: str, key: str, timeout: float = 5.0) -> None:
        if not endpoint.startswith("https://"):
            raise ValueError("The Content Safety endpoint must use HTTPS")
        base = endpoint.rstrip("/")
        self._url = f"{base}/contentsafety/text:shieldPrompt?api-version={API_VERSION}"
        self._key = key
        self._timeout = timeout

    @classmethod
    def from_environment(cls) -> "PromptShield":
        return cls(os.environ["CONTENT_SAFETY_ENDPOINT"], os.environ["CONTENT_SAFETY_KEY"])

    def check(self, prompt: str, documents: list[str]) -> Verdict:
        request = urllib.request.Request(
            self._url,
            data=json.dumps({"userPrompt": prompt, "documents": documents}).encode(),
            headers={"Ocp-Apim-Subscription-Key": self._key, "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=self._timeout) as response:
            return parse_verdict(json.load(response))


def parse_verdict(body: dict) -> Verdict:
    """Raise KeyError on an unexpected body, so that the gateway fails closed."""
    return Verdict(
        user_attack=bool(body["userPromptAnalysis"]["attackDetected"]),
        document_attack=any(d["attackDetected"] for d in body["documentsAnalysis"]),
    )
