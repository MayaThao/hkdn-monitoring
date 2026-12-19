import json
from datetime import UTC, datetime
from functools import partial
from time import monotonic

from monitoring.correlator import app as app_module


def test_default_app_correlates_cr1_and_records_recovery(tmp_path, monkeypatch, caplog):
    now = monotonic()
    log_path = tmp_path / "incidents.jsonl"
    monkeypatch.setattr(
        app_module,
        "build_correlation_runtime",
        partial(app_module.build_correlation_runtime, clock=lambda: now),
    )
    caplog.set_level("INFO", logger=app_module.__name__)
    app = app_module.create_app(config_override={"INCIDENT_LOG_PATH": log_path})
    client = app.test_client()
    alert = {
        "status": "firing",
        "fingerprint": "host-db",
        "startsAt": datetime.now(UTC).isoformat(),
        "endsAt": "0001-01-01T00:00:00Z",
        "labels": {
            "alertname": "HostDown",
            "host": "vm-db",
            "scenario": "AS-04",
            "severity": "critical",
        },
    }

    def post(item):
        response = client.post("/webhook", json={"version": "4", "alerts": [item]})
        assert response.status_code == 200
        return response.json["results"][0]

    wrong_host = {**alert, "labels": {**alert["labels"], "scenario": "AS-05"}}
    assert post(wrong_host)["skip_reason"] == "host_mismatch"
    metrics = client.get("/metrics").data
    assert b"correlator_open_incidents 0.0" in metrics
    assert b"correlator_notifications_sent_total 1.0" in metrics
    assert "[FIRING][CRITICAL] HostDown – vm-db" in caplog.text

    assert post(alert)["status"] == "located"
    assert post(alert)["status"] == "located"
    assert b"correlator_open_incidents 1.0" in client.get("/metrics").data

    now += 60
    app.extensions["correlation_runtime"].poll()
    metrics = client.get("/metrics").data
    assert b'correlator_incidents_total{rule="R2"} 1.0' in metrics
    assert b"correlator_notifications_sent_total 2.0" in metrics

    resolved = {
        **alert,
        "status": "resolved",
        "endsAt": datetime.now(UTC).isoformat(),
    }
    assert post(resolved)["status"] == "located"
    assert post(resolved)["status"] == "located"
    metrics = client.get("/metrics").data
    assert b"correlator_open_incidents 0.0" in metrics
    assert b"correlator_notifications_sent_total 3.0" in metrics
    assert b"correlator_notification_failures_total 0.0" in metrics
    assert "[FIRING][CRITICAL] Sự cố máy – vm-db" in caplog.text
    assert "[RESOLVED][CRITICAL] Sự cố máy – vm-db" in caplog.text

    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["root_cause"] == "vm-db"
    assert record["rule"] == "R2"
    assert record["notifications_sent"] == 2
    assert len(record["alerts"]) == 1
    assert record["alerts"][0]["status"] == "resolved"
