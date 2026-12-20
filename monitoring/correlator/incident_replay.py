from collections.abc import Mapping
from datetime import datetime


def is_replayed_firing(
    alert: Mapping[str, object],
    *,
    restarted_at: datetime,
) -> bool:
    """Identify a firing alert that began before the restart."""
    if alert.get("status") != "firing":
        return False

    starts_at = alert.get("startsAt")
    if not isinstance(starts_at, str) or restarted_at.utcoffset() is None:
        return False

    try:
        started = datetime.fromisoformat(starts_at)
    except ValueError:
        return False

    if started.utcoffset() is None:
        return False

    return started < restarted_at