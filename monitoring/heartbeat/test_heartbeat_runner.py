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


class TestHeartbeatRunnerTiming(unittest.TestCase):

    def simulate_runner(self, durations, failed_cycle=None):
        from monitoring.heartbeat import heartbeat_runner as runner

        clock = [0.0]
        starts = []
        waits = []

        engine = Mock()
        engine.config = {"check_interval_seconds": 30}

        stop = Mock()
        stop.is_set.side_effect = (
            lambda: len(starts) >= len(durations)
        )

        def wait(seconds):
            waits.append(seconds)
            clock[0] += seconds
            return False

        stop.wait.side_effect = wait

        def cycle(*args):
            index = len(starts)
            starts.append(clock[0])
            clock[0] += durations[index]

            if index == failed_cycle:
                raise RuntimeError("Simulated cycle failure")

            return {
                "status": "OK",
                "alerting_enabled": True,
            }

        with patch.object(runner, "HeartbeatEngine", return_value=engine), \
             patch.object(runner, "HeartbeatNotification"), \
             patch.object(runner, "TelegramHealth"), \
             patch.object(runner, "signal"), \
             patch.object(runner, "stop_event", stop), \
             patch.object(runner, "time") as mock_time, \
             patch.object(runner, "run_cycle_once", side_effect=cycle):

            mock_time.monotonic.side_effect = lambda: clock[0]
            runner.main()

        return starts, waits

    def test_cycle_starts_every_30_seconds(self):
        starts, waits = self.simulate_runner([2, 5, 10])

        self.assertEqual(starts, [0, 30, 60])
        self.assertEqual(waits, [28, 25, 20])

    def test_cycle_overrun_does_not_add_delay(self):
        starts, waits = self.simulate_runner([35, 5])

        self.assertEqual(starts, [0, 35])
        self.assertEqual(waits, [0, 25])

    def test_failed_cycle_preserves_interval(self):
        starts, waits = self.simulate_runner(
            [4, 6], failed_cycle=0
        )

        self.assertEqual(starts, [0, 30])
        self.assertEqual(waits, [26, 24])



if __name__ == "__main__":
    unittest.main(verbosity=2)
