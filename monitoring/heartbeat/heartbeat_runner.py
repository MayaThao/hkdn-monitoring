"""Main runtime entry point for RD-2 Heartbeat."""

import logging
import signal
import threading

from monitoring.heartbeat.heartbeat_engine import HeartbeatEngine
from monitoring.heartbeat.heartbeat_notification import (
    HeartbeatNotification,
)
from monitoring.heartbeat.telegram_notifier import send_telegram
from monitoring.heartbeat.metrics_writer import write_metrics


LOGGER = logging.getLogger("heartbeat.runner")

OVERRIDE_DIR = "/var/lib/heartbeat/overrides"

stop_event = threading.Event()


def handle_shutdown(signum, frame):
    """Request a graceful shutdown."""
    LOGGER.info("Shutdown signal received: %s", signum)
    stop_event.set()


def run_cycle_once(engine, notification):
    """Execute one complete heartbeat cycle."""

    result = engine.run_cycle()

    notification.process_result(result)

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

    notification = HeartbeatNotification(
        send_telegram=send_telegram,
    )

    interval = engine.config["check_interval_seconds"]

    LOGGER.info(
        "Heartbeat Runner initialized. Interval: %s seconds.",
        interval,
    )

    while not stop_event.is_set():
        try:
            result = run_cycle_once(
                engine,
                notification,
            )

            LOGGER.info(
                "Heartbeat cycle completed. Status: %s, "
                "Alerting enabled: %s",
                result["status"],
                result["alerting_enabled"],
            )

        except Exception:
            LOGGER.exception("Heartbeat cycle failed.")

        # Wait interruptibly instead of using time.sleep().
        stop_event.wait(interval)

    LOGGER.info("RD-2 Heartbeat Runner stopped.")


if __name__ == "__main__":
    main()
