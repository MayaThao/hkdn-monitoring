from collections.abc import Callable, Mapping
from itertools import count

from monitoring.correlator.incident import AlertKey, Incident


SelectIncidents = Callable[
    [tuple[Incident, ...], Mapping[str, object]],
    Incident | tuple[Incident, ...] | None,
]


class IncidentManager:
    """Gom các alert firing đã qua bước khử trùng vào sự cố."""

    def __init__(
        self,
        select_incident: SelectIncidents,
        window_seconds: float = 60.0,
    ) -> None:
        self._select_incident = select_incident
        self._window_seconds = window_seconds
        self._incident_ids = count(1)
        self._open_incidents: dict[str, Incident] = {}
        self._alert_incidents: dict[AlertKey, Incident] = {}

    def add_firing(
        self,
        key: AlertKey,
        alert: Mapping[str, object],
        received_at: float,
    ) -> Incident:
        incident, _ = self.assign_firing(key, alert, received_at)
        return incident

    def assign_firing(
        self,
        key: AlertKey,
        alert: Mapping[str, object],
        received_at: float,
    ) -> tuple[Incident, tuple[str, ...]]:
        matches = self._select_incident(
            tuple(self._open_incidents.values()),
            alert,
        )
        if isinstance(matches, Incident):
            matches = (matches,)

        absorbed = []
        if matches:
            assessed = tuple(match for match in matches if match.root_cause is not None)
            # Attach only the incoming alert to an assessed incident. A separate
            # incident in its window still needs to be assessed on its own.
            pending = () if assessed else tuple(
                match for match in matches
                if not match.correlation_started and received_at < match.window_deadline
            )
            incident = min(
                assessed or pending or matches,
                key=lambda match: match.window_deadline,
            )
            for other in pending:
                if other is incident:
                    continue
                incident.alerts.update(other.alerts)
                incident.active_keys.update(other.active_keys)
                for active_key in other.active_keys:
                    self._alert_incidents[active_key] = incident
                del self._open_incidents[other.incident_id]
                absorbed.append(other.incident_id)
        else:
            incident = Incident(
                incident_id=f"incident-{next(self._incident_ids)}",
                window_deadline=received_at + self._window_seconds,
            )
            self._open_incidents[incident.incident_id] = incident

        incident.add_firing(key, alert)
        self._alert_incidents[key] = incident
        return incident, tuple(absorbed)

    def resolve(self, key: AlertKey) -> Incident | None:
        incident = self._alert_incidents.pop(key, None)
        if incident is None:
            return None

        incident.mark_resolved(key)
        if not incident.is_resolved:
            return None

        del self._open_incidents[incident.incident_id]
        return incident

    def take_due(self, now: float) -> list[Incident]:
        """Trả mỗi sự cố đang mở một lần khi cửa sổ gom kết thúc."""
        due = []

        for incident in self._open_incidents.values():
            if now >= incident.window_deadline and not incident.correlation_started:
                incident.correlation_started = True
                due.append(incident)

        return due

    @property
    def open_incident_count(self) -> int:
        return len(self._open_incidents)
