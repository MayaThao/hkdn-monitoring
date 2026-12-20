import json
from collections.abc import Mapping

from monitoring.correlator.incident import Incident


def _incident_header(
    status: str, incident: Incident, root_cause: Mapping[str, object]
) -> str:
    severity = str(root_cause.get("severity") or "warning").upper()
    title = root_cause.get("title") or f"Sự cố {incident.incident_id}"
    kind = root_cause.get("root_cause_type")
    location = root_cause.get("host")

    if kind == "rack":
        title = f"Sự cố {root_cause['root_cause']}"
        location = root_cause.get("site")
    elif kind == "host":
        title = "Sự cố máy"
    elif kind == "exporter":
        title = "Sự cố exporter"
    elif kind == "service":
        service = root_cause.get("root_cause")
        title = {"db": "Sự cố Database", "web": "Sự cố Web"}.get(
            service, f"Sự cố dịch vụ {service}"
        )

    header = f"[{status}][{severity}] {title}"
    if location:
        header += f" – {location}"
    return header


def format_passthrough_alert(alert: Mapping[str, object]) -> str:
    """Render the original Alertmanager alert without changing its fields."""
    labels = alert.get("labels")
    if not isinstance(labels, Mapping):
        labels = {}
    status = str(alert.get("status") or "firing").upper()
    severity = str(labels.get("severity") or "unknown").upper()
    name = labels.get("alertname") or "Alertmanager"
    host = labels.get("host") or labels.get("instance") or "không rõ host"
    return f"[{status}][{severity}] {name} – {host}\n" + json.dumps(
        dict(alert), ensure_ascii=False, indent=2
    )


def format_incident_message(
    incident: Incident,
    root_cause: Mapping[str, object],
    *,
    dashboard_url: str | None = None,
    rebuilt_after_restart: bool = False,
) -> str:
    description = (
        root_cause.get("description")
        or root_cause.get("root_cause")
        or "Chưa xác định"
    )
    affected = root_cause.get("affected")
    affected_hosts = root_cause.get("affected_hosts")

    lines = [_incident_header("FIRING", incident, root_cause)]

    if rebuilt_after_restart:
        lines.append("Sự cố được dựng lại sau khi dịch vụ khởi động lại.")

    lines.append(f"Nguyên nhân gốc: {description}")

    if isinstance(affected, (list, tuple)) and affected:
        lines.append("Dịch vụ ảnh hưởng: " + ", ".join(map(str, affected)))

    if isinstance(affected_hosts, (list, tuple)) and affected_hosts:
        lines.append("Host ảnh hưởng: " + ", ".join(map(str, affected_hosts)))

    alerts = []
    for alert in incident.alerts.values():
        if alert_name := alert.get("alertname"):
            host = alert.get("host")
            alerts.append(f"{alert_name} {host}" if host else str(alert_name))
    merged = f"Đã gộp {len(incident.alerts)} cảnh báo"
    if alerts:
        merged += ": " + ", ".join(alerts)
    lines.append(merged)

    if started_at := root_cause.get("started_at"):
        lines.append(f"Bắt đầu: {started_at}")

    if dashboard_url:
        lines.append(f"Dashboard: {dashboard_url}")

    return "\n".join(lines)


def format_recovery_message(
    incident: Incident,
    root_cause: Mapping[str, object],
    duration_seconds: float,
) -> str:
    header = _incident_header("RESOLVED", incident, root_cause)
    minutes, seconds = divmod(max(0, int(duration_seconds)), 60)
    return (
        f"{header} đã khôi phục\n"
        f"Thời gian gián đoạn: {minutes} phút {seconds} giây"
    )


def format_combined_recovery_message(
    incident: Incident,
    root_cause: Mapping[str, object],
    *,
    opened_at: str,
    resolved_at: str,
    duration_seconds: float,
) -> str:
    header = _incident_header("RESOLVED", incident, root_cause)
    description = (
        root_cause.get("description")
        or root_cause.get("root_cause")
        or "Chưa xác định"
    )
    affected = root_cause.get("affected")
    affected_names = (
        ", ".join(map(str, affected)) if isinstance(affected, (list, tuple)) else ""
    )
    minutes, seconds = divmod(max(0, int(duration_seconds)), 60)
    return "\n".join([
        f"{header} đã xảy ra và tự khôi phục",
        f"Nguyên nhân gốc: {description}",
        f"Ảnh hưởng: {affected_names or 'Không ghi nhận'}",
        f"Bắt đầu: {opened_at} – Khôi phục: {resolved_at}",
        f"Thời gian gián đoạn: {minutes} phút {seconds} giây",
    ])