
"""
N4.7 - RD-2 Heartbeat Core
Group 2 - Chung Tieu Phi

Check Alertmanager API and classify Watchdog status.
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


urlopen = build_opener(NoRedirectHandler()).open


# RD-2 draft parameters
ALERTMANAGER_URL = "http://100.88.182.70:9093"
CHECK_INTERVAL = 30
API_TIMEOUT = 5
FAILURE_THRESHOLD = 3
STALE_THRESHOLD = 150
REMINDER_INTERVAL = 1800


# Heartbeat statuses
OK = "OK"
STALE = "STALE"
UNREACHABLE = "UNREACHABLE"


def classify_watchdog(
    alerts,
    now=None,
    stale_threshold=STALE_THRESHOLD,
):
    """Classify Watchdog from Alertmanager API data."""

    if now is None:
        now = datetime.now(timezone.utc)

    if not isinstance(alerts, list):
        return STALE

    for alert in alerts:
        if not isinstance(alert, dict):
            continue

        labels = alert.get("labels")
        status = alert.get("status")

        if not isinstance(labels, dict):
            continue

        if not isinstance(status, dict):
            continue

        if labels.get("alertname") != "Watchdog":
            continue

        if status.get("state") != "active":
            continue

        updated_at = alert.get("updatedAt")

        if not isinstance(updated_at, str):
            continue

        try:
            updated_time = datetime.fromisoformat(
                updated_at.replace("Z", "+00:00")
            )

            if updated_time.tzinfo is None:
                continue

            age = (now - updated_time).total_seconds()

        except (ValueError, TypeError, OverflowError):
            continue

        if -1 <= age <= stale_threshold:
            return OK

    return STALE


def check_heartbeat(
    base_url=ALERTMANAGER_URL,
    timeout=API_TIMEOUT,
    stale_threshold=STALE_THRESHOLD,
):
    """Query Alertmanager and return heartbeat status."""

    query = urlencode({
        "filter": 'alertname="Watchdog"'
    })

    url = (
        f"{base_url.rstrip('/')}"
        f"/api/v2/alerts?{query}"
    )

    try:
        with urlopen(url, timeout=timeout) as response:
            if response.status != 200:
                return UNREACHABLE

            alerts = json.loads(response.read())

    except HTTPError as exc:
        exc.close()
        return UNREACHABLE

    except (URLError, TimeoutError, OSError, HTTPException):
        return UNREACHABLE

    except (ValueError, TypeError):
        return STALE

    return classify_watchdog(
        alerts,
        stale_threshold=stale_threshold,
    )


@dataclass
class HeartbeatState:
    """Manage consecutive failures and incident events."""

    failure_threshold: int = FAILURE_THRESHOLD
    reminder_interval: int = REMINDER_INTERVAL

    failure_count: int = 0
    incident_active: bool = False

    last_ok: datetime | None = None
    first_failure: datetime | None = None
    last_notification: datetime | None = None

    def __post_init__(self):
        if self.failure_threshold < 1:
            raise ValueError(
                "failure_threshold must be positive"
            )

        if self.reminder_interval <= 0:
            raise ValueError(
                "reminder_interval must be positive"
            )

    def process_result(self, status, now=None):
        """Process one heartbeat result."""

        if status not in (OK, STALE, UNREACHABLE):
            raise ValueError("Invalid heartbeat status")

        if now is None:
            now = datetime.now(timezone.utc)

        if now.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone"
            )

        # Successful heartbeat
        if status == OK:
            event = None

            if self.incident_active:
                event = self.build_event(
                    "RECOVERY",
                    status,
                    now,
                )

            self.last_ok = now
            self.reset_incident()

            return event

        # Failed heartbeat
        if self.failure_count == 0:
            self.first_failure = now

        self.failure_count += 1

        # Open a new incident
        if not self.incident_active:

            if self.failure_count >= self.failure_threshold:
                self.incident_active = True
                self.last_notification = now

                return self.build_event(
                    "INCIDENT",
                    status,
                    now,
                )

            return None

        # Existing incident: prevent duplicate events
        elapsed = (
            now - self.last_notification
        ).total_seconds()

        if elapsed >= self.reminder_interval:
            self.last_notification = now

            return self.build_event(
                "REMINDER",
                status,
                now,
            )

        return None

    def reset_incident(self):
        """Reset incident state but preserve last OK."""

        self.failure_count = 0
        self.incident_active = False
        self.first_failure = None
        self.last_notification = None

    def build_event(self, event_type, status, now):
        """Build event data for Telegram integration."""

        duration = None

        if self.first_failure is not None:
            duration = int(
                (now - self.first_failure).total_seconds()
            )

        return {
            "event": event_type,
            "status": status,
            "timestamp": now.isoformat(),
            "failure_count": self.failure_count,
            "last_ok": (
                self.last_ok.isoformat()
                if self.last_ok is not None
                else None
            ),
            "first_failure": (
                self.first_failure.isoformat()
                if self.first_failure is not None
                else None
            ),
            "duration_seconds": duration,
        }

def format_message(event: dict) -> str:
    """Format a heartbeat event for Telegram delivery."""

    if not isinstance(event, dict):
        raise ValueError("Invalid heartbeat event")

    event_type = event.get("event")
    status = event.get("status", "UNKNOWN")
    timestamp = event.get("timestamp", "Unknown")
    last_ok = event.get("last_ok") or "Chưa ghi nhận"
    failure_count = event.get("failure_count", 0)
    duration = event.get("duration_seconds")

    if duration is None:
        duration_text = "Chưa xác định"
    else:
        minutes, seconds = divmod(
            max(0, int(duration)), 60
        )

        duration_text = (
            f"{minutes} phút {seconds} giây"
        )

    error_descriptions = {
        "UNREACHABLE": (
            "Không kết nối được Alertmanager trên VM1"
        ),
        "STALE": (
            "Watchdog không tồn tại hoặc đã quá hạn"
        ),
    }

    possible_causes = {
        "UNREACHABLE": (
            "VM1 ngừng, Alertmanager dừng "
            "hoặc mất kết nối Tailscale"
        ),
        "STALE": (
            "Prometheus dừng, rule Watchdog lỗi "
            "hoặc mất kết nối tới Alertmanager"
        ),
    }

    error_description = error_descriptions.get(
        status, status
    )

    cause = possible_causes.get(
        status, "Chưa xác định"
    )

    if event_type == "INCIDENT":
        lines = [
            "[HEARTBEAT] INCIDENT",
            "[CRITICAL] Mất tín hiệu hệ thống giám sát",
            f"Lỗi: {status} - {error_description}",
            f"OK lần cuối: {last_ok}",
            f"Số lần thất bại liên tiếp: {failure_count}",
            f"Có thể do: {cause}",
        ]

    elif event_type == "REMINDER":
        lines = [
            "[HEARTBEAT] REMINDER",
            "Sự cố Heartbeat vẫn chưa được khôi phục",
            f"Lỗi: {status} - {error_description}",
            f"OK lần cuối: {last_ok}",
            f"Số lần thất bại liên tiếp: {failure_count}",
            f"Thời gian gián đoạn: {duration_text}",
            f"Có thể do: {cause}",
        ]

    elif event_type == "RECOVERY":
        lines = [
            "[HEARTBEAT] RECOVERY",
            "Hệ thống giám sát đã khôi phục",
            "Trạng thái: OK",
            f"Thời gian gián đoạn: {duration_text}",
        ]

    elif event_type == "SCHEDULE_END":
        lines = [
            "[HEARTBEAT] SCHEDULE_END",
            "Ngừng theo dõi theo lịch, sự cố chưa khôi phục",
            f"OK lần cuối: {last_ok}",
            f"Thời gian gián đoạn: {duration_text}",
        ]

    else:
        raise ValueError(
            f"Unsupported heartbeat event: {event_type}"
        )

    lines.extend([
        f"Thời điểm: {timestamp}",
        "Gửi từ: heartbeat trên vm-web",
    ])

    return "\n".join(lines)
