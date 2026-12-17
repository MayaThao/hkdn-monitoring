
from flask import Blueprint, Response, current_app
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest


metrics_bp = Blueprint("metrics", __name__)


@metrics_bp.get("/metrics")
def metrics():
    """Expose application metrics in Prometheus format."""

    registry = current_app.extensions["correlator_registry"]

    return Response(
        generate_latest(registry),
        content_type=CONTENT_TYPE_LATEST,
    )
