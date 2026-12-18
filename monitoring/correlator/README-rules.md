# Quy tắc nguyên nhân gốc R1 – R5 (`rules.py`)

SCRUM-95, N3-3B. Đặc tả: `docs/design/rd2-rd3-specification.md` mục 4.5 (quy tắc), 4.6 (mẫu tin), 4.11 (kịch bản CR-1 – CR-4). Dùng `topology.py` (SCRUM-93).

## 1. Cách gọi (N3-3A, khi hết `W_CORR`)

```python
from topology import load_topology
from rules import find_root_cause

topo = load_topology("monitoring/correlator/topology.yml")   # đọc 1 lần lúc khởi động
result = find_root_cause(incident_alerts, topo)
```

`incident_alerts`: danh sách cảnh báo của sự cố, dạng đã chuẩn hóa (13 khóa đã thống nhất) hoặc alert gốc trong `alerts[]` của Alertmanager. Hàm không đổi dữ liệu đầu vào, không gửi tin, không đọc mạng.

## 2. Cảnh báo bị loại theo tên

`excluded_reason(alert)` trả `"excluded_alert"` cho cảnh báo có `alertname` trong `EXCLUDED_ALERTNAMES` (hiện là `MySQLExporterCannotConnect`: AS-07 warning, exporter không đăng nhập được nhưng Database vẫn chạy, đặc tả v0.3 mục 4.5). `find_root_cause()` gọi hàm này trước `skip_reason()`; N3-3A gọi lại trước khi đưa cảnh báo vào workflow để không mở sự cố.

```python
from monitoring.correlator.rules import excluded_reason
if excluded_reason(alert):   # "excluded_alert"
    ...  # chuyển tiếp raw, ghi log, không mở incident
```

## 2a. Thứ tự quy tắc

Chỉ cảnh báo `firing` dùng để xét điều kiện. Quy tắc đầu tiên khớp thì dừng.

| Quy tắc | Điều kiện | Nguyên nhân gốc (`root_cause_type`) | Ảnh hưởng (`affected`, `affected_hosts`) |
| --- | --- | --- | --- |
| R1 | Mọi máy của một rack có ≥ 2 máy đều có AS-04 | Rack (`rack`), ghi kèm "hoặc mất kết nối mạng tới rack" | Máy và dịch vụ trên rack, cộng dịch vụ phụ thuộc |
| R2 | Có AS-04 trên máy | Máy (`host`) | Dịch vụ trên máy, cộng dịch vụ phụ thuộc; AS-05/07/09 cùng máy là hệ quả |
| R3 | Dịch vụ có dịch vụ khác phụ thuộc vào bị lỗi (hiện tại: Database, AS-07), máy không có AS-04 | Dịch vụ (`service`) | Dịch vụ phụ thuộc (Web); AS-05 nếu có là hệ quả |
| R4 | Dịch vụ không có ai phụ thuộc bị lỗi (hiện tại: Web, AS-05), không khớp R1 – R3 | Dịch vụ (`service`) | Không có |
| R5 | Chỉ còn AS-09, máy không có AS-04 | Exporter trên máy (`exporter`) | Không có |

R3/R4 viết theo `depends_on` trong `topology.yml` thay vì cố định mã AS-07/AS-05. Với topology hiện tại, kết quả đúng như bảng 4.5; thêm dịch vụ mới (ví dụ `cache`) không phải sửa mã. Khi có nhiều dịch vụ cùng lỗi, nguyên nhân gốc là dịch vụ "sâu nhất" (không phụ thuộc dịch vụ lỗi nào khác).

## 3. Kết quả trả về

| Khóa | Ví dụ (CR-2) | Ghi chú |
| --- | --- | --- |
| `rule` | `"R3"` | `None` nếu không có cảnh báo firing nào được tương quan |
| `root_cause`, `root_causes` | `"db"`, `["db"]` | `root_causes` đủ danh sách khi nhiều máy/rack cùng khớp |
| `root_cause_type` | `"service"` | `rack`, `host`, `service`, `exporter` |
| `host`, `rack`, `site` | `"vm-db"`, `"rack-02"`, `"site-01"` | Vị trí nguyên nhân gốc chính (R1: `host` = `None`) |
| `title` | `"Sự cố dịch vụ db (vm-db, site-01)"` | Dòng tiêu đề tin (mục 4.6) |
| `description` | `"dịch vụ db trên vm-db lỗi (AS-07). web chưa báo lỗi (Web có thể vẫn trả HTTP 200) nhưng phụ thuộc db nên bị ảnh hưởng"` | Dòng "Nguyên nhân gốc" |
| `affected`, `affected_hosts` | `["web"]`, `[]` | Theo thứ tự trong `topology.yml` |
| `indirectly_affected` | `["web"]` | Dịch vụ bị ảnh hưởng nhưng chưa tự báo lỗi |
| `severity` | `"critical"` | Mức cao nhất của cảnh báo firing đã gộp |
| `started_at` | `"2026-12-14T09:01:15.000Z"` | `startsAt` sớm nhất |
| `merged_alerts` | `[{fingerprint, alertname, scenario, host, status, startsAt}]` | Gồm cả cảnh báo đã resolved; dùng cho log JSON (mục 4.8) |
| `passthrough` | `[{"reason": "out_of_scope", "alert": {...}}]` | Cảnh báo không tương quan; `reason` là `excluded_alert`, `missing_host`, `missing_scenario`, `out_of_scope`, `unknown_host` hoặc `host_mismatch`; `alert` là bản `raw` để chuyển tiếp nguyên dạng |

## 4. Chạy thử với payload

```bash
python monitoring/correlator/rules.py monitoring/correlator/tests/fixtures/alerts/cr3-tat-vm2-vm3.json
```

File là một payload webhook hoặc danh sách payload (nhiều POST của cùng sự cố). Thêm `--short` để in gọn từng file (mỗi file một sự cố):

```bash
cd monitoring/correlator/tests/fixtures/alerts
python ../../../rules.py --short cr1-tat-vm3.json cr2-dung-mysql.json cr3-tat-vm2-vm3.json cr4-dung-node-exporter-vm2.json
```

| File mẫu (`tests/fixtures/alerts/`) | Kịch bản | Kết quả |
| --- | --- | --- |
| `cr1-tat-vm3.json` | CR-1: tắt VM3 (chỉ nhận AS-04 do inhibition IH-1) | R2, `vm-db`; ảnh hưởng `web`, `db` |
| `cr1-tat-vm3-khong-inhibition.json` | CR-1 khi AS-07, AS-09 cùng máy vẫn đến | R2, `vm-db` |
| `cr2-dung-mysql.json` | CR-2: dừng MySQL, VM3 vẫn chạy | R3, `db`; ảnh hưởng `web` |
| `cr2-dung-mysql-web-loi.json` | CR-2 khi Web cũng báo AS-05 | R3, `db` |
| `cr3-tat-vm2-vm3.json` | CR-3: tắt VM2 và VM3 (2 POST) | R1, `rack-02` hoặc mất mạng tới rack-02 |
| `cr4-dung-node-exporter-vm2.json` | CR-4: dừng Node Exporter VM2 | R5, exporter trên `vm-web` |
| `r4-web-loi.json` | Web lỗi riêng | R4, `web` |
| `ca-loi-nhan-va-pham-vi.json` | Thiếu host, thiếu scenario, AS-01, host lạ, kèm 1 AS-09 | 4 cảnh báo chuyển tiếp; R5 cho AS-09 |
| `cr1-da-khoi-phuc.json` | Mọi cảnh báo đã resolved | `rule` = `None` |

## 5. Integration test với payload của N3-3A

`tests/test_integration_3a_payload.py` đọc trực tiếp payload thật trong `monitoring/evidence/07-12-2026/Scrum-68/` (AS-09 `vm-web`, firing và resolved): firing → R5 exporter trên `vm-web`; resolved → không kết luận; chạy với cả alert gốc và alert chuẩn hóa 13 trường.

## 6. Giới hạn

- Đây là kiểm thử phát triển Tuần 7 bằng payload mô phỏng. Nghiệm thu CR-1 – CR-5 (10 lần, AC27/AC28) thuộc Nhóm 4, Tuần 9 – 10.
- Gom cảnh báo vào sự cố, khử trùng, cửa sổ `W_CORR` và gửi tin thuộc N3-3A (SCRUM-91, SCRUM-92).
