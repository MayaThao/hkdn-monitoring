import pytest
from prometheus_client import CollectorRegistry

from monitoring.correlator.incident_metrics import IncidentMetrics
from monitoring.correlator.incident_notifier import IncidentNotifier


@pytest.mark.parametrize(
    ("outcome", "expected_sent", "expected_failures"),
    [
        ("success", 1, 0),
        ("failure", 0, 1),
        ("exception", 0, 1),
    ],
)
def test_notifier_records_delivery_outcome(
    outcome, expected_sent, expected_failures
):
    registry = CollectorRegistry()
    messages = []

    def send_message(message):
        messages.append(message)
        if outcome == "exception":
            raise RuntimeError("simulated delivery failure")
        return outcome == "success"

    notifier = IncidentNotifier(send_message, IncidentMetrics(registry))

    assert notifier.deliver("Sự cố vm-db") is (outcome == "success")
    assert messages == ["Sự cố vm-db"]
    assert registry.get_sample_value(
        "correlator_notifications_sent_total"
    ) == expected_sent
    assert registry.get_sample_value(
        "correlator_notification_failures_total"
    ) == expected_failures