
from flask import Blueprint, jsonify


health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Health check endpoint."""

    return jsonify({
        "status": "healthy",
        "service": "alertmanager-webhook-receiver",
    }), 200
