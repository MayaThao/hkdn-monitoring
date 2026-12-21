import json
import os
import unittest
from unittest.mock import MagicMock, Mock, patch

from monitoring.heartbeat.telegram_health import check_telegram
from monitoring.heartbeat.telegram_notifier import send_telegram
from monitoring.heartbeat.heartbeat_runner import run_cycle_once


class TestTelegramV07Integration(unittest.TestCase):
    def test_getme_success(self):
        response = MagicMock()
        response.status = 200
        response.read.return_value = b'{"ok": true}'

        with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "TEST"}):
            with patch("urllib.request.urlopen") as api:
                api.return_value.__enter__.return_value = response
                self.assertTrue(check_telegram())
                self.assertIn("getMe", api.call_args.args[0])

    def test_send_logs_telegram_date(self):
        response = MagicMock()
        response.status = 200
        response.read.return_value = json.dumps({
            "ok": True,
            "result": {"date": 1797357298}
        }).encode()

        env = {"TELEGRAM_BOT_TOKEN": "TEST", "TELEGRAM_CHAT_ID": "123"}

        with patch.dict(os.environ, env):
            with patch("urllib.request.urlopen") as api:
                api.return_value.__enter__.return_value = response
                with self.assertLogs(
                    "monitoring.heartbeat.telegram_notifier", level="INFO"
                ) as logs:
                    self.assertTrue(send_telegram("Test"))

        self.assertIn("1797357298", "\n".join(logs.output))

    def test_runner_writes_five_metrics(self):
        engine = Mock()
        engine.run_cycle.return_value = {
            "metrics": {
                "heartbeat_last_check_timestamp_seconds": 100,
                "heartbeat_status": 1,
                "heartbeat_alerting_enabled": 1,
            }
        }
        health = Mock()
        health.metrics.return_value = {
            "heartbeat_telegram_up": 1,
            "heartbeat_telegram_failures_total": 0,
        }

        with patch(
            "monitoring.heartbeat.heartbeat_runner.write_metrics",
            return_value=True,
        ) as writer:
            run_cycle_once(engine, Mock(), health)

        health.poll.assert_called_once()
        self.assertEqual(len(writer.call_args.args[0]), 5)