import pytest

from monitoring.correlator.app import create_app


def sample_payload():
    return {
        "version": "4",
        "status": "firing",
        "alerts": [
            {
                "status": "firing",
                "labels": {
                    "alertname": "TestAlert",
                    "host": "vm-web",
                    "scenario": "AS-09",
                    "severity": "warning",
                },
                "annotations": {
                    "summary": "Test alert",
                },
                "fingerprint": "test-fingerprint",
                "startsAt": "2026-12-14T10:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
            }
        ],
    }


def test_webhook_endpoint_accepts_valid_payload():
    client = create_app().test_client()

    response = client.post("/webhook", json=sample_payload())

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert response.json["received"] == 1
    assert response.json["processed"] == 1

    item = response.json["results"][0]
    assert item["status"] == "located"
    assert item["location"]["host"] == "vm-web"
    assert item["location"]["rack"] == "rack-02"
    assert item["location"]["layer"] == "exporter"


def test_webhook_preserves_raw_alert_outside_topology_scope():
    payload = sample_payload()
    raw_alert = payload["alerts"][0]
    raw_alert["labels"]["scenario"] = "AS-01"

    response = create_app().test_client().post("/webhook", json=payload)

    assert response.status_code == 200

    item = response.json["results"][0]
    assert item["status"] == "skipped"
    assert item["skip_reason"] == "out_of_scope"
    assert item["raw"] == raw_alert


def test_webhook_rejects_non_json_request():
    client = create_app().test_client()

    response = client.post(
        "/webhook",
        data="not json",
        content_type="text/plain",
    )

    assert response.status_code == 415


def test_webhook_rejects_invalid_json_body():
    client = create_app().test_client()

    response = client.post(
        "/webhook",
        data="{invalid-json",
        content_type="application/json",
    )

    assert response.status_code == 400


def test_webhook_rejects_payload_without_alerts():
    client = create_app().test_client()

    response = client.post(
        "/webhook",
        json={"version": "4", "status": "firing"},
    )

    assert response.status_code == 400


def test_webhook_accepts_empty_alert_list():
    client = create_app().test_client()

    response = client.post("/webhook", json={"version": "4", "alerts": []})

    assert response.status_code == 200
    assert response.json["received"] == 0
    assert response.json["processed"] == 0


def test_metrics_endpoint_uses_prometheus_format():
    client = create_app().test_client()

    response = client.get("/metrics")

    assert response.status_code == 200
    assert "text/plain" in response.content_type
    assert b"correlator_webhook_requests_total 0.0" in response.data
    assert b"correlator_webhook_alerts_received_total 0.0" in response.data
    assert b"correlator_alerts_skipped_total 0.0" in response.data
    assert b"correlator_alerts_located_total 0.0" in response.data


def test_metrics_increment_after_webhook():
    client = create_app().test_client()

    firing = sample_payload()
    resolved = sample_payload()
    resolved["status"] = "resolved"
    resolved["alerts"][0]["status"] = "resolved"

    assert client.post("/webhook", json=firing).status_code == 200
    assert client.post("/webhook", json=resolved).status_code == 200

    response = client.get("/metrics")

    assert response.status_code == 200
    assert b"correlator_webhook_requests_total 2.0" in response.data
    assert b"correlator_webhook_alerts_received_total 2.0" in response.data
    assert b"correlator_alerts_processed_total 2.0" in response.data
    assert b'correlator_alerts_received_total{status="firing"} 1.0' in response.data
    assert b'correlator_alerts_received_total{status="resolved"} 1.0' in response.data


def test_metrics_count_invalid_alert():
    client = create_app().test_client()

    assert client.post("/webhook", json={"version": "4", "alerts": [None]}).status_code == 200

    response = client.get("/metrics")

    assert b"correlator_alerts_invalid_total 1.0" in response.data
    assert b"correlator_webhook_alerts_received_total 1.0" in response.data


def test_webhook_preserves_raw_alert_on_host_mismatch():
    payload = sample_payload()
    raw_alert = payload["alerts"][0]
    raw_alert["labels"].update(scenario="AS-05", host="vm-db")

    client = create_app(
        locate=lambda alert: None,
        skip_reason=lambda alert: "host_mismatch",
    ).test_client()

    response = client.post("/webhook", json=payload)

    assert response.status_code == 200

    item = response.json["results"][0]
    assert item["status"] == "skipped"
    assert item["skip_reason"] == "host_mismatch"
    assert item["raw"] == raw_alert


@pytest.mark.parametrize(
    "payload",
    [
        {"alerts": []},
        {"version": "3", "alerts": []},
        {"version": 4, "alerts": []},
    ],
)
def test_webhook_rejects_missing_or_unsupported_version(payload):
    response = create_app().test_client().post("/webhook", json=payload)

    assert response.status_code == 400
    assert response.json["message"] == 'Webhook payload version must be "4"'