
"""Direct Telegram notification module for RD-2 Heartbeat."""

import json
import logging
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.client import HTTPException

logger = logging.getLogger(__name__)

TELEGRAM_TIMEOUT = 10


def send_telegram(message: str) -> bool:
    """Send one Telegram notification without automatic retry."""

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    # Validate configuration.
    if not token or not chat_id:
        logger.error("Telegram configuration is missing.")
        return False

    # Validate message.
    if not isinstance(message, str) or not message.strip():
        logger.error("Telegram message is empty or invalid.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message,
    }

    try:
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        logger.info("Telegram sendMessage called at %s", datetime.now(timezone.utc).isoformat())
        with urllib.request.urlopen(
            request,
            timeout=TELEGRAM_TIMEOUT,
        ) as response:

            if response.status != 200:
                logger.error("Telegram returned an unexpected HTTP status.")
                return False

            result = json.loads(response.read().decode("utf-8"))

            if isinstance(result, dict) and result.get("ok") is True:
                message_result = result.get("result")
                telegram_date = message_result.get("date") if isinstance(message_result, dict) else None
                logger.info("Telegram response date: %s", telegram_date)
                return True

            logger.error("Telegram API rejected the notification.")
            return False

    except urllib.error.HTTPError as exc:
        logger.error("Telegram HTTP error: %s", exc.code)
        exc.close()

    except TimeoutError:
        logger.error("Telegram request timed out.")

    except urllib.error.URLError:
        logger.error("Telegram connection failed or timed out.")

    except (ValueError, UnicodeError):
        logger.error("Invalid Telegram request or response.")

    except (OSError, HTTPException):
        logger.error("Telegram network operation failed.")

    return False
