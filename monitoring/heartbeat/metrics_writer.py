
"""Prometheus textfile metrics writer for RD-2 Heartbeat."""

import logging
import math
import os
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_METRICS_PATH = Path(
    "/var/lib/heartbeat/metrics/heartbeat.prom"
)

METRIC_NAMES = (
    "heartbeat_last_check_timestamp_seconds",
    "heartbeat_status",
    "heartbeat_alerting_enabled",
    "heartbeat_telegram_up",
    "heartbeat_telegram_failures_total",
)


def write_metrics(
    metrics: dict,
    output_path=DEFAULT_METRICS_PATH,
) -> bool:
    """Validate and atomically write Heartbeat metrics."""

    temp_path = None

    try:
        if not isinstance(metrics, dict):
            raise ValueError("Metrics must be a dictionary.")

        lines = []

        for name in METRIC_NAMES:
            if name not in metrics:
                raise ValueError(f"Missing metric: {name}")

            value = metrics[name]

            if type(value) not in (int, float):
                raise ValueError(f"Invalid metric type: {name}")

            if not math.isfinite(value):
                raise ValueError(f"Invalid metric value: {name}")

            if name == "heartbeat_last_check_timestamp_seconds":
                if value < 0:
                    raise ValueError("Invalid heartbeat timestamp.")
            elif name == "heartbeat_telegram_failures_total":
                if type(value) is not int or value < 0:
                    raise ValueError("Invalid Telegram failure counter")
            elif value not in (0, 1):
                raise ValueError(f"Invalid binary metric: {name}")

            metric_type = "counter" if name == "heartbeat_telegram_failures_total" else "gauge"
            lines.append(f"# TYPE {name} {metric_type}")
            lines.append(f"{name} {value}")

        content = "\n".join(lines) + "\n"
        output_path = Path(output_path)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=output_path.parent,
            prefix=".heartbeat-",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)

            temp_file.write(content)
            temp_file.flush()
            os.fsync(temp_file.fileno())

        os.chmod(temp_path, 0o644)
        os.replace(temp_path, output_path)

        logger.debug("Heartbeat metrics updated successfully.")
        return True

    except (OSError, ValueError, TypeError, OverflowError) as exc:
        logger.error(
            "Heartbeat metrics write failed: %s",
            type(exc).__name__,
        )
        return False

    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                logger.warning("Unable to clean temporary metrics file.")
