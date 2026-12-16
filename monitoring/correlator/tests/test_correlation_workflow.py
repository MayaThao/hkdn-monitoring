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
    assert messages[0].startswith("[CRITICAL] Sự cố vm-db")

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
    assert messages[1].startswith("[RESOLVED] Sự cố vm-db")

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
    assert messages[0].startswith("[CRITICAL] Sự cố vm-db")
    restart_notice = "Sự cố được dựng lại sau khi dịch vụ khởi động lại."
    assert (restart_notice in messages[0]) is replayed


@pytest.mark.parametrize(
    ("resolved_at", "attempts", "expected_rule"),
    [(130.0, 0, None), (170.0, 1, "R2")],
)
def test_recovery_requires_a_successfully_sent_initial_message(
    tmp_path, resolved_at, attempts, expected_rule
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
    workflow.record(
        {**alert, "status": "resolved"},
        now=resolved_at,
        timestamp="2026-12-15T10:01:00Z",
    )
    workflow.poll(now=200.0, timestamp="2026-12-15T10:02:00Z")

    assert len(messages) == attempts
    assert all(not message.startswith("[RESOLVED]") for message in messages)
    assert registry.get_sample_value("correlator_notification_failures_total") == attempts
    record = json.loads(log_path.read_text(encoding="utf-8"))
    assert record["rule"] == expected_rule
    assert record["notifications_sent"] == 0
