from prometheus_client import CollectorRegistry, Counter, Gauge


class IncidentMetrics:
    """Prometheus metrics for incident correlation and notifications."""

    def __init__(self, registry: CollectorRegistry) -> None:
        self.incidents = Counter(
            "correlator_incidents",
            "Incidents counted by root-cause rule.",
            labelnames=("rule",),
            registry=registry,
        )
        self.notifications_sent = Counter(
            "correlator_notifications_sent",
            "Correlator notifications sent successfully.",
            registry=registry,
        )
        self.notification_failures = Counter(
            "correlator_notification_failures",
            "Correlator notifications lost after all delivery attempts.",
            registry=registry,
        )
        self.open_incidents = Gauge(
            "correlator_open_incidents",
            "Current number of open incidents.",
            registry=registry,
        )