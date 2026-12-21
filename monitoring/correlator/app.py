
import logging
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from threading import Event, Thread

from flask import Flask
from prometheus_client import CollectorRegistry, Counter

from monitoring.correlator.config import Config
from monitoring.correlator.correlation_poller import run_polling
from monitoring.correlator.correlation_setup import build_correlation_runtime
from monitoring.correlator.routes.health import health_bp
from monitoring.correlator.routes.metrics import metrics_bp
from monitoring.correlator.routes.webhook import webhook_bp
from monitoring.correlator.rules import find_root_cause
from monitoring.correlator.telegram import send_to_telegram
from monitoring.correlator.topology import load_topology

logger = logging.getLogger(__name__)


def send_to_console(message: str) -> bool:
    logger.info("Correlation notification (console)\n%s", message)
    return True


def create_app(
    locate=None,
    skip_reason=None,
    config_override=None,
) -> Flask:
    """Create and configure the Correlator Flask application."""

    app = Flask(__name__)
    app.config.from_object(Config)

    if config_override:
        app.config.update(config_override)

    topology = None
    if locate is None and skip_reason is None:
        topology = load_topology(Path(__file__).with_name("topology.yml"))
        locate = topology.locate
        skip_reason = topology.skip_reason

    app.config["TOPOLOGY_LOCATE"] = locate
    app.config["TOPOLOGY_SKIP_REASON"] = skip_reason

    registry = CollectorRegistry()

    metrics = {
        "webhook_requests": Counter(
            "correlator_webhook_requests",
            "Total webhook requests received.",
            registry=registry,
        ),
        "alerts_received": Counter(
            "correlator_webhook_alerts_received",
            "Total alert entries in valid webhook payloads.",
            registry=registry,
        ),
        "correlator_alerts_received": Counter(
            "correlator_alerts_received",
            "Total valid alerts received, grouped by alert status.",
            labelnames=("status",),
            registry=registry,
        ),
        "alerts_processed": Counter(
            "correlator_alerts_processed",
            "Total alerts normalized or located successfully.",
            registry=registry,
        ),
        "alerts_invalid": Counter(
            "correlator_alerts_invalid",
            "Total invalid alert objects.",
            registry=registry,
        ),
        "alerts_skipped": Counter(
            "correlator_alerts_skipped",
            "Total alerts skipped by topology validation.",
            registry=registry,
        ),
        "alerts_located": Counter(
            "correlator_alerts_located",
            "Total alerts successfully located in topology.",
            registry=registry,
        ),
    }

    app.extensions["correlator_registry"] = registry
    app.extensions["correlator_metrics"] = metrics

    if topology is not None:
        token = app.config["TELEGRAM_BOT_TOKEN"]
        chat_id = app.config["TELEGRAM_CHAT_ID"]
        if bool(token) != bool(chat_id):
            raise ValueError(
                "Configure both CORRELATOR_TELEGRAM_BOT_TOKEN and CORRELATOR_TELEGRAM_CHAT_ID"
            )
        sender = send_to_console
        if token and chat_id:
            sender = partial(send_to_telegram, token=token, chat_id=chat_id)

        app.extensions["correlation_runtime"] = build_correlation_runtime(
            registry=registry,
            topology=topology,
            resolve_root_cause=find_root_cause,
            send_message=sender,
            log_path=Path(app.config["INCIDENT_LOG_PATH"]),
            restarted_at=datetime.now(UTC),
        )

    app.register_blueprint(webhook_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(metrics_bp)

    return app


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    application = create_app()
    stop_polling = Event()
    poller = Thread(
        target=run_polling,
        args=(application.extensions["correlation_runtime"], stop_polling),
        name="correlation-poller",
        daemon=True,
    )
    poller.start()
    try:
        application.run(
            host=application.config["HOST"],
            port=application.config["PORT"],
            debug=application.config["DEBUG"],
            use_reloader=False,
        )
    finally:
        stop_polling.set()
        poller.join()
