
"""
N4.7 - RD-2 Heartbeat Notification Unit Tests
Group 2 - Chung Tieu Phi

Test notification delivery, retry and duplicate prevention.
"""

import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock

from monitoring.heartbeat.heartbeat_notification import (
    HeartbeatNotification,
)


class TestHeartbeatNotification(unittest.TestCase):

    def setUp(self):
        self.now = datetime.fromisoformat(
            "2026-12-16T17:00:00+07:00"
        )

        self.sender = Mock(return_value=True)

        self.notification = HeartbeatNotification(
            send_telegram=self.sender,
            retry_interval=30,
        )

    def make_result(
        self,
        event_type=None,
        seconds=0,
        enabled=True,
        reason="SCHEDULE_ACTIVE",
        incident_active=True,
    ):
        now = self.now + timedelta(seconds=seconds)

        event = None

        if event_type is not None:
            event = {
                "event": event_type,
                "timestamp": now.isoformat(),
                "message": f"[HEARTBEAT] {event_type}",
            }

        return {
            "checked_at": now.isoformat(),
            "alerting_enabled": enabled,
            "alerting_reason": reason,
            "incident_active": incident_active,
            "event": event,
        }

    def test_75_send_success(self):
        result = self.make_result("INCIDENT")

        sent = self.notification.process_result(result)

        self.assertTrue(sent)
        self.sender.assert_called_once_with(
            "[HEARTBEAT] INCIDENT"
        )
        self.assertIsNone(
            self.notification.pending_event
        )

    def test_76_no_duplicate_successful_event(self):
        result = self.make_result("INCIDENT")

        self.notification.process_result(result)
        self.notification.process_result(result)

        self.assertEqual(self.sender.call_count, 1)

    def test_77_keep_pending_after_failure(self):
        self.sender.return_value = False

        result = self.make_result("INCIDENT")

        sent = self.notification.process_result(result)

        self.assertFalse(sent)
        self.assertIsNotNone(
            self.notification.pending_event
        )
        self.assertEqual(
            self.notification.pending_event["event"],
            "INCIDENT",
        )

    def test_78_no_retry_before_30_seconds(self):
        self.sender.return_value = False

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        sent = self.notification.process_result(
            self.make_result(seconds=29)
        )

        self.assertIsNone(sent)
        self.assertEqual(self.sender.call_count, 1)

    def test_79_retry_success_after_30_seconds(self):
        self.sender.side_effect = [False, True]

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        sent = self.notification.process_result(
            self.make_result(seconds=30)
        )

        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 2)
        self.assertIsNone(
            self.notification.pending_event
        )

    def test_80_retry_again_after_failure(self):
        self.sender.side_effect = [
            False,
            False,
            True,
        ]

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        self.notification.process_result(
            self.make_result(seconds=30)
        )

        self.notification.process_result(
            self.make_result(seconds=59)
        )

        self.assertEqual(self.sender.call_count, 2)

        sent = self.notification.process_result(
            self.make_result(seconds=60)
        )

        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 3)
        self.assertIsNone(
            self.notification.pending_event
        )

    def test_81_sender_exception(self):
        self.sender.side_effect = TimeoutError(
            "Telegram timeout"
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_notification",
            level="WARNING",
        ):
            sent = self.notification.process_result(
                self.make_result("INCIDENT")
            )

        self.assertFalse(sent)
        self.assertIsNotNone(
            self.notification.pending_event
        )

    def test_82_cancel_pending_incident_on_recovery(self):
        self.sender.side_effect = [False, True]

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        sent = self.notification.process_result(
            self.make_result(
                "RECOVERY",
                seconds=30,
                incident_active=False,
            )
        )

        self.assertTrue(sent)
        self.sender.assert_called_with(
            "[HEARTBEAT] RECOVERY"
        )
        self.assertEqual(self.sender.call_count, 2)
        self.assertIsNone(
            self.notification.pending_event
        )

    def test_83_no_retry_outside_schedule(self):
        self.sender.return_value = False

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        self.notification.process_result(
            self.make_result(
                seconds=30,
                enabled=False,
                reason="OUTSIDE_SCHEDULE",
                incident_active=False,
            )
        )

        self.assertEqual(self.sender.call_count, 1)
        self.assertIsNone(
            self.notification.pending_event
        )

    def test_84_no_notification_when_paused(self):
        result = self.make_result(
            "INCIDENT",
            enabled=False,
            reason="PAUSED",
        )

        sent = self.notification.process_result(result)

        self.assertIsNone(sent)
        self.sender.assert_not_called()

    def test_85_notification_when_forced_active(self):
        result = self.make_result(
            "INCIDENT",
            enabled=True,
            reason="FORCED_ACTIVE",
        )

        sent = self.notification.process_result(result)

        self.assertTrue(sent)
        self.sender.assert_called_once()

    def test_86_pending_incident_has_priority(self):
        self.sender.side_effect = [False, True]

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        self.notification.process_result(
            self.make_result(
                "REMINDER",
                seconds=1800,
            )
        )

        self.sender.assert_called_with(
            "[HEARTBEAT] INCIDENT"
        )
        self.assertEqual(self.sender.call_count, 2)

    def test_87_send_schedule_end(self):
        result = self.make_result(
            "SCHEDULE_END",
            enabled=False,
            reason="OUTSIDE_SCHEDULE",
            incident_active=False,
        )

        sent = self.notification.process_result(result)

        self.assertTrue(sent)
        self.sender.assert_called_once_with(
            "[HEARTBEAT] SCHEDULE_END"
        )

    def test_88_no_retry_failed_schedule_end(self):
        self.sender.return_value = False

        sent = self.notification.process_result(
            self.make_result(
                "SCHEDULE_END",
                enabled=False,
                reason="OUTSIDE_SCHEDULE",
                incident_active=False,
            )
        )

        self.assertFalse(sent)
        self.assertIsNone(
            self.notification.pending_event
        )

        self.notification.process_result(
            self.make_result(
                seconds=30,
                enabled=False,
                reason="OUTSIDE_SCHEDULE",
                incident_active=False,
            )
        )

        self.assertEqual(self.sender.call_count, 1)

    def test_89_no_duplicate_schedule_end(self):
        result = self.make_result(
            "SCHEDULE_END",
            enabled=False,
            reason="OUTSIDE_SCHEDULE",
            incident_active=False,
        )

        self.notification.process_result(result)
        self.notification.process_result(result)

        self.assertEqual(self.sender.call_count, 1)

    def test_90_no_event_no_notification(self):
        result = self.make_result(
            incident_active=False
        )

        sent = self.notification.process_result(result)

        self.assertIsNone(sent)
        self.sender.assert_not_called()

    def test_91_invalid_sender(self):
        with self.assertRaises(TypeError):
            HeartbeatNotification(
                send_telegram=None
            )

    def test_92_invalid_retry_interval(self):
        with self.assertRaises(ValueError):
            HeartbeatNotification(
                send_telegram=self.sender,
                retry_interval=0,
            )


    def test_112_send_schedule_end_once(self):
        result = self.make_result(
            "SCHEDULE_END",
            enabled=False,
            reason="OUTSIDE_SCHEDULE",
            incident_active=False,
        )

        sent = self.notification.process_result(result)

        self.assertTrue(sent)
        self.sender.assert_called_once_with(
            "[HEARTBEAT] SCHEDULE_END"
        )

        self.assertIsNone(
            self.notification.pending_event
        )

        duplicate = self.notification.process_result(result)

        self.assertIsNone(duplicate)
        self.assertEqual(self.sender.call_count, 1)

    def test_113_no_retry_failed_final_notification(self):
        self.sender.return_value = False

        result = self.make_result(
            "SCHEDULE_END",
            enabled=False,
            reason="OUTSIDE_SCHEDULE",
            incident_active=False,
        )

        sent = self.notification.process_result(result)

        self.assertFalse(sent)
        self.assertIsNone(
            self.notification.pending_event
        )
        self.assertIsNone(
            self.notification.next_retry_at
        )

        self.notification.process_result(
            self.make_result(
                seconds=30,
                enabled=False,
                reason="OUTSIDE_SCHEDULE",
                incident_active=False,
            )
        )

        self.assertEqual(self.sender.call_count, 1)

        self.notification.process_result(result)
        self.assertEqual(self.sender.call_count, 1)

    def test_132_v05_pause_final_cancels_pending_incident(self):
        self.sender.return_value = False

        self.notification.process_result(
            self.make_result("INCIDENT")
        )

        self.assertIsNotNone(
            self.notification.pending_event
        )

        self.sender.return_value = True

        result = self.make_result(
            "SCHEDULE_END",
            seconds=30,
            enabled=False,
            reason="PAUSED",
            incident_active=False,
        )

        self.assertTrue(
            self.notification.process_result(result)
        )

        self.assertEqual(self.sender.call_count, 2)

        self.sender.assert_called_with(
            "[HEARTBEAT] SCHEDULE_END"
        )

        self.assertIsNone(
            self.notification.pending_event
        )

        self.notification.process_result(result)
        self.assertEqual(self.sender.call_count, 2)

    def test_133_v05_failed_pause_final_is_not_retried(self):
        self.sender.return_value = False

        result = self.make_result(
            "SCHEDULE_END",
            enabled=False,
            reason="PAUSED",
            incident_active=False,
        )

        self.assertFalse(
            self.notification.process_result(result)
        )

        self.assertIsNone(
            self.notification.pending_event
        )

        self.assertIsNone(
            self.notification.next_retry_at
        )

        self.notification.process_result(result)

        self.notification.process_result(
            self.make_result(
                seconds=30,
                enabled=False,
                reason="PAUSED",
                incident_active=False,
            )
        )

        self.assertEqual(self.sender.call_count, 1)


if __name__ == "__main__":
    unittest.main()
