from collections.abc import Mapping

from monitoring.correlator.incident import Incident


def format_incident_message(
    incident: Incident,
    root_cause: Mapping[str, object],
    *,
    dashboard_url: str | None = None,
    rebuilt_after_restart: bool = False,
) -> str:
    severity = str(root_cause.get("severity") or "warning").upper()
    title = root_cause.get("title") or f"Sự cố {incident.incident_id}"
    description = (
        root_cause.get("description")
        or root_cause.get("root_cause")
        or "Chưa xác định"
    )
    affected = root_cause.get("affected")
    affected_hosts = root_cause.get("affected_hosts")

    lines = [f"[{severity}] {title}"]

    if rebuilt_after_restart:
        lines.append("Sự cố được dựng lại sau khi dịch vụ khởi động lại.")

    lines.append(f"Nguyên nhân gốc: {description}")

    if isinstance(affected, (list, tuple)) and affected:
        lines.append("Dịch vụ ảnh hưởng: " + ", ".join(map(str, affected)))

    if isinstance(affected_hosts, (list, tuple)) and affected_hosts:
        lines.append("Host ảnh hưởng: " + ", ".join(map(str, affected_hosts)))

    lines.append(f"Đã gộp {len(incident.alerts)} cảnh báo")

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
    title = root_cause.get("title") or f"Sự cố {incident.incident_id}"
    minutes, seconds = divmod(max(0, int(duration_seconds)), 60)
    return (
        f"[RESOLVED] {title} đã khôi phục\n"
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
    title = root_cause.get("title") or f"Sự cố {incident.incident_id}"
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
        f"[RESOLVED] {title} đã xảy ra và tự khôi phục",
        f"Nguyên nhân gốc: {description}",
        f"Ảnh hưởng: {affected_names or 'Không ghi nhận'}",
        f"Bắt đầu: {opened_at} – Khôi phục: {resolved_at}",
        f"Thời gian gián đoạn: {minutes} phút {seconds} giây",
    ])