# [N3-3B] Mô hình phụ thuộc topology.yml và module đọc topology (RD-3)

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-93 (Epic SCRUM-87)  
**Thời gian thực hiện:** 14/12/2026  
**Đặc tả:** SCRUM-81 – `docs/design/rd2-rd3-specification.md` mục 4.3

## 1. Mục tiêu công việc

- Khai báo mô hình phụ thuộc hạ tầng (site, rack, máy, dịch vụ, tầng của từng tình huống cảnh báo) trong `monitoring/correlator/topology.yml`.
- Viết module Python đọc, kiểm tra và tra cứu topology, làm nền cho quy tắc nguyên nhân gốc R1 – R5 (Task 2) và dịch vụ tương quan của N3-3A (SCRUM-91, SCRUM-92).
- Thêm máy hoặc dịch vụ chỉ cần sửa YAML, không sửa mã.

## 2. Các file

| File | Nội dung |
|---|---|
| `monitoring/correlator/topology.yml` | Mô hình phụ thuộc hiện tại |
| `monitoring/correlator/topology.py` | Đọc, kiểm tra, tra cứu topology |
| `monitoring/correlator/README-topology.md` | Schema, cách thêm máy/dịch vụ, danh sách hàm |
| `monitoring/correlator/tests/test_topology.py` | 56 unit test |
| `monitoring/correlator/requirements.txt`, `requirements-dev.txt` | Thư viện cần cài (dùng chung với N3-3A) |
| `monitoring/correlator/tests/fixtures/topology/` | 1 YAML hợp lệ (mở rộng) và 8 YAML không hợp lệ |
| `monitoring/evidence/2026-12-14/scrum-93-topology-yml/` | Kết quả chạy test và kiểm tra file |

## 3. Topology hiện tại

Giá trị theo `baseline.md` mục 2.5, giống mẫu trong đặc tả:

| Thành phần | Giá trị |
|---|---|
| Site | `site-01` |
| `rack-01` | `vm-monitoring` |
| `rack-02` | `vm-web`, `vm-db` |
| Dịch vụ | `web` trên `vm-web`, phụ thuộc `db`; `db` trên `vm-db` |
| Tình huống được tương quan | AS-04 → `host`, AS-09 → `exporter`, AS-05 → `service:web`, AS-07 → `service:db` |

Tên máy trùng giá trị label `host` đang dùng trên Prometheus và dashboard Grafana VM1.

## 4. Kiểm tra khi đọc file

Module liệt kê **toàn bộ** lỗi trong một lần (`TopologyError`), không dừng ở lỗi đầu tiên:

| Loại lỗi | Ví dụ thông báo |
|---|---|
| YAML sai cú pháp, file rỗng | `YAML sai cú pháp: ...`, `nội dung gốc phải là mapping` |
| Thiếu trường hoặc gõ sai tên trường | `thiếu trường bắt buộc 'racks'`, `trường 'rack' không có trong schema` |
| Trùng khóa | `khóa 'rack-02' bị khai báo hai lần` |
| Một máy ở hai rack | `máy 'vm-db' nằm ở hai rack: 'rack-01' và 'rack-02'` |
| Dịch vụ trên máy không tồn tại | `dịch vụ 'db' chạy trên máy 'vm-dbb' không có trong rack nào` |
| Phụ thuộc sai | `phụ thuộc 'database' nhưng 'database' chưa khai báo`, `phụ thuộc chính nó`, `phụ thuộc vòng: web -> db -> web` |
| Tầng sai | `AS-07: tầng 'services:db' không hợp lệ`, `'service:website' trỏ tới dịch vụ 'website' chưa khai báo` |

PyYAML mặc định ghi đè im lặng khi trùng khóa; module dùng loader riêng (dựa trên `SafeLoader`) để phát hiện lỗi này.

## 5. Hàm tra cứu

| Hàm | Ví dụ | Kết quả |
|---|---|---|
| `rack_of`, `site_of` | `rack_of("vm-db")` | `rack-02`, `site-01` |
| `hosts_in_rack` | `hosts_in_rack("rack-02")` | `vm-web`, `vm-db` |
| `services_on`, `host_of_service` | `services_on("vm-db")` | `db` |
| `dependencies_of`, `dependents_of` | `dependents_of("db")` | `web` |
| `affected_services` | `affected_services(["db"])` | `db`, `web` |
| `layer_of`, `is_correlated` | `layer_of("AS-07")` | `service:db` |
| `locate` | `locate({"scenario": "AS-04", "host": "vm-db"})` | tầng `host`, `rack-02`, `site-01` |
| `skip_reason` | `skip_reason({"scenario": "AS-01", "host": "vm-db"})` | `out_of_scope` |

`locate()` trả `None` khi cảnh báo phải chuyển tiếp nguyên dạng (đặc tả mục 4.5). `skip_reason()` trả lý do, xét theo thứ tự: `missing_host`, `missing_scenario`, `out_of_scope`, `unknown_host`.

## 6. Kết quả kiểm thử

Lệnh: `python -m pytest monitoring/correlator/tests -v` (Python 3.12.8, PyYAML 6.0.4, pytest 9.2.0).

| Nhóm test | Số test | Kết quả |
|---|---|---|
| topology.yml của repo đúng đặc tả | 1 | Đạt |
| Tra cứu máy, rack, site, dịch vụ | 6 | Đạt |
| Web phụ thuộc Database, phạm vi ảnh hưởng | 2 | Đạt |
| Ánh xạ 4 tình huống, tình huống ngoài phạm vi | 9 | Đạt |
| `locate()` và các trường hợp chuyển tiếp nguyên dạng | 9 | Đạt |
| `skip_reason()`: 4 lý do và trường hợp được tương quan | 9 | Đạt |
| Thêm rack, máy, dịch vụ chỉ bằng YAML; đọc từ dict | 3 | Đạt |
| YAML không hợp lệ (file và giá trị) | 17 | Đạt |
| **Tổng** | **56** | **56/56 đạt** |

Minh chứng (`monitoring/evidence/2026-12-14/scrum-93-topology-yml/`):

| Ảnh/File | Nội dung |
|---|---|
| `01-pytest-56-passed.png` | Chạy `python -m pytest monitoring/correlator/tests -v`: 56 passed |
| `02-topology-hop-le.png` | `python monitoring/correlator/topology.py`: đọc `topology.yml` của repo, kết quả `OK: topology hợp lệ` |
| `03-topology-loi.png` | Kiểm tra file sai `invalid_unknown_references.yml`: báo đủ 4 lỗi trong một lần |
| `04-pytest-topology-log.txt` | Bản chữ đầy đủ kết quả 56 test |
| `05-kiem-tra-topology-cli-log.txt` | Bản chữ kết quả kiểm tra file đúng và file sai (mã thoát 1) |

## 7. Đã thống nhất với N3-3A (Tuyền, 14/12/2026)

| Nội dung | Thống nhất |
|---|---|
| Cảnh báo đã chuẩn hóa | Các khóa `fingerprint`, `status`, `alertname`, `scenario`, `severity`, `host`, `site`, `rack`, `startsAt`, `endsAt`, `labels`, `annotations`, `raw`; thiếu thì để `None` |
| Giá trị `host`, `scenario` | `vm-monitoring`, `vm-web`, `vm-db` (không dùng tên Tailscale); `AS-04`, `AS-05`, `AS-07`, `AS-09` |
| Cảnh báo không tương quan | N3-3A gọi `locate()`; trả `None` thì chuyển tiếp nguyên dạng, ghi log lý do từ `skip_reason()` |
| Thư viện | Dùng chung `monitoring/correlator/requirements.txt`; N3-3A bổ sung framework HTTP |

Task 2 sẽ dùng module này cho quy tắc R1 – R5 và hàm `find_root_cause(alerts, topo)`.

## 8. Vấn đề còn tồn tại

- Label `site`/`rack` trên VM1 đã được sửa khớp baseline, cùng giá trị với `topology.yml`. Quy tắc tương quan vẫn tra rack theo `host` trong `topology.yml` (nguồn duy nhất theo đặc tả mục 4.3); `labels.site`/`labels.rack` của cảnh báo chỉ dùng để tham khảo.
- Topology chỉ có 1 site, 2 rack, 3 máy (P-27).
