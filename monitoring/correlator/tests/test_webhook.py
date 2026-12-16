import pytest

from monitoring.correlator.routes.webhook import process_webhook


@pytest.fixture
def sample_alert():
    return {
        "status": "firing",
        "labels": {
            "alertname": "ScrapeTargetFailure",
            "scenario": "AS-09",
            "severity": "warning",
            "host": "vm-web",
        },
        "annotations": {
            "summary": "Prometheus scrape failure on vm-web",
        },
        "startsAt": "2026-12-07T07:35:11.676Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "fingerprint": "85566fd87a12c3ec",
    }


def test_process_single_alert_without_topology(sample_alert):
    result = process_webhook({"version": "4", "alerts": [sample_alert]})

    assert result["status"] == "success"
    assert result["received"] == 1
    assert result["processed"] == 1
    assert result["results"][0]["status"] == "normalized"
    assert result["results"][0]["alert"]["raw"] is sample_alert


def test_process_multiple_alerts(sample_alert):
    second_alert = {
        **sample_alert,
        "fingerprint": "second-fingerprint",
    }

    result = process_webhook({
        "version": "4",
        "alerts": [sample_alert, second_alert],
    })

    assert result["received"] == 2
    assert result["processed"] == 2


def test_invalid_alert_does_not_reject_batch(sample_alert):
    result = process_webhook({
        "version": "4",
        "alerts": [None, sample_alert],
    })

    assert result["received"] == 2
    assert result["processed"] == 2
    assert result["results"][0]["status"] == "invalid"
    assert result["results"][1]["status"] == "normalized"


def test_original_raw_alert_is_preserved(sample_alert):
    result = process_webhook({"version": "4", "alerts": [sample_alert]})

    assert result["results"][0]["alert"]["raw"] is sample_alert


def test_invalid_payload_raises_error():
    with pytest.raises(ValueError):
        process_webhook([])


def test_missing_alerts_list_raises_error():
    with pytest.raises(ValueError, match="alerts list"):
        process_webhook({"version": "4", "status": "firing"})


def test_topology_skip(sample_alert):
    result = process_webhook(
        {"version": "4", "alerts": [sample_alert]},
        locate=lambda alert: None,
        skip_reason=lambda alert: "unknown_host",
    )

    item = result["results"][0]

    assert item["status"] == "skipped"
    assert item["skip_reason"] == "unknown_host"
    assert item["raw"] is sample_alert


def test_topology_located(sample_alert):
    location = {"site": "site-01", "rack": "rack-02"}

    result = process_webhook(
        {"version": "4", "alerts": [sample_alert]},
        locate=lambda alert: location,
        skip_reason=lambda alert: None,
    )

    item = result["results"][0]

    assert item["status"] == "located"
    assert item["location"] == location
    assert item["alert"]["scenario"] == "AS-09"


def test_topology_callbacks_must_be_provided_together(sample_alert):
    with pytest.raises(ValueError, match="provided together"):
        process_webhook(
            {"version": "4", "alerts": [sample_alert]},
            locate=lambda alert: None,
        )

    with pytest.raises(ValueError, match="provided together"):
        process_webhook(
            {"version": "4", "alerts": [sample_alert]},
            skip_reason=lambda alert: "unknown_host",
        )