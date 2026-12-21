import json
import pytest
from prometheus_client import CollectorRegistry

from monitoring.correlator.correlation_service import CorrelationService
from monitoring.correlator.correlation_workflow import CorrelationWorkflow
from monitoring.correlator.incident_manager import IncidentManager
from monitoring.correlator.incident_metrics import IncidentMetrics
from monitoring.correlator.incident_notifier import IncidentNotifier


def test_workflow_sends_one_incident_and_one_recovery_and_logs_once(tmp_path):
    metrics = IncidentMetrics(CollectorRegistry())
    messages = []
    log_path = tmp_path / "incidents.jsonl"

    def select_first_open(incidents, alert):
        return incidents[0] if incidents else None

    def send_message(message):
        messages.append(message)
        return True

    def resolver(alerts):
        return {
            "rule": "R2",
            "root_cause": "vm-db",
            "title": "Sự cố vm-db",
            "severity": "critical",
        }

    workflow = CorrelationWorkflow(
        CorrelationService(IncidentManager(select_first_open), metrics),
        IncidentNotifier(send_message, metrics),
        resolver,
        log_path=log_path,
    )
    host_down = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "scenario": "AS-04",
        "status": "firing",
    }
    late_alert = {
        "fingerprint": "exporter-down",
        "startsAt": "2026-12-15T10:01:10Z",
        "scenario": "AS-09",
        "status": "firing",
    }

    workflow.record(host_down, now=100.0, timestamp="2026-12-15T10:00:00Z")
    workflow.poll(now=159.9, timestamp="2026-12-15T10:00:59Z")
    assert messages == []

    workflow.poll(now=160.0, timestamp="2026-12-15T10:01:00Z")
    workflow.record(late_alert, now=170.0, timestamp="2026-12-15T10:01:10Z")
    assert len(messages) == 1
    assert messages[0].startswith("[FIRING][CRITICAL] Sự cố vm-db")

    workflow.record(
        {**host_down, "status": "resolved"},
        now=180.0,
        timestamp="2026-12-15T10:01:20Z",
    )
    assert len(messages) == 1
    assert not log_path.exists()

    resolved_late = {**late_alert, "status": "resolved"}
    workflow.record(resolved_late, now=190.0, timestamp="2026-12-15T10:01:30Z")
    workflow.record(resolved_late, now=191.0, timestamp="2026-12-15T10:01:31Z")

    assert len(messages) == 2
    assert messages[1].startswith("[RESOLVED][CRITICAL] Sự cố vm-db")

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["rule"] == "R2"
    assert record["root_cause"] == "vm-db"
    assert record["opened_at"] == "2026-12-15T10:00:00Z"
    assert record["notifications_sent"] == 2
    assert record["notification_times"] == [
        "2026-12-15T10:01:00Z",
        "2026-12-15T10:01:30Z",
    ]
    assert {alert["status"] for alert in record["alerts"]} == {"resolved"}

@pytest.mark.parametrize("replayed", [False, True])
def test_only_replayed_incident_has_restart_notice(tmp_path, replayed):
    metrics = IncidentMetrics(CollectorRegistry())
    messages = []

    def send_message(message):
        messages.append(message)
        return True

    workflow = CorrelationWorkflow(
        CorrelationService(
            IncidentManager(select_incident=lambda incidents, alert: None),
            metrics,
        ),
        IncidentNotifier(send_message, metrics),
        lambda alerts: {
            "rule": "R2",
            "root_cause": "vm-db",
            "title": "Sự cố vm-db",
            "severity": "critical",
        },
        log_path=tmp_path / "incidents.jsonl",
    )
    alert = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-16T09:58:00Z",
        "scenario": "AS-04",
        "status": "firing",
    }

    workflow.record(
        alert,
        now=100.0,
        timestamp="2026-12-16T10:00:00Z",
        replayed=replayed,
    )
    workflow.poll(now=160.0, timestamp="2026-12-16T10:01:00Z")

    assert len(messages) == 1
    restart_notice = "Sự cố được dựng lại sau khi dịch vụ khởi động lại."
    assert (restart_notice in messages[0]) is replayed


@pytest.mark.parametrize(
    ("resolved_at", "combined_at", "initial_attempts"),
    [(130.0, 160.0, 0), (170.0, 170.0, 1)],
)
def test_failed_notification_is_counted_when_incident_closes(
    tmp_path, resolved_at, combined_at, initial_attempts
):
    messages = []
    log_path = tmp_path / "incidents.jsonl"

    def fail_delivery(message):
        messages.append(message)
        return False

    registry = CollectorRegistry()
    metrics = IncidentMetrics(registry)
    workflow = CorrelationWorkflow(
        CorrelationService(IncidentManager(lambda incidents, alert: ())),
        IncidentNotifier(fail_delivery, metrics),
        lambda alerts: {"rule": "R2", "root_cause": "vm-db"},
        log_path=log_path,
    )
    alert = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "scenario": "AS-04",
        "status": "firing",
    }

    workflow.record(alert, now=100.0, timestamp="2026-12-15T10:00:00Z")

    # Ca resolved muộn đã thử gửi tin sự cố ở deadline.
    if initial_attempts:
        workflow.poll(now=160.0, timestamp="2026-12-15T10:01:00Z")
        assert len(messages) == 1
        assert messages[0].startswith("[FIRING][WARNING]")

    resolved_timestamp = (
        "2026-12-15T10:00:30Z" if resolved_at == 130.0 else "2026-12-15T10:01:10Z"
    )
    workflow.record(
        {**alert, "status": "resolved"},
        now=resolved_at,
        timestamp=resolved_timestamp,
    )

    for offset, combined_attempts in [(0, 1), (5, 2), (20, 3), (65, 4)]:
        workflow.poll(
            now=combined_at + offset,
            timestamp="2026-12-15T10:03:00Z",
        )
        assert len(messages) == initial_attempts + combined_attempts
        lost = registry.get_sample_value("correlator_notification_failures_total")
        assert lost == (1 if combined_attempts == 4 else 0)
        if combined_attempts < 4:
            assert not log_path.exists()

    combined_messages = messages[initial_attempts:]
    assert len(set(combined_messages)) == 1
    assert combined_messages[0].startswith("[RESOLVED]")
    assert "đã xảy ra và tự khôi phục" in combined_messages[0]

    workflow.poll(now=300.0, timestamp="2026-12-15T10:03:20Z")
    assert len(messages) == initial_attempts + 4
    assert registry.get_sample_value(
        "correlator_notification_failures_total"
    ) == 1
    assert registry.get_sample_value("correlator_notifications_sent_total") == 0

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["rule"] == "R2"
    assert record["notifications_sent"] == 0

def test_incident_send_retries_with_backoff(tmp_path):
    registry = CollectorRegistry()
    metrics = IncidentMetrics(registry)
    attempts = []

    def send(message):
        attempts.append(message)
        return len(attempts) == 4

    workflow = CorrelationWorkflow(
        CorrelationService(IncidentManager(lambda incidents, alert: ()), metrics),
        IncidentNotifier(send, metrics),
        lambda alerts: {
            "rule": "R2",
            "root_cause": "vm-db",
            "severity": "critical",
        },
        log_path=tmp_path / "incidents.jsonl",
    )
    alert = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-16T10:00:00Z",
        "scenario": "AS-04",
        "status": "firing",
    }
    workflow.record(alert, now=100.0, timestamp="2026-12-16T10:00:00Z")

    checkpoints = [
        (160.0, "2026-12-16T10:01:00Z", 1),
        (164.0, "2026-12-16T10:01:04Z", 1),
        (165.0, "2026-12-16T10:01:05Z", 2),
        (179.0, "2026-12-16T10:01:19Z", 2),
        (180.0, "2026-12-16T10:01:20Z", 3),
        (224.0, "2026-12-16T10:02:04Z", 3),
        (225.0, "2026-12-16T10:02:05Z", 4),
        (300.0, "2026-12-16T10:03:20Z", 4),
    ]
    for now, timestamp, expected_attempts in checkpoints:
        workflow.poll(now=now, timestamp=timestamp)
        assert len(attempts) == expected_attempts, f"Unexpected attempts at {now}"

    assert len(set(attempts)) == 1
    assert registry.get_sample_value("correlator_notification_failures_total") == 0
    assert registry.get_sample_value("correlator_notifications_sent_total") == 1

def test_recovery_replaces_unsent_incident_notification(tmp_path):
    registry = CollectorRegistry()
    metrics = IncidentMetrics(registry)
    attempts = []
    log_path = tmp_path / "incidents.jsonl"

    def send(message):
        attempts.append(message)
        return len(attempts) > 2

    workflow = CorrelationWorkflow(
        CorrelationService(IncidentManager(lambda incidents, alert: ()), metrics),
        IncidentNotifier(send, metrics),
        lambda alerts: {
            "rule": "R3",
            "root_cause": "db",
            "title": "Sự cố Database vm-db",
            "description": "Database trên vm-db không nhận kết nối",
            "affected": ["web"],
            "severity": "critical",
        },
        log_path=log_path,
    )
    alert = {
        "fingerprint": "mysql-down",
        "startsAt": "2026-12-16T10:00:00Z",
        "scenario": "AS-07",
        "status": "firing",
    }

    workflow.record(alert, now=100.0, timestamp="2026-12-16T10:00:00Z")
    workflow.poll(now=160.0, timestamp="2026-12-16T10:01:00Z")
    assert len(attempts) == 1
    assert attempts[0].startswith("[FIRING][CRITICAL]")
    workflow.poll(now=165.0, timestamp="2026-12-16T10:01:05Z")
    assert attempts == [attempts[0], attempts[0]]

    workflow.record(
        {**alert, "status": "resolved"},
        now=170.0,
        timestamp="2026-12-16T10:01:10Z",
    )
    assert len(attempts) == 3
    combined = attempts[2]
    assert combined.startswith("[RESOLVED][CRITICAL]")
    assert "đã xảy ra và tự khôi phục" in combined
    assert "Nguyên nhân gốc: Database trên vm-db" in combined
    assert "Ảnh hưởng: web" in combined
    assert "1 phút 10 giây" in combined

    workflow.poll(now=230.0, timestamp="2026-12-16T10:02:10Z")
    assert len(attempts) == 3
    assert registry.get_sample_value("correlator_notification_failures_total") == 0
    assert registry.get_sample_value("correlator_notifications_sent_total") == 1
    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["rule"] == "R3"
    assert record["notifications_sent"] == 1