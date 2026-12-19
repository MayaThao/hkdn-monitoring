
"""
N4.7 - RD-2 Heartbeat Schedule Unit Tests
Group 2 - Chung Tieu Phi
"""

import unittest

from datetime import datetime, timezone

from monitoring.heartbeat.heartbeat_schedule import (
    HeartbeatSchedule,
)


class TestHeartbeatSchedule(unittest.TestCase):

    def setUp(self):
        self.schedule = HeartbeatSchedule()

    def check_time(self, time_string):
        now = datetime.fromisoformat(time_string)

        return self.schedule.is_alerting_enabled(now)

    def test_29_outside_window(self):
        for hour in ("00:00:00", "08:00:00", "15:59:59"):
            with self.subTest(hour=hour):
                self.assertFalse(
                    self.check_time(
                        f"2026-12-15T{hour}+07:00"
                    )
                )

    def test_30_vm1_start_time(self):
        self.assertFalse(
            self.check_time(
                "2026-12-15T16:00:00+07:00"
            )
        )

    def test_31_before_alerting_start(self):
        self.assertFalse(
            self.check_time(
                "2026-12-15T16:14:59+07:00"
            )
        )

    def test_32_alerting_start(self):
        self.assertTrue(
            self.check_time(
                "2026-12-15T16:15:00+07:00"
            )
        )

    def test_33_inside_window(self):
        self.assertTrue(
            self.check_time(
                "2026-12-15T18:00:00+07:00"
            )
        )

    def test_34_before_alerting_end(self):
        self.assertTrue(
            self.check_time(
                "2026-12-15T22:49:59+07:00"
            )
        )

    def test_35_alerting_end(self):
        self.assertFalse(
            self.check_time(
                "2026-12-15T22:50:00+07:00"
            )
        )

    def test_36_vm1_shutdown_time(self):
        self.assertFalse(
            self.check_time(
                "2026-12-15T23:00:00+07:00"
            )
        )

    def test_37_utc_conversion(self):
        now = datetime(
            2026, 12, 15, 9, 15,
            tzinfo=timezone.utc,
        )

        local_now = self.schedule.to_local_time(now)

        self.assertEqual(
            local_now.isoformat(),
            "2026-12-15T16:15:00+07:00",
        )

        self.assertTrue(
            self.schedule.is_alerting_enabled(now)
        )

    def test_38_saturday(self):
        self.assertTrue(
            self.check_time(
                "2026-12-19T18:00:00+07:00"
            )
        )

    def test_39_sunday(self):
        self.assertTrue(
            self.check_time(
                "2026-12-20T18:00:00+07:00"
            )
        )

    def test_40_alerting_window(self):
        now = datetime.fromisoformat(
            "2026-12-15T12:00:00+07:00"
        )

        start, end = self.schedule.get_alerting_window(now)

        self.assertEqual(
            start.isoformat(),
            "2026-12-15T16:15:00+07:00",
        )

        self.assertEqual(
            end.isoformat(),
            "2026-12-15T22:50:00+07:00",
        )

    def test_41_naive_timestamp(self):
        now = datetime(2026, 12, 15, 18, 0)

        with self.assertRaises(ValueError):
            self.schedule.is_alerting_enabled(now)


if __name__ == "__main__":
    unittest.main()
