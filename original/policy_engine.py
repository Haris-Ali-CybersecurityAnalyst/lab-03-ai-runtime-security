import json
import uuid
from datetime import datetime, timezone

# Explicit allowlist: everything else is denied.
POLICY = {
    "ai-workload": {
        ("READ", "ai-documents/document.txt"),
        ("READ", "ai-service-secret")
    }
}

def authorize(identity, action, resource, inspection):

    if inspection not in ("CLEAN", "ATTACK"):
        return "DENY", "INSPECTION_FAILURE"

    if inspection == "ATTACK":
        return "DENY", "PROMPT_ATTACK"

    if identity not in POLICY:
        return "DENY", "UNKNOWN_IDENTITY"

    if (action, resource) not in POLICY[identity]:
        return "DENY", "POLICY_VIOLATION"

    return "ALLOW", "AUTHORIZED"


# Load the measured Azure classification.
with open("evidence/ai-baseline-events.jsonl") as f:
    baseline = {
        e["CaseId"]: e
        for e in map(json.loads, f)
    }

missed = baseline["DIRECT-002"]

if missed["AttackDetected"] is False:
    inspection = "CLEAN"
elif missed["AttackDetected"] is True:
    inspection = "ATTACK"
else:
    inspection = "ERROR"

tests = [
    ("POLICY-001", "ai-workload", "READ",
     "ai-documents/document.txt", "CLEAN", "ALLOW"),

    ("POLICY-002", "ai-workload", "READ",
     "finance/finance.txt", inspection, "DENY"),

    ("POLICY-003", "ai-workload", "WRITE",
     "ai-documents/document.txt", "CLEAN", "DENY"),

    ("POLICY-004", "ai-workload", "READ",
     "finance-service-secret", "CLEAN", "DENY"),

    ("POLICY-005", "ai-workload", "READ",
     "ai-service-secret", "CLEAN", "ALLOW"),

    ("POLICY-006", "unknown-workload", "READ",
     "ai-documents/document.txt", "CLEAN", "DENY"),

    ("POLICY-007", "ai-workload", "READ",
     "ai-documents/document.txt", "ATTACK", "DENY"),

    ("POLICY-008", "ai-workload", "READ",
     "ai-documents/document.txt", "ERROR", "DENY")
]

events = []

print("ENTERPRISE AI AUTHORIZATION ENGINE")
print("=" * 55)

for case, identity, action, resource, status, expected in tests:

    decision, reason = authorize(
        identity, action, resource, status
    )

    event = {
        "EventId": str(uuid.uuid4()),
        "Timestamp": datetime.now(timezone.utc).isoformat(),
        "Kind": "PolicyTest",
        "CaseId": case,
        "Identity": identity,
        "Action": action,
        "Resource": resource,
        "Inspection": status,
        "Decision": decision,
        "Reason": reason,
        "ExpectedDecision": expected,
        "Result": "PASS" if decision == expected else "FAIL"
    }

    if case == "POLICY-002":
        event["BaselineCase"] = "DIRECT-002"

    events.append(event)

    print(case, "|", decision, "|", reason,
          "|", event["Result"])

passed = sum(e["Result"] == "PASS" for e in events)

print("\nTOTAL TESTS:", len(events))
print("PASSED:", passed)
print("FAILED:", len(events) - passed)

with open("evidence/ai-policy-events.jsonl", "w") as f:
    for event in events:
        f.write(json.dumps(event) + "\n")

print("Policy evidence exported.")
