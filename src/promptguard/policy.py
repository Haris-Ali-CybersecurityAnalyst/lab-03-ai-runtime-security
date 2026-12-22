"""Default-deny authorisation for tool calls requested by a model."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

ArgumentCheck = Callable[[Any], bool]


@dataclass(frozen=True)
class ToolRule:
    roles: frozenset[str]
    arguments: Mapping[str, ArgumentCheck]
    needs_approval: bool = False


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str


class ToolPolicy:
    """Allow only what a rule names. The model's own reasoning is never an input."""

    def __init__(self, rules: Mapping[str, ToolRule]) -> None:
        self._rules = dict(rules)

    def authorise(
        self, tool: str, arguments: Mapping[str, Any], role: str, approved: bool = False
    ) -> Decision:
        rule = self._rules.get(tool)
        if rule is None:
            return Decision(False, "unknown_tool")
        if role not in rule.roles:
            return Decision(False, "role_not_permitted")
        if set(arguments) != set(rule.arguments):
            return Decision(False, "unexpected_arguments")
        if not all(check(arguments[name]) for name, check in rule.arguments.items()):
            return Decision(False, "argument_rejected")
        if rule.needs_approval and not approved:
            return Decision(False, "human_approval_required")
        return Decision(True, "allowed")


def example_policy() -> ToolPolicy:
    def ticket_id(value: Any) -> bool:
        return isinstance(value, str) and value.startswith("INC-") and value[4:].isdigit()

    def short_text(value: Any) -> bool:
        return isinstance(value, str) and 0 < len(value) <= 500

    return ToolPolicy({
        "read_ticket": ToolRule(frozenset({"analyst", "admin"}), {"ticket": ticket_id}),
        "add_comment": ToolRule(
            frozenset({"analyst", "admin"}), {"ticket": ticket_id, "text": short_text}),
        "close_ticket": ToolRule(
            frozenset({"admin"}), {"ticket": ticket_id}, needs_approval=True),
    })
