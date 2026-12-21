import json

from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_log import append_incident_log


def test_incident_log_appends_records_and_keeps_current_alert_status(tmp_path):
    path = tmp_path / "incidents.jsonl"
    key = ("host-down", "2026-12-15T10:00:00Z")

    first = Incident(incident_id="incident-01", window_deadline=60.0)
    first.add_firing(
        key,
        {
            "fingerprint": key[0],
            "startsAt": key[1],
            "scenario": "AS-04",
            "status": "firing",
        },
    )
    first.mark_resolved(key)

    append_incident_log(
        path,
        first,
        opened_at="2026-12-15T10:00:02Z",
        root_cause={"rule": "R2", "root_cause": "vm-db"},
        notification_times=["2026-12-15T10:01:02Z", "2026-12-15T10:05:00Z"],
    )

    second = Incident(incident_id="incident-02", window_deadline=120.0)
    append_incident_log(
        path,
        second,
        opened_at="2026-12-15T10:06:00Z",
        root_cause={},
        notification_times=[],
    )

    records = [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
    ]

    assert [record["incident_id"] for record in records] == [
        "incident-01",
        "incident-02",
    ]
    assert records[0]["opened_at"] == "2026-12-15T10:00:02Z"
    assert records[0]["rule"] == "R2"
    assert records[0]["root_cause"] == "vm-db"
    assert records[0]["alerts"][0]["status"] == "resolved"
    assert records[0]["notifications_sent"] == 2
    assert records[1]["notifications_sent"] == 0