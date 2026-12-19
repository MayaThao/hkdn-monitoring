from monitoring.correlator.incident import Incident
from monitoring.correlator.incident_messages import (
    format_incident_message,
    format_recovery_message,
)


def test_incident_message_includes_root_cause_and_impact():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)
    incident.add_firing(
        ("alert-01", "2026-12-15T10:00:00Z"),
        {"alertname": "HostDown", "host": "vm-db"},
    )
    incident.add_firing(
        ("alert-02", "2026-12-15T10:00:10Z"),
        {"alertname": "ScrapeTargetFailure", "host": "vm-db"},
    )
    root_cause = {
        "severity": "critical",
        "root_cause_type": "host",
        "host": "vm-db",
        "description": "VM3 mất kết nối",
        "affected": ["db", "web"],
        "affected_hosts": ["vm-db"],
        "started_at": "2026-12-15T10:00:00Z",
    }

    message = format_incident_message(
        incident, root_cause, dashboard_url="https://example.com/dashboard"
    )

    assert message.splitlines() == [
        "[FIRING][CRITICAL] Sự cố máy – vm-db",
        "Nguyên nhân gốc: VM3 mất kết nối",
        "Dịch vụ ảnh hưởng: db, web",
        "Host ảnh hưởng: vm-db",
        "Đã gộp 2 cảnh báo: HostDown vm-db, ScrapeTargetFailure vm-db",
        "Bắt đầu: 2026-12-15T10:00:00Z",
        "Dashboard: https://example.com/dashboard",
    ]


def test_recovery_message_includes_downtime():
    incident = Incident(incident_id="incident-01", window_deadline=60.0)

    message = format_recovery_message(
        incident,
        {"root_cause_type": "rack", "root_cause": "rack-02", "site": "site-01",
         "severity": "critical"},
        duration_seconds=380,
    )

    assert message.splitlines() == [
        "[RESOLVED][CRITICAL] Sự cố rack-02 – site-01 đã khôi phục",
        "Thời gian gián đoạn: 6 phút 20 giây",
    ]