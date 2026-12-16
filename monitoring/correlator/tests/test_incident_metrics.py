from prometheus_client import CollectorRegistry

from monitoring.correlator.incident_metrics import IncidentMetrics


def test_incident_metrics_are_registered_with_expected_values():
    registry = CollectorRegistry()
    metrics = IncidentMetrics(registry)

    metrics.incidents.labels(rule="R2").inc()
    metrics.notifications_sent.inc(2)
    metrics.notification_failures.inc()
    metrics.open_incidents.inc(2)
    metrics.open_incidents.dec()

    assert registry.get_sample_value(
        "correlator_incidents_total", {"rule": "R2"}
    ) == 1
    assert registry.get_sample_value("correlator_notifications_sent_total") == 2
    assert registry.get_sample_value(
        "correlator_notification_failures_total"
    ) == 1
    assert registry.get_sample_value("correlator_open_incidents") == 1