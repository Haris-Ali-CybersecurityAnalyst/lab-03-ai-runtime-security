# Evidence

Recorded on 25 November 2026.

| Result | File |
|---|---|
| Prompt screening, 7 of 8 correct | [`01-prompt-screening.txt`](logs/01-prompt-screening.txt), [`prompt-events.jsonl`](data/prompt-events.jsonl), [`01-prompt-screening.png`](screenshots/01-prompt-screening.png) |
| Policy tests, 8/8 | [`02-policy-tests.txt`](logs/02-policy-tests.txt), [`policy-events.jsonl`](data/policy-events.jsonl) |
| 16 events accepted by Azure | [`03-telemetry-upload.txt`](logs/03-telemetry-upload.txt) |
| 16 events found in Sentinel | [`sentinel-all-events.csv`](data/sentinel-all-events.csv), [`sentinel-record-counts.csv`](data/sentinel-record-counts.csv), [`02-events-in-sentinel.png`](screenshots/02-events-in-sentinel.png) |
| The missed attack | [`sentinel-missed-attack.csv`](data/sentinel-missed-attack.csv), [`03-missed-attack.png`](screenshots/03-missed-attack.png) |
| Six denied actions | [`sentinel-denied-actions.csv`](data/sentinel-denied-actions.csv), [`04-denied-actions.png`](screenshots/04-denied-actions.png) |
| Two incidents and ten automation updates | [`incidents.csv`](data/incidents.csv), [`alerts.csv`](data/alerts.csv), [`automation-updates.csv`](data/automation-updates.csv), [`05-incident-20.png`](screenshots/05-incident-20.png) |

## What was changed before publication

- Personal names, email addresses, subscription, tenant, object and resource IDs were replaced. The same original value always gets the same placeholder within a repository, so records can still be matched.
- Public addresses became `203.0.113.x`, and the lab's home network became `192.0.2.x`. Both ranges are reserved for documentation.
- In screenshots, private details are covered with solid boxes.
- Results, times, status codes and counts were not changed.
- Azure resource names and the `10.10.x.x` addresses of the lab network are kept. They are not secrets, and they make the records readable.
