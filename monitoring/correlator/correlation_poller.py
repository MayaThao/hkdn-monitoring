import logging
from threading import Event

from monitoring.correlator.correlation_runtime import CorrelationRuntime


logger = logging.getLogger(__name__)


def run_polling(
    runtime: CorrelationRuntime,
    stop_event: Event,
    interval_seconds: float = 1.0,
) -> None:
    """Check incident deadlines periodically until shutdown is requested."""
    if interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")

    while not stop_event.wait(interval_seconds):
        try:
            runtime.poll()
        except Exception:
            logger.exception("Could not poll incident deadlines")