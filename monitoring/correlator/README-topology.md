# Mô hình phụ thuộc `topology.yml` (RD-3)

SCRUM-93, phần 1 – N3-3B. Đặc tả: `docs/design/rd2-rd3-specification.md` mục 4.3.

## 1. File và module

| File | Nội dung |
| --- | --- |
| `topology.yml` | Mô hình phụ thuộc hiện tại: 1 site, 2 rack, 3 máy, 2 dịch vụ |
| `topology.py` | Đọc, kiểm tra và tra cứu topology |
| `tests/test_topology.py` | Unit test |
| `requirements.txt`, `requirements-dev.txt` | Thư viện cần cài (dùng chung với N3-3A) |
| `tests/fixtures/topology/` | YAML mẫu hợp lệ và không hợp lệ |

## 2. Schema

```yaml
site: site-01                    # tên site
racks:                           # rack -> danh sách máy (tên máy = label `host` trong Prometheus)
  rack-01: [vm-monitoring]
  rack-02: [vm-web, vm-db]
services:                        # dịch vụ -> máy chạy dịch vụ, dịch vụ mà nó phụ thuộc
  web:
    host: vm-web
    depends_on: [db]
  db:
    host: vm-db
scenario_layer:                  # tình huống -> tầng
  AS-04: host                    # Host Down
  AS-09: exporter                # Scrape Target Failure
  AS-05: service:web             # Web Service Down
  AS-07: service:db              # Database Unreachable
```

Quy định khi đọc file (sai thì báo `TopologyError`, liệt kê mọi lỗi cùng lúc):

- Bắt buộc đủ 4 trường `site`, `racks`, `services`, `scenario_layer`; không có trường lạ.
- Mỗi rack có ít nhất 1 máy; một máy chỉ nằm trong một rack; không trùng khóa.
- `services.<tên>.host` phải là máy có trong `racks`; `depends_on` chỉ chứa dịch vụ đã khai báo, không tự phụ thuộc, không phụ thuộc vòng.
- Tầng trong `scenario_layer` chỉ là `host`, `exporter` hoặc `service:<tên dịch vụ đã khai báo>`.

## 3. Thêm máy hoặc dịch vụ (không sửa mã)

Ví dụ thêm máy `vm-cache` ở `rack-03` chạy dịch vụ `cache`, Web phụ thuộc thêm `cache`:

```yaml
racks:
  rack-03: [vm-cache]
services:
  web:
    host: vm-web
    depends_on: [db, cache]
  cache:
    host: vm-cache
    depends_on: [db]
scenario_layer:
  AS-11: service:cache
```

Sau khi sửa, kiểm tra nhanh:

```bash
python monitoring/correlator/topology.py            # in topology đã đọc, OK hoặc danh sách lỗi
```

Bản đầy đủ của ví dụ: `tests/fixtures/topology/valid_add_rack_and_service.yml`.

## 4. Hàm tra cứu

```python
from topology import load_topology

topo = load_topology("monitoring/correlator/topology.yml")
```

| Hàm | Ví dụ | Kết quả |
| --- | --- | --- |
| `rack_of(host)` / `site_of(host)` | `rack_of("vm-db")` | `"rack-02"` / `"site-01"` |
| `hosts_in_rack(rack)` | `hosts_in_rack("rack-02")` | `("vm-web", "vm-db")` |
| `services_on(host)` | `services_on("vm-db")` | `("db",)` |
| `host_of_service(svc)` | `host_of_service("web")` | `"vm-web"` |
| `dependencies_of(svc)` | `dependencies_of("web")` | `{"db"}` |
| `dependents_of(svc)` | `dependents_of("db")` | `{"web"}` (Web bị ảnh hưởng khi DB lỗi) |
| `affected_services(roots)` | `affected_services(["db"])` | `{"db", "web"}` |
| `layer_of(scenario)` | `layer_of("AS-07")` | `"service:db"` |
| `is_correlated(scenario)` | `is_correlated("AS-01")` | `False` |
| `locate(alert)` | `locate({"scenario": "AS-07", "host": "vm-db"})` | `AlertLocation(layer="service", service="db", rack="rack-02", ...)` |
| `skip_reason(alert)` | `skip_reason({"scenario": "AS-01", "host": "vm-db"})` | `"out_of_scope"` |

`locate()` nhận cảnh báo đã chuẩn hóa (trường `scenario`, `host` ở cấp ngoài) hoặc có `labels` như payload Alertmanager. Trả `None` khi cảnh báo phải **chuyển tiếp nguyên dạng**; `skip_reason()` cho biết lý do (xét theo thứ tự):

| Lý do | Khi nào |
| --- | --- |
| `missing_host` | Thiếu `host` |
| `missing_scenario` | Thiếu `scenario` |
| `out_of_scope` | `scenario` không có trong `scenario_layer` (ví dụ AS-01, AS-10) |
| `unknown_host` | `host` không có trong topology (ví dụ tên Tailscale `vm3-database`) |
| `host_mismatch` | Tình huống thuộc tầng `service:<tên>` nhưng `host` không phải máy chạy dịch vụ đó (ví dụ AS-05 Web với `host=vm-db`): nhãn cảnh báo sai. Thêm theo góp ý review PR #60 |

Cảnh báo được tương quan thì `skip_reason()` trả `None`.

## 5. Chạy test

```bash
pip install -r monitoring/correlator/requirements-dev.txt
python -m pytest monitoring/correlator/tests -v
```

## 6. Đã thống nhất với N3-3A (14/12/2026)

- Cảnh báo sau khi chuẩn hóa có các khóa: `fingerprint`, `status`, `alertname`, `scenario`, `severity`, `host`, `site`, `rack`, `startsAt`, `endsAt`, `labels`, `annotations`, `raw`. Thiếu thì để `None`.
- `host` trùng tên máy trong `racks` (`vm-monitoring`, `vm-web`, `vm-db`), không dùng tên Tailscale. `scenario` dạng `AS-04`, `AS-05`, `AS-07`, `AS-09`.
- N3-3A gọi `locate()`; `None` thì chuyển tiếp nguyên dạng, ghi log lý do từ `skip_reason()`.
- Dùng chung `requirements.txt`; N3-3A bổ sung framework HTTP.
- 15/12/2026: thêm lý do `host_mismatch` (góp ý review PR #60); N3-3A ghi log như 4 lý do còn lại.
