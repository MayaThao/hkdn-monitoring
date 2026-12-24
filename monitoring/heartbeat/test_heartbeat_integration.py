
"""
N4.7 - RD-2 Heartbeat Integration Tests
Group 2 - Chung Tieu Phi

Verify integration between HeartbeatEngine
and HeartbeatNotification using a mock Telegram sender.
"""

import unittest
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from monitoring.heartbeat.heartbeat_core import (
    OK,
    STALE,
    UNREACHABLE,
)

from monitoring.heartbeat.heartbeat_engine import (
    HeartbeatEngine,
)

from monitoring.heartbeat.heartbeat_notification import (
    HeartbeatNotification,
)


class TestHeartbeatIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.engine = HeartbeatEngine(
            override_dir=self.temp_dir.name,
        )

        self.sender = Mock(return_value=True)

        self.notification = HeartbeatNotification(
            send_telegram=self.sender,
            retry_interval=30,
        )

        self.now = datetime.fromisoformat(
            "2026-12-16T17:00:00+07:00"
        )

    def run_cycle(self, status, seconds=0):
        now = self.now + timedelta(seconds=seconds)

        result = self.engine.process_result(
            status,
            now=now,
        )

        sent = self.notification.process_result(
            result,
            now=now,
        )

        return result, sent

    def trigger_incident(self, status=UNREACHABLE):
        self.run_cycle(status, seconds=0)
        self.run_cycle(status, seconds=30)

        return self.run_cycle(
            status,
            seconds=60,
        )

    def test_93_ok_no_notification(self):
        result, sent = self.run_cycle(OK)

        self.assertEqual(result["status"], OK)
        self.assertEqual(result["failure_count"], 0)
        self.assertFalse(result["incident_active"])
        self.assertIsNone(result["event"])
        self.assertIsNone(sent)

        self.sender.assert_not_called()

    def test_94_unreachable_incident(self):
        result, sent = self.trigger_incident(
            UNREACHABLE
        )

        self.assertEqual(
            result["status"],
            UNREACHABLE,
        )

        self.assertEqual(result["failure_count"], 3)
        self.assertTrue(result["incident_active"])

        self.assertEqual(
            result["event"]["event"],
            "INCIDENT",
        )

        self.assertTrue(sent)
        self.sender.assert_called_once()

        message = self.sender.call_args.args[0]

        self.assertIn(
            "[FIRING][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring",
            message,
        )

        self.assertIn("UNREACHABLE", message)

    def test_95_stale_incident(self):
        result, sent = self.trigger_incident(STALE)

        self.assertEqual(result["status"], STALE)
        self.assertEqual(result["failure_count"], 3)

        self.assertEqual(
            result["event"]["event"],
            "INCIDENT",
        )

        self.assertTrue(sent)
        self.sender.assert_called_once()

        message = self.sender.call_args.args[0]

        self.assertIn(
            "[FIRING][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring",
            message,
        )

        self.assertIn("STALE", message)

    def test_96_retry_after_failure(self):
        self.sender.side_effect = [False, True]

        result, sent = self.trigger_incident()

        self.assertFalse(sent)

        self.assertIsNotNone(
            self.notification.pending_event
        )

        result, sent = self.run_cycle(
            UNREACHABLE,
            seconds=89,
        )

        self.assertIsNone(sent)
        self.assertEqual(self.sender.call_count, 1)

        result, sent = self.run_cycle(
            UNREACHABLE,
            seconds=90,
        )

        self.assertIsNone(result["event"])
        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 2)

        self.assertIsNone(
            self.notification.pending_event
        )

    def test_97_no_duplicate_incident(self):
        self.trigger_incident()

        for seconds in (90, 120, 150, 180):
            result, sent = self.run_cycle(
                UNREACHABLE,
                seconds=seconds,
            )

            self.assertTrue(
                result["incident_active"]
            )

            self.assertIsNone(result["event"])
            self.assertIsNone(sent)

        self.assertEqual(self.sender.call_count, 1)

    def test_98_recovery_notification(self):
        self.trigger_incident()

        result, sent = self.run_cycle(
            OK,
            seconds=90,
        )

        self.assertEqual(result["status"], OK)
        self.assertEqual(result["failure_count"], 0)
        self.assertFalse(result["incident_active"])

        self.assertEqual(
            result["event"]["event"],
            "RECOVERY",
        )

        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 2)

        message = self.sender.call_args.args[0]

        self.assertIn(
            "[RESOLVED][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring",
            message,
        )

        self.run_cycle(OK, seconds=120)

        self.assertEqual(self.sender.call_count, 2)

    def test_99_schedule_end_notification(self):
        self.now = datetime.fromisoformat(
            "2026-12-16T23:48:00+07:00"
        )

        self.trigger_incident()

        result, sent = self.run_cycle(
            UNREACHABLE,
            seconds=120,
        )

        self.assertFalse(
            result["alerting_enabled"]
        )

        self.assertFalse(
            result["incident_active"]
        )

        self.assertEqual(
            result["alerting_reason"],
            "OUTSIDE_SCHEDULE",
        )

        self.assertEqual(
            result["event"]["event"],
            "SCHEDULE_END",
        )

        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 2)

        message = self.sender.call_args.args[0]

        self.assertIn(
            "[FIRING][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring",
            message,
        )

        self.run_cycle(
            UNREACHABLE,
            seconds=150,
        )

        self.assertEqual(self.sender.call_count, 2)

    def test_100_metrics_interface(self):
        result, sent = self.run_cycle(OK)

        metrics = result["metrics"]

        self.assertEqual(
            set(metrics.keys()),
            {
                "heartbeat_last_check_timestamp_seconds",
                "heartbeat_status",
                "heartbeat_alerting_enabled",
            },
        )

        self.assertEqual(
            metrics[
                "heartbeat_last_check_timestamp_seconds"
            ],
            self.now.timestamp(),
        )

        self.assertEqual(
            metrics["heartbeat_status"],
            1,
        )

        self.assertEqual(
            metrics["heartbeat_alerting_enabled"],
            1,
        )

        for status, seconds in (
            (STALE, 30),
            (UNREACHABLE, 60),
        ):
            result, sent = self.run_cycle(
                status,
                seconds=seconds,
            )

            self.assertEqual(
                result["metrics"]["heartbeat_status"],
                0,
            )

        self.now = datetime.fromisoformat(
            "2026-12-16T23:50:00+07:00"
        )

        result, sent = self.run_cycle(OK)

        self.assertEqual(
            result["metrics"][
                "heartbeat_alerting_enabled"
            ],
            0,
        )

        self.assertEqual(
            result["metrics"]["heartbeat_status"],
            1,
        )


    def test_114_recovery_notification_at_schedule_end(self):
        self.now = datetime.fromisoformat(
            "2026-12-16T23:48:30+07:00"
        )

        incident, sent = self.trigger_incident()

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )
        self.assertTrue(sent)
        self.assertEqual(self.sender.call_count, 1)

        result, sent = self.run_cycle(
            OK,
            seconds=90,
        )

        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertTrue(sent)
        self.assertFalse(result["alerting_enabled"])
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)

        self.assertEqual(
            result["alerting_reason"],
            "OUTSIDE_SCHEDULE",
        )

        self.assertEqual(
            result["metrics"]["heartbeat_status"], 1
        )
        self.assertEqual(
            result["metrics"]["heartbeat_alerting_enabled"], 0
        )

        self.assertEqual(self.sender.call_count, 2)

        message = self.sender.call_args.args[0]

        self.assertTrue(
            message.startswith("[RESOLVED][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring")
        )

        for seconds in (120, 150):
            result, sent = self.run_cycle(
                OK,
                seconds=seconds,
            )

            self.assertIsNone(result["event"])
            self.assertIsNone(sent)

        self.assertEqual(self.sender.call_count, 2)
        self.assertIsNone(
            self.notification.pending_event
        )


if __name__ == "__main__":
    unittest.main()
