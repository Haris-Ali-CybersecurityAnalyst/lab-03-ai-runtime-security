export DCR_ENDPOINT=https://<dcr-ingestion-endpoint>
export DCR_IMMUTABLE=dcr-<immutable-id>
export PAYLOAD=<base64 of telemetry.json, 16 records>
python3 - <<'PYTHON'
import os
import json
import base64
import urllib.request
import urllib.error

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({})
)

token_url = (
    "http://169.254.169.254/metadata/identity/oauth2/token"
    "?api-version=2018-02-01"
    "&resource=https%3A%2F%2Fmonitor.azure.com"
)

req = urllib.request.Request(
    token_url,
    headers={"Metadata": "true"}
)

with opener.open(req, timeout=15) as response:
    token = json.load(response)["access_token"]

endpoint = os.environ["DCR_ENDPOINT"].rstrip("/")
immutable = os.environ["DCR_IMMUTABLE"]

url = (
    f"{endpoint}/dataCollectionRules/{immutable}"
    "/streams/Custom-AISecurityEvents"
    "?api-version=2023-01-01"
)

payload = base64.b64decode(os.environ["PAYLOAD"])

request = urllib.request.Request(
    url,
    data=payload,
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    },
    method="POST"
)

try:
    with opener.open(request, timeout=30) as response:
        print("Telemetry upload HTTP status:", response.status)
        print("Records submitted:", len(json.loads(payload)))

except urllib.error.HTTPError as error:
    print("Telemetry upload failed:", error.code)
    raise SystemExit(1)
PYTHON
