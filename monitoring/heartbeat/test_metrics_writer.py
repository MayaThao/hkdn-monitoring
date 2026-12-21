
"""Unit tests for RD-2 Heartbeat metrics writer."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from monitoring.heartbeat.metrics_writer import write_metrics


class TestMetricsWriter(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.output_path = (
            Path(self.temp_dir.name) / "heartbeat.prom"
        )

        self.metrics = {
            "heartbeat_last_check_timestamp_seconds": 1797357298.48,
            "heartbeat_status": 1,
            "heartbeat_alerting_enabled": 1,
            "heartbeat_telegram_up": 1,
            "heartbeat_telegram_failures_total": 0,
        }

    def test_mw01_valid_metrics(self):
        self.assertTrue(
            write_metrics(self.metrics, self.output_path)
        )

        expected = (
            "# TYPE heartbeat_last_check_timestamp_seconds gauge\n"
            "heartbeat_last_check_timestamp_seconds 1797357298.48\n"
            "# TYPE heartbeat_status gauge\n"
            "heartbeat_status 1\n"
            "# TYPE heartbeat_alerting_enabled gauge\n"
            "heartbeat_alerting_enabled 1\n"
            "# TYPE heartbeat_telegram_up gauge\n"
            "heartbeat_telegram_up 1\n"
            "# TYPE heartbeat_telegram_failures_total counter\n"
            "heartbeat_telegram_failures_total 0\n"
        )

        self.assertEqual(
            self.output_path.read_text(encoding="utf-8"),
            expected,
        )

    def test_mw02_update_metrics(self):
        self.assertTrue(
            write_metrics(self.metrics, self.output_path)
        )

        self.metrics["heartbeat_status"] = 0
        self.metrics["heartbeat_alerting_enabled"] = 0

        self.assertTrue(
            write_metrics(self.metrics, self.output_path)
        )

        content = self.output_path.read_text(encoding="utf-8")

        self.assertIn("heartbeat_status 0\n", content)
        self.assertIn("heartbeat_alerting_enabled 0\n", content)
        self.assertNotIn("heartbeat_status 1\n", content)

    def test_mw03_missing_metric(self):
        del self.metrics["heartbeat_status"]

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )
        self.assertFalse(self.output_path.exists())

    def test_mw04_invalid_dictionary(self):
        self.assertFalse(
            write_metrics([], self.output_path)
        )

    def test_mw05_invalid_type(self):
        self.metrics["heartbeat_status"] = "1"

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw06_negative_timestamp(self):
        self.metrics["heartbeat_last_check_timestamp_seconds"] = -1

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw07_nan_value(self):
        self.metrics["heartbeat_last_check_timestamp_seconds"] = (
            float("nan")
        )

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw08_infinite_value(self):
        self.metrics["heartbeat_last_check_timestamp_seconds"] = (
            float("inf")
        )

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw09_invalid_heartbeat_status(self):
        self.metrics["heartbeat_status"] = 2

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw10_invalid_alerting_enabled(self):
        self.metrics["heartbeat_alerting_enabled"] = -1

        self.assertFalse(
            write_metrics(self.metrics, self.output_path)
        )

    def test_mw11_missing_directory(self):
        invalid_path = (
            Path(self.temp_dir.name)
            / "missing"
            / "heartbeat.prom"
        )

        self.assertFalse(
            write_metrics(self.metrics, invalid_path)
        )

    def test_mw12_permission_error(self):
        with patch(
            "monitoring.heartbeat.metrics_writer.tempfile.NamedTemporaryFile",
            side_effect=PermissionError("Permission denied"),
        ):
            self.assertFalse(
                write_metrics(self.metrics, self.output_path)
            )

    def test_mw13_preserve_existing_file(self):
        self.assertTrue(
            write_metrics(self.metrics, self.output_path)
        )

        original = self.output_path.read_bytes()
        self.metrics["heartbeat_status"] = 0

        with patch(
            "monitoring.heartbeat.metrics_writer.os.replace",
            side_effect=OSError("Replace failed"),
        ):
            self.assertFalse(
                write_metrics(self.metrics, self.output_path)
            )

        self.assertEqual(
            self.output_path.read_bytes(),
            original,
        )

    def test_mw14_cleanup_temporary_file(self):
        with patch(
            "monitoring.heartbeat.metrics_writer.os.replace",
            side_effect=OSError("Replace failed"),
        ):
            self.assertFalse(
                write_metrics(self.metrics, self.output_path)
            )

        remaining_files = list(
            Path(self.temp_dir.name).iterdir()
        )

        self.assertEqual(remaining_files, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
