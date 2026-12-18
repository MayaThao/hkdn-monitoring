
from monitoring.correlator.services.payload_parser import parse_alert


def test_parse_valid_alert():
    raw = {
        "status": "firing",
        "labels": {
            "alertname": "TestAlert",
            "host": "vm-web",
        },
        "fingerprint": "test-001",
    }

    result = parse_alert(raw)

    assert result is not None
    assert result["alertname"] == "TestAlert"
    assert result["host"] == "vm-web"
    assert result["raw"] is raw


def test_parse_invalid_alert_returns_none():
    assert parse_alert(None) is None
    assert parse_alert([]) is None
    assert parse_alert("invalid") is None
