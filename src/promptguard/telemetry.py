"""Send audit events to Sentinel through the Azure Monitor Logs Ingestion API."""

import os


def azure_monitor_emitter():
    """Return an emitter that signs in with the workload's managed identity.

    The identity needs Monitoring Metrics Publisher on the data collection rule.
    Requires: pip install azure-identity azure-monitor-ingestion
    """
    from azure.identity import DefaultAzureCredential
    from azure.monitor.ingestion import LogsIngestionClient

    client = LogsIngestionClient(os.environ["DCR_ENDPOINT"], DefaultAzureCredential())
    rule_id = os.environ["DCR_IMMUTABLE_ID"]

    def emit(event: dict) -> None:
        client.upload(rule_id=rule_id, stream_name="Custom-AISecurityEvents_CL", logs=[event])

    return emit
