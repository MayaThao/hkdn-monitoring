import pytest

from monitoring.correlator.services.validator import (
    validate_alert,
    validate_webhook_payload,
)


def test_valid_webhook_payload():
    payload = {"version": "4", "alerts": [{"status": "firing"}]}

    alerts = validate_webhook_payload(payload)

    assert len(alerts) == 1


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        "invalid",
        123,
    ],
)
def test_reject_non_object_payload(payload):
    with pytest.raises(ValueError, match="JSON object"):
        validate_webhook_payload(payload)


@pytest.mark.parametrize(
    "payload",
    [
        {"version": "4"},
        {"version": "4", "alerts": None},
        {"version": "4", "alerts": {}},
        {"version": "4", "alerts": "invalid"},
    ],
)
def test_reject_payload_without_alert_list(payload):
    with pytest.raises(ValueError, match="alerts list"):
        validate_webhook_payload(payload)


def test_validate_alert_object():
    assert validate_alert({"status": "firing"}) is True


@pytest.mark.parametrize("alert", [None, [], "invalid", 123])
def test_reject_non_object_alert(alert):
    assert validate_alert(alert) is False


def test_empty_alert_list_is_valid():
    assert validate_webhook_payload({"version": "4", "alerts": []}) == []