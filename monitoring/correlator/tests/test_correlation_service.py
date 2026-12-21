from monitoring.correlator.correlation_service import CorrelationService
from monitoring.correlator.incident_manager import IncidentManager

from prometheus_client import CollectorRegistry

from monitoring.correlator.incident_metrics import IncidentMetrics

def test_service_deduplicates_and_returns_closed_incident_once():
    def select_first_open(incidents, alert):
        return incidents[0] if incidents else None

    manager = IncidentManager(select_incident=select_first_open)
    service = CorrelationService(manager)

    host_down = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "status": "firing",
    }
    scrape_failure = {
        "fingerprint": "scrape-failure",
        "startsAt": "2026-12-15T10:01:10Z",
        "status": "firing",
    }

    assert service.record(host_down, received_at=100.0).status == "firing"
    assert service.record(host_down, received_at=110.0).status == "duplicate"
    assert service.record(scrape_failure, received_at=170.0).status == "firing"

    resolved_host = {**host_down, "status": "resolved"}
    partial = service.record(resolved_host, received_at=180.0)
    assert partial.status == "resolved"
    assert partial.closed_incident is None

    resolved_scrape = {**scrape_failure, "status": "resolved"}
    final = service.record(resolved_scrape, received_at=190.0)
    assert final.status == "resolved"
    assert final.closed_incident is not None
    assert final.closed_incident.is_resolved
    assert len(final.closed_incident.alerts) == 2

    replay = service.record(resolved_scrape, received_at=200.0)
    assert replay.status == "ignored"
    assert replay.closed_incident is None

def test_resolver_runs_once_at_deadline_with_original_firing_alerts():
    def select_first_open(incidents, alert):
        return incidents[0] if incidents else None

    service = CorrelationService(IncidentManager(select_first_open))
    host_down = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "scenario": "AS-04",
        "status": "firing",
    }
    database_down = {
        "fingerprint": "database-down",
        "startsAt": "2026-12-15T10:00:10Z",
        "scenario": "AS-07",
        "status": "firing",
    }
    calls = []

    def resolver(alerts):
        calls.append({alert["scenario"]: alert["status"] for alert in alerts})
        return {"rule": "R3", "root_cause": "db"}

    service.record(host_down, received_at=100.0)
    service.record(database_down, received_at=110.0)
    service.record({**host_down, "status": "resolved"}, received_at=120.0)

    assert service.correlate_due(159.9, resolver) == []
    assert calls == []

    assessments = service.correlate_due(160.0, resolver)

    assert len(assessments) == 1
    assert assessments[0].root_cause["rule"] == "R3"
    assert calls == [{"AS-04": "firing", "AS-07": "firing"}]
    assert assessments[0].incident.root_cause == assessments[0].root_cause

    assert service.correlate_due(170.0, resolver) == []
    assert len(calls) == 1


def test_resolver_failure_can_retry_on_next_poll():
    service = CorrelationService(
        IncidentManager(select_incident=lambda incidents, alert: None)
    )
    service.record(
        {
            "fingerprint": "host-down",
            "startsAt": "2026-12-15T10:00:00Z",
            "status": "firing",
        },
        received_at=100.0,
    )
    attempts = []

    def resolver(alerts):
        attempts.append(alerts)
        if len(attempts) == 1:
            raise RuntimeError("temporary resolver failure")
        return {"rule": "R2", "root_cause": "vm-db"}

    assert service.correlate_due(160.0, resolver) == []

    assessments = service.correlate_due(161.0, resolver)

    assert len(assessments) == 1
    assert assessments[0].root_cause["root_cause"] == "vm-db"
    assert len(attempts) == 2
    assert service.correlate_due(162.0, resolver) == []

def test_service_updates_incident_metrics_through_lifecycle():
    registry = CollectorRegistry()
    service = CorrelationService(
        IncidentManager(select_incident=lambda incidents, alert: None),
        metrics=IncidentMetrics(registry),
    )
    firing = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "status": "firing",
    }

    service.record(firing, received_at=100.0)
    assert registry.get_sample_value("correlator_open_incidents") == 1

    duplicate = service.record(firing, received_at=110.0)
    assert duplicate.status == "duplicate"
    assert registry.get_sample_value("correlator_open_incidents") == 1

    def resolver(alerts):
        return {"rule": "R2", "root_cause": "vm-db"}

    assert len(service.correlate_due(160.0, resolver)) == 1
    assert service.correlate_due(161.0, resolver) == []
    assert registry.get_sample_value(
        "correlator_incidents_total", {"rule": "R2"}
    ) == 1

    resolved = service.record({**firing, "status": "resolved"}, received_at=170.0)
    assert resolved.closed_incident is not None
    assert registry.get_sample_value("correlator_open_incidents") == 0


def test_closed_firing_is_ignored_until_retry_window_expires():
    service = CorrelationService(IncidentManager(lambda incidents, alert: ()))
    firing = {
        "fingerprint": "host-down",
        "startsAt": "2026-12-15T10:00:00Z",
        "status": "firing",
    }
    opened = service.record(firing, received_at=100).incident
    final = service.record({**firing, "status": "resolved"}, received_at=170)
    assert final.closed_incident is opened

    duplicate = service.record(firing, received_at=769.9)
    assert duplicate.status == "duplicate"
    assert duplicate.incident is None

    new_firing = {**firing, "startsAt": "2026-12-15T10:05:00Z"}
    assert service.record(new_firing, received_at=769.9).status == "firing"

    expired = service.record(firing, received_at=770)
    assert expired.status == "firing"
    assert expired.incident is not opened
