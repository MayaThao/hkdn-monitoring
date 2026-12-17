"""Integration test với payload Alertmanager thật do N3-3A cung cấp (SCRUM-95).

Nguồn: monitoring/evidence/07-12-2026/Scrum-68/
- 09-as09-prometheus-alert-firing.json   (AS-09 ScrapeTargetFailure vm-web, firing)
- 10-as09-prometheus-alert-resolved.json (cùng cảnh báo, resolved)

Kiểm tra cả hai dạng đầu vào mà N3-3A có thể truyền cho find_root_cause():
alert gốc trong alerts[] và alert đã chuẩn hóa theo contract 13 trường (14/12/2026).
"""

import json
from pathlib import Path

import pytest

from rules import alerts_from_payloads, find_root_cause
from topology import load_topology

REPO = Path(__file__).resolve().parents[3]
SAMPLES = REPO / "monitoring" / "evidence" / "07-12-2026" / "Scrum-68"
FIRING = SAMPLES / "09-as09-prometheus-alert-firing.json"
RESOLVED = SAMPLES / "10-as09-prometheus-alert-resolved.json"

pytestmark = pytest.mark.skipif(not FIRING.exists() or not RESOLVED.exists(),
                                reason="Không tìm thấy payload mẫu của N3-3A")

CONTRACT_KEYS = ("fingerprint", "status", "alertname", "scenario", "severity", "host", "site", "rack",
                 "startsAt", "endsAt", "labels", "annotations", "raw")


@pytest.fixture(scope="module")
def topo():
    return load_topology(Path(__file__).resolve().parents[1] / "topology.yml")


def payload(path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalize(alert):
    """Mô phỏng Normalizer của N3-3A theo contract đã thống nhất (chỉ dùng trong test)."""
    labels = alert.get("labels") or {}
    ends = alert.get("endsAt")
    return {
        "fingerprint": alert.get("fingerprint"),
        "status": alert.get("status"),
        "alertname": labels.get("alertname"),
        "scenario": labels.get("scenario"),
        "severity": labels.get("severity"),
        "host": labels.get("host"),
        "site": labels.get("site"),
        "rack": labels.get("rack"),
        "startsAt": alert.get("startsAt"),
        "endsAt": None if not ends or ends.startswith("0001-") else ends,
        "labels": labels,
        "annotations": alert.get("annotations") or {},
        "raw": alert,
    }


def test_sample_payloads_are_alertmanager_v4():
    for path in (FIRING, RESOLVED):
        p = payload(path)
        assert p["version"] == "4" and isinstance(p["alerts"], list) and p["alerts"]
    assert payload(FIRING)["alerts"][0]["fingerprint"] == payload(RESOLVED)["alerts"][0]["fingerprint"]


@pytest.mark.parametrize("form", ["raw", "normalized"])
def test_firing_payload_gives_r5_exporter_on_vm_web(topo, form):
    alerts = alerts_from_payloads([payload(FIRING)])
    if form == "normalized":
        alerts = [normalize(x) for x in alerts]
        assert all(set(x) == set(CONTRACT_KEYS) for x in alerts)
    r = find_root_cause(alerts, topo)
    assert r["rule"] == "R5"
    assert r["root_cause"] == "vm-web" and r["root_cause_type"] == "exporter"
    assert r["rack"] == "rack-02" and r["site"] == "site-01"  # tra theo topology, payload không có site/rack
    assert r["affected"] == [] and r["affected_hosts"] == []
    assert r["severity"] == "warning"
    assert r["started_at"] == "2026-12-07T07:35:11.676Z"
    assert r["merged_alerts"][0]["alertname"] == "ScrapeTargetFailure"
    assert r["passthrough"] == []


@pytest.mark.parametrize("form", ["raw", "normalized"])
def test_resolved_payload_gives_no_rule(topo, form):
    alerts = alerts_from_payloads([payload(RESOLVED)])
    if form == "normalized":
        alerts = [normalize(x) for x in alerts]
    r = find_root_cause(alerts, topo)
    assert r["rule"] is None
    assert [m["status"] for m in r["merged_alerts"]] == ["resolved"]


def test_incident_state_after_resolved_update(topo):
    """N3-3A giữ trạng thái mới nhất theo (fingerprint, startsAt): firing rồi resolved -> sự cố đóng."""
    state = {}
    for p in (payload(FIRING), payload(RESOLVED)):
        for x in p["alerts"]:
            state[(x["fingerprint"], x["startsAt"])] = normalize(x)
    assert len(state) == 1  # cùng cặp khóa -> cập nhật, không tạo cảnh báo mới
    r = find_root_cause(list(state.values()), topo)
    assert r["rule"] is None and r["merged_alerts"][0]["status"] == "resolved"


def test_normalized_endsat_zero_value_becomes_none():
    a = normalize(payload(FIRING)["alerts"][0])
    assert a["endsAt"] is None and a["raw"]["endsAt"].startswith("0001-")


def test_rules_importable_as_package():
    """N3-3A import theo kiểu package từ thư mục gốc repo (cách app.py của SCRUM-91 import topology)."""
    import importlib
    import sys

    sys.path.insert(0, str(REPO))
    try:
        mod = importlib.import_module("monitoring.correlator.rules")
        topo_mod = importlib.import_module("monitoring.correlator.topology")
        topo = topo_mod.load_topology(REPO / "monitoring" / "correlator" / "topology.yml")
        r = mod.find_root_cause([{"scenario": "AS-04", "host": "vm-db", "status": "firing"}], topo)
        assert r["rule"] == "R2" and r["root_cause"] == "vm-db"
    finally:
        sys.path.remove(str(REPO))


def test_wrong_label_alert_is_passed_through(topo):
    """host_mismatch: AS-05 (Web) gắn nhầm host=vm-db -> chuyển tiếp nguyên dạng, không tương quan."""
    raw = json.loads(json.dumps(payload(FIRING)["alerts"][0]))
    raw["labels"].update({"scenario": "AS-05", "alertname": "WebServiceDown", "host": "vm-db", "severity": "critical"})
    r = find_root_cause([normalize(raw)], topo)
    assert r["rule"] is None
    assert r["passthrough"] == [{"reason": "host_mismatch", "alert": raw}]
