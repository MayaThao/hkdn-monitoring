from collections.abc import Mapping
from dataclasses import dataclass, field

AlertKey = tuple[str, str]


@dataclass
class Incident:
    incident_id: str
    window_deadline: float
    alerts: dict[AlertKey, dict[str, object]] = field(default_factory=dict)
    active_keys: set[AlertKey] = field(default_factory=set)
    correlation_started: bool = False
    notification_sent: bool = False
    root_cause: Mapping[str, object] | None = None

    def add_firing(self, key: AlertKey, alert: Mapping[str, object]) -> None:
        self.alerts[key] = dict(alert)
        self.active_keys.add(key)

    def mark_resolved(self, key: AlertKey) -> None:
        self.active_keys.discard(key)

    def alerts_for_correlation(self) -> list[dict[str, object]]:
        """Return the original firing snapshots, including alerts that resolved later."""
        return [dict(alert) for alert in self.alerts.values()]

    def alerts_with_current_status(self) -> list[dict[str, object]]:
        return [
            {
                **alert,
                "status": "firing" if key in self.active_keys else "resolved",
            }
            for key, alert in self.alerts.items()
        ]

    @property
    def is_resolved(self) -> bool:
        return bool(self.alerts) and not self.active_keys
