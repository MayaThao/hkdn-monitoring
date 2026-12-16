import logging
from collections.abc import Callable

from monitoring.correlator.incident_metrics import IncidentMetrics


logger = logging.getLogger(__name__)


class IncidentNotifier:
    """Send an incident notification and record the delivery result."""

    def __init__(
        self,
        send_message: Callable[[str], bool],
        metrics: IncidentMetrics,
    ) -> None:
        self._send_message = send_message
        self._metrics = metrics

    def deliver(self, message: str) -> bool:
        try:
            sent = self._send_message(message)
        except Exception as exc:
            logger.warning("Incident notification failed: %s", type(exc).__name__)
            self._metrics.notification_failures.inc()
            return False

        if not sent:
            self._metrics.notification_failures.inc()
            return False

        self._metrics.notifications_sent.inc()
        return True