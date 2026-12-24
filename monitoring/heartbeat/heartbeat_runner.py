"""Main runtime entry point for RD-2 Heartbeat."""

import logging
import signal
import threading
import time

from monitoring.heartbeat.heartbeat_engine import HeartbeatEngine
from monitoring.heartbeat.heartbeat_notification import (
    HeartbeatNotification,
)
from monitoring.heartbeat.telegram_notifier import send_telegram
from monitoring.heartbeat.metrics_writer import write_metrics
from monitoring.heartbeat.telegram_health import TelegramHealth


LOGGER = logging.getLogger("heartbeat.runner")

OVERRIDE_DIR = "/var/lib/heartbeat/overrides"

stop_event = threading.Event()


def handle_shutdown(signum, frame):
    """Request a graceful shutdown."""
    LOGGER.info("Shutdown signal received: %s", signum)
    stop_event.set()


def run_cycle_once(engine, notification, health=None):
    """Execute one complete heartbeat cycle."""

    if health is not None:
        health.poll()

    result = engine.run_cycle()
    notification.process_result(result)

    if health is not None:
        result["metrics"].update(health.metrics())

    if not write_metrics(result["metrics"]):
        LOGGER.error("Unable to update Heartbeat metrics.")

    return result


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    signal.signal(signal.SIGTERM, handle_shutdown)
    signal.signal(signal.SIGINT, handle_shutdown)

    LOGGER.info("Starting RD-2 Heartbeat Runner.")

    # Keep both instances alive across all cycles.
    engine = HeartbeatEngine(
        override_dir=OVERRIDE_DIR,
    )

    health = TelegramHealth()

    def tracked_send(message):
        success = False
        try:
            success = send_telegram(message) is True
            return success
        finally:
            health.record_send(success)

    notification = HeartbeatNotification(send_telegram=tracked_send)

    interval = engine.config["check_interval_seconds"]

    LOGGER.info(
        "Heartbeat Runner initialized. Interval: %s seconds.",
        interval,
    )

    while not stop_event.is_set():
        cycle_started_at = time.monotonic()

        try:
            result = run_cycle_once(
                engine,
                notification,
                health,
            )

            LOGGER.info(
                "Heartbeat cycle completed. Status: %s, "
                "Alerting enabled: %s",
                result["status"],
                result["alerting_enabled"],
            )

        except Exception:
            LOGGER.exception("Heartbeat cycle failed.")

        # Measure the interval from the beginning of the cycle.
        elapsed = time.monotonic() - cycle_started_at
        remaining = max(0, interval - elapsed)

        # Keep the wait interruptible for graceful shutdown.
        stop_event.wait(remaining)

    LOGGER.info("RD-2 Heartbeat Runner stopped.")


if __name__ == "__main__":
    main()
