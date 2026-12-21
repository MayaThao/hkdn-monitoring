import json
from io import BytesIO
from pathlib import Path

import pytest

from monitoring.correlator import telegram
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


@pytest.mark.parametrize(
    ("database_already_notified", "database_resolves_before_deadline"),
    [(False, False), (False, True), (True, False)],
)
def test_web_alert_joins_database_and_exporter_incidents(
    tmp_path, database_already_notified, database_resolves_before_deadline
):
    correlator = Path(__file__).resolve().parents[1]
    fixtures = correlator / "tests" / "fixtures" / "alerts"
    topology = load_topology(correlator / "topology.yml")
    database_payload, web_payload = json.loads(
        (fixtures / "cr2-dung-mysql-web-loi.json").read_text(encoding="utf-8")
    )
    database = database_payload["alerts"][0]
    web = web_payload["alerts"][0]
    exporter = json.loads(
        (fixtures / "cr4-dung-node-exporter-vm2.json").read_text(encoding="utf-8")
    )[0]["alerts"][0]
    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    messages = []
    assessments = []
    now = 100.0
    log_path = tmp_path / "incidents.jsonl"

    def send(message):
        messages.append(message)
        return True

    def resolve(alerts, topology):
        result = find_root_cause(alerts, topology)
        assessments.append(result)
        return result

    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=resolve,
        send_message=send,
        log_path=log_path,
        clock=lambda: now,
    )
    app.extensions["correlation_runtime"] = runtime
    client = app.test_client()

    def post(alert):
        response = client.post("/webhook", json={"version": "4", "alerts": [alert]})
        assert response.status_code == 200
        assert response.json["results"][0]["status"] == "located"

    if database_already_notified:
        post(database)
        now = 160.0
        runtime.poll()
        assert len(messages) == 1
        post(exporter)
    else:
        post(exporter)
        now = 110.0
        post(database)

    now += 10

    # Đã nhận AS-09 và AS-07 cùng rack, chưa nhận AS-05.
    before_web = client.get("/metrics").data
    assert b"correlator_open_incidents 1.0" in before_web

    # AS-05 nhập vào incident hiện có, số incident vẫn là 1.
    post(web)
    after_web = client.get("/metrics").data
    assert b"correlator_open_incidents 1.0" in after_web

    if database_resolves_before_deadline:
        post({**database, "status": "resolved"})

    if not database_already_notified:
        now = 159.9
        runtime.poll()
        assert not messages
        now = 160.0
        runtime.poll()

    now = 240.0
    runtime.poll()
    assert len(messages) == 1
    assert len(assessments) == 1
    assert assessments[0]["rule"] == "R3"
    assert assessments[0]["affected"] == ["web"]

    for alert in (database, exporter, web):
        post({**alert, "status": "resolved"})
    assert len(messages) == 2
    assert messages[-1].startswith("[RESOLVED]")
    assert b"correlator_open_incidents 0.0" in client.get("/metrics").data
    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["incident_id"] == "incident-1"
    assert record["rule"] == "R3"
    assert len(record["alerts"]) == 3
    assert {alert["status"] for alert in record["alerts"]} == {"resolved"}

def test_cr6_database_failure_opens_new_incident_after_web_notification(tmp_path):
    correlator = Path(__file__).resolve().parents[1]
    fixtures = correlator / "tests" / "fixtures" / "alerts"
    topology = load_topology(correlator / "topology.yml")

    database_payload, web_payload = json.loads(
        (fixtures / "cr2-dung-mysql-web-loi.json").read_text(encoding="utf-8")
    )

    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    client = app.test_client()
    messages = []
    assessments = []
    now = 100.0

    def send(message):
        messages.append(message)
        return True

    def resolve(alerts, topology):
        result = find_root_cause(alerts, topology)
        assessments.append(result)
        return result

    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=resolve,
        send_message=send,
        log_path=tmp_path / "incidents.jsonl",
        clock=lambda: now,
    )
    app.extensions["correlation_runtime"] = runtime

    # Web lỗi trước. Sau 60 giây, Correlator đã gửi tin R4.
    response = client.post("/webhook", json=web_payload)
    assert response.status_code == 200
    assert response.json["results"][0]["status"] == "located"

    now = 160.0
    runtime.poll()
    assert [result["rule"] for result in assessments] == ["R4"]
    assert len(messages) == 1

    # Năm phút sau tin R4, Database mới lỗi. Sự cố Web vẫn đang mở.
    now = 460.0
    response = client.post("/webhook", json=database_payload)
    assert response.status_code == 200
    assert response.json["results"][0]["status"] == "located"

    metrics = client.get("/metrics").data
    assert b"correlator_open_incidents 2.0" in metrics
    assert len(messages) == 1

    # Incident Database có cửa sổ gom riêng, tính từ lúc nhận AS-07.
    now = 519.9
    runtime.poll()
    assert len(messages) == 1

    now = 520.0
    runtime.poll()
    assert [result["rule"] for result in assessments] == ["R4", "R3"]
    assert assessments[1]["root_cause"] == "db"
    assert "web" in assessments[1]["affected"]
    assert len(messages) == 2

def test_cr7_short_database_incident_sends_one_combined_recovery(tmp_path):
    correlator = Path(__file__).resolve().parents[1]
    fixture = correlator / "tests" / "fixtures" / "alerts" / "cr2-dung-mysql.json"
    alert = json.loads(fixture.read_text(encoding="utf-8"))[0]["alerts"][0]
    alert = {**alert, "startsAt": "2026-12-16T10:00:00Z"}

    topology = load_topology(correlator / "topology.yml")
    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    client = app.test_client()
    messages = []
    log_path = tmp_path / "incidents.jsonl"
    now = 100.0
    timestamp = "2026-12-16T10:00:00Z"

    def send(message):
        messages.append(message)
        return True

    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=find_root_cause,
        send_message=send,
        log_path=log_path,
        clock=lambda: now,
        timestamp=lambda: timestamp,
    )
    app.extensions["correlation_runtime"] = runtime

    def post(item):
        response = client.post("/webhook", json={"version": "4", "alerts": [item]})
        assert response.status_code == 200
        assert response.json["results"][0]["status"] == "located"

    post(alert)

    now = 130.0
    timestamp = "2026-12-16T10:00:30Z"
    post({**alert, "status": "resolved", "endsAt": timestamp})
    assert b"correlator_open_incidents 0.0" in client.get("/metrics").data
    assert messages == []

    now = 159.9
    runtime.poll()
    assert messages == []

    now = 160.0
    timestamp = "2026-12-16T10:01:00Z"
    runtime.poll()
    assert len(messages) == 1
    assert "đã xảy ra và tự khôi phục" in messages[0]
    assert "30 giây" in messages[0]
    assert "vm-db" in messages[0]
    assert "web" in messages[0].lower()

    now = 180.0
    runtime.poll()
    assert len(messages) == 1

    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["rule"] == "R3"
    assert record["notifications_sent"] == 1
    assert record["alerts"][0]["status"] == "resolved"


def test_late_web_alert_does_not_absorb_pending_host_down(tmp_path):
    correlator = Path(__file__).resolve().parents[1]
    fixtures = correlator / "tests" / "fixtures" / "alerts"
    database, web = json.loads(
        (fixtures / "cr2-dung-mysql-web-loi.json").read_text(encoding="utf-8")
    )
    host_down, _ = json.loads(
        (fixtures / "cr3-tat-vm2-vm3.json").read_text(encoding="utf-8")
    )
    topology = load_topology(correlator / "topology.yml")
    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    client = app.test_client()
    now = 100.0
    assessments = []

    def resolve(alerts, topo):
        assessment = find_root_cause(alerts, topo)
        assessments.append((assessment["rule"], assessment["root_cause"]))
        return assessment

    log_path = tmp_path / "incidents.jsonl"
    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=resolve,
        send_message=lambda message: True,
        log_path=log_path,
        clock=lambda: now,
    )
    app.extensions["correlation_runtime"] = runtime

    assert client.post("/webhook", json=database).status_code == 200
    now = 160.0
    runtime.poll()
    assert assessments == [("R3", "db")]

    now = 170.0
    assert client.post("/webhook", json=host_down).status_code == 200
    assert b"correlator_open_incidents 2.0" in client.get("/metrics").data

    now = 180.0
    assert client.post("/webhook", json=web).status_code == 200
    assert b"correlator_open_incidents 2.0" in client.get("/metrics").data

    now = 230.0
    runtime.poll()
    assert assessments == [("R3", "db"), ("R2", "vm-web")]
    assert b"correlator_notifications_sent_total 2.0" in client.get("/metrics").data

    resolved_host = {**host_down["alerts"][0], "status": "resolved"}
    response = client.post("/webhook", json={"version": "4", "alerts": [resolved_host]})
    assert response.status_code == 200
    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["rule"] == "R2"
    assert [alert["scenario"] for alert in record["alerts"]] == ["AS-04"]


@pytest.mark.parametrize("alertname", ["MySQLExporterCannotConnect", "OtherDatabaseAlert", None])
def test_as07_exporter_warning_is_skipped_before_opening_incident(tmp_path, alertname):
    """Check the exporter warning and other AS-07 alerts outside the R3 contract."""
    correlator = Path(__file__).resolve().parents[1]
    fixture = correlator / "tests" / "fixtures" / "alerts" / "cr2-dung-mysql.json"
    critical = json.loads(fixture.read_text(encoding="utf-8"))[0]["alerts"][0]
    labels = {**critical["labels"]}
    if alertname is None:
        del labels["alertname"]
    else:
        labels["alertname"] = alertname
    if alertname == "MySQLExporterCannotConnect":
        labels["severity"] = "warning"
    excluded = {**critical, "fingerprint": "excluded-as07", "labels": labels}

    app = create_app(
        config_override={"INCIDENT_LOG_PATH": str(tmp_path / "incidents.jsonl")}
    )
    client = app.test_client()

    response = client.post("/webhook", json={"version": "4", "alerts": [excluded]})
    assert response.status_code == 200

    result = response.json["results"][0]
    assert result["status"] == "skipped"
    assert result["skip_reason"] == "excluded_alert"
    assert result["raw"] == excluded
    assert b"correlator_open_incidents 0.0" in client.get("/metrics").data

    response = client.post("/webhook", json={"version": "4", "alerts": [critical]})
    assert response.status_code == 200
    assert response.json["results"][0]["status"] == "located"
    assert b"correlator_open_incidents 1.0" in client.get("/metrics").data


@pytest.mark.parametrize("failed_web_attempts", [2, 4], ids=["pending", "exhausted"])
def test_cr10_database_opens_separately_when_web_delivery_fails(
    tmp_path, failed_web_attempts
):
    correlator = Path(__file__).resolve().parents[1]
    fixtures = correlator / "tests" / "fixtures" / "alerts"
    database, web = json.loads(
        (fixtures / "cr2-dung-mysql-web-loi.json").read_text(encoding="utf-8")
    )
    topology = load_topology(correlator / "topology.yml")
    app = create_app(locate=topology.locate, skip_reason=topology.skip_reason)
    client = app.test_client()
    now = 0.0
    web_attempts = []
    delivered = []

    def send(message):
        if "Sự cố Web" in message.splitlines()[0]:
            web_attempts.append(message)
            if len(web_attempts) <= failed_web_attempts:
                return False
        delivered.append(message)
        return True

    runtime = build_correlation_runtime(
        registry=app.extensions["correlator_registry"],
        topology=topology,
        resolve_root_cause=find_root_cause,
        send_message=send,
        log_path=tmp_path / "incidents.jsonl",
        clock=lambda: now,
    )
    app.extensions["correlation_runtime"] = runtime

    assert client.post("/webhook", json=web).status_code == 200
    failed_at = [60.0, 65.0, 80.0, 125.0][:failed_web_attempts]
    for now in failed_at:
        runtime.poll()

    now = failed_at[-1] + 5.0
    response = client.post("/webhook", json=database)
    assert response.status_code == 200
    assert response.json["results"][0]["status"] == "located"
    assert b"correlator_open_incidents 2.0" in client.get("/metrics").data

    if failed_web_attempts == 2:
        now = 80.0
        runtime.poll()
        assert delivered[0].startswith("[FIRING][CRITICAL] Sự cố Web – vm-web")

    now = failed_at[-1] + 65.0
    runtime.poll()
    assert delivered[-1].startswith("[FIRING][CRITICAL] Sự cố Database – vm-db")
    assert len(delivered) == (2 if failed_web_attempts == 2 else 1)
    assert len(set(web_attempts)) == 1
    assert all("vm-db" not in message for message in web_attempts)

    metrics = client.get("/metrics").data
    assert b'correlator_incidents_total{rule="R4"} 1.0' in metrics
    assert b'correlator_incidents_total{rule="R3"} 1.0' in metrics
    lost = 1 if failed_web_attempts == 4 else 0
    assert f"correlator_notification_failures_total {lost}.0".encode() in metrics


def test_cr9_raw_warning_is_sent_to_telegram_without_an_incident(tmp_path, monkeypatch):
    correlator = Path(__file__).resolve().parents[1]
    fixture = correlator / "tests" / "fixtures" / "alerts" / "cr2-dung-mysql.json"
    critical = json.loads(fixture.read_text(encoding="utf-8"))[0]["alerts"][0]
    warning = {
        **critical,
        "fingerprint": "mysql-exporter-warning",
        "labels": {
            **critical["labels"],
            "alertname": "MySQLExporterCannotConnect",
            "severity": "warning",
        },
        "annotations": {"description": "TCP 3306 vẫn mở <probe & exporter>"},
    }
    requests = []

    def fake_urlopen(request, *, timeout):
        requests.append((request, timeout))
        return BytesIO(b'{"ok":true,"result":{"message_id":12}}')

    monkeypatch.setattr(telegram, "urlopen", fake_urlopen)
    log_path = tmp_path / "incidents.jsonl"
    app = create_app(
        config_override={
            "INCIDENT_LOG_PATH": log_path,
            "TELEGRAM_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "test-chat",
        }
    )
    client = app.test_client()

    response = client.post("/webhook", json={"version": "4", "alerts": [warning]})
    assert response.status_code == 200
    assert response.json["results"][0] == {
        "index": 0,
        "status": "skipped",
        "skip_reason": "excluded_alert",
        "raw": warning,
    }
    [(request, timeout)] = requests
    assert request.get_method() == "POST"
    assert request.full_url == "https://api.telegram.org/bottest-token/sendMessage"
    assert timeout == 5
    body = json.loads(request.data)
    assert body["chat_id"] == "test-chat"
    header, raw = body["text"].split("\n", 1)
    assert header == "[FIRING][WARNING] MySQLExporterCannotConnect – vm-db"
    assert json.loads(raw) == warning

    metrics = client.get("/metrics").data
    assert b"correlator_open_incidents 0.0" in metrics
    assert b'correlator_incidents_total{rule=' not in metrics
    assert b"correlator_notifications_sent_total 1.0" in metrics
    assert not log_path.exists()
