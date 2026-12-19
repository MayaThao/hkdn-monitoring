"""Tests for Telegram health."""
import unittest
from unittest.mock import Mock

from monitoring.heartbeat.telegram_health import TelegramHealth


class TestTelegramHealth(unittest.TestCase):
    def test_startup_and_ten_minutes(self):
        clock = Mock(side_effect=[0, 599, 600])
        check = Mock(side_effect=[True, False])
        health = TelegramHealth(check=check, clock=clock)
        health.poll()
        self.assertEqual(health.up, 1)
        health.poll()
        self.assertEqual(check.call_count, 1)
        health.poll()
        self.assertEqual(check.call_count, 2)
        self.assertEqual(health.up, 0)
        self.assertEqual(health.failures, 0)

    def test_only_failed_sends_increment_counter(self):
        health = TelegramHealth(check=lambda: False, clock=lambda: 0)
        health.poll()
        health.record_send(True)
        self.assertEqual(health.failures, 0)
        health.record_send(False)
        health.record_send(False)
        self.assertEqual(health.failures, 2)
        self.assertEqual(health.metrics()["heartbeat_telegram_up"], 0)
