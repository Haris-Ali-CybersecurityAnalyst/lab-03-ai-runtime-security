# Evidence

Each row links a recorded result to the file that proves it. **Pending** means that the result was recorded in the lab, but the file has not been sanitised and added here yet.

| Result | File to add | Status |
|---|---|---|
| 87.5% accuracy and 75% recall | `01-evaluation-report.json` | Pending |
| 8/8 default-deny tests | `02-policy-tests.txt` | Pending |
| 16 events ingested | `03-ai-events-table.png` | Pending |
| Sentinel incident created | `04-sentinel-incident.png` | Pending |
| SOAR update verified | `05-incident-timeline.png` | Pending |

## Before a file is added

1. Remove subscription, tenant, object and workspace IDs, public IP addresses, email addresses, user names, tokens and keys. Cover them with a solid box. Blur can be reversed.
2. Check the browser address bar, the tabs and the account menu in every screenshot.
3. Remove image metadata: `exiftool -all= image.png`.
4. Give the date and the tool version in the file or beside it.
