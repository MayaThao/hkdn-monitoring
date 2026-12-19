"""Đọc, kiểm tra và tra cứu mô hình phụ thuộc ``topology.yml`` (RD-3).

Schema theo ``docs/design/rd2-rd3-specification.md`` mục 4.3::

    site: site-01
    racks:
      rack-01: [vm-monitoring]
      rack-02: [vm-web, vm-db]
    services:
      web: {host: vm-web, depends_on: [db]}
      db:  {host: vm-db}
    scenario_layer:
      AS-04: host
      AS-09: exporter
      AS-05: service:web
      AS-07: service:db

Mọi quan hệ máy, rack, site, dịch vụ đều đọc từ file. Thêm máy hoặc dịch vụ
chỉ cần sửa YAML, không sửa mã.

Cách dùng::

    from topology import load_topology
    topo = load_topology("monitoring/correlator/topology.yml")
    topo.rack_of("vm-db")              # "rack-02"
    topo.dependents_of("db")           # {"web"}
    topo.locate({"scenario": "AS-07", "host": "vm-db"})
    topo.skip_reason({"scenario": "AS-01", "host": "vm-db"})   # "out_of_scope"
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Mapping, Optional, Tuple

import yaml

__all__ = [
    "TopologyError",
    "Service",
    "AlertLocation",
    "Topology",
    "load_topology",
    "parse_topology",
    "LAYER_HOST",
    "LAYER_EXPORTER",
    "LAYER_SERVICE",
    "SKIP_MISSING_HOST",
    "SKIP_MISSING_SCENARIO",
    "SKIP_OUT_OF_SCOPE",
    "SKIP_UNKNOWN_HOST",
    "SKIP_HOST_MISMATCH",
]

LAYER_HOST = "host"
LAYER_EXPORTER = "exporter"
LAYER_SERVICE = "service"

REQUIRED_KEYS = ("site", "racks", "services", "scenario_layer")

# Lý do cảnh báo không được tương quan (chuyển tiếp nguyên dạng), thống nhất với N3-3A
SKIP_MISSING_HOST = "missing_host"          # thiếu nhãn host
SKIP_MISSING_SCENARIO = "missing_scenario"  # thiếu nhãn scenario
SKIP_OUT_OF_SCOPE = "out_of_scope"          # scenario không có trong scenario_layer
SKIP_UNKNOWN_HOST = "unknown_host"          # host không có trong topology
SKIP_HOST_MISMATCH = "host_mismatch"        # host khác máy chạy dịch vụ của scenario (nhãn sai)


class TopologyError(ValueError):
    """topology.yml sai cú pháp hoặc sai nội dung.

    ``errors`` chứa toàn bộ lỗi tìm được, để sửa một lần thay vì từng lỗi một.
    """

    def __init__(self, source: str, errors: List[str]):
        self.source = source
        self.errors = list(errors)
        lines = "\n".join(f"  - {e}" for e in self.errors)
        super().__init__(f"Topology không hợp lệ ({source}):\n{lines}")


@dataclass(frozen=True)
class Service:
    name: str
    host: str
    depends_on: Tuple[str, ...] = ()


@dataclass(frozen=True)
class AlertLocation:
    """Vị trí của một cảnh báo trong topology.

    ``layer`` là ``host``, ``exporter`` hoặc ``service``; ``service`` chỉ có
    giá trị khi ``layer == "service"``.
    """

    scenario: str
    layer: str
    host: str
    rack: str
    site: str
    service: Optional[str] = None


@dataclass(frozen=True)
class Topology:
    site: str
    racks: Mapping[str, Tuple[str, ...]]
    services: Mapping[str, Service]
    scenario_layer: Mapping[str, str]
    _host_rack: Mapping[str, str] = field(default_factory=dict, repr=False)

    # ---------- máy, rack, site ----------
    @property
    def hosts(self) -> Tuple[str, ...]:
        return tuple(h for rack_hosts in self.racks.values() for h in rack_hosts)

    def has_host(self, host: str) -> bool:
        return host in self._host_rack

    def rack_of(self, host: str) -> Optional[str]:
        return self._host_rack.get(host)

    def site_of(self, host: str) -> Optional[str]:
        return self.site if host in self._host_rack else None

    def hosts_in_rack(self, rack: str) -> Tuple[str, ...]:
        return tuple(self.racks.get(rack, ()))

    # ---------- dịch vụ ----------
    def host_of_service(self, service: str) -> Optional[str]:
        svc = self.services.get(service)
        return svc.host if svc else None

    def services_on(self, host: str) -> Tuple[str, ...]:
        return tuple(s.name for s in self.services.values() if s.host == host)

    def services_in_rack(self, rack: str) -> Tuple[str, ...]:
        hosts = set(self.hosts_in_rack(rack))
        return tuple(s.name for s in self.services.values() if s.host in hosts)

    def dependencies_of(self, service: str) -> FrozenSet[str]:
        """Các dịch vụ mà ``service`` phụ thuộc (trực tiếp và gián tiếp)."""
        seen: set = set()
        stack = list(self.services[service].depends_on) if service in self.services else []
        while stack:
            name = stack.pop()
            if name not in seen:
                seen.add(name)
                stack.extend(self.services[name].depends_on)
        return frozenset(seen)

    def dependents_of(self, service: str) -> FrozenSet[str]:
        """Các dịch vụ phụ thuộc vào ``service`` (trực tiếp và gián tiếp).

        Ví dụ ``dependents_of("db") == {"web"}``: Database lỗi thì Web bị ảnh
        hưởng dù Web vẫn trả HTTP 200.
        """
        return frozenset(n for n in self.services if service in self.dependencies_of(n))

    def affected_services(self, roots) -> FrozenSet[str]:
        """Dịch vụ gốc cộng mọi dịch vụ phụ thuộc vào chúng."""
        result = set()
        for name in roots:
            if name in self.services:
                result.add(name)
                result |= self.dependents_of(name)
        return frozenset(result)

    # ---------- tình huống cảnh báo ----------
    def layer_of(self, scenario: str) -> Optional[str]:
        """Giá trị gốc trong scenario_layer, ví dụ ``"service:db"``; ``None`` nếu ngoài phạm vi."""
        return self.scenario_layer.get(scenario)

    def is_correlated(self, scenario: Optional[str]) -> bool:
        return scenario in self.scenario_layer

    @staticmethod
    def _labels(alert: Mapping[str, Any]) -> Tuple[Optional[str], Optional[str]]:
        labels = alert.get("labels") or {}
        scenario = alert.get("scenario") or labels.get("scenario")
        host = alert.get("host") or labels.get("host")
        return scenario, host

    def skip_reason(self, alert: Mapping[str, Any]) -> Optional[str]:
        """Lý do cảnh báo **không** được tương quan; ``None`` nếu được tương quan.

        Trả về một trong: ``missing_host``, ``missing_scenario``, ``out_of_scope``,
        ``unknown_host``, ``host_mismatch`` (xét theo thứ tự này). N3-3A dùng giá trị này để ghi log.
        ``host_mismatch``: scenario thuộc tầng ``service:<tên>`` nhưng ``host`` không phải máy chạy
        dịch vụ đó (ví dụ AS-05 Web với host=vm-db), tức nhãn cảnh báo sai.
        """
        scenario, host = self._labels(alert)
        if not host:
            return SKIP_MISSING_HOST
        if not scenario:
            return SKIP_MISSING_SCENARIO
        if not self.is_correlated(scenario):
            return SKIP_OUT_OF_SCOPE
        if not self.has_host(host):
            return SKIP_UNKNOWN_HOST
        kind, _, service = self.scenario_layer[scenario].partition(":")
        if kind == LAYER_SERVICE and self.host_of_service(service) != host:
            return SKIP_HOST_MISMATCH
        return None

    def locate(self, alert: Mapping[str, Any]) -> Optional[AlertLocation]:
        """Xác định tầng, máy, rack, site của một cảnh báo đã chuẩn hóa.

        Nhận dict có ``scenario`` và ``host`` ở cấp ngoài cùng, hoặc nằm trong
        ``labels`` (payload Alertmanager). Trả ``None`` khi cảnh báo không được
        tương quan và phải chuyển tiếp nguyên dạng; lý do xem ``skip_reason()``.
        """
        if self.skip_reason(alert) is not None:
            return None
        scenario, host = self._labels(alert)
        kind, _, service = self.scenario_layer[scenario].partition(":")
        return AlertLocation(
            scenario=scenario,
            layer=kind,
            host=host,
            rack=self._host_rack[host],
            site=self.site,
            service=service or None,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Dạng dict đơn giản, dùng cho log hoặc debug."""
        return {
            "site": self.site,
            "racks": {r: list(h) for r, h in self.racks.items()},
            "services": {
                s.name: {"host": s.host, "depends_on": list(s.depends_on)}
                for s in self.services.values()
            },
            "scenario_layer": dict(self.scenario_layer),
        }


# ---------------------------------------------------------------------------
# Đọc file
# ---------------------------------------------------------------------------


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader báo lỗi khi trùng khóa (PyYAML mặc định ghi đè im lặng)."""


def _construct_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False):
    seen = {}
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise yaml.constructor.ConstructorError(
                "khi đọc mapping", node.start_mark,
                f"khóa '{key}' bị khai báo hai lần", key_node.start_mark,
            )
        seen[key] = True
    return loader.construct_mapping(node, deep=deep)


_UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def load_topology(path) -> Topology:
    """Đọc và kiểm tra ``topology.yml``. Lỗi thì ném ``TopologyError``."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise TopologyError(str(path), [f"không đọc được file: {exc}"]) from exc
    try:
        data = yaml.load(text, Loader=_UniqueKeyLoader)  # noqa: S506 - SafeLoader con
    except yaml.YAMLError as exc:
        raise TopologyError(str(path), [f"YAML sai cú pháp: {exc}"]) from exc
    return parse_topology(data, source=str(path))


def _is_name(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != "" and value == value.strip()


def parse_topology(data: Any, source: str = "<dict>") -> Topology:
    """Kiểm tra dữ liệu đã đọc từ YAML và dựng ``Topology``."""
    errors: List[str] = []
    if not isinstance(data, dict):
        raise TopologyError(source, ["nội dung gốc phải là mapping (site, racks, services, scenario_layer)"])

    for key in REQUIRED_KEYS:
        if key not in data:
            errors.append(f"thiếu trường bắt buộc '{key}'")
    for key in data:
        if key not in REQUIRED_KEYS:
            errors.append(f"trường '{key}' không có trong schema (chỉ dùng {', '.join(REQUIRED_KEYS)})")

    # site
    site = data.get("site")
    if "site" in data and not _is_name(site):
        errors.append("'site' phải là chuỗi khác rỗng")

    # racks
    racks: Dict[str, Tuple[str, ...]] = {}
    host_rack: Dict[str, str] = {}
    raw_racks = data.get("racks")
    if "racks" in data:
        if not isinstance(raw_racks, dict) or not raw_racks:
            errors.append("'racks' phải là mapping có ít nhất một rack")
        else:
            for rack, hosts in raw_racks.items():
                if not _is_name(rack):
                    errors.append(f"tên rack không hợp lệ: {rack!r}")
                    continue
                if not isinstance(hosts, list) or not hosts:
                    errors.append(f"rack '{rack}' phải là danh sách có ít nhất một máy")
                    continue
                clean = []
                for host in hosts:
                    if not _is_name(host):
                        errors.append(f"rack '{rack}' có tên máy không hợp lệ: {host!r}")
                    elif host in host_rack:
                        errors.append(f"máy '{host}' nằm ở hai rack: '{host_rack[host]}' và '{rack}'")
                    else:
                        host_rack[host] = rack
                        clean.append(host)
                racks[rack] = tuple(clean)

    # services
    services: Dict[str, Service] = {}
    raw_services = data.get("services")
    if "services" in data:
        if not isinstance(raw_services, dict):
            errors.append("'services' phải là mapping (có thể rỗng: {})")
            raw_services = {}
        for name, spec in raw_services.items():
            if not _is_name(name) or ":" in name:
                errors.append(f"tên dịch vụ không hợp lệ: {name!r}")
                continue
            if not isinstance(spec, dict):
                errors.append(f"dịch vụ '{name}' phải là mapping có 'host'")
                continue
            for key in spec:
                if key not in ("host", "depends_on"):
                    errors.append(f"dịch vụ '{name}' có trường lạ '{key}' (chỉ dùng host, depends_on)")
            host = spec.get("host")
            if not _is_name(host):
                errors.append(f"dịch vụ '{name}' thiếu 'host'")
                continue
            if racks and host not in host_rack:
                errors.append(f"dịch vụ '{name}' chạy trên máy '{host}' không có trong rack nào")
            deps = spec.get("depends_on", [])
            if deps is None:
                deps = []
            if not isinstance(deps, list) or not all(_is_name(d) for d in deps):
                errors.append(f"'depends_on' của dịch vụ '{name}' phải là danh sách tên dịch vụ")
                deps = []
            services[name] = Service(name=name, host=host, depends_on=tuple(deps))

        for svc in services.values():
            for dep in svc.depends_on:
                if dep == svc.name:
                    errors.append(f"dịch vụ '{svc.name}' phụ thuộc chính nó")
                elif dep not in services:
                    errors.append(f"dịch vụ '{svc.name}' phụ thuộc '{dep}' nhưng '{dep}' chưa khai báo")
        cycle = _find_cycle(services)
        if cycle:
            errors.append("phụ thuộc vòng: " + " -> ".join(cycle))

    # scenario_layer
    layers: Dict[str, str] = {}
    raw_layers = data.get("scenario_layer")
    if "scenario_layer" in data:
        if not isinstance(raw_layers, dict) or not raw_layers:
            errors.append("'scenario_layer' phải là mapping có ít nhất một tình huống")
        else:
            for scenario, layer in raw_layers.items():
                if not _is_name(scenario):
                    errors.append(f"mã tình huống không hợp lệ: {scenario!r}")
                    continue
                if layer in (LAYER_HOST, LAYER_EXPORTER):
                    layers[scenario] = layer
                elif isinstance(layer, str) and layer.startswith(LAYER_SERVICE + ":"):
                    svc_name = layer.split(":", 1)[1]
                    if svc_name not in services:
                        errors.append(f"{scenario}: '{layer}' trỏ tới dịch vụ '{svc_name}' chưa khai báo")
                    else:
                        layers[scenario] = layer
                else:
                    errors.append(
                        f"{scenario}: tầng '{layer}' không hợp lệ (dùng host, exporter hoặc service:<tên>)"
                    )

    if errors:
        raise TopologyError(source, errors)
    return Topology(site=site, racks=racks, services=services, scenario_layer=layers, _host_rack=host_rack)


def _find_cycle(services: Mapping[str, Service]) -> Optional[List[str]]:
    """Trả về một vòng phụ thuộc nếu có, ví dụ ``["a", "b", "a"]``."""
    state: Dict[str, int] = {}  # 1 = đang duyệt, 2 = xong
    path: List[str] = []

    def visit(name: str) -> Optional[List[str]]:
        state[name] = 1
        path.append(name)
        for dep in services[name].depends_on:
            if dep not in services or dep == name:
                continue  # đã báo lỗi riêng
            if state.get(dep) == 1:
                return path[path.index(dep):] + [dep]
            if dep not in state:
                found = visit(dep)
                if found:
                    return found
        path.pop()
        state[name] = 2
        return None

    for name in services:
        if name not in state:
            found = visit(name)
            if found:
                return found
    return None


if __name__ == "__main__":  # python topology.py [đường dẫn] : kiểm tra nhanh file
    import json
    import sys

    for stream in (sys.stdout, sys.stderr):  # console Windows mặc định không phải UTF-8
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    target = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("topology.yml")
    try:
        topo = load_topology(target)
    except TopologyError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    print(json.dumps(topo.to_dict(), ensure_ascii=False, indent=2))
    print("OK: topology hợp lệ")
