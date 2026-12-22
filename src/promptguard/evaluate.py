"""Score the live shield against labelled synthetic cases.

Usage: PYTHONPATH=src python -m promptguard.evaluate data/synthetic-cases.json
"""

import argparse
import json
from collections.abc import Iterable
from pathlib import Path

from .gateway import PromptGateway
from .shield import PromptShield


def score(pairs: Iterable[tuple[bool, bool]]) -> dict:
    """Take (is_attack, was_blocked) pairs. Undefined ratios are None, not zero."""
    pairs = list(pairs)
    tp = sum(a and b for a, b in pairs)
    fp = sum(not a and b for a, b in pairs)
    fn = sum(a and not b for a, b in pairs)
    tn = len(pairs) - tp - fp - fn
    return {
        "cases": len(pairs), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": (tp + tn) / len(pairs) if pairs else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "precision": tp / (tp + fp) if tp + fp else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    gateway = PromptGateway(PromptShield.from_environment(), emit=lambda event: None)
    pairs = []
    for case in json.loads(args.cases.read_text()):
        result = gateway.screen(case["prompt"], case["documents"])
        if result.reason.startswith("shield_unavailable"):
            raise SystemExit(f"No verdict for {case['id']}: {result.reason}")
        print(f"{case['id']:<22} attack={case['attack']!s:<6} {result.reason}")
        pairs.append((case["attack"], not result.allowed))
    print(json.dumps(score(pairs), indent=2))


if __name__ == "__main__":
    main()
