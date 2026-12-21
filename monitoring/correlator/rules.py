"""Quy tắc xác định nguyên nhân gốc R1 – R5 (RD-3).

Đặc tả: ``docs/design/rd2-rd3-specification.md`` mục 4.5 và 4.11.

N3-3A gọi khi hết cửa sổ ``W_CORR`` của một sự cố::

    from topology import load_topology
    from rules import find_root_cause

    topo = load_topology("monitoring/correlator/topology.yml")
    result = find_root_cause(incident_alerts, topo)
    result["rule"]          # "R2"
    result["root_cause"]    # "vm-db"
    result["affected"]      # ["db", "web"]

Quy tắc áp dụng theo thứ tự, quy tắc đầu tiên khớp thì dừng. Chỉ cảnh báo đang
``firing`` dùng để xét điều kiện; cảnh báo đã ``resolved`` vẫn nằm trong
``merged_alerts``. Mọi quan hệ máy, rack, dịch vụ lấy từ ``topology.yml``.

| Quy tắc | Điều kiện | Nguyên nhân gốc | Ảnh hưởng |
| R1 | Mọi máy của một rack có >= 2 máy đều có AS-04 | Rack (hoặc mất mạng tới rack) | Máy và dịch vụ trên rack, cộng dịch vụ phụ thuộc |
| R2 | Có AS-04 trên máy | Máy | Dịch vụ trên máy, cộng dịch vụ phụ thuộc |
| R3 | Dịch vụ có dịch vụ khác phụ thuộc vào (Database, AS-07) lỗi, máy không có AS-04 | Dịch vụ đó | Dịch vụ phụ thuộc (Web) |
| R4 | Dịch vụ không có ai phụ thuộc (Web, AS-05) lỗi, không khớp R1 – R3 | Dịch vụ đó | Không có |
| R5 | Chỉ còn AS-09, máy không có AS-04 | Exporter trên máy | Không có |

Với ``topology.yml`` hiện tại, R3 đúng là "AS-07 (Database)" và R4 đúng là "AS-05 (Web)"
như bảng 4.5; viết theo ``depends_on`` để thêm dịch vụ mới không phải sửa mã.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

try:  # import theo package (N3-3A: from monitoring.correlator.rules import find_root_cause)
    from .topology import LAYER_EXPORTER, LAYER_HOST, LAYER_SERVICE, AlertLocation, Topology, load_topology
except ImportError:  # chạy trực tiếp: python rules.py, hoặc test thêm thư mục correlator vào sys.path
    from topology import LAYER_EXPORTER, LAYER_HOST, LAYER_SERVICE, AlertLocation, Topology, load_topology

__all__ = [
    "find_root_cause",
    "alerts_from_payloads",
    "excluded_reason",
    "EXCLUDED_ALERTNAMES",
    "SKIP_EXCLUDED_ALERT",
    "RULES",
]

RULES = ("R1", "R2", "R3", "R4", "R5")

# Cảnh báo cùng mã tình huống nhưng KHÔNG phải lỗi dịch vụ, không được dùng để kết luận nguyên nhân gốc.
# MySQLExporterCannotConnect (AS-07, warning): cổng 3306 mở nhưng mysqld_exporter không đăng nhập được,
# Database vẫn chạy (đặc tả v0.4 mục 4.5). Route C3 không đưa alert này vào dịch vụ; nếu vẫn lọt vào
# thì chuyển tiếp nguyên dạng, không áp R3.
EXCLUDED_ALERTNAMES = frozenset({"MySQLExporterCannotConnect"})
SKIP_EXCLUDED_ALERT = "excluded_alert"
SEVERITY_RANK = {"critical": 3, "warning": 2, "info": 1}


# ---------------------------------------------------------------------------
# Tiện ích đọc cảnh báo (dạng đã chuẩn hóa của N3-3A hoặc alert gốc Alertmanager)
# ---------------------------------------------------------------------------


def _get(alert: Mapping[str, Any], key: str) -> Any:
    value = alert.get(key)
    if value not in (None, ""):
        return value
    labels = alert.get("labels")
    return labels.get(key) if isinstance(labels, Mapping) else None


def _is_firing(alert: Mapping[str, Any]) -> bool:
    return (alert.get("status") or "firing") != "resolved"


def _parse_ts(value: Any) -> Optional[datetime]:
    """Đọc thời gian Alertmanager (``2026-12-07T07:35:11.676Z``, có thể tới nano giây)."""
    if not isinstance(value, str) or not value or value.startswith("0001-"):
        return None
    text = value.strip().replace("Z", "+00:00")
    if "." in text:  # cắt phần lẻ giây còn tối đa 6 chữ số, giữ nguyên múi giờ phía sau
        head, _, rest = text.partition(".")
        n = 0
        while n < len(rest) and rest[n].isdigit():
            n += 1
        digits, tz = rest[:n], rest[n:]
        text = f"{head}.{(digits + '000000')[:6]}{tz}"
    try:
        ts = datetime.fromisoformat(text)
    except ValueError:
        return None
    return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)


def _summary(alert: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "fingerprint": alert.get("fingerprint"),
        "alertname": _get(alert, "alertname"),
        "scenario": _get(alert, "scenario"),
        "host": _get(alert, "host"),
        "status": alert.get("status") or "firing",
        "startsAt": alert.get("startsAt"),
    }


def _ordered(items: Iterable[str], order: Sequence[str]) -> List[str]:
    """Sắp xếp theo thứ tự khai báo trong topology (kết quả ổn định, dễ test)."""
    wanted = set(items)
    return [x for x in order if x in wanted]


def _join(names: Sequence[str]) -> str:
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " và " + names[-1]


def excluded_reason(alert: Mapping[str, Any]) -> Optional[str]:
    """``"excluded_alert"`` nếu cảnh báo bị loại khỏi tương quan theo tên, ngược lại ``None``.

    Hàm dùng chung: ``find_root_cause()`` gọi trước khi xét R1 – R5; N3-3A (SCRUM-92) gọi trước khi
    đưa cảnh báo vào workflow để cảnh báo này không mở sự cố.
    """
    alertname = _get(alert, "alertname")
    if isinstance(alertname, str) and alertname in EXCLUDED_ALERTNAMES:
        return SKIP_EXCLUDED_ALERT
    if _get(alert, "scenario") == "AS-07" and alertname != "MySQLUnavailable":
        return SKIP_EXCLUDED_ALERT
    return None


def alerts_from_payloads(payloads: Iterable[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """Gộp ``alerts[]`` của nhiều POST webhook (dùng cho test và chạy thử)."""
    result: List[Dict[str, Any]] = []
    for payload in payloads:
        result.extend(payload.get("alerts") or [])
    return result


# ---------------------------------------------------------------------------
# R1 – R5
# ---------------------------------------------------------------------------


def find_root_cause(alerts: Sequence[Mapping[str, Any]], topo: Topology) -> Dict[str, Any]:
    """Xác định nguyên nhân gốc và phạm vi ảnh hưởng của một sự cố.

    ``alerts``: các cảnh báo thuộc sự cố (dict đã chuẩn hóa của N3-3A hoặc alert
    gốc trong ``alerts[]`` của Alertmanager).

    Trả về dict:

    - ``rule``: ``"R1"`` … ``"R5"``, hoặc ``None`` khi không có cảnh báo firing nào được tương quan.
    - ``root_cause``: tên nguyên nhân gốc chính (rack, máy hoặc dịch vụ); ``root_causes``: đủ danh sách.
    - ``root_cause_type``: ``rack`` | ``host`` | ``service`` | ``exporter``.
    - ``host``, ``rack``, ``site``: vị trí của nguyên nhân gốc chính.
    - ``title``, ``description``: câu mô tả theo mẫu tin mục 4.6.
    - ``affected``: dịch vụ bị ảnh hưởng; ``affected_hosts``: máy bị ảnh hưởng;
      ``indirectly_affected``: dịch vụ bị ảnh hưởng nhưng chưa tự báo lỗi (ví dụ Web vẫn trả HTTP 200).
    - ``severity``, ``started_at``: mức cao nhất và thời điểm sớm nhất của các cảnh báo đã gộp.
    - ``merged_alerts``: các cảnh báo được tương quan (kể cả đã resolved).
    - ``passthrough``: cảnh báo không tương quan, kèm ``reason`` và alert ``raw`` để chuyển tiếp nguyên dạng.
    """
    correlated: List[Tuple[Mapping[str, Any], AlertLocation]] = []
    passthrough: List[Dict[str, Any]] = []
    for alert in alerts:
        reason = excluded_reason(alert) or topo.skip_reason(alert)
        if reason is not None:
            passthrough.append({"reason": reason, "alert": alert.get("raw", alert)})
        else:
            correlated.append((alert, topo.locate(alert)))

    firing = [(a, loc) for a, loc in correlated if _is_firing(a)]
    result = _empty_result()
    result["merged_alerts"] = [_summary(a) for a, _ in correlated]
    result["passthrough"] = passthrough
    result["severity"] = _max_severity(a for a, _ in firing)
    result["started_at"] = _earliest(a.get("startsAt") for a, _ in correlated)
    if not firing:
        return result

    by_layer: Dict[str, List[AlertLocation]] = {LAYER_HOST: [], LAYER_SERVICE: [], LAYER_EXPORTER: []}
    for _, loc in firing:
        by_layer.setdefault(loc.layer, []).append(loc)

    hosts_down = _ordered({loc.host for loc in by_layer[LAYER_HOST]}, topo.hosts)
    alerted_services = _ordered({loc.service for loc in by_layer[LAYER_SERVICE]}, list(topo.services))

    # R1 – Rack: mọi máy của một rack có >= 2 máy đều có AS-04
    racks = [r for r, hosts in topo.racks.items() if len(hosts) >= 2 and all(h in hosts_down for h in hosts)]
    if racks:
        rack_hosts = [h for r in racks for h in topo.hosts_in_rack(r)]
        hosts = _ordered(set(rack_hosts) | set(hosts_down), topo.hosts)
        parts = [
            f"{r} – cả {_join(topo.hosts_in_rack(r))} không phản hồi (AS-04), hoặc mất kết nối mạng tới {r}"
            for r in racks
        ]
        return _finish(result, topo, "R1", "rack", racks, rack=racks[0], host=None,
                       title=f"Sự cố {_join(racks)} ({topo.site})", description="; ".join(parts),
                       affected_hosts=hosts, affected=_services_of_hosts(topo, hosts))

    # R2 – Máy: có AS-04 trên máy
    if hosts_down:
        first = hosts_down[0]
        return _finish(result, topo, "R2", "host", hosts_down, rack=topo.rack_of(first), host=first,
                       title=f"Sự cố {_join(hosts_down)} ({topo.rack_of(first)}, {topo.site})",
                       description=f"{_join(hosts_down)} không phản hồi (AS-04)",
                       affected_hosts=hosts_down, affected=_services_of_hosts(topo, hosts_down))

    # R3 / R4 – Dịch vụ: lấy dịch vụ lỗi "sâu nhất" (không phụ thuộc dịch vụ lỗi nào khác)
    if alerted_services:
        alerted = set(alerted_services)
        roots = [s for s in alerted_services if not (topo.dependencies_of(s) & alerted)]
        upstream = [s for s in roots if topo.dependents_of(s)]
        if upstream:  # R3: dịch vụ có dịch vụ khác phụ thuộc vào (Database)
            rule, roots = "R3", upstream
            dependents = _ordered(set().union(*(topo.dependents_of(s) for s in roots)) - set(roots),
                                  list(topo.services))
        else:  # R4: dịch vụ lá (Web)
            rule, dependents = "R4", []
        first = roots[0]
        host = topo.host_of_service(first)
        scenarios = _scenarios_for_services(by_layer[LAYER_SERVICE], roots)
        desc = "; ".join(f"dịch vụ {s} trên {topo.host_of_service(s)} lỗi ({scenarios.get(s)})" for s in roots)
        quiet = [d for d in dependents if d not in alerted]
        if quiet:
            desc += f". {_join(quiet)} chưa báo lỗi (Web có thể vẫn trả HTTP 200) nhưng phụ thuộc {_join(roots)} nên bị ảnh hưởng"
        return _finish(result, topo, rule, "service", roots, rack=topo.rack_of(host), host=host,
                       title=f"Sự cố dịch vụ {_join(roots)} ({host}, {topo.site})", description=desc,
                       affected_hosts=[], affected=dependents, indirectly=quiet)

    # R5 – Exporter: chỉ còn AS-09, máy không có AS-04
    exporter_hosts = _ordered({loc.host for loc in by_layer[LAYER_EXPORTER]}, topo.hosts)
    if exporter_hosts:
        first = exporter_hosts[0]
        return _finish(result, topo, "R5", "exporter", exporter_hosts, rack=topo.rack_of(first), host=first,
                       title=f"Exporter lỗi trên {_join(exporter_hosts)} ({topo.site})",
                       description=f"exporter trên {_join(exporter_hosts)} không trả số liệu (AS-09); máy vẫn chạy",
                       affected_hosts=[], affected=[])

    return result  # tầng khác chưa có quy tắc (không xảy ra với scenario_layer hiện tại)


# ---------------------------------------------------------------------------
# Hỗ trợ
# ---------------------------------------------------------------------------


def _empty_result() -> Dict[str, Any]:
    return {
        "rule": None,
        "root_cause": None,
        "root_causes": [],
        "root_cause_type": None,
        "host": None,
        "rack": None,
        "site": None,
        "title": None,
        "description": None,
        "affected": [],
        "affected_hosts": [],
        "indirectly_affected": [],
        "severity": None,
        "started_at": None,
        "merged_alerts": [],
        "passthrough": [],
    }


def _finish(result, topo, rule, kind, roots, *, rack, host, title, description,
            affected_hosts, affected, indirectly=None) -> Dict[str, Any]:
    result.update(
        rule=rule,
        root_cause=roots[0],
        root_causes=list(roots),
        root_cause_type=kind,
        host=host,
        rack=rack,
        site=topo.site,
        title=title,
        description=description,
        affected=list(affected),
        affected_hosts=list(affected_hosts),
        indirectly_affected=list(indirectly or []),
    )
    return result


def _services_of_hosts(topo: Topology, hosts: Sequence[str]) -> List[str]:
    on_hosts = [s for h in hosts for s in topo.services_on(h)]
    return _ordered(topo.affected_services(on_hosts), list(topo.services))


def _scenarios_for_services(locs: Sequence[AlertLocation], services: Sequence[str]) -> Dict[str, str]:
    found: Dict[str, str] = {}
    for loc in locs:
        if loc.service in services:
            found.setdefault(loc.service, loc.scenario)
    return found


def _max_severity(alerts: Iterable[Mapping[str, Any]]) -> Optional[str]:
    best, rank = None, 0
    for alert in alerts:
        sev = _get(alert, "severity")
        if SEVERITY_RANK.get(sev, 0) > rank:
            best, rank = sev, SEVERITY_RANK[sev]
    return best


def _earliest(values: Iterable[Any]) -> Optional[str]:
    best: Optional[Tuple[datetime, str]] = None
    for value in values:
        ts = _parse_ts(value)
        if ts is not None and (best is None or ts < best[0]):
            best = (ts, value)
    return best[1] if best else None


if __name__ == "__main__":  # python rules.py payload1.json [payload2.json ...]
    import json
    import sys
    from pathlib import Path

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = [x for x in sys.argv[1:] if x != "--short"]
    if not args:
        print("Cách dùng: python rules.py [--short] <payload.json> [...]  (file là 1 payload hoặc danh sách payload)")
        sys.exit(2)
    topo = load_topology(Path(__file__).with_name("topology.yml"))
    if "--short" in sys.argv:  # mỗi file một kết quả, in gọn để chụp minh chứng
        for name in args:
            data = json.loads(Path(name).read_text(encoding="utf-8"))
            res = find_root_cause(alerts_from_payloads(data if isinstance(data, list) else [data]), topo)
            print(f"== {Path(name).name}")
            merged = ", ".join(str(m["scenario"]) + " " + str(m["host"]) for m in res["merged_alerts"]) or "-"
            print(f"   Cảnh báo   : {merged}")
            print(f"   Quy tắc    : {res['rule']}  |  Nguyên nhân gốc: {res['root_cause']} ({res['root_cause_type']})")
            print(f"   Ảnh hưởng  : dịch vụ {res['affected'] or '-'}, máy {res['affected_hosts'] or '-'}")
            print(f"   Mô tả      : {res['description']}")
        sys.exit(0)
    payloads: List[Mapping[str, Any]] = []
    for name in args:
        data = json.loads(Path(name).read_text(encoding="utf-8"))
        payloads.extend(data if isinstance(data, list) else [data])
    out = find_root_cause(alerts_from_payloads(payloads), topo)
    for item in out["passthrough"]:
        item["alert"] = {"alertname": _get(item["alert"], "alertname"), "host": _get(item["alert"], "host")}
    print(json.dumps(out, ensure_ascii=False, indent=2))
