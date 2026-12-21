
"""
N4.7 - RD-2 Heartbeat Notification
Group 2 - Chung Tieu Phi

Manage notification delivery, retry and duplicate prevention.
"""

import logging
from datetime import datetime, timedelta, timezone


LOGGER = logging.getLogger(__name__)

RETRY_INTERVAL = 30


class HeartbeatNotification:
    """Manage heartbeat notification delivery."""

    def __init__(
        self,
        send_telegram,
        retry_interval=RETRY_INTERVAL,
    ):
        if not callable(send_telegram):
            raise TypeError("send_telegram must be callable")

        if retry_interval <= 0:
            raise ValueError("retry_interval must be positive")

        self.send_telegram = send_telegram
        self.retry_interval = retry_interval

        self.pending_event = None
        self.next_retry_at = None
        self.last_sent_event = None
        self.last_processed_event = None

    @staticmethod
    def event_key(event):
        """Identify a notification event."""

        return (
            event["event"],
            event["timestamp"],
        )

    def clear_pending(self):
        """Remove a pending notification."""

        self.pending_event = None
        self.next_retry_at = None

    def process_result(self, result, now=None):
        """Process notification delivery for one heartbeat cycle."""

        if now is None:
            now = datetime.fromisoformat(
                result["checked_at"]
            )

        if now.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone"
            )

        now = now.astimezone(timezone.utc)

        event = result.get("event")
        enabled = result["alerting_enabled"]

        # Cancel outdated notifications outside alerting hours.
        if not enabled:
            self.clear_pending()

            if (
                event is None
                or not (
                    event["event"] == "SCHEDULE_END"
                    or (
                        event["event"] == "RECOVERY"
                        and result["alerting_reason"] == "OUTSIDE_SCHEDULE"
                    )
                )
                or result["alerting_reason"] not in (
                    "OUTSIDE_SCHEDULE", "PAUSED"
                )
            ):
                return None

        # Cancel outdated incident notifications after recovery.
        if (
            self.pending_event is not None
            and self.pending_event["event"]
            in ("INCIDENT", "REMINDER")
            and not result["incident_active"]
        ):
            self.clear_pending()

        # Accept a new notification event.
        if event is not None:
            key = self.event_key(event)

            if key != self.last_processed_event:
                self.last_processed_event = key

                # Do not replace an unsent incident with a reminder.
                keep_incident = (
                    self.pending_event is not None
                    and self.pending_event["event"] == "INCIDENT"
                    and event["event"] == "REMINDER"
                )

                if not keep_incident:
                    self.pending_event = dict(event)
                    self.next_retry_at = now

        if self.pending_event is None:
            return None

        # Do not retry before the configured interval.
        if (
            self.next_retry_at is not None
            and now < self.next_retry_at
        ):
            return None

        pending = self.pending_event
        key = self.event_key(pending)

        # Avoid resending a confirmed successful event.
        if key == self.last_sent_event:
            self.clear_pending()
            return None

        LOGGER.info("Heartbeat Bot API call at %s", datetime.now(timezone.utc).isoformat())
        try:
            success = (
                self.send_telegram(
                    pending["message"]
                ) is True
            )

        except Exception as error:
            LOGGER.warning(
                "Heartbeat notification failed: %s",
                type(error).__name__,
            )
            success = False

        if success:
            self.last_sent_event = key

            LOGGER.info(
                "Heartbeat notification sent: %s",
                pending["event"],
            )

            self.clear_pending()
            return True

        LOGGER.warning(
            "Heartbeat notification failed: %s",
            pending["event"],
        )

        # Final notifications outside the schedule
        # are one-time notification attempts.
        if pending["event"] == "SCHEDULE_END" or not enabled:
            self.clear_pending()
            return False

        self.next_retry_at = now + timedelta(
            seconds=self.retry_interval
        )

        return False
