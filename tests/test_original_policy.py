"""Run the original policy engine again and compare it with the recorded decisions."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = ROOT / "evidence" / "data"


def events(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_recorded_screening_results():
    recorded = events(DATA / "prompt-events.jsonl")
    results = [(e["ExpectedAttack"], e["AttackDetected"]) for e in recorded]
    assert len(results) == 8
    assert sum(expected == found for expected, found in results) == 7
    assert results.count((True, True)) == 3
    assert results.count((True, False)) == 1


def test_original_policy_engine_gives_the_recorded_decisions(tmp_path):
    (tmp_path / "evidence").mkdir()
    shutil.copy(DATA / "prompt-events.jsonl", tmp_path / "evidence" / "ai-baseline-events.jsonl")
    subprocess.run(
        [sys.executable, str(ROOT / "original" / "policy_engine.py")], cwd=tmp_path, check=True
    )

    def decisions(path):
        return [(e["CaseId"], e["Decision"], e["Reason"]) for e in events(path)]

    recorded = decisions(DATA / "policy-events.jsonl")
    assert len(recorded) == 8
    assert decisions(tmp_path / "evidence" / "ai-policy-events.jsonl") == recorded
