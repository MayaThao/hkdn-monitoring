
"""
N4.7 - RD-2 Heartbeat Engine
Group 2 - Chung Tieu Phi

Integrate heartbeat checking, incident state,
daily schedule and temporary overrides.
"""

from datetime import datetime, timezone

from monitoring.heartbeat.heartbeat_core import (
    OK,
    STALE,
    UNREACHABLE,
    HeartbeatState,
    check_heartbeat,
    format_message,
)

from monitoring.heartbeat.heartbeat_schedule import (
    DEFAULT_CONFIG_PATH,
    HeartbeatSchedule,
    load_config,
)

from monitoring.heartbeat.heartbeat_overrides import (
    DEFAULT_OVERRIDE_DIR,
    HeartbeatOverrides,
)


class HeartbeatEngine:
    """Coordinate one complete heartbeat cycle."""

    def __init__(
        self,
        config_path=DEFAULT_CONFIG_PATH,
        override_dir=DEFAULT_OVERRIDE_DIR,
    ):
        self.config = load_config(config_path)

        self.schedule = HeartbeatSchedule(
            config_path=config_path
        )

        self.overrides = HeartbeatOverrides(
            schedule=self.schedule,
            override_dir=override_dir,
        )

        self.state = HeartbeatState(
            failure_threshold=self.config[
                "failure_threshold"
            ],
            reminder_interval=self.config[
                "reminder_interval_seconds"
            ],
        )

        self.previous_alerting_enabled = False
        self.previous_reason = None
        self.previous_check = None

    def process_result(self, status, now=None):
        """Process a heartbeat result with schedule rules."""

        if status not in (OK, STALE, UNREACHABLE):
            raise ValueError("Invalid heartbeat status")

        if now is None:
            now = datetime.now(timezone.utc)

        if now.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone"
            )

        local_now = self.schedule.to_local_time(now)

        enabled, reason = self.overrides.evaluate(
            local_now
        )

        event = None

        # Clear stale incidents if the previous
        # daily window was missed between checks.
        if self.previous_check is not None:
            previous_local = self.schedule.to_local_time(
                self.previous_check
            )

            if (
                previous_local.date() != local_now.date()
                and self.previous_reason != "FORCED_ACTIVE"
            ):
                self.state.reset_incident()

        if enabled:
            if not self.previous_alerting_enabled:
                self.state.reset_incident()

            event = self.state.process_result(
                status,
                now=now,
            )

        else:
            # Send one final event when monitoring
            # ends according to the schedule.
            if (
                self.previous_alerting_enabled
                and self.state.incident_active
                and reason == "OUTSIDE_SCHEDULE"
                and status !=OK
            ):
                event = self.state.build_event(
                    "SCHEDULE_END",
                    status,
                    now,
                )

            self.state.reset_incident()

            # Continue tracking the latest successful
            # heartbeat even outside alerting hours.
            if status == OK:
                self.state.last_ok = now

        # Format all heartbeat notification events.
        if event is not None:
            event["message"] = format_message(event)

        self.previous_alerting_enabled = enabled
        self.previous_reason = reason
        self.previous_check = now



        return {
            "status": status,
            "checked_at": now.isoformat(),
            "alerting_enabled": enabled,
            "alerting_reason": reason,
            "failure_count": self.state.failure_count,
            "incident_active": self.state.incident_active,
            "event": event,
            "metrics": {
                "heartbeat_last_check_timestamp_seconds":
                    now.timestamp(),

                "heartbeat_status":
                    1 if status == OK else 0,

                "heartbeat_alerting_enabled":
                    1 if enabled else 0,
            },
        }

    def run_cycle(self):
        """Check Alertmanager and process one cycle."""

        status = check_heartbeat(
            base_url=self.config["alertmanager_url"],
            timeout=self.config["api_timeout_seconds"],
            stale_threshold=self.config[
                "stale_threshold_seconds"
            ],
        )

        return self.process_result(status)
