# Kiểm chứng prototype Monitoring — Tuần 8

## SCRUM-114 — Xác minh dữ liệu Prometheus và chuẩn bị Correlator trên VM1

- **Người thực hiện:** Thanh Tuyền (N3-3A)
- **Ngày kiểm chứng:** 21/12/2026
- **Môi trường:** `vm1-monitoring`, Correlator chạy từ `main` tại commit `fdfb03d`
- **Địa chỉ thử:** `http://127.0.0.1:5501`, bộ gửi thông báo dùng console

### Kết quả kiểm tra

| Hạng mục | Kết quả | Minh chứng |
| --- | --- | --- |
| Trạng thái `vm-db` trước sự cố | Bốn job `node`, `mysql`, `blackbox-icmp` và `blackbox-tcp` đều có `up = 1`. Blackbox kết nối TCP thành công tới MySQL tại `100.75.248.109:3306`, với `probe_success = 1`. | [Ảnh 01 — Baseline vm-db](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/01-vm-db-baseline.png) |
| Correlator trên VM1 | `/health` và `/metrics` đều trả HTTP `200`. Gauge sự cố mở và bộ đếm tin đã gửi đều bằng `0`. | [Ảnh 02 — Health và metrics](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/02-correlator-health-metrics.png) |
| Tiếp nhận webhook | `/webhook` trả HTTP `200` và xử lý `1/1` alert AS-09 ở trạng thái `resolved`. Kết quả `located` xác định `vm-web`, `rack-02`, `site-01`. | [Ảnh 03 — Webhook resolved](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/03-webhook-resolved.png) |

### Dữ liệu bàn giao cho lượt CR-1

- `up{host="vm-db"}` dùng để đối chiếu trạng thái thu thập dữ liệu trước và trong sự cố.
- `probe_success{host="vm-db",job="blackbox-tcp"}` dùng để đối chiếu khả năng kết nối TCP tới MySQL trước khi tắt VM Database và sau khi khôi phục.


## SCRUM-115 — Kiểm chứng Correlator theo kịch bản CR-1 trên VM1

- **Ngày kiểm thử:** 21/12/2026
- **Môi trường:** `vm1-monitoring`, Correlator chạy từ commit `fdfb03d` tại `127.0.0.1:5501`, dùng bộ gửi console.
- **Cách kiểm thử:** Gửi trực tiếp webhook AS-04 `firing` cho `vm-db`, chờ Correlator chốt nguyên nhân, rồi gửi `resolved` với cùng `fingerprint` và `startsAt`.

### Kết quả lượt mô phỏng — Pass

| Mốc kiểm tra | Kết quả |
| --- | --- |
| Nhận `firing` | `/webhook` trả HTTP `200`, định vị cảnh báo vào `vm-db` và mở 1 sự cố. |
| Chốt nguyên nhân | Sau khoảng 60,1 giây, Correlator chốt **R2**, xác định **`vm-db` không phản hồi**. Tin console ghi dịch vụ bị ảnh hưởng là **Web (`web`)** và **Database (`db`)**. |
| Nhận `resolved` | `/webhook` trả HTTP `200`. Số sự cố mở về `0` và bộ đếm thông báo qua console tăng lên `2`, gồm một tin sự cố và một tin khôi phục. |
| Đối chiếu JSONL | Có đúng 1 bản ghi của lượt thử, với `rule: R2`, `root_cause: vm-db`, alert ở trạng thái `resolved` và `notifications_sent: 2`. |

### Minh chứng

- [Ảnh 01 — Tin sự cố và tin khôi phục trên console](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/01-cr1-firing-resolved-console.png)
- [Ảnh 02 — Bản ghi JSONL của lượt CR-1 mô phỏng](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/02-cr1-incident-jsonl.png)

### CR-1 đầu cuối — Chờ tích hợp C3

Kết quả Pass áp dụng cho phần Correlator xử lý webhook AS-04 mô phỏng trên VM1. Alertmanager đang dùng tuyến mặc định `telegram-group` và chưa có bộ nhận webhook tới Correlator. Khi C3 sẵn sàng, nhóm sẽ chạy ca tắt và khôi phục VM3 để xác minh toàn bộ luồng Prometheus → Alertmanager → Correlator → Telegram.