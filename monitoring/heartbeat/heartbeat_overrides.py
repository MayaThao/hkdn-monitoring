
"""
N4.7 - RD-2 Heartbeat Schedule Overrides
Group 2 - Chung Tieu Phi
"""

import logging

from datetime import datetime, timedelta, timezone
from pathlib import Path

from monitoring.heartbeat.heartbeat_schedule import (
    HeartbeatSchedule,
)


LOGGER = logging.getLogger(__name__)

DEFAULT_OVERRIDE_DIR = Path("/etc/heartbeat")


class HeartbeatOverrides:
    """Manage temporary heartbeat schedule overrides."""

    def __init__(
        self,
        schedule=None,
        override_dir=DEFAULT_OVERRIDE_DIR,
    ):
        self.schedule = schedule or HeartbeatSchedule()
        self.override_dir = Path(override_dir)

        self.override_modified_at = {
            "pause-until": None,
            "active-until": None,
        }

        self.previous_overrides = {
            "pause-until": None,
            "active-until": None,
        }

    def read_override(self, name, now):
        """Read and validate an override file."""

        self.override_modified_at[name] = None

        path = self.override_dir / name

        try:
            with path.open("r", encoding="utf-8") as file:
                content = file.read().strip()
                stat = path.stat()

            if not content:
                raise ValueError("Empty override file")

            expires_at = datetime.fromisoformat(
                content.replace("Z", "+00:00")
            )

            if expires_at.utcoffset() is None:
                raise ValueError(
                    "Expiration must include timezone"
                )

            expires_at = self.schedule.to_local_time(
                expires_at
            )

            local_now = self.schedule.to_local_time(now)

            # Use file modification time as the
            # portable proxy for creation time.
            created_at = datetime.fromtimestamp(
                stat.st_mtime,
                tz=timezone.utc,
            )

            created_at = self.schedule.to_local_time(
                created_at
            )

            if expires_at <= created_at:
                raise ValueError(
                    "Expiration must be after file timestamp"
                )

            if name == "pause-until":
                latest_end = datetime.combine(
                    created_at.date(),
                    self.schedule.end_time,
                    tzinfo=self.schedule.timezone,
                )

                if expires_at > latest_end:
                    raise ValueError(
                        "pause-until exceeds VM1 shutdown time"
                    )

            elif name == "active-until":
                latest_end = created_at + timedelta(
                    hours=48
                )

                if expires_at > latest_end:
                    raise ValueError(
                        "active-until exceeds 48 hours"
                    )

            if expires_at <= local_now:
                return None

            self.override_modified_at[name] = created_at

            return expires_at

        except FileNotFoundError:
            return None

        except (OSError, ValueError, OverflowError) as error:
            LOGGER.error(
                "Invalid override %s: %s",
                name,
                error,
            )

            return None

    def log_transition(self, name, expires_at):
        """Log override activation and termination."""

        previous = self.previous_overrides[name]

        if previous == expires_at:
            return

        if previous is not None:
            LOGGER.info(
                "Override ended: %s",
                name,
            )

        if expires_at is not None:
            LOGGER.info(
                "Override activated: %s until %s",
                name,
                expires_at.isoformat(),
            )

        self.previous_overrides[name] = expires_at

    def evaluate(self, now=None):
        """Return effective alerting status and reason."""

        local_now = self.schedule.to_local_time(now)

        pause_until = self.read_override(
            "pause-until",
            local_now,
        )

        active_until = self.read_override(
            "active-until",
            local_now,
        )

        self.log_transition(
            "pause-until",
            pause_until,
        )

        self.log_transition(
            "active-until",
            active_until,
        )

        if pause_until is not None and active_until is not None:
            LOGGER.warning(
                "Override conflict: pause-until=%s, active-until=%s; "
                "pause-until takes precedence",
                pause_until.isoformat(),
                active_until.isoformat(),
            )

        if pause_until is not None:
            return False, "PAUSED"

        if active_until is not None:
            return True, "FORCED_ACTIVE"

        enabled = self.schedule.is_alerting_enabled(
            local_now
        )

        if enabled:
            return True, "SCHEDULE_ACTIVE"

        return False, "OUTSIDE_SCHEDULE"
