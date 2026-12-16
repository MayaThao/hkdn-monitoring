# [N3-3B] Quy tắc xác định nguyên nhân gốc R1 – R5 và bộ kiểm thử tương quan (RD-3)

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-95 (Epic SCRUM-87), phụ thuộc SCRUM-93 (PR #60)  
**Thời gian thực hiện:** 14/12 – 15/12/2026  
**Đặc tả:** SCRUM-81 – `docs/design/rd2-rd3-specification.md` mục 4.5, 4.6, 4.11

## 1. Mục tiêu công việc

- Viết module xác định nguyên nhân gốc và phạm vi ảnh hưởng của một sự cố theo quy tắc R1 – R5, dùng mô hình phụ thuộc `topology.yml` (SCRUM-93).
- Cung cấp hàm `find_root_cause(alerts, topo)` để N3-3A gọi khi hết cửa sổ `W_CORR` (SCRUM-92).
- Chuẩn bị dữ liệu mô phỏng và kiểm thử CR-1 – CR-4 cùng các trường hợp cảnh báo thiếu nhãn, ngoài phạm vi.

## 2. Các file

| File | Nội dung |
|---|---|
| `monitoring/correlator/rules.py` | Quy tắc R1 – R5, hàm `find_root_cause`, chạy thử từ dòng lệnh |
| `monitoring/correlator/README-rules.md` | Cách gọi, thứ tự quy tắc, ý nghĩa từng khóa kết quả |
| `monitoring/correlator/tests/test_rules.py` | 35 test cho R1 – R5 và CR-1 – CR-4 |
| `monitoring/correlator/tests/test_integration_3a_payload.py` | 9 integration test: payload thật của N3-3A, import theo package |
| `monitoring/correlator/topology.py` | Bổ sung lý do bỏ qua `host_mismatch` (góp ý review PR #60) |
| `monitoring/correlator/tests/fixtures/alerts/` | 9 file payload Alertmanager webhook v4 mô phỏng |
| `monitoring/evidence/2026-12-15/scrum-95-root-cause-rules/` | Ảnh và log kết quả |

Payload mô phỏng theo đúng dạng payload thật đã ghi ở `monitoring/evidence/07-12-2026/Scrum-68/09-as09-prometheus-alert-firing.json` (version 4, `alerts[]` có `labels`, `annotations`, `startsAt`, `endsAt`, `fingerprint`).

## 3. Quy tắc

Chỉ cảnh báo `firing` được dùng để xét điều kiện; quy tắc đầu tiên khớp thì dừng.

| Quy tắc | Điều kiện | Nguyên nhân gốc | Ảnh hưởng |
|---|---|---|---|
| R1 | Mọi máy của một rack có ≥ 2 máy đều có AS-04 | Rack, ghi kèm "hoặc mất kết nối mạng tới rack" | Máy, dịch vụ trên rack và dịch vụ phụ thuộc |
| R2 | Có AS-04 trên máy | Máy | Dịch vụ trên máy và dịch vụ phụ thuộc |
| R3 | Database lỗi (AS-07), máy không có AS-04 | Database | Web (phụ thuộc Database) |
| R4 | Web lỗi (AS-05), không khớp R1 – R3 | Web | Không có |
| R5 | Chỉ còn AS-09, máy không có AS-04 | Exporter trên máy | Không có |

Quan hệ máy, rack, dịch vụ đều lấy từ `topology.yml`. R3/R4 viết theo `depends_on` ("dịch vụ có dịch vụ khác phụ thuộc vào" / "dịch vụ lá"), với topology hiện tại cho đúng kết quả bảng 4.5; thêm dịch vụ mới không phải sửa mã (đã kiểm thử với topology mở rộng có `cache`).

Cảnh báo thiếu `host`, thiếu `scenario`, ngoài AS-04/05/07/09, `host` lạ hoặc `host` không khớp dịch vụ (`host_mismatch`) nằm trong `passthrough` kèm lý do và alert `raw`, không ảnh hưởng kết luận (đúng thống nhất với N3-3A ở SCRUM-93).

**Bổ sung `host_mismatch` (góp ý của My khi review PR #60):** `locate()` trước đây không kiểm tra `host` của cảnh báo tầng dịch vụ có đúng máy chạy dịch vụ đó không (ví dụ AS-05 Web với `host=vm-db` vẫn trả dịch vụ `web`). Nay `skip_reason()` trả `host_mismatch`, cảnh báo được chuyển tiếp nguyên dạng và ghi log để phát hiện nhãn sai. Tầng `host` (AS-04) và `exporter` (AS-09) không đổi vì áp dụng cho mọi máy.

## 4. Kết quả CR-1 – CR-4

| Mã | Cách tạo (mô phỏng) | Cảnh báo nhận | Mong đợi (đặc tả 4.11) | Thực tế | Kết quả |
|---|---|---|---|---|---|
| CR-1 | Tắt VM3 | AS-04 `vm-db` | R2, nguyên nhân `vm-db`; ảnh hưởng Database, Web | R2, `vm-db`; ảnh hưởng `web`, `db`; máy `vm-db` | Đạt |
| CR-1 (không inhibition) | Tắt VM3 | AS-04, AS-07, AS-09 `vm-db` | R2, AS-07, AS-09 là hệ quả | R2, `vm-db`; gộp 3 cảnh báo | Đạt |
| CR-2 | Dừng MySQL, VM3 chạy | AS-07 `vm-db` | R3, nguyên nhân Database; ảnh hưởng Web ("Web vẫn trả HTTP 200 nhưng phụ thuộc Database") | R3, `db`; ảnh hưởng `web` (`indirectly_affected`), mô tả có câu về HTTP 200 | Đạt |
| CR-2 (Web cũng lỗi) | Dừng MySQL | AS-07 `vm-db`, AS-05 `vm-web` | R3, AS-05 là hệ quả | R3, `db`; gộp 2 cảnh báo | Đạt |
| CR-3 | Tắt VM2 và VM3 | AS-04 `vm-web`, AS-04 `vm-db` (2 POST) | R1, `rack-02` hoặc mất mạng tới rack-02; ảnh hưởng 2 máy, 2 dịch vụ | R1, `rack-02`; mô tả có "hoặc mất kết nối mạng tới rack-02"; ảnh hưởng `vm-web`, `vm-db`, `web`, `db` | Đạt |
| CR-4 | Dừng Node Exporter VM2 | AS-09 `vm-web` | R5, exporter trên `vm-web`; không dịch vụ bị ảnh hưởng | R5, `vm-web`; ảnh hưởng rỗng; mức `warning` | Đạt |

CR-5 (dừng dịch vụ tương quan, `CorrelatorDown`) không thuộc module này.

## 5. Integration test với payload của N3-3A

N3-3A (Tuyền) cung cấp payload thật thu từ webhook ở `monitoring/evidence/07-12-2026/Scrum-68/` (`09-as09-prometheus-alert-firing.json`, `10-as09-prometheus-alert-resolved.json`; cảnh báo `ScrapeTargetFailure` AS-09 trên `vm-web`). Test đọc trực tiếp hai file này, chạy với cả alert gốc và alert đã chuẩn hóa theo contract 13 trường.

| Ca kiểm thử | Mong đợi | Thực tế | Kết quả |
|---|---|---|---|
| Payload đúng định dạng webhook v4, firing và resolved cùng `fingerprint` | Đúng | Đúng | Đạt |
| Payload firing (alert gốc và alert chuẩn hóa) | R5, exporter trên `vm-web`, `rack-02`, `site-01`, mức `warning` | Đúng như mong đợi; rack, site tra từ topology vì payload không có nhãn này | Đạt |
| Payload resolved (alert gốc và alert chuẩn hóa) | Không kết luận quy tắc | `rule` = `None`, cảnh báo ghi trạng thái `resolved` | Đạt |
| Firing rồi resolved, giữ trạng thái mới nhất theo (`fingerprint`, `startsAt`) | 1 cảnh báo, sự cố đóng | Đúng | Đạt |
| `endsAt` = `0001-01-01T00:00:00Z` khi chuẩn hóa | `None`, `raw` giữ nguyên | Đúng | Đạt |
| Cảnh báo nhãn sai (AS-05 với `host=vm-db`) | Chuyển tiếp nguyên dạng, lý do `host_mismatch` | Đúng | Đạt |

## 6. Kết quả kiểm thử

Lệnh: `python -m pytest monitoring/correlator/tests -v` (Python 3.12.8, PyYAML 6.0.4, pytest 9.2.0). Kết quả: **104/104 đạt** khi chụp ảnh `01` (61 test topology gồm 56 của SCRUM-93 và 5 test `host_mismatch`, 35 test quy tắc, 8 integration test). Sau review PR #64 (16/12) bổ sung 1 test import theo package: **105/105 đạt**.

**Tương thích với SCRUM-91 (PR #64):** receiver của N3-3A import theo package (`from monitoring.correlator.topology import ...`). `rules.py` ban đầu chỉ dùng `from topology import ...` nên lỗi `ModuleNotFoundError` khi N3-3A import `monitoring.correlator.rules`; đã sửa để import được cả hai cách. Gộp thử PR #64 với nhánh này: 148/148 test đạt.

| Nhóm test (`test_rules.py`) | Số test | Kết quả |
|---|---|---|
| CR-1 – CR-4 và biến thể (payload Alertmanager) | 12 | Đạt |
| Từng quy tắc và thứ tự ưu tiên (R1 cần đủ máy, rack 1 máy không xét R1, R2 > R3, R3 > R4, R4 > R5, AS-09 cùng máy có AS-04 → R2, nhiều máy/exporter) | 10 | Đạt |
| Cảnh báo chuyển tiếp nguyên dạng, sự cố rỗng, cảnh báo đã resolved | 6 | Đạt |
| Dạng kết quả, `merged_alerts`, `started_at` (lẻ giây, nano giây, `0001-01-01`) | 6 | Đạt |
| Topology mở rộng (`cache`) không sửa mã | 1 | Đạt |
| **Tổng** | **35** | **35/35 đạt** |

Minh chứng (`monitoring/evidence/2026-12-15/scrum-95-root-cause-rules/`):

| Ảnh/File | Nội dung |
|---|---|
| `01-pytest-104-passed.png` | Chạy `python -m pytest monitoring/correlator/tests -v`: 104 passed |
| `02-cr1-cr4-ket-qua.png` | `python monitoring/correlator/rules.py --short` cho 4 payload CR-1 – CR-4: quy tắc, nguyên nhân gốc, ảnh hưởng |
| `03-pytest-rules-log.txt` | Bản chữ kết quả 104 test |
| `04-chay-cr1-cr4-log.txt` | Kết quả đầy đủ (JSON) của `rules.py` cho CR-1 – CR-4 |

## 7. Giao tiếp với N3-3A

- N3-3A gọi `find_root_cause(incident_alerts, topo)` khi hết `W_CORR`, đọc `topo` một lần lúc khởi động.
- Đầu vào: cảnh báo đã chuẩn hóa (13 khóa đã thống nhất) hoặc alert gốc của Alertmanager.
- Đầu ra: `rule`, `root_cause`, `affected` như đã đề xuất, thêm `title`, `description`, `severity`, `started_at` để soạn tin theo mục 4.6, và `merged_alerts` (`fingerprint`, `scenario`, `startsAt`) cho log JSON mục 4.8.
- Tuần 7 chỉ ghi log kết quả; gửi Telegram thuộc Tuần 9.

## 8. Vấn đề còn tồn tại

- Payload thật hiện có của N3-3A chỉ gồm AS-09. CR-1 – CR-4 dùng payload mô phỏng cùng định dạng; chạy lại với payload thật khi N3-3A thu được AS-04, AS-05, AS-07 (cuối tuần, CR-1 tắt VM3).
- Theo thông tin của Nhóm 1 (review PR #60): AS-07 có hai rule (`MySQLUnavailable` critical, `MySQLExporterCannotConnect` warning, PR #61); route C3 sẽ chỉ đưa AS-07 critical vào dịch vụ tương quan. Module không cần đổi.
- Đây là kiểm thử phát triển. Nghiệm thu CR-1 – CR-5 chạy 10 lần (AC27, AC28) và RD-4 thuộc Nhóm 4, Tuần 9 – 10.

## 9. Sửa sau review PR #65 (17/12/2026)

Theo comment của Tuyền (N3-3A) trên PR #65:

| # | Vấn đề | Sửa | Test |
|---|---|---|---|
| 1 | Chỉ có AS-07 warning `MySQLExporterCannotConnect` (exporter không đăng nhập được, Database vẫn chạy) thì resolver trả R3, báo nhầm Database lỗi | Thêm hàm dùng chung `excluded_reason(alert)` trong `rules.py` (danh sách `EXCLUDED_ALERTNAMES`). `find_root_cause()` gọi trước khi xét R1 – R5: cảnh báo bị loại vào `passthrough` với lý do `excluded_alert`, giữ nguyên `raw`. N3-3A gọi lại hàm này ở SCRUM-92 để cảnh báo không mở sự cố | Chỉ có warning → `rule` = `None`; có cả warning và `MySQLUnavailable` → chỉ critical được dùng, ra R3 |
| 2 | `_parse_ts()` làm mất múi giờ khi timestamp có phần lẻ giây (`10:00:00.125+07:00` bị đọc thành giờ UTC) | Chỉ lấy các chữ số liền sau dấu chấm làm phần lẻ giây, phần còn lại giữ nguyên là múi giờ | `10:00:00.125+07:00` được chọn sớm hơn `04:00:00.125Z`; thêm một ca ngược lại |

Đặc tả v0.3 (PR #62) mục 4.5: chỉ `MySQLUnavailable` là Database lỗi; route C3 không đưa `MySQLExporterCannotConnect` vào dịch vụ, nếu vẫn nhận được thì chuyển tiếp nguyên dạng. Route C3 do N3-3C cấu hình.

Kết quả: **110/110 test đạt** (thêm 5 test).
