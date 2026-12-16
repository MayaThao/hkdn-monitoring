
"""
N4.7 - RD-2 Heartbeat Engine Unit Tests
Group 2 - Chung Tieu Phi
"""

import os
import unittest

from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock
from http.client import IncompleteRead

from monitoring.heartbeat.heartbeat_engine import (
    HeartbeatEngine,
)


class TestHeartbeatEngine(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.engine = HeartbeatEngine(
            override_dir=self.temp_dir.name
        )

    def process(self, status, timestamp):
        return self.engine.process_result(
            status,
            datetime.fromisoformat(timestamp),
        )

    def create_incident(
        self,
        start="2026-12-15T18:00:00+07:00",
        status="UNREACHABLE",
    ):
        now = datetime.fromisoformat(start)

        for i in range(3):
            result = self.engine.process_result(
                status,
                now + timedelta(seconds=i * 30),
            )

        return result

    def write_override(
        self,
        name,
        content,
        modified_at="2026-12-15T17:00:00+07:00",
    ):
        path = Path(self.temp_dir.name) / name
        path.write_text(content, encoding="utf-8")

        timestamp = datetime.fromisoformat(
            modified_at
        ).timestamp()

        os.utime(path, (timestamp, timestamp))

    def test_57_no_alert_outside_schedule(self):
        result = self.process(
            "UNREACHABLE",
            "2026-12-15T16:10:00+07:00",
        )

        self.assertFalse(result["alerting_enabled"])
        self.assertEqual(result["failure_count"], 0)
        self.assertIsNone(result["event"])

    def test_58_start_counting_at_1615(self):
        self.process(
            "UNREACHABLE",
            "2026-12-15T16:14:30+07:00",
        )

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T16:15:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(result["failure_count"], 1)
        self.assertIsNone(result["event"])

    def test_59_incident_after_three_failures(self):
        result = self.create_incident()

        self.assertTrue(result["incident_active"])
        self.assertEqual(result["failure_count"], 3)
        self.assertEqual(
            result["event"]["event"], "INCIDENT"
        )

    def test_60_no_duplicate_incident(self):
        self.create_incident()

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T18:01:30+07:00",
        )

        self.assertIsNone(result["event"])

    def test_61_reminder_after_30_minutes(self):
        self.create_incident()

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T18:31:00+07:00",
        )

        self.assertEqual(
            result["event"]["event"], "REMINDER"
        )

        self.assertTrue(
            result["event"]["message"].startswith(
                "[HEARTBEAT] REMINDER"
            )
        )

    def test_62_recovery_inside_schedule(self):
        self.create_incident()

        result = self.process(
            "OK",
            "2026-12-15T18:02:00+07:00",
        )

        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)

        self.assertTrue(
            result["event"]["message"].startswith(
                "[HEARTBEAT] RECOVERY"
            )
        )

    def test_63_schedule_end_at_2250(self):
        self.create_incident(
            start="2026-12-15T22:48:00+07:00"
        )

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T22:50:00+07:00",
        )

        self.assertEqual(
            result["event"]["event"], "SCHEDULE_END"
        )
        self.assertFalse(result["incident_active"])
        self.assertFalse(result["alerting_enabled"])

        self.assertTrue(
            result["event"]["message"].startswith(
                "[HEARTBEAT] SCHEDULE_END"
            )
        )

    def test_64_no_duplicate_schedule_end(self):
        self.create_incident(
            start="2026-12-15T22:48:00+07:00"
        )

        self.process(
            "UNREACHABLE",
            "2026-12-15T22:50:00+07:00",
        )

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T22:50:30+07:00",
        )

        self.assertIsNone(result["event"])

    def test_65_no_false_recovery_next_day(self):
        self.create_incident(
            start="2026-12-15T22:48:00+07:00"
        )

        self.process(
            "UNREACHABLE",
            "2026-12-15T22:50:00+07:00",
        )

        result = self.process(
            "OK",
            "2026-12-16T16:15:00+07:00",
        )

        self.assertIsNone(result["event"])
        self.assertFalse(result["incident_active"])

    def test_66_pause_suppresses_alerts(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        result = self.create_incident()

        self.assertFalse(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "PAUSED"
        )
        self.assertEqual(result["failure_count"], 0)
        self.assertIsNone(result["event"])

    def test_67_pause_expiration_resumes_counting(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        self.process(
            "UNREACHABLE",
            "2026-12-15T18:29:30+07:00",
        )

        result = self.process(
            "UNREACHABLE",
            "2026-12-15T18:30:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(result["failure_count"], 1)
        self.assertIsNone(result["event"])

    def test_68_active_until_allows_alerts(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        result = self.create_incident(
            start="2026-12-15T23:30:00+07:00"
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "FORCED_ACTIVE"
        )
        self.assertEqual(
            result["event"]["event"], "INCIDENT"
        )

    def test_69_metrics_when_ok(self):
        timestamp = "2026-12-15T18:00:00+07:00"

        result = self.process("OK", timestamp)
        metrics = result["metrics"]

        self.assertEqual(metrics["heartbeat_status"], 1)
        self.assertEqual(
            metrics["heartbeat_alerting_enabled"], 1
        )
        self.assertEqual(
            metrics["heartbeat_last_check_timestamp_seconds"],
            datetime.fromisoformat(timestamp).timestamp(),
        )

    def test_70_metrics_when_disabled(self):
        result = self.process(
            "UNREACHABLE",
            "2026-12-15T23:30:00+07:00",
        )

        metrics = result["metrics"]

        self.assertEqual(metrics["heartbeat_status"], 0)
        self.assertEqual(
            metrics["heartbeat_alerting_enabled"], 0
        )

    def test_71_incident_message_prefix(self):
        result = self.create_incident()

        message = result["event"]["message"]

        self.assertTrue(
            message.startswith("[HEARTBEAT] INCIDENT")
        )
        self.assertIn("UNREACHABLE", message)

    def test_72_stale_incident_message(self):
        result = self.create_incident(status="STALE")

        message = result["event"]["message"]

        self.assertTrue(
            message.startswith("[HEARTBEAT] INCIDENT")
        )
        self.assertIn("STALE", message)

    @patch(
        "monitoring.heartbeat.heartbeat_engine.check_heartbeat"
    )
    def test_73_run_cycle_api_integration(self, mock_check):
        mock_check.return_value = "OK"

        result = self.engine.run_cycle()

        mock_check.assert_called_once_with(
            base_url=self.engine.config["alertmanager_url"],
            timeout=self.engine.config["api_timeout_seconds"],
            stale_threshold=self.engine.config[
                "stale_threshold_seconds"
            ],
        )

        self.assertEqual(result["status"], "OK")
        self.assertEqual(
            result["metrics"]["heartbeat_status"], 1
        )

    def test_74_invalid_status(self):
        with self.assertRaises(ValueError):
            self.process(
                "INVALID",
                "2026-12-15T18:00:00+07:00",
            )

    @patch("monitoring.heartbeat.heartbeat_core.urlopen")
    @patch("monitoring.heartbeat.heartbeat_engine.datetime")
    def test_102_run_cycle_incomplete_read(
        self, mock_datetime, mock_urlopen
    ):
        now = datetime.fromisoformat(
            "2026-12-16T18:00:00+07:00"
        )

        mock_datetime.now.return_value = now

        response = MagicMock()
        response.status = 200
        response.read.side_effect = IncompleteRead(
            b'[{"labels":', 100
        )

        mock_urlopen.return_value.__enter__.return_value = (
            response
        )

        result = self.engine.run_cycle()

        self.assertEqual(result["status"], "UNREACHABLE")
        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(result["failure_count"], 1)
        self.assertFalse(result["incident_active"])
        self.assertIsNone(result["event"])

        self.assertEqual(
            result["metrics"]["heartbeat_status"], 0
        )

        self.assertEqual(
            result["metrics"][
                "heartbeat_last_check_timestamp_seconds"
            ],
            now.timestamp(),
        )
    def test_103_schedule_end_when_recovered(self):
        incident = self.create_incident(
            start="2026-12-16T22:48:30+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        timestamp = "2026-12-16T22:50:00+07:00"

        result = self.process("OK", timestamp)

        self.assertEqual(result["status"], "OK")
        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertTrue(
            result["event"]["message"].startswith(
                "[HEARTBEAT] RECOVERY"
            )
        )
        self.assertFalse(result["incident_active"])
        self.assertFalse(result["alerting_enabled"])
        self.assertEqual(result["failure_count"], 0)

        self.assertEqual(
            self.engine.state.last_ok,
            datetime.fromisoformat(timestamp),
        )

        self.assertEqual(
            result["metrics"]["heartbeat_status"], 1
        )

        next_result = self.process(
            "OK",
            "2026-12-16T22:50:30+07:00",
        )

        self.assertIsNone(next_result["event"])
        self.assertFalse(next_result["incident_active"])


    def test_104_schedule_end_when_still_failed(self):
        for status in ("STALE", "UNREACHABLE"):
            with self.subTest(status=status):
                self.engine = HeartbeatEngine(
                    override_dir=self.temp_dir.name
                )

                incident = self.create_incident(
                    start="2026-12-16T22:48:30+07:00"
                )

                self.assertEqual(
                    incident["event"]["event"], "INCIDENT"
                )

                result = self.process(
                    status,
                    "2026-12-16T22:50:00+07:00",
                )

                self.assertEqual(
                    result["event"]["event"],
                    "SCHEDULE_END",
                )

                self.assertEqual(
                    result["event"]["status"], status
                )

                self.assertFalse(result["incident_active"])
                self.assertFalse(result["alerting_enabled"])
                self.assertEqual(result["failure_count"], 0)

                self.assertEqual(
                    result["metrics"]["heartbeat_status"], 0
                )

                next_result = self.process(
                    status,
                    "2026-12-16T22:50:30+07:00",
                )

                self.assertIsNone(next_result["event"])



    def test_109_expired_active_until_no_false_recovery(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-15T23:30:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T16:15:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "SCHEDULE_ACTIVE"
        )
        self.assertIsNone(result["event"])
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)

    def test_110_active_until_continues_across_midnight(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-15T23:30:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T00:30:00+07:00",
        )

        self.assertEqual(
            result["alerting_reason"], "FORCED_ACTIVE"
        )
        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])

    def test_111_active_until_overlaps_next_schedule(self):
        self.write_override(
            "active-until",
            "2026-12-16T17:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-15T23:30:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T17:01:00+07:00",
        )

        self.assertEqual(
            result["alerting_reason"], "SCHEDULE_ACTIVE"
        )
        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])


    def test_115_same_day_override_gap(self):
        self.write_override(
            "active-until",
            "2026-12-16T10:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T16:15:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertIsNone(result["event"])
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)

    def test_116_override_ends_at_schedule_start(self):
        self.write_override(
            "active-until",
            "2026-12-16T16:15:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T16:15:00+07:00",
        )

        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])

    def test_117_same_day_override_overlaps_schedule(self):
        self.write_override(
            "active-until",
            "2026-12-16T17:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        result = self.process(
            "OK",
            "2026-12-16T17:01:00+07:00",
        )

        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])


    def test_118_new_override_after_expired_override_gap(self):
        self.write_override(
            "active-until",
            "2026-12-16T10:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        self.write_override(
            "active-until",
            "2026-12-16T15:00:00+07:00",
            modified_at="2026-12-16T11:00:00+07:00",
        )

        result = self.process(
            "OK",
            "2026-12-16T12:00:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "FORCED_ACTIVE"
        )
        self.assertIsNone(result["event"])
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)


    def test_119_override_extended_before_expiration(self):
        self.write_override(
            "active-until",
            "2026-12-16T10:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        self.write_override(
            "active-until",
            "2026-12-16T15:00:00+07:00",
            modified_at="2026-12-16T09:30:00+07:00",
        )

        result = self.process(
            "OK",
            "2026-12-16T12:00:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "FORCED_ACTIVE"
        )
        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)


    def test_120_override_gap_covered_by_schedule_across_days(self):
        self.write_override(
            "active-until",
            "2026-12-16T17:00:00+07:00",
        )

        incident = self.create_incident(
            start="2026-12-15T23:30:00+07:00"
        )

        self.assertEqual(
            incident["event"]["event"], "INCIDENT"
        )

        self.write_override(
            "active-until",
            "2026-12-16T21:00:00+07:00",
            modified_at="2026-12-16T18:00:00+07:00",
        )

        result = self.process(
            "OK",
            "2026-12-16T19:00:00+07:00",
        )

        self.assertTrue(result["alerting_enabled"])
        self.assertEqual(
            result["alerting_reason"], "FORCED_ACTIVE"
        )
        self.assertIsNotNone(result["event"])
        self.assertEqual(
            result["event"]["event"], "RECOVERY"
        )
        self.assertFalse(result["incident_active"])
        self.assertEqual(result["failure_count"], 0)


    if __name__ == "__main__":
        unittest.main()
