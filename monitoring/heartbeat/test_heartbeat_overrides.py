
"""
N4.7 - RD-2 Heartbeat Overrides Unit Tests
Group 2 - Chung Tieu Phi
"""

import os
import unittest

from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from monitoring.heartbeat.heartbeat_overrides import (
    HeartbeatOverrides,
)


class TestHeartbeatOverrides(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.override_dir = Path(self.temp_dir.name)

        self.overrides = HeartbeatOverrides(
            override_dir=self.override_dir
        )

    def evaluate(self, timestamp):
        now = datetime.fromisoformat(timestamp)

        return self.overrides.evaluate(now)

    def write_override(
        self,
        name,
        content,
        created_at="2026-12-15T17:00:00+07:00",
    ):
        path = self.override_dir / name

        path.write_text(
            content,
            encoding="utf-8",
        )

        timestamp = datetime.fromisoformat(
            created_at
        ).timestamp()

        os.utime(
            path,
            (timestamp, timestamp),
        )

        return path

    def test_42_no_override_inside_window(self):
        result = self.evaluate(
            "2026-12-15T18:00:00+07:00"
        )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )

    def test_43_no_override_outside_window(self):
        result = self.evaluate(
            "2026-12-15T23:00:00+07:00"
        )

        self.assertEqual(
            result,
            (False, "OUTSIDE_SCHEDULE"),
        )

    def test_44_pause_until_active(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        result = self.evaluate(
            "2026-12-15T18:00:00+07:00"
        )

        self.assertEqual(
            result,
            (False, "PAUSED"),
        )

    def test_45_pause_until_expired(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        result = self.evaluate(
            "2026-12-15T18:30:00+07:00"
        )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )

    def test_46_pause_until_exceeds_shutdown(self):
        self.write_override(
            "pause-until",
            "2026-12-15T23:00:01+07:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="ERROR",
        ):
            result = self.evaluate(
                "2026-12-15T18:00:00+07:00"
            )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )

    def test_47_active_until_outside_window(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        result = self.evaluate(
            "2026-12-15T23:30:00+07:00"
        )

        self.assertEqual(
            result,
            (True, "FORCED_ACTIVE"),
        )

    def test_48_active_until_expired(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        result = self.evaluate(
            "2026-12-16T02:00:00+07:00"
        )

        self.assertEqual(
            result,
            (False, "OUTSIDE_SCHEDULE"),
        )

    def test_49_active_until_exactly_48_hours(self):
        self.write_override(
            "active-until",
            "2026-12-17T17:00:00+07:00",
        )

        result = self.evaluate(
            "2026-12-16T08:00:00+07:00"
        )

        self.assertEqual(
            result,
            (True, "FORCED_ACTIVE"),
        )

    def test_50_active_until_exceeds_48_hours(self):
        self.write_override(
            "active-until",
            "2026-12-17T17:00:01+07:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="ERROR",
        ):
            result = self.evaluate(
                "2026-12-16T08:00:00+07:00"
            )

        self.assertEqual(
            result,
            (False, "OUTSIDE_SCHEDULE"),
        )

    def test_51_empty_override_file(self):
        self.write_override(
            "pause-until",
            "",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="ERROR",
        ):
            result = self.evaluate(
                "2026-12-15T18:00:00+07:00"
            )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )

    def test_52_invalid_override_format(self):
        self.write_override(
            "pause-until",
            "invalid-timestamp",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="ERROR",
        ):
            result = self.evaluate(
                "2026-12-15T18:00:00+07:00"
            )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )

    def test_53_missing_timezone(self):
        self.write_override(
            "active-until",
            "2026-12-16T02:00:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="ERROR",
        ):
            result = self.evaluate(
                "2026-12-15T23:30:00+07:00"
            )

        self.assertEqual(
            result,
            (False, "OUTSIDE_SCHEDULE"),
        )

    def test_54_pause_has_priority(self):
        self.write_override(
            "pause-until",
            "2026-12-15T20:00:00+07:00",
        )

        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        result = self.evaluate(
            "2026-12-15T18:00:00+07:00"
        )

        self.assertEqual(
            result,
            (False, "PAUSED"),
        )

    def test_55_override_activation_log(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="INFO",
        ) as logs:
            self.evaluate(
                "2026-12-15T18:00:00+07:00"
            )

        self.assertIn(
            "Override activated: pause-until",
            "\n".join(logs.output),
        )

    def test_56_override_expiration_log(self):
        self.write_override(
            "pause-until",
            "2026-12-15T18:30:00+07:00",
        )

        self.evaluate(
            "2026-12-15T18:00:00+07:00"
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="INFO",
        ) as logs:
            result = self.evaluate(
                "2026-12-15T18:30:00+07:00"
            )

        self.assertIn(
            "Override ended: pause-until",
            "\n".join(logs.output),
        )

        self.assertEqual(
            result,
            (True, "SCHEDULE_ACTIVE"),
        )


    def test_121_v05_override_conflict_warning(self):
        self.write_override(
            "pause-until",
            "2026-12-15T20:00:00+07:00",
        )

        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="WARNING",
        ) as logs:
            result = self.evaluate(
                "2026-12-15T18:00:00+07:00"
            )

        self.assertEqual(result, (False, "PAUSED"))

        self.assertEqual(len(logs.output), 1)

        self.assertIn(
            "Override conflict",
            logs.output[0],
        )

        self.assertIn(
            "pause-until takes precedence",
            logs.output[0],
        )

    def test_122_v05_conflict_logged_every_cycle(self):
        self.write_override(
            "pause-until",
            "2026-12-15T20:00:00+07:00",
        )

        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        timestamps = [
            "2026-12-15T18:00:00+07:00",
            "2026-12-15T18:00:30+07:00",
            "2026-12-15T18:01:00+07:00",
        ]

        for timestamp in timestamps:
            with self.subTest(timestamp=timestamp):
                with self.assertLogs(
                    "monitoring.heartbeat.heartbeat_overrides",
                    level="WARNING",
                ) as logs:
                    result = self.evaluate(timestamp)

                self.assertEqual(
                    result,
                    (False, "PAUSED"),
                )

                self.assertEqual(len(logs.output), 1)

                self.assertIn(
                    "Override conflict",
                    logs.output[0],
                )

    def test_123_v05_conflict_ends_on_expiration(self):
        self.write_override(
            "pause-until",
            "2026-12-15T20:00:00+07:00",
        )

        self.write_override(
            "active-until",
            "2026-12-16T02:00:00+07:00",
        )

        with self.assertLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="WARNING",
        ):
            self.assertEqual(
                self.evaluate(
                    "2026-12-15T19:59:30+07:00"
                ),
                (False, "PAUSED"),
            )

        with self.assertNoLogs(
            "monitoring.heartbeat.heartbeat_overrides",
            level="WARNING",
        ):
            result = self.evaluate(
                "2026-12-15T20:00:00+07:00"
            )

        self.assertEqual(
            result,
            (True, "FORCED_ACTIVE"),
        )


if __name__ == "__main__":
    unittest.main()
