
import logging

from flask import Flask
from prometheus_client import CollectorRegistry, Counter

from monitoring.correlator.config import Config
from monitoring.correlator.routes.health import health_bp
from monitoring.correlator.routes.metrics import metrics_bp
from monitoring.correlator.routes.webhook import webhook_bp

from pathlib import Path
from monitoring.correlator.topology import load_topology

logger = logging.getLogger(__name__)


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

    application.run(
        host=application.config["HOST"],
        port=application.config["PORT"],
        debug=application.config["DEBUG"],
    )
