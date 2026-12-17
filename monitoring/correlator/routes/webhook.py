import logging
from typing import Any, Callable

from flask import Blueprint, current_app, jsonify, request

from monitoring.correlator.rules import excluded_reason
from monitoring.correlator.services.payload_parser import parse_alert
from monitoring.correlator.services.validator import validate_webhook_payload


logger = logging.getLogger(__name__)

webhook_bp = Blueprint("webhook", __name__)


def process_webhook(
    payload: dict[str, Any],
    locate: Callable[[dict[str, Any]], Any] | None = None,
    skip_reason: Callable[[dict[str, Any]], str | None] | None = None,
) -> dict[str, Any]:
    """Process an Alertmanager webhook v4 payload."""

    if (locate is None) != (skip_reason is None):
        raise ValueError("locate and skip_reason must be provided together")

    alerts = validate_webhook_payload(payload)
    results = []

    for index, raw_alert in enumerate(alerts):
        normalized_alert = parse_alert(raw_alert)

        if normalized_alert is None:
            logger.warning(
                "Invalid alert at index %s: expected JSON object",
                index,
            )
            results.append({
                "index": index,
                "status": "invalid",
                "error": "Alert must be a JSON object",
                "raw": raw_alert,
            })
            continue

        alertname = normalized_alert.get("alertname")
        reason = None
        if isinstance(alertname, str):
            reason = excluded_reason(normalized_alert)

        if reason is None and locate is None:
            logger.info(
                "Alert normalized: fingerprint=%s alertname=%s "
                "host=%s scenario=%s status=%s",
                normalized_alert["fingerprint"],
                normalized_alert["alertname"],
                normalized_alert["host"],
                normalized_alert["scenario"],
                normalized_alert["status"],
            )
            results.append({
                "index": index,
                "status": "normalized",
                "alert": normalized_alert,
            })
            continue

        location = None
        if reason is None and locate is not None:
            location = locate(normalized_alert)
            if location is None and skip_reason is not None:
                reason = skip_reason(normalized_alert)

        if location is None:
            logger.info(
                "Alert skipped: fingerprint=%s reason=%s",
                normalized_alert["fingerprint"],
                reason,
            )
            results.append({
                "index": index,
                "status": "skipped",
                "skip_reason": reason,
                "raw": raw_alert,
            })
            continue

        results.append({
            "index": index,
            "status": "located",
            "alert": normalized_alert,
            "location": location,
        })

    return {
        "status": "success",
        "received": len(alerts),
        "processed": len(results),
        "results": results,
    }


@webhook_bp.post("/webhook")
def receive_webhook():
    """Receive Alertmanager webhook requests."""

    metrics = current_app.extensions["correlator_metrics"]
    metrics["webhook_requests"].inc()

    if not request.is_json:
        return jsonify({
            "status": "error",
            "message": "Content-Type must be application/json",
        }), 415

    payload = request.get_json(silent=True)

    try:
        result = process_webhook(
            payload,
            locate=current_app.config.get("TOPOLOGY_LOCATE"),
            skip_reason=current_app.config.get("TOPOLOGY_SKIP_REASON"),
        )
    except ValueError as exc:
        return jsonify({
            "status": "error",
            "message": str(exc),
        }), 400
    except Exception:
        logger.exception("Unexpected webhook processing error")
        return jsonify({
            "status": "error",
            "message": "Internal server error",
        }), 500

    metrics["alerts_received"].inc(result["received"])

    for item in result["results"]:
        status = item["status"]

        if status != "invalid":
            alert = item.get("alert", item.get("raw"))
            alert_status = alert.get("status")
            if alert_status in ("firing", "resolved"):
                metrics["correlator_alerts_received"].labels(
                    status=alert_status,
                ).inc()

        if status in ("normalized", "located"):
            metrics["alerts_processed"].inc()
        elif status == "invalid":
            metrics["alerts_invalid"].inc()
        elif status == "skipped":
            metrics["alerts_skipped"].inc()

        if status == "located":
            metrics["alerts_located"].inc()

    runtime = current_app.extensions.get("correlation_runtime")
    if runtime is not None:
        runtime.ingest_webhook(result["results"])

    return jsonify(result), 200