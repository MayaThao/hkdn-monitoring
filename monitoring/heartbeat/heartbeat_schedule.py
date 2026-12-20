
"""
N4.7 - RD-2 Heartbeat Schedule
Group 2 - Chung Tieu Phi

Determine the heartbeat alerting window
according to RD-2 specification v0.3.
"""

import json

from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


DEFAULT_CONFIG_PATH = Path(__file__).with_name("config.json")


def load_config(config_path=DEFAULT_CONFIG_PATH):
    """Load heartbeat configuration from JSON."""

    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


class HeartbeatSchedule:
    """Manage the daily heartbeat alerting window."""

    def __init__(self, config_path=DEFAULT_CONFIG_PATH):

        config = load_config(config_path)
        schedule = config["schedule"]

        self.timezone = ZoneInfo(schedule["timezone"])

        self.start_time = time.fromisoformat(
            schedule["start_time"]
        )

        self.end_time = time.fromisoformat(
            schedule["end_time"]
        )

        self.start_grace_minutes = schedule[
            "start_grace_minutes"
        ]

        self.end_grace_minutes = schedule[
            "end_grace_minutes"
        ]

        self.validate_schedule()

    def validate_schedule(self):
        """Validate daily schedule configuration."""

        if self.start_time.tzinfo is not None:
            raise ValueError(
                "start_time must be a local time"
            )

        if self.end_time.tzinfo is not None:
            raise ValueError(
                "end_time must be a local time"
            )

        if self.start_time >= self.end_time:
            raise ValueError(
                "start_time must be before end_time"
            )

        for value in (
            self.start_grace_minutes,
            self.end_grace_minutes,
        ):
            if type(value) is not int or value < 0:
                raise ValueError(
                    "Grace periods must be non-negative integers"
                )

        start, end = self.get_alerting_window()

        if start >= end:
            raise ValueError(
                "Invalid alerting window"
            )

    def to_local_time(self, now=None):
        """Convert an aware timestamp to configured timezone."""

        if now is None:
            now = datetime.now(timezone.utc)

        if now.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone"
            )

        return now.astimezone(self.timezone)

    def get_alerting_window(self, now=None):
        """Return the daily alerting start and end timestamps."""

        local_now = self.to_local_time(now)

        start = datetime.combine(
            local_now.date(),
            self.start_time,
            tzinfo=self.timezone,
        )

        end = datetime.combine(
            local_now.date(),
            self.end_time,
            tzinfo=self.timezone,
        )

        alerting_start = start + timedelta(
            minutes=self.start_grace_minutes
        )

        alerting_end = end - timedelta(
            minutes=self.end_grace_minutes
        )

        return alerting_start, alerting_end

    def is_alerting_enabled(self, now=None):
        """Return True only within the daily alerting window."""

        local_now = self.to_local_time(now)

        start, end = self.get_alerting_window(
            local_now
        )

        return start <= local_now < end
