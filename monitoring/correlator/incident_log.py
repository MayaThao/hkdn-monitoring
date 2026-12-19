import json
from collections.abc import Mapping, Sequence
from pathlib import Path

from monitoring.correlator.incident import Incident


def append_incident_log(
    path: Path,
    incident: Incident,
    *,
    opened_at: str,
    root_cause: Mapping[str, object],
    notification_times: Sequence[str],
) -> None:
    """Append one JSON record with the incident and its sent notifications."""
    entry = {
        "incident_id": incident.incident_id,
        "opened_at": opened_at,
        "rule": root_cause.get("rule"),
        "root_cause": root_cause.get("root_cause"),
        "alerts": [
            {
                "fingerprint": alert.get("fingerprint"),
                "scenario": alert.get("scenario"),
                "startsAt": alert.get("startsAt"),
                "status": alert["status"],
            }
            for alert in incident.alerts_with_current_status()
        ],
        "notification_times": list(notification_times),
        "notifications_sent": len(notification_times),
    }

    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")