from collections.abc import Iterable, Mapping
from typing import Literal


AlertUpdate = Literal["firing", "resolved", "duplicate", "ignored", "invalid"]


def alert_key(alert: Mapping[str, object]) -> tuple[str, str] | None:
    """Return the key for one occurrence of an alert."""
    fingerprint = alert.get("fingerprint")
    starts_at = alert.get("startsAt")

    if not isinstance(fingerprint, str) or not fingerprint.strip():
        return None
    if not isinstance(starts_at, str) or not starts_at.strip():
        return None

    return fingerprint, starts_at


class AlertState:
    """Track the state of each alert occurrence."""

    def __init__(self) -> None:
        self._states: dict[tuple[str, str], Literal["firing", "resolved"]] = {}

    def record(self, alert: Mapping[str, object]) -> AlertUpdate:
        key = alert_key(alert)
        if key is None:
            return "invalid"

        previous = self._states.get(key)
        status = alert.get("status")

        if status == "firing":
            if previous is not None:
                return "duplicate"

            self._states[key] = "firing"
            return "firing"

        if status == "resolved":
            if previous is None:
                return "ignored"
            if previous == "resolved":
                return "duplicate"

            self._states[key] = "resolved"
            return "resolved"

        return "invalid"

    def discard(self, keys: Iterable[tuple[str, str]]) -> None:
        """Release alert keys after their incident closes."""
        for key in keys:
            self._states.pop(key, None)