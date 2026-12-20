
"""Unit tests for the RD-2 Telegram notifier."""

import json
import os
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

from monitoring.heartbeat.telegram_notifier import send_telegram


class TestTelegramNotifier(unittest.TestCase):

    def setUp(self):
        self.token = "TEST_TOKEN_NOT_REAL"

        env_patch = patch.dict(
            os.environ,
            {
                "TELEGRAM_BOT_TOKEN": self.token,
                "TELEGRAM_CHAT_ID": "-123456789",
            },
        )
        env_patch.start()
        self.addCleanup(env_patch.stop)

        api_patch = patch(
            "monitoring.heartbeat.telegram_notifier.urllib.request.urlopen"
        )
        self.mock_api = api_patch.start()
        self.addCleanup(api_patch.stop)

    def mock_response(self, payload, status=200):
        response = MagicMock()
        response.status = status
        response.read.return_value = json.dumps(
            payload
        ).encode("utf-8")

        self.mock_api.return_value.__enter__.return_value = response
        return response

    def test_tg01_success(self):
        self.mock_response({"ok": True})

        self.assertIs(
            send_telegram("[HEARTBEAT] Test message"), True
        )
        self.mock_api.assert_called_once()

        request = self.mock_api.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(payload["chat_id"], "-123456789")
        self.assertEqual(
            payload["text"], "[HEARTBEAT] Test message"
        )

    def test_tg02_missing_token(self):
        os.environ.pop("TELEGRAM_BOT_TOKEN", None)

        self.assertIs(send_telegram("Test"), False)
        self.mock_api.assert_not_called()

    def test_tg03_missing_chat_id(self):
        os.environ.pop("TELEGRAM_CHAT_ID", None)

        self.assertIs(send_telegram("Test"), False)
        self.mock_api.assert_not_called()

    def test_tg04_empty_message(self):
        self.assertIs(send_telegram(""), False)
        self.mock_api.assert_not_called()

    def test_tg05_timeout(self):
        self.mock_api.side_effect = TimeoutError()

        self.assertIs(send_telegram("Test"), False)

    def test_tg06_connection_error(self):
        self.mock_api.side_effect = urllib.error.URLError(
            "Connection failed"
        )

        self.assertIs(send_telegram("Test"), False)

    def test_tg07_http_401(self):
        self.mock_api.side_effect = urllib.error.HTTPError(
            "https://api.telegram.org",
            401,
            "Unauthorized",
            None,
            None,
        )

        self.assertIs(send_telegram("Test"), False)

    def test_tg08_http_429(self):
        self.mock_api.side_effect = urllib.error.HTTPError(
            "https://api.telegram.org",
            429,
            "Too Many Requests",
            None,
            None,
        )

        self.assertIs(send_telegram("Test"), False)

    def test_tg09_api_rejected(self):
        self.mock_response({"ok": False})

        self.assertIs(send_telegram("Test"), False)

    def test_tg10_invalid_json(self):
        response = self.mock_response({})
        response.read.return_value = b"invalid json"

        self.assertIs(send_telegram("Test"), False)

    def test_tg11_no_automatic_retry(self):
        self.mock_api.side_effect = TimeoutError()

        self.assertIs(send_telegram("Test"), False)
        self.mock_api.assert_called_once()

    def test_tg12_token_not_logged(self):
        self.mock_api.side_effect = urllib.error.URLError(
            f"Connection failed: {self.token}"
        )

        with self.assertLogs(
            "monitoring.heartbeat.telegram_notifier", level="ERROR"
        ) as logs:
            self.assertIs(send_telegram("Test"), False)

        self.assertNotIn(
            self.token, "\n".join(logs.output)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
