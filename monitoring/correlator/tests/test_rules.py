"""Test quy tắc nguyên nhân gốc R1 – R5 (SCRUM-95).

Dữ liệu: payload Alertmanager webhook v4 mô phỏng trong tests/fixtures/alerts/
(dạng giống monitoring/evidence/07-12-2026/Scrum-68/09-as09-prometheus-alert-firing.json).
Chạy từ thư mục gốc repo:  python -m pytest monitoring/correlator/tests -v
"""

import json
from pathlib import Path

import pytest

from rules import alerts_from_payloads, excluded_reason, find_root_cause
from topology import load_topology

HERE = Path(__file__).resolve().parent
ALERTS = HERE / "fixtures" / "alerts"
TOPO_FIXTURES = HERE / "fixtures" / "topology"


@pytest.fixture(scope="module")
def topo():
    return load_topology(HERE.parent / "topology.yml")


def load(name):
    return alerts_from_payloads(json.loads((ALERTS / name).read_text(encoding="utf-8")))


def a(scenario, host, status="firing", severity="critical", starts="2026-12-14T09:01:00Z", fp=None):
    """Cảnh báo đã chuẩn hóa theo hợp đồng với N3-3A."""
    alertname = "MySQLUnavailable" if scenario == "AS-07" else scenario
    return {
        "fingerprint": fp or f"{scenario}-{host}",
        "status": status,
        "alertname": alertname,
        "scenario": scenario,
        "severity": severity,
        "host": host,
        "site": "site-01",
        "rack": None,
        "startsAt": starts,
        "endsAt": None,
        "labels": {},
        "annotations": {},
        "raw": {"labels": {"alertname": alertname, "host": host}},
    }


# ---------------------------------------------------------------------------
# CR-1 → CR-4 (đặc tả mục 4.11), bằng payload Alertmanager
# ---------------------------------------------------------------------------

CR_CASES = [
    # file, rule, root_cause, root type, affected services, affected hosts
    ("cr1-tat-vm3.json", "R2", "vm-db", "host", ["web", "db"], ["vm-db"]),
    ("cr1-tat-vm3-khong-inhibition.json", "R2", "vm-db", "host", ["web", "db"], ["vm-db"]),
    ("cr2-dung-mysql.json", "R3", "db", "service", ["web"], []),
    ("cr2-dung-mysql-web-loi.json", "R3", "db", "service", ["web"], []),
    ("cr3-tat-vm2-vm3.json", "R1", "rack-02", "rack", ["web", "db"], ["vm-web", "vm-db"]),
    ("cr4-dung-node-exporter-vm2.json", "R5", "vm-web", "exporter", [], []),
]


@pytest.mark.parametrize(
    "fixture, rule, root, kind, affected, hosts", CR_CASES,
    ids=["CR-1", "CR-1-khong-inhibition", "CR-2", "CR-2-web-cung-loi", "CR-3", "CR-4"],
)
def test_cr_scenarios(topo, fixture, rule, root, kind, affected, hosts):
    result = find_root_cause(load(fixture), topo)
    assert result["rule"] == rule
    assert result["root_cause"] == root
    assert result["root_cause_type"] == kind
    assert result["affected"] == affected
    assert result["affected_hosts"] == hosts
    assert result["site"] == "site-01"
    assert result["passthrough"] == []


def test_cr1_database_and_web_affected(topo):
    r = find_root_cause(load("cr1-tat-vm3.json"), topo)
    assert r["rack"] == "rack-02" and r["host"] == "vm-db"
    assert r["severity"] == "critical"
    assert r["started_at"] == "2026-12-14T09:01:05.120Z"
    assert r["description"] == "vm-db không phản hồi (AS-04)"


def test_cr1_without_inhibition_merges_consequences(topo):
    r = find_root_cause(load("cr1-tat-vm3-khong-inhibition.json"), topo)
    assert [m["scenario"] for m in r["merged_alerts"]] == ["AS-04", "AS-07", "AS-09"]
    assert r["severity"] == "critical"  # AS-09 là warning, mức cao nhất vẫn critical


def test_cr2_web_still_http_200_but_affected(topo):
    r = find_root_cause(load("cr2-dung-mysql.json"), topo)
    assert r["indirectly_affected"] == ["web"]  # Web chưa tự báo lỗi
    assert "HTTP 200" in r["description"] and "phụ thuộc db" in r["description"]


def test_cr2_with_web_alert_web_is_consequence(topo):
    r = find_root_cause(load("cr2-dung-mysql-web-loi.json"), topo)
    assert r["root_cause"] == "db" and r["root_causes"] == ["db"]
    assert r["indirectly_affected"] == []  # Web đã tự báo AS-05
    assert len(r["merged_alerts"]) == 2


def test_cr3_mentions_network_loss_not_only_rack_failure(topo):
    r = find_root_cause(load("cr3-tat-vm2-vm3.json"), topo)
    assert "hoặc mất kết nối mạng tới rack-02" in r["description"]
    assert r["title"] == "Sự cố rack-02 (site-01)"
    assert r["started_at"] == "2026-12-14T09:01:05.000Z"  # sớm nhất trong 2 POST


def test_cr4_exporter_only_no_service_affected(topo):
    r = find_root_cause(load("cr4-dung-node-exporter-vm2.json"), topo)
    assert r["severity"] == "warning"
    assert "máy vẫn chạy" in r["description"]


# ---------------------------------------------------------------------------
# Từng quy tắc và thứ tự ưu tiên
# ---------------------------------------------------------------------------


def test_r1_needs_every_host_of_rack(topo):
    # chỉ 1/2 máy của rack-02 tắt -> R2, không phải R1
    r = find_root_cause([a("AS-04", "vm-web")], topo)
    assert r["rule"] == "R2" and r["root_cause"] == "vm-web"
    assert r["affected"] == ["web"]  # db vẫn chạy, web không phụ thuộc ngược


def test_r1_ignores_rack_with_single_host(topo):
    # rack-01 chỉ có 1 máy -> không xét R1
    r = find_root_cause([a("AS-04", "vm-monitoring")], topo)
    assert r["rule"] == "R2" and r["root_cause"] == "vm-monitoring"
    assert r["affected"] == []  # không có dịch vụ khai báo trên vm-monitoring


def test_r1_also_lists_other_down_hosts(topo):
    alerts = [a("AS-04", "vm-web"), a("AS-04", "vm-db"), a("AS-04", "vm-monitoring")]
    r = find_root_cause(alerts, topo)
    assert r["rule"] == "R1" and r["root_cause"] == "rack-02"
    assert r["affected_hosts"] == ["vm-monitoring", "vm-web", "vm-db"]


def test_r2_wins_over_r3(topo):
    # AS-04 vm-web và AS-07 vm-db: R2 khớp trước, dừng
    r = find_root_cause([a("AS-07", "vm-db"), a("AS-04", "vm-web")], topo)
    assert r["rule"] == "R2" and r["root_cause"] == "vm-web"


def test_r2_multiple_hosts_in_different_racks(topo):
    r = find_root_cause([a("AS-04", "vm-db"), a("AS-04", "vm-monitoring")], topo)
    assert r["rule"] == "R2"
    assert r["root_causes"] == ["vm-monitoring", "vm-db"]  # theo thứ tự topology
    assert r["affected"] == ["web", "db"]


def test_r3_wins_over_r4(topo):
    r = find_root_cause([a("AS-05", "vm-web"), a("AS-07", "vm-db")], topo)
    assert r["rule"] == "R3" and r["root_cause"] == "db"


def test_r4_web_only(topo):
    r = find_root_cause(load("r4-web-loi.json"), topo)
    assert r["rule"] == "R4" and r["root_cause"] == "web"
    assert r["affected"] == [] and r["affected_hosts"] == []


def test_r4_wins_over_r5(topo):
    r = find_root_cause([a("AS-09", "vm-web", severity="warning"), a("AS-05", "vm-web")], topo)
    assert r["rule"] == "R4"


def test_r5_not_used_when_same_host_has_as04(topo):
    r = find_root_cause([a("AS-09", "vm-web", severity="warning"), a("AS-04", "vm-web")], topo)
    assert r["rule"] == "R2" and r["root_cause"] == "vm-web"


def test_r5_multiple_exporters(topo):
    r = find_root_cause([a("AS-09", "vm-db", severity="warning"), a("AS-09", "vm-web", severity="warning")], topo)
    assert r["rule"] == "R5" and r["root_causes"] == ["vm-web", "vm-db"]


# ---------------------------------------------------------------------------
# Cảnh báo thiếu nhãn, ngoài phạm vi, đã resolved
# ---------------------------------------------------------------------------


def test_passthrough_alerts_do_not_change_result(topo):
    r = find_root_cause(load("ca-loi-nhan-va-pham-vi.json"), topo)
    assert [p["reason"] for p in r["passthrough"]] == ["missing_host", "missing_scenario", "out_of_scope", "unknown_host"]
    assert r["rule"] == "R5" and r["root_cause"] == "vm-web"  # chỉ AS-09 vm-web được tương quan
    assert len(r["merged_alerts"]) == 1
    # chuyển tiếp nguyên dạng = alert gốc của Alertmanager
    assert all("labels" in p["alert"] and "fingerprint" in p["alert"] for p in r["passthrough"])


def test_passthrough_uses_raw_of_normalized_alert(topo):
    alert = a("AS-01", "vm-web")
    r = find_root_cause([alert], topo)
    assert r["passthrough"] == [{"reason": "out_of_scope", "alert": alert["raw"]}]


def test_only_passthrough_alerts_gives_no_rule(topo):
    r = find_root_cause([a("AS-01", "vm-web"), a("AS-04", "vm3-database")], topo)
    assert r["rule"] is None and r["root_cause"] is None
    assert len(r["passthrough"]) == 2


def test_empty_incident(topo):
    r = find_root_cause([], topo)
    assert r["rule"] is None and r["merged_alerts"] == [] and r["passthrough"] == []


def test_resolved_alerts_are_merged_but_not_used_for_rules(topo):
    alerts = [a("AS-04", "vm-db", status="resolved"), a("AS-07", "vm-db")]
    r = find_root_cause(alerts, topo)
    assert r["rule"] == "R3"  # AS-04 đã resolved, chỉ còn AS-07 firing
    assert len(r["merged_alerts"]) == 2


def test_all_resolved_gives_no_rule(topo):
    r = find_root_cause(load("cr1-da-khoi-phuc.json"), topo)
    assert r["rule"] is None
    assert r["merged_alerts"][0]["status"] == "resolved"


def test_result_has_stable_keys(topo):
    keys = {"rule", "root_cause", "root_causes", "root_cause_type", "host", "rack", "site", "title",
            "description", "affected", "affected_hosts", "indirectly_affected", "severity", "started_at",
            "merged_alerts", "passthrough"}
    assert set(find_root_cause([], topo)) == keys
    assert set(find_root_cause(load("cr3-tat-vm2-vm3.json"), topo)) == keys


def test_merged_alert_summary_fields(topo):
    r = find_root_cause(load("cr4-dung-node-exporter-vm2.json"), topo)
    m = r["merged_alerts"][0]
    assert set(m) == {"fingerprint", "alertname", "scenario", "host", "status", "startsAt"}
    assert m["alertname"] == "ScrapeTargetFailure" and m["scenario"] == "AS-09"


@pytest.mark.parametrize(
    "starts, expected",
    [
        (["2026-12-14T09:01:20Z", "2026-12-14T09:01:05.5Z"], "2026-12-14T09:01:05.5Z"),
        (["2026-12-14T09:01:05.123456789Z", "2026-12-14T09:01:05.2Z"], "2026-12-14T09:01:05.123456789Z"),
        (["0001-01-01T00:00:00Z", "2026-12-14T09:00:00Z"], "2026-12-14T09:00:00Z"),
        (["khong-phai-thoi-gian"], None),
        # cùng phần lẻ giây, khác múi giờ: 10:00:00.125+07:00 = 03:00:00.125Z, sớm hơn 04:00:00.125Z
        (["2026-12-14T04:00:00.125Z", "2026-12-14T10:00:00.125+07:00"], "2026-12-14T10:00:00.125+07:00"),
        (["2026-12-14T10:00:00.5+07:00", "2026-12-14T03:00:00.4Z"], "2026-12-14T03:00:00.4Z"),
    ],
    ids=["le-giay", "nano-giay", "bo-qua-gia-tri-0001", "sai-dinh-dang", "le-giay-mui-gio", "le-giay-mui-gio-2"],
)
def test_started_at_is_earliest(topo, starts, expected):
    alerts = [a("AS-04", "vm-db", starts=s, fp=str(i)) for i, s in enumerate(starts)]
    assert find_root_cause(alerts, topo)["started_at"] == expected


# ---------------------------------------------------------------------------
# Thêm dịch vụ chỉ bằng YAML: quy tắc vẫn đúng, không sửa mã
# ---------------------------------------------------------------------------


def test_extended_topology_cache_service(topo):
    big = load_topology(TOPO_FIXTURES / "valid_add_rack_and_service.yml")
    # cache lỗi (AS-11): web phụ thuộc cache -> R3, ảnh hưởng web
    r = find_root_cause([a("AS-11", "vm-cache")], big)
    assert r["rule"] == "R3" and r["root_cause"] == "cache" and r["affected"] == ["web"]
    # db lỗi: cache và web đều phụ thuộc db (web gián tiếp qua cache)
    r = find_root_cause([a("AS-07", "vm-db"), a("AS-11", "vm-cache")], big)
    assert r["rule"] == "R3" and r["root_cause"] == "db" and r["affected"] == ["web", "cache"]
    # rack-03 chỉ có 1 máy -> R2
    r = find_root_cause([a("AS-04", "vm-cache")], big)
    assert r["rule"] == "R2" and r["affected"] == ["web", "cache"]


# ---------------------------------------------------------------------------
# AS-07 warning MySQLExporterCannotConnect: không kết luận Database lỗi (đặc tả v0.4 mục 4.5)
# ---------------------------------------------------------------------------


def _exporter_warning(host="vm-db"):
    alert = a("AS-07", host, severity="warning", fp="exporter-warning")
    alert["alertname"] = "MySQLExporterCannotConnect"
    alert["raw"] = {"labels": {"alertname": "MySQLExporterCannotConnect", "scenario": "AS-07", "host": host}}
    return alert


def test_excluded_reason_shared_function():
    assert excluded_reason(_exporter_warning()) == "excluded_alert"
    assert excluded_reason({"labels": {"alertname": "MySQLExporterCannotConnect"}}) == "excluded_alert"
    assert excluded_reason(a("AS-07", "vm-db")) is None


@pytest.mark.parametrize("alertname", ["OtherDatabaseAlert", None, ["MySQLUnavailable"]])
def test_as07_without_mysql_unavailable_name_is_passed_through(topo, alertname):
    labels = {"scenario": "AS-07", "host": "vm-db"}
    if alertname is not None:
        labels["alertname"] = alertname
    alert = {"status": "firing", "labels": labels}

    result = find_root_cause([alert], topo)

    assert result["rule"] is None
    assert result["merged_alerts"] == []
    assert result["passthrough"] == [{"reason": "excluded_alert", "alert": alert}]


def test_only_exporter_warning_gives_no_rule(topo):
    warn = _exporter_warning()
    r = find_root_cause([warn], topo)
    assert r["rule"] is None and r["root_cause"] is None and r["affected"] == []
    assert r["merged_alerts"] == []
    assert r["passthrough"] == [{"reason": "excluded_alert", "alert": warn["raw"]}]


def test_exporter_warning_with_mysql_unavailable_uses_only_critical(topo):
    critical = a("AS-07", "vm-db", fp="mysql-unavailable")
    r = find_root_cause([_exporter_warning(), critical], topo)
    assert r["rule"] == "R3" and r["root_cause"] == "db" and r["affected"] == ["web"]
    assert [m["fingerprint"] for m in r["merged_alerts"]] == ["mysql-unavailable"]
    assert r["severity"] == "critical"
    assert [p["reason"] for p in r["passthrough"]] == ["excluded_alert"]
