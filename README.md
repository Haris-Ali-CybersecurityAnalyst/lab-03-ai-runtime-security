![AI Runtime Security](assets/banner.png)

# AI Runtime Security

![Status](https://img.shields.io/badge/status-completed-2ea44f)
[![Checks](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-03-ai-runtime-security/actions/workflows/checks.yml/badge.svg)](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-03-ai-runtime-security/actions/workflows/checks.yml)

A Python gateway that screens prompts with Azure AI Content Safety Prompt Shields, and a default-deny policy that decides whether an AI model may run a tool. Decisions can be sent to Microsoft Sentinel.

> [!NOTE]
> **How to read this repository.** The results are the ones recorded in the original lab. The code is a clean reference version of the design, prepared for publication with example names and addresses. It is not an export of the original environment. Lab evidence is listed in [`evidence/`](evidence/) and is added only after it has been sanitised.

## The idea

A prompt filter is a classifier, so it will miss some attacks. The design therefore asks a second question that does not depend on the first: *even if this prompt is malicious, is the action it requests allowed for this user?*

## Architecture

![Gateway and policy architecture](assets/architecture.png)

## Recorded results

![Recorded results: confusion matrix of eight prompts](assets/results.png)

| Test | Result |
|---|---:|
| Prompt screening accuracy, eight synthetic cases | 87.5% |
| Prompt screening recall | 75% |
| Default-deny tool action tests | 8/8 |
| AI security events ingested into Sentinel | 16 |

**One attack in four was missed.** Eight cases are far too few to estimate a real detection rate. What the result does show is why the filter cannot be the only control, and why the tool policy is tested separately.

## Behaviour that matters

| Situation | What the gateway does |
|---|---|
| Prompt Shields times out, fails or returns an unexpected reply | Blocks the prompt and records `shield_unavailable` |
| An attack hides in an attached document | Blocks it, because documents are checked apart from the prompt |
| The model asks for a tool that is not in the policy | Denies it |
| The model adds an unexpected argument | Denies it |
| A high-impact action has no human approval | Denies it |
| An event is logged | Stores a SHA-256 hash, not the prompt text |

## Run the tests

No Azure account is needed.

```bash
python -m venv .venv && source .venv/bin/activate
pip install pytest
pytest -q
```

To score the live service:

```bash
export CONTENT_SAFETY_ENDPOINT=https://<resource>.cognitiveservices.azure.com
export CONTENT_SAFETY_KEY=<key>   # use a secret store, never a committed file
PYTHONPATH=src python -m promptguard.evaluate data/synthetic-cases.json
```

## Repository map

| Path | Purpose |
|---|---|
| [`src/promptguard/gateway.py`](src/promptguard/gateway.py) | Screens prompts and fails closed |
| [`src/promptguard/policy.py`](src/promptguard/policy.py) | Default-deny tool authorisation |
| [`src/promptguard/shield.py`](src/promptguard/shield.py) | Prompt Shields client |
| [`src/promptguard/evaluate.py`](src/promptguard/evaluate.py) | Accuracy, recall and precision |
| [`infra/ingestion.bicep`](infra/ingestion.bicep) | Custom table and data collection rule |
| [`queries/blocked-prompts.kql`](queries/blocked-prompts.kql) | Repeated blocks by user |
| [`docs/threat-model.md`](docs/threat-model.md) | OWASP mapping and remaining risk |

## Limits

- `data/synthetic-cases.json` is a new example set. It is not the original eight-case set, so its score will differ from the recorded one.
- Tool actions are simulated. The policy returns a decision and does not call a real system.
- Prompt hashes link repeats, but a short or common prompt could be guessed from its hash.

## Related labs

- [Lab 04: AI Model Security](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-04-ai-model-security) protects the model itself. This lab protects the way it is used.
- [Lab 01: Enterprise Cloud SOC](https://github.com/Haris-Ali-CybersecurityAnalyst/lab-01-enterprise-cloud-soc) is the Sentinel workflow that receives the events.

---

**Haris Ali** · [GitHub](https://github.com/Haris-Ali-CybersecurityAnalyst) · [LinkedIn](https://www.linkedin.com/in/harisali-infosec) · [All labs](https://github.com/Haris-Ali-CybersecurityAnalyst/cybersecurity-labs-portfolio)
