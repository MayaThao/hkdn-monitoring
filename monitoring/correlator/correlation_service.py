import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from monitoring.correlator.alert_state import AlertState, AlertUpdate, alert_key
from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_manager import IncidentManager
from monitoring.correlator.incident_metrics import IncidentMetrics

logger = logging.getLogger(__name__)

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

@dataclass(frozen=True)
class CorrelationResult:
    status: AlertUpdate
    closed_incident: Incident | None = None
    incident: Incident | None = None

class CorrelationService:
    """Process a normalized alert that has been located in the topology."""

    def __init__(self, incidents: IncidentManager) -> None:
        self._alerts = AlertState()
        self._incidents = incidents

    def record(
        self,
        alert: Mapping[str, object],
        received_at: float,
    ) -> CorrelationResult:
        key = alert_key(alert)
        if key is None:
            return CorrelationResult(status="invalid")

        status = self._alerts.record(alert)

        if status == "firing":
            incident = self._incidents.add_firing(key, alert, received_at)
            self._update_open_incidents()
            return CorrelationResult(status=status, incident=incident)

        if status == "resolved":
            closed_incident = self._incidents.resolve(key)
            if closed_incident is not None:
                self._alerts.discard(closed_incident.alerts)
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

            rule = result.get("rule")
            if self._metrics is not None and isinstance(rule, str):
                self._metrics.incidents.labels(rule=rule).inc()

            assessments.append(
                IncidentAssessment(incident=incident, root_cause=result)
            )

        return assessments

    def __init__(
        self,
        incidents: IncidentManager,
        metrics: IncidentMetrics | None = None,
    ) -> None:
        self._alerts = AlertState()
        self._incidents = incidents
        self._metrics = metrics

    def _update_open_incidents(self) -> None:
        if self._metrics is not None:
            self._metrics.open_incidents.set(self._incidents.open_incident_count)