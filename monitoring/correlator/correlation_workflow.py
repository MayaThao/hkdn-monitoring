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
    format_combined_recovery_message,
    format_incident_message,
    format_recovery_message,
)
from monitoring.correlator.incident_notifier import IncidentNotifier

logger = logging.getLogger(__name__)
RETRY_DELAYS = (5.0, 15.0, 45.0)


@dataclass
class IncidentHistory:
    opened_at: str
    opened_at_tick: float
    root_cause: Mapping[str, object] | None = None
    notification_times: list[str] = field(default_factory=list)
    rebuilt_after_restart: bool = False


@dataclass(frozen=True)
class PendingNotification:
    incident: Incident
    message: str
    due_at: float
    attempt: int
    closes_incident: bool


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
        self._early_recoveries: dict[str, tuple[Incident, float, str]] = {}
        self._pending_notifications: dict[str, PendingNotification] = {}

    def record(
        self,
        alert: Mapping[str, object],
        *,
        now: float,
        timestamp: str,
        replayed: bool = False,
    ) -> CorrelationResult:
        # Assess expired windows before adding the incoming alert.
        self._assess_due_incidents(now=now, timestamp=timestamp)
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

        # A resolved alert can cancel a pending firing retry before it is sent.
        self._deliver_due_notifications(now=now, timestamp=timestamp)
        return result

    def poll(self, *, now: float, timestamp: str) -> None:
        self._assess_due_incidents(now=now, timestamp=timestamp)
        self._deliver_due_notifications(now=now, timestamp=timestamp)

    def _assess_due_incidents(self, *, now: float, timestamp: str) -> None:
        for assessment in self._service.correlate_due(now, self._resolver):
            incident = assessment.incident
            history = self._history[incident.incident_id]
            history.root_cause = assessment.root_cause

            if assessment.root_cause.get("rule") is None:
                continue

            message = format_incident_message(
                incident,
                assessment.root_cause,
                dashboard_url=self._dashboard_url,
                rebuilt_after_restart=history.rebuilt_after_restart,
            )
            self._attempt_delivery(
                incident, message, now=now, timestamp=timestamp
            )

    def _deliver_due_notifications(self, *, now: float, timestamp: str) -> None:
        for incident_id, (incident, closed_at, resolved_at) in list(
            self._early_recoveries.items()
        ):
            if now < incident.window_deadline:
                continue

            history = self._history[incident_id]
            if history.root_cause is None:
                try:
                    # The original firing alerts are retained in the incident.
                    history.root_cause = self._resolver(list(incident.alerts.values()))
                except Exception:
                    logger.exception(
                        "Could not resolve closed incident %s", incident_id
                    )
                    continue
                self._service.record_assessment(history.root_cause)

            message = format_combined_recovery_message(
                incident,
                history.root_cause,
                opened_at=history.opened_at,
                resolved_at=resolved_at,
                duration_seconds=closed_at - history.opened_at_tick,
            )
            del self._early_recoveries[incident_id]
            self._attempt_delivery(
                incident,
                message,
                now=now,
                timestamp=timestamp,
                closes_incident=True,
            )

        for incident_id, pending in list(self._pending_notifications.items()):
            if now < pending.due_at:
                continue

            del self._pending_notifications[incident_id]
            self._attempt_delivery(
                pending.incident,
                pending.message,
                now=now,
                timestamp=timestamp,
                attempt=pending.attempt,
                closes_incident=pending.closes_incident,
            )

        self._flush_logs()

    def _attempt_delivery(
        self,
        incident: Incident,
        message: str,
        *,
        now: float,
        timestamp: str,
        attempt: int = 1,
        closes_incident: bool = False,
    ) -> None:
        incident_id = incident.incident_id
        history = self._history[incident_id]

        if self._notifier.deliver(message):
            history.notification_times.append(timestamp)
            if not closes_incident:
                incident.notification_sent = True
                incident.notified_root_cause = history.root_cause
        else:
            logger.warning(
                "Notification delivery failed for %s (attempt %s/%s)",
                incident_id,
                attempt,
                len(RETRY_DELAYS) + 1,
            )
            if attempt <= len(RETRY_DELAYS):
                self._pending_notifications[incident_id] = PendingNotification(
                    incident=incident,
                    message=message,
                    due_at=now + RETRY_DELAYS[attempt - 1],
                    attempt=attempt + 1,
                    closes_incident=closes_incident,
                )
                return

        if closes_incident:
            self._pending_logs[incident_id] = (incident, self._history.pop(incident_id))

    def _finish(self, incident: Incident, *, now: float, timestamp: str) -> None:
        incident_id = incident.incident_id
        self._pending_notifications.pop(incident_id, None)
        history = self._history[incident_id]

        if not incident.notification_sent:
            self._early_recoveries[incident_id] = (incident, now, timestamp)
            return

        message = format_recovery_message(
            incident,
            history.root_cause or {},
            duration_seconds=now - history.opened_at_tick,
        )
        self._attempt_delivery(
            incident,
            message,
            now=now,
            timestamp=timestamp,
            closes_incident=True,
        )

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