"""Telegram health checks for Heartbeat."""
import json
import logging
import os
import time
import urllib.request
from http.client import HTTPException

LOGGER = logging.getLogger(__name__)
CHECK_INTERVAL = 600


def check_telegram():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        return False
    try:
        url = f"https://api.telegram.org/bot{token}/getMe"
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.loads(response.read())
            return response.status == 200 and isinstance(data, dict) and data.get("ok") is True
    except (OSError, HTTPException, ValueError, TypeError):
        LOGGER.warning("Telegram getMe failed")
        return False


class TelegramHealth:
    def __init__(self, check=check_telegram, clock=time.monotonic):
        self.check = check
        self.clock = clock
        self.next_check = None
        self.up = 0
        self.failures = 0

    def poll(self):
        now = self.clock()
        if self.next_check is None or now >= self.next_check:
            self.up = int(self.check() is True)
            self.next_check = now + CHECK_INTERVAL

    def record_send(self, success):
        if success is not True:
            self.failures += 1

    def metrics(self):
        return {
            "heartbeat_telegram_up": self.up,
            "heartbeat_telegram_failures_total": self.failures,
        }
