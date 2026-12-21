import logging
from collections import deque
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from monitoring.correlator.alert_state import AlertState, AlertUpdate, alert_key
from monitoring.correlator.incident import AlertKey, Incident
from monitoring.correlator.incident_manager import IncidentManager
from monitoring.correlator.incident_metrics import IncidentMetrics

logger = logging.getLogger(__name__)
RECENTLY_CLOSED_SECONDS = 600.0

ResolveRootCause = Callable[
    [list[dict[str, object]]],
    Mapping[str, object],
]


@dataclass(frozen=True)
class IncidentAssessment:
    incident: Incident
    root_cause: Mapping[str, object]


@dataclass(frozen=True)
class CorrelationResult:
    status: AlertUpdate
    closed_incident: Incident | None = None
    incident: Incident | None = None
    absorbed_incident_ids: tuple[str, ...] = ()


class CorrelationService:
    """Process a normalized alert that has been located in the topology."""

    def __init__(
        self,
        incidents: IncidentManager,
        metrics: IncidentMetrics | None = None,
    ) -> None:
        self._alerts = AlertState()
        self._incidents = incidents
        self._metrics = metrics
        self._recently_closed: set[AlertKey] = set()
        self._closed_expirations: deque[tuple[float, AlertKey]] = deque()

    def record(
        self,
        alert: Mapping[str, object],
        received_at: float,
    ) -> CorrelationResult:
        self._expire_closed_alerts(received_at)
        key = alert_key(alert)
        if key is None:
            return CorrelationResult(status="invalid")

        if alert.get("status") == "firing" and key in self._recently_closed:
            return CorrelationResult(status="duplicate")

        status = self._alerts.record(alert)

        if status == "firing":
            incident, absorbed = self._incidents.assign_firing(key, alert, received_at)
            self._update_open_incidents()
            return CorrelationResult(
                status=status,
                incident=incident,
                absorbed_incident_ids=absorbed,
            )

        if status == "resolved":
            closed_incident = self._incidents.resolve(key)
            if closed_incident is not None:
                self._alerts.discard(closed_incident.alerts)
                expires_at = received_at + RECENTLY_CLOSED_SECONDS
                self._recently_closed.update(closed_incident.alerts)
                self._closed_expirations.extend(
                    (expires_at, closed_key) for closed_key in closed_incident.alerts
                )
                self._update_open_incidents()
                return CorrelationResult(
                    status=status,
                    closed_incident=closed_incident,
                )

        return CorrelationResult(status=status)

    def correlate_due(
        self,
        now: float,
        resolve_root_cause: ResolveRootCause,
    ) -> list[IncidentAssessment]:
        self._expire_closed_alerts(now)
        assessments = []

        for incident in self._incidents.take_due(now):
            try:
                result = resolve_root_cause(incident.alerts_for_correlation())
            except Exception:
                incident.correlation_started = False
                logger.exception(
                    "Root cause resolution failed for %s",
                    incident.incident_id,
                )
                continue

            incident.root_cause = result
            self.record_assessment(result)
            assessments.append(
                IncidentAssessment(incident=incident, root_cause=result)
            )

        return assessments

    def record_assessment(self, result: Mapping[str, object]) -> None:
        rule = result.get("rule")
        if self._metrics is not None and isinstance(rule, str):
            self._metrics.incidents.labels(rule=rule).inc()

    def _expire_closed_alerts(self, now: float) -> None:
        while self._closed_expirations and self._closed_expirations[0][0] <= now:
            _, key = self._closed_expirations.popleft()
            self._recently_closed.remove(key)

    def _update_open_incidents(self) -> None:
        if self._metrics is not None:
            self._metrics.open_incidents.set(self._incidents.open_incident_count)