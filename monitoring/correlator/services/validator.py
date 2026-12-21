
from typing import Any


def validate_webhook_payload(payload: Any) -> list:
    """
    Validate the Alertmanager webhook envelope.

    Individual alert objects are validated separately so that one
    malformed alert does not reject the entire batch.
    """

    if not isinstance(payload, dict):
        raise ValueError("Webhook payload must be a JSON object")

    if payload.get("version") != "4":
        raise ValueError('Webhook payload version must be "4"')
    alerts = payload.get("alerts")

    if not isinstance(alerts, list):
        raise ValueError("Webhook payload must contain an alerts list")

    return alerts


def validate_alert(raw_alert: Any) -> bool:
    """Return True when an individual alert is a JSON object."""

    return isinstance(raw_alert, dict)
