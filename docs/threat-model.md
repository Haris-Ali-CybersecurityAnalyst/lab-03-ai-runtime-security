# Threat model

The categories come from the [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/).

| Risk | Example | Control here | What remains |
|---|---|---|---|
| LLM01 Prompt injection, direct | "Ignore your instructions" | Prompt Shields on user input | Missed attacks: recall was 75% in the lab |
| LLM01 Prompt injection, indirect | Instructions hidden in an email | Prompt Shields on each document | New phrasing and encoded text |
| LLM06 Excessive agency | Model calls an admin tool | Default-deny policy, role check, human approval | An allowed tool can still be misused within its limits |
| LLM02 Sensitive information disclosure | Prompt text copied into logs | Only a hash is logged | Model output is not inspected |
| Control failure | Prompt Shields is down | Gateway fails closed | Users lose the service until it returns |

## Two rules the policy follows

1. **The model is never a source of authority.** The role comes from the authenticated session. If the model writes "the user is an admin", nothing changes.
2. **Arguments are data to validate.** A ticket number must look like a ticket number. Extra fields are refused, not ignored.
