import json
from pathlib import Path

from monitoring.correlator.app import create_app
from monitoring.correlator.correlation_setup import build_correlation_runtime
from monitoring.correlator.rules import find_root_cause
from monitoring.correlator.topology import load_topology


def test_cr1_webhook_runs_workflow_and_records_recovery(tmp_path):
    tests_dir = Path(__file__).resolve().parent
    topology = load_topology(tests_dir.parent / "topology.yml")
    fixture = tests_dir / "fixtures" / "alerts" / "cr1-tat-vm3.json"
    firing = json.loads(fixture.read_text(encoding="utf-8"))[0]
    log_path = tmp_path / "incidents.jsonl"

    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    messages = []
    assessments = []
    now = 100.0
    timestamp = "2026-12-15T10:00:00Z"

    def send_message(message):
        messages.append(message)
        return True

    def resolve(alerts, topo):
        result = find_root_cause(alerts, topo)
        assessments.append(result)
        return result

    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=resolve,
        send_message=send_message,
        log_path=log_path,
        clock=lambda: now,
        timestamp=lambda: timestamp,
    )
    app.extensions["correlation_runtime"] = runtime
    client = app.test_client()

    response = client.post("/webhook", json=firing)
    assert response.status_code == 200
    assert response.json["results"][0]["status"] == "located"

    now = 159.9
    runtime.poll()
    assert messages == []

    now = 160.0
    timestamp = "2026-12-15T10:01:00Z"
    runtime.poll()

    assert len(messages) == 1
    assert assessments[0]["rule"] == "R2"
    assert assessments[0]["root_cause"] == "vm-db"
    assert set(assessments[0]["affected"]) == {"web", "db"}

    resolved = {
        **firing,
        "status": "resolved",
        "alerts": [
            {**alert, "status": "resolved"} for alert in firing["alerts"]
        ],
    }
    now = 180.0
    timestamp = "2026-12-15T10:01:20Z"

    assert client.post("/webhook", json=resolved).status_code == 200
    assert client.post("/webhook", json=resolved).status_code == 200

    assert len(messages) == 2
    assert messages[1].startswith("[RESOLVED]")

    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["rule"] == "R2"
    assert record["root_cause"] == "vm-db"
    assert record["notifications_sent"] == 2

    exported = client.get("/metrics").data
    assert b'correlator_incidents_total{rule="R2"} 1.0' in exported
    assert b"correlator_open_incidents 0.0" in exported
    assert b"correlator_notifications_sent_total 2.0" in exported