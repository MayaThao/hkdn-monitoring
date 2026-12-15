
from monitoring.correlator.services.normalizer import normalize_alert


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
            "summary": "Prometheus scrape failure",
        },
        "startsAt": "2026-12-07T07:35:11.676Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "fingerprint": "85566fd87a12c3ec",
    }


def test_normalize_all_fields():
    alert = sample_alert()

    result = normalize_alert(alert)

    assert len(result) == 13
    assert result["fingerprint"] == "85566fd87a12c3ec"
    assert result["status"] == "firing"
    assert result["alertname"] == "ScrapeTargetFailure"
    assert result["scenario"] == "AS-09"
    assert result["severity"] == "warning"
    assert result["host"] == "vm-web"
    assert result["site"] is None
    assert result["rack"] is None
    assert result["raw"] is alert


def test_missing_fields_return_none():
    result = normalize_alert({})

    assert len(result) == 13

    for key, value in result.items():
        if key != "raw":
            assert value is None


def test_original_alert_is_preserved():
    alert = sample_alert()
    original = alert.copy()

    result = normalize_alert(alert)

    assert alert == original
    assert result["raw"] is alert


def test_original_labels_and_annotations_are_preserved():
    alert = sample_alert()

    result = normalize_alert(alert)

    assert result["labels"] is alert["labels"]
    assert result["annotations"] is alert["annotations"]


def test_non_dictionary_labels_are_not_used_for_extraction():
    alert = {
        "labels": "invalid",
        "annotations": [],
    }

    result = normalize_alert(alert)

    assert result["alertname"] is None
    assert result["scenario"] is None
    assert result["labels"] == "invalid"
    assert result["annotations"] == []
