from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_messages import (
    format_incident_message,
    format_recovery_message,
)


def test_incident_message_includes_root_cause_and_impact():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    incident.add_firing(("alert-01", "2026-12-15T10:00:00Z"), {})
    incident.add_firing(("alert-02", "2026-12-15T10:00:10Z"), {})
    root_cause = {
        "severity": "critical",
        "title": "Sự cố vm-db",
        "description": "VM3 mất kết nối",
        "affected": ["db", "web"],
        "affected_hosts": ["vm-db"],
        "started_at": "2026-12-15T10:00:00Z",
    }

    message = format_incident_message(
        incident, root_cause, dashboard_url="https://example.com/dashboard"
    )

    assert message.splitlines() == [
        "[CRITICAL] Sự cố vm-db",
        "Nguyên nhân gốc: VM3 mất kết nối",
        "Dịch vụ ảnh hưởng: db, web",
        "Host ảnh hưởng: vm-db",
        "Đã gộp 2 cảnh báo",
        "Bắt đầu: 2026-12-15T10:00:00Z",
        "Dashboard: https://example.com/dashboard",
    ]


def test_recovery_message_includes_downtime():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)

    message = format_recovery_message(
        incident, {"title": "Sự cố vm-db"}, duration_seconds=380
    )

    assert message.splitlines() == [
        "[RESOLVED] Sự cố vm-db đã khôi phục",
        "Thời gian gián đoạn: 6 phút 20 giây",
    ]