"""Unit test cho topology.py (SCRUM-93, phần 1).

Chạy từ thư mục gốc repo:  python -m pytest monitoring/correlator/tests -v
"""

from pathlib import Path

import pytest

from topology import (
    SKIP_MISSING_HOST,
    SKIP_MISSING_SCENARIO,
    SKIP_OUT_OF_SCOPE,
    SKIP_UNKNOWN_HOST,
    SKIP_HOST_MISMATCH,
    AlertLocation,
    TopologyError,
    load_topology,
    parse_topology,
)

HERE = Path(__file__).resolve().parent
REPO_TOPOLOGY = HERE.parent / "topology.yml"
FIXTURES = HERE / "fixtures" / "topology"


@pytest.fixture(scope="module")
def topo():
    return load_topology(REPO_TOPOLOGY)


# ---------------------------------------------------------------------------
# topology.yml của repo đúng đặc tả SCRUM-81 mục 4.3
# ---------------------------------------------------------------------------


def test_repo_topology_matches_spec(topo):
    assert topo.site == "site-01"
    assert dict(topo.racks) == {"rack-01": ("vm-monitoring",), "rack-02": ("vm-web", "vm-db")}
    assert set(topo.services) == {"web", "db"}
    assert dict(topo.scenario_layer) == {
        "AS-04": "host",
        "AS-09": "exporter",
        "AS-05": "service:web",
        "AS-07": "service:db",
    }


@pytest.mark.parametrize(
    "host, rack",
    [("vm-monitoring", "rack-01"), ("vm-web", "rack-02"), ("vm-db", "rack-02")],
)
def test_host_to_rack_and_site(topo, host, rack):
    assert topo.rack_of(host) == rack
    assert topo.site_of(host) == "site-01"


def test_unknown_host_has_no_rack(topo):
    assert topo.rack_of("vm-khong-co") is None
    assert topo.site_of("vm-khong-co") is None
    assert not topo.has_host("vm-khong-co")


def test_hosts_in_rack(topo):
    assert topo.hosts_in_rack("rack-02") == ("vm-web", "vm-db")
    assert topo.hosts_in_rack("rack-01") == ("vm-monitoring",)
    assert topo.hosts_in_rack("rack-99") == ()
    assert topo.hosts == ("vm-monitoring", "vm-web", "vm-db")


def test_services_and_hosts(topo):
    assert topo.host_of_service("web") == "vm-web"
    assert topo.host_of_service("db") == "vm-db"
    assert topo.services_on("vm-db") == ("db",)
    assert topo.services_on("vm-monitoring") == ()
    assert set(topo.services_in_rack("rack-02")) == {"web", "db"}


def test_web_depends_on_database(topo):
    assert topo.dependencies_of("web") == {"db"}
    assert topo.dependents_of("db") == {"web"}
    assert topo.dependents_of("web") == frozenset()


def test_affected_services(topo):
    # Database lỗi thì Web bị ảnh hưởng (Web vẫn trả HTTP 200)
    assert topo.affected_services(["db"]) == {"db", "web"}
    assert topo.affected_services(["web"]) == {"web"}
    assert topo.affected_services(topo.services_on("vm-db")) == {"db", "web"}


@pytest.mark.parametrize(
    "scenario, layer",
    [("AS-04", "host"), ("AS-09", "exporter"), ("AS-05", "service:web"), ("AS-07", "service:db")],
)
def test_four_scenarios_are_mapped(topo, scenario, layer):
    assert topo.layer_of(scenario) == layer
    assert topo.is_correlated(scenario)


@pytest.mark.parametrize("scenario", ["AS-01", "AS-06", "Watchdog", None, ""], ids=["AS-01", "AS-06", "Watchdog", "None", "rong"])
def test_other_scenarios_are_not_correlated(topo, scenario):
    assert not topo.is_correlated(scenario)
    assert topo.layer_of(scenario) is None


# ---------------------------------------------------------------------------
# locate(): cảnh báo đã chuẩn hóa (3A) hoặc labels thô của Alertmanager
# ---------------------------------------------------------------------------


def test_locate_host_down(topo):
    loc = topo.locate({"scenario": "AS-04", "host": "vm-db", "alertname": "HostDown"})
    assert loc == AlertLocation(scenario="AS-04", layer="host", host="vm-db", rack="rack-02", site="site-01")


def test_locate_database_down(topo):
    loc = topo.locate({"scenario": "AS-07", "host": "vm-db"})
    assert loc.layer == "service" and loc.service == "db" and loc.rack == "rack-02"


def test_locate_exporter_from_alertmanager_labels(topo):
    alert = {"status": "firing", "labels": {"alertname": "ScrapeTargetFailure", "scenario": "AS-09", "host": "vm-web"}}
    loc = topo.locate(alert)
    assert loc.layer == "exporter" and loc.host == "vm-web" and loc.service is None


@pytest.mark.parametrize(
    "alert",
    [
        {"scenario": "AS-04"},                               # thiếu host
        {"scenario": "AS-04", "host": ""},                   # host rỗng
        {"scenario": "AS-01", "host": "vm-db"},              # tình huống ngoài phạm vi
        {"host": "vm-db"},                                   # thiếu scenario
        {"scenario": "AS-04", "host": "vm3-database"},       # host không có trong topology
        {"labels": {"alertname": "Watchdog"}},
    ],
    ids=["thieu-host", "host-rong", "ngoai-pham-vi", "thieu-scenario", "host-la", "watchdog"],
)
def test_locate_returns_none_for_pass_through_alerts(topo, alert):
    assert topo.locate(alert) is None


@pytest.mark.parametrize(
    "alert, reason",
    [
        ({"scenario": "AS-04", "host": "vm-db"}, None),
        ({"labels": {"scenario": "AS-09", "host": "vm-web"}}, None),
        ({"scenario": "AS-04"}, SKIP_MISSING_HOST),
        ({"scenario": "AS-04", "host": None}, SKIP_MISSING_HOST),
        ({"scenario": None, "host": None}, SKIP_MISSING_HOST),       # thiếu cả hai: báo host trước
        ({"host": "vm-db"}, SKIP_MISSING_SCENARIO),
        ({"scenario": "AS-01", "host": "vm-db"}, SKIP_OUT_OF_SCOPE),
        ({"labels": {"alertname": "Watchdog", "host": "vm-monitoring", "scenario": "AS-10"}}, SKIP_OUT_OF_SCOPE),
        ({"scenario": "AS-07", "host": "vm3-database"}, SKIP_UNKNOWN_HOST),
        ({"scenario": "AS-05", "host": "vm-db"}, SKIP_HOST_MISMATCH),        # Web không chạy trên vm-db
        ({"scenario": "AS-07", "host": "vm-web"}, SKIP_HOST_MISMATCH),       # Database không chạy trên vm-web
        ({"labels": {"scenario": "AS-07", "host": "vm-monitoring"}}, SKIP_HOST_MISMATCH),
        ({"scenario": "AS-04", "host": "vm-monitoring"}, None),              # tầng host: mọi máy đều hợp lệ
        ({"scenario": "AS-09", "host": "vm-db"}, None),                      # tầng exporter: mọi máy đều hợp lệ
    ],
    ids=["dung", "dung-labels", "thieu-host", "host-none", "thieu-ca-hai", "thieu-scenario",
         "ngoai-pham-vi", "as10-monitoring", "host-tailscale", "as05-tren-vm-db", "as07-tren-vm-web",
         "as07-labels-vm-monitoring", "as04-vm-monitoring", "as09-vm-db"],
)
def test_skip_reason(topo, alert, reason):
    assert topo.skip_reason(alert) == reason
    assert (topo.locate(alert) is None) == (reason is not None)


# ---------------------------------------------------------------------------
# Thêm máy / dịch vụ chỉ bằng YAML
# ---------------------------------------------------------------------------


def test_add_rack_host_and_service_without_code_change():
    t = load_topology(FIXTURES / "valid_add_rack_and_service.yml")
    assert t.rack_of("vm-cache") == "rack-03"
    assert t.host_of_service("cache") == "vm-cache"
    assert t.dependencies_of("web") == {"db", "cache"}
    assert t.dependents_of("db") == {"web", "cache"}  # gián tiếp qua cache
    assert t.affected_services(["db"]) == {"db", "cache", "web"}
    assert t.locate({"scenario": "AS-11", "host": "vm-cache"}).service == "cache"


def test_parse_from_dict():
    t = parse_topology({
        "site": "s", "racks": {"r": ["h"]}, "services": {}, "scenario_layer": {"AS-04": "host"},
    })
    assert t.rack_of("h") == "r" and t.services_on("h") == ()


def test_to_dict_round_trip(topo):
    assert parse_topology(topo.to_dict()).to_dict() == topo.to_dict()


# ---------------------------------------------------------------------------
# YAML không hợp lệ: báo lỗi rõ ràng
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fixture, expected",
    [
        ("invalid_syntax.yml", ["YAML sai cú pháp"]),
        ("invalid_empty.yml", ["nội dung gốc phải là mapping"]),
        ("invalid_missing_fields.yml", ["thiếu trường bắt buộc 'services'", "thiếu trường bắt buộc 'scenario_layer'"]),
        ("invalid_host_two_racks.yml", ["máy 'vm-db' nằm ở hai rack"]),
        ("invalid_unknown_references.yml", [
            "phụ thuộc 'database' nhưng 'database' chưa khai báo",
            "máy 'vm-dbb' không có trong rack nào",
            "dịch vụ 'website' chưa khai báo",
            "tầng 'services:db' không hợp lệ",
        ]),
        ("invalid_cycle.yml", ["phụ thuộc vòng"]),
        ("invalid_duplicate_key.yml", ["khóa 'rack-02' bị khai báo hai lần"]),
        ("invalid_typo_top_level.yml", ["thiếu trường bắt buộc 'racks'", "trường 'rack' không có trong schema"]),
    ],
    ids=["sai-cu-phap", "file-rong", "thieu-truong", "may-o-hai-rack", "tham-chieu-sai", "phu-thuoc-vong",
         "trung-khoa", "go-sai-ten-truong"],
)
def test_invalid_topology_reports_all_errors(fixture, expected):
    with pytest.raises(TopologyError) as info:
        load_topology(FIXTURES / fixture)
    message = str(info.value)
    for text in expected:
        assert text in message, f"thiếu thông báo: {text}\n{message}"


def test_missing_file():
    with pytest.raises(TopologyError, match="không đọc được file"):
        load_topology(FIXTURES / "khong-ton-tai.yml")


@pytest.mark.parametrize(
    "patch, expected",
    [
        ({"site": ""}, "'site' phải là chuỗi khác rỗng"),
        ({"racks": {}}, "'racks' phải là mapping có ít nhất một rack"),
        ({"racks": {"rack-01": []}}, "rack 'rack-01' phải là danh sách"),
        ({"services": {"web": {"host": "vm-web", "depends_on": ["web"]}}}, "phụ thuộc chính nó"),
        ({"services": {"web": {"depends_on": []}}}, "dịch vụ 'web' thiếu 'host'"),
        ({"services": {"web": {"host": "vm-web", "port": 80}}}, "trường lạ 'port'"),
        ({"scenario_layer": {}}, "'scenario_layer' phải là mapping có ít nhất một tình huống"),
        ({"scenario_layer": {"AS-04": "rack"}}, "tầng 'rack' không hợp lệ"),
    ],
    ids=["site-rong", "racks-rong", "rack-khong-co-may", "tu-phu-thuoc", "thieu-host",
         "truong-la", "scenario-layer-rong", "tang-sai"],
)
def test_invalid_values(patch, expected):
    data = {
        "site": "site-01",
        "racks": {"rack-01": ["vm-monitoring"], "rack-02": ["vm-web", "vm-db"]},
        "services": {"web": {"host": "vm-web", "depends_on": ["db"]}, "db": {"host": "vm-db"}},
        "scenario_layer": {"AS-04": "host"},
    }
    data.update(patch)
    with pytest.raises(TopologyError) as info:
        parse_topology(data)
    assert expected in str(info.value)
