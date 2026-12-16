import logging
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from monitoring.correlator.correlation_service import (
    CorrelationResult,
    CorrelationService,
    ResolveRootCause,
)
from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_log import append_incident_log
from monitoring.correlator.incident_messages import (
    format_incident_message,
    format_recovery_message,
)
from monitoring.correlator.incident_notifier import IncidentNotifier


logger = logging.getLogger(__name__)


@dataclass
class IncidentHistory:
    opened_at: str
    opened_at_tick: float
    root_cause: Mapping[str, object] | None = None
    notification_times: list[str] = field(default_factory=list)
    rebuilt_after_restart: bool = False


class CorrelationWorkflow:
    def __init__(
        self,
        service: CorrelationService,
        notifier: IncidentNotifier,
        resolver: ResolveRootCause,
        *,
        log_path: Path,
        dashboard_url: str | None = None,
    ) -> None:
        self._service = service
        self._notifier = notifier
        self._resolver = resolver
        self._log_path = log_path
        self._dashboard_url = dashboard_url
        self._history: dict[str, IncidentHistory] = {}
        self._pending_logs: dict[str, tuple[Incident, IncidentHistory]] = {}

    def record(
        self,
        alert: Mapping[str, object],
        *,
        now: float,
        timestamp: str,
        replayed: bool = False,
    ) -> CorrelationResult:
        self.poll(now=now, timestamp=timestamp)
        result = self._service.record(alert, received_at=now)

        if result.incident is not None:
            incident_id = result.incident.incident_id
            if incident_id not in self._history:
                self._history[incident_id] = IncidentHistory(
                    opened_at=timestamp,
                    opened_at_tick=now,
                )
            history = self._history[incident_id]
            history.rebuilt_after_restart |= replayed
            for absorbed_id in result.absorbed_incident_ids:
                absorbed = self._history.pop(absorbed_id)
                history.rebuilt_after_restart |= absorbed.rebuilt_after_restart

        if result.closed_incident is not None:
            self._finish(result.closed_incident, now=now, timestamp=timestamp)

        return result

    def poll(self, *, now: float, timestamp: str) -> None:
        self._flush_logs()

        for assessment in self._service.correlate_due(now, self._resolver):
            history = self._history[assessment.incident.incident_id]
            history.root_cause = assessment.root_cause

            if assessment.root_cause.get("rule") is None:
                continue

            message = format_incident_message(
                assessment.incident,
                assessment.root_cause,
                dashboard_url=self._dashboard_url,
                rebuilt_after_restart=history.rebuilt_after_restart,
            )
            if self._notifier.deliver(message):
                assessment.incident.notification_sent = True
                history.notification_times.append(timestamp)

    def _finish(self, incident: Incident, *, now: float, timestamp: str) -> None:
        history = self._history.pop(incident.incident_id)
        root_cause = history.root_cause or {}

        if history.notification_times:
            message = format_recovery_message(
                incident,
                root_cause,
                duration_seconds=now - history.opened_at_tick,
            )
            if self._notifier.deliver(message):
                history.notification_times.append(timestamp)

        self._pending_logs[incident.incident_id] = (incident, history)
        self._flush_logs()

    def _flush_logs(self) -> None:
        for incident_id, (incident, history) in list(self._pending_logs.items()):
            try:
                append_incident_log(
                    self._log_path,
                    incident,
                    opened_at=history.opened_at,
                    root_cause=history.root_cause or {},
                    notification_times=history.notification_times,
                )
            except OSError:
                logger.exception("Could not write log for %s", incident_id)
                continue

            del self._pending_logs[incident_id]
