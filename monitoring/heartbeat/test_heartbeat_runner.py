import unittest
from unittest.mock import Mock, patch

from monitoring.heartbeat.heartbeat_runner import run_cycle_once


class TestHeartbeatRunner(unittest.TestCase):

    def setUp(self):
        self.metrics = {
            "heartbeat_last_check_timestamp_seconds": 1797359000.0,
            "heartbeat_status": 1,
            "heartbeat_alerting_enabled": 1,
        }

        self.result = {
            "status": "OK",
            "checked_at": "2026-12-16T17:00:00+07:00",
            "alerting_enabled": True,
            "metrics": self.metrics,
        }

        self.engine = Mock()
        self.engine.run_cycle.return_value = self.result

        self.notification = Mock()

    @patch("monitoring.heartbeat.heartbeat_runner.write_metrics")
    def test_runner_processes_one_cycle(self, mock_write):
        mock_write.return_value = True

        result = run_cycle_once(
            self.engine,
            self.notification,
        )

        self.engine.run_cycle.assert_called_once_with()

        self.notification.process_result.assert_called_once_with(
            self.result
        )

        mock_write.assert_called_once_with(
            self.metrics
        )

        self.assertEqual(result, self.result)

    @patch("monitoring.heartbeat.heartbeat_runner.write_metrics")
    def test_runner_handles_metrics_write_failure(self, mock_write):
        mock_write.return_value = False

        result = run_cycle_once(
            self.engine,
            self.notification,
        )

        self.assertEqual(result, self.result)
        self.engine.run_cycle.assert_called_once()
        self.notification.process_result.assert_called_once()
        mock_write.assert_called_once_with(self.metrics)




class TestHeartbeatRunnerMultipleCycles(unittest.TestCase):

    @patch("monitoring.heartbeat.heartbeat_runner.write_metrics")
    def test_same_instances_are_reused(self, mock_write):
        from monitoring.heartbeat.heartbeat_runner import run_cycle_once

        engine = Mock()
        notification = Mock()

        engine.run_cycle.return_value = {
            "status": "OK",
            "checked_at": "2026-12-16T17:00:00+07:00",
            "alerting_enabled": True,
            "metrics": {
                "heartbeat_last_check_timestamp_seconds": 1797359000.0,
                "heartbeat_status": 1,
                "heartbeat_alerting_enabled": 1,
            },
        }

        mock_write.return_value = True

        run_cycle_once(engine, notification)
        run_cycle_once(engine, notification)
        run_cycle_once(engine, notification)

        self.assertEqual(engine.run_cycle.call_count, 3)
        self.assertEqual(notification.process_result.call_count, 3)
        self.assertEqual(mock_write.call_count, 3)

        print("PASS: Same Engine and Notification reused across 3 cycles.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
