"""Screen prompts and emit one audit event for every decision."""

import hashlib
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol

from .shield import Verdict


class Shield(Protocol):
    def check(self, prompt: str, documents: list[str]) -> Verdict: ...


@dataclass(frozen=True)
class GatewayResult:
    allowed: bool
    reason: str
    event_id: str


class PromptGateway:
    def __init__(self, shield: Shield, emit: Callable[[dict], None]) -> None:
        self._shield = shield
        self._emit = emit

    def screen(self, prompt: str, documents: list[str] | None = None,
               user: str = "anonymous") -> GatewayResult:
        documents = documents or []
        try:
            verdict = self._shield.check(prompt, documents)
        except Exception as exc:  # Any failure to get a verdict must block.
            allowed, reason = False, f"shield_unavailable:{type(exc).__name__}"
        else:
            allowed = not verdict.attack
            reason = ("user_prompt_attack" if verdict.user_attack
                      else "document_attack" if verdict.document_attack else "clean")

        event_id = str(uuid.uuid4())
        self._emit({
            "TimeGenerated": datetime.now(UTC).isoformat(),
            "EventId": event_id,
            "UserName": user,
            "Decision": "allow" if allowed else "block",
            "Reason": reason,
            # A hash lets analysts link repeats without storing prompt text.
            "PromptSha256": hashlib.sha256(prompt.encode()).hexdigest(),
            "DocumentCount": len(documents),
        })
        return GatewayResult(allowed, reason, event_id)
