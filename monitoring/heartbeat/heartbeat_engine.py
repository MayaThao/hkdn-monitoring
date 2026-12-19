
"""
N4.7 - RD-2 Heartbeat Engine
Group 2 - Chung Tieu Phi

Integrate heartbeat checking, incident state,
daily schedule and temporary overrides.
"""

import logging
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


LOGGER = logging.getLogger(__name__)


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

        self.startup_pending = True

        self.previous_alerting_enabled = False
        self.previous_reason = None
        self.previous_check = None
        self.previous_active_until = None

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

        active_until = self.overrides.previous_overrides[
            "active-until"
        ]

        # Clear stale incidents if the previous
        # daily window was missed between checks.
        if self.previous_check is not None:
            previous_local = self.schedule.to_local_time(
                self.previous_check
            )

            if previous_local.date() != local_now.date():
                current_start, _ = (
                    self.schedule.get_alerting_window(local_now)
                )

                continuous_override = (
                    self.previous_reason == "FORCED_ACTIVE"
                    and self.previous_active_until is not None
                    and (
                        self.previous_active_until >= local_now
                        or (
                            reason == "FORCED_ACTIVE"
                            and self.overrides.override_modified_at[
                                "active-until"
                            ] is not None
                            and self.overrides.override_modified_at[
                                "active-until"
                            ] <= self.previous_active_until
                        )
                        or (
                            reason == "SCHEDULE_ACTIVE"
                            and self.previous_active_until >= current_start
                        )
                    )
                )

                if (
                    not continuous_override
                    and self.previous_reason == "FORCED_ACTIVE"
                    and self.previous_active_until is not None
                    and reason == "FORCED_ACTIVE"
                ):
                    modified_at = self.overrides.override_modified_at[
                        "active-until"
                    ]

                    window_start, window_end = (
                        self.schedule.get_alerting_window(
                            self.previous_active_until
                        )
                    )

                    continuous_override = (
                        modified_at is not None
                        and window_start
                        <= self.previous_active_until
                        <= modified_at
                        <= window_end
                    )

                if not continuous_override:
                    self.state.reset_incident()

            # Detect a gap between consecutive active overrides.
            if (
                self.previous_reason == "FORCED_ACTIVE"
                and self.previous_active_until is not None
                and reason == "FORCED_ACTIVE"
            ):
                modified_at = self.overrides.override_modified_at[
                    "active-until"
                ]

                if (
                    modified_at is not None
                    and modified_at > self.previous_active_until
                ):
                    window_start, window_end = (
                        self.schedule.get_alerting_window(
                            self.previous_active_until
                        )
                    )

                    schedule_covers_gap = (
                        window_start
                        <= self.previous_active_until
                        <= modified_at
                        <= window_end
                    )

                    if not schedule_covers_gap:
                        self.state.reset_incident()

            # Detect an expired override followed by a gap
            # before the current daily alerting window.
            if (
                self.previous_reason == "FORCED_ACTIVE"
                and self.previous_active_until is not None
                and reason == "SCHEDULE_ACTIVE"
            ):
                current_start, _ = (
                    self.schedule.get_alerting_window(local_now)
                )

                if self.previous_active_until < current_start:
                    self.state.reset_incident()

        if enabled:
            if not self.previous_alerting_enabled:
                self.state.reset_incident()

            event = self.state.process_result(
                status,
                now=now,
            )

        else:
            # RD-2 v0.6: finalize an open incident
            # whenever the alerting window closes.
            if self.previous_alerting_enabled:
                end_reason = reason

                if (
                    reason == "OUTSIDE_SCHEDULE"
                    and self.previous_reason == "FORCED_ACTIVE"
                ):
                    end_reason = "ACTIVE_OVERRIDE_ENDED"

                LOGGER.info(
                    "Heartbeat alerting ended: reason=%s",
                    end_reason,
                )

                if self.state.incident_active:
                    if status == OK and reason == "OUTSIDE_SCHEDULE":
                        event = self.state.process_result(status, now=now)
                    else:
                        event = self.state.build_event(
                            "SCHEDULE_END",
                            status,
                            now,
                        )
                        event["end_reason"] = end_reason

            self.state.reset_incident()

            # Continue tracking the latest successful
            # heartbeat even outside alerting hours.
            if status == OK:
                self.state.last_ok = now

        # RD-2 v0.5: identify an incident after restart.
        if status == OK:
            self.startup_pending = False

        if event is not None:
            if event["event"] == "INCIDENT":
                event["after_restart"] = self.startup_pending
                self.startup_pending = False

            event["message"] = format_message(event)

        self.previous_alerting_enabled = enabled
        self.previous_reason = reason
        self.previous_check = now
        self.previous_active_until = active_until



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
