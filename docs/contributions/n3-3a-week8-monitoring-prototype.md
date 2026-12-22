# Kiểm chứng prototype Monitoring — Tuần 8

## SCRUM-114 — Xác minh dữ liệu Prometheus và chuẩn bị Correlator trên VM1

- **Người thực hiện:** Thanh Tuyền (N3-3A)
- **Ngày kiểm chứng:** 21/12/2026
- **Môi trường:** `vm1-monitoring`, Correlator chạy từ `main` tại commit `fdfb03d`
- **Địa chỉ thử:** `http://127.0.0.1:5501`, bộ gửi thông báo dùng console

### Kết quả kiểm tra

| Hạng mục | Kết quả | Minh chứng |
| --- | --- | --- |
| Trạng thái `vm-db` trước sự cố và kiểm tra bổ sung | Trước sự cố, bốn job `node`, `mysql`, `blackbox-icmp` và `blackbox-tcp` đều có `up = 1`. Truy vấn riêng lúc **09:51:51 UTC (16:51:51 giờ Việt Nam)** xác nhận kết nối TCP tới MySQL tại `100.75.248.109:3306` có `probe_success = 1`. | [Ảnh 01 — Trạng thái thu thập dữ liệu của vm-db](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/01-vm-db-baseline.png), [Ảnh 04 — Truy vấn riêng TCP probe tới MySQL](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/04-vm-db-tcp-probe-success.png) |
| Correlator trên VM1 | `/health` và `/metrics` đều trả HTTP `200`. Gauge sự cố mở và bộ đếm tin đã gửi đều bằng `0`. | [Ảnh 02 — Health và metrics](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/02-correlator-health-metrics.png) |
| Tiếp nhận webhook | `/webhook` trả HTTP `200` và xử lý `1/1` alert AS-09 ở trạng thái `resolved`. Kết quả `located` xác định `vm-web`, `rack-02`, `site-01`. | [Ảnh 03 — Webhook resolved](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/03-webhook-resolved.png) |

### Dữ liệu bàn giao cho lượt CR-1

- `up{host="vm-db"}` dùng để đối chiếu trạng thái thu thập dữ liệu trước và trong sự cố.
- `probe_success{host="vm-db",job="blackbox-tcp"}` dùng để đối chiếu khả năng kết nối TCP tới MySQL trước khi tắt VM Database và sau khi khôi phục.