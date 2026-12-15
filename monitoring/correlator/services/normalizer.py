
from typing import Any

from monitoring.correlator.models.alert import NormalizedAlert


def normalize_alert(alert: dict[str, Any]) -> NormalizedAlert:
    """
    Normalize one Alertmanager alert into the shared 13-field contract.

    Missing normalized fields are represented by None.
    The original alert is preserved in raw without modification.
    """

    labels = alert.get("labels")
    annotations = alert.get("annotations")

    if not isinstance(labels, dict):
        labels = {}

    if not isinstance(annotations, dict):
        annotations = {}

    return {
        "fingerprint": alert.get("fingerprint"),
        "status": alert.get("status"),
        "alertname": labels.get("alertname"),
        "scenario": labels.get("scenario"),
        "severity": labels.get("severity"),
        "host": labels.get("host"),
        "site": labels.get("site"),
        "rack": labels.get("rack"),
        "startsAt": alert.get("startsAt"),
        "endsAt": alert.get("endsAt"),
        "labels": alert.get("labels"),
        "annotations": alert.get("annotations"),
        "raw": alert,
    }
