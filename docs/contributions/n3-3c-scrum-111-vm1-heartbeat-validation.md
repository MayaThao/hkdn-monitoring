# SCRUM-111 — Đồng bộ 17 Alert Rules và xác minh đầu vào prototype

| Thông tin | Giá trị |
| --- | --- |
| Phạm vi | N3-3C, tuần 8 |
| Người thực hiện | Lê Minh Đức |
| Ngày kiểm chứng | 21/12/2026 |
| Jira | [SCRUM-111](https://hkdn-monitoring.atlassian.net/browse/SCRUM-111) |
| PR minh chứng | [PR #84](https://github.com/MayaThao/hkdn-monitoring/pull/84), commit `3f3660b` |

## 1. Mục tiêu và phạm vi

Đồng bộ bộ Alert Rules trên VM1 (`vm1-monitoring`) theo `main`, xác minh luồng Node Exporter → Prometheus → Grafana và kiểm tra Prometheus nhận được số liệu Heartbeat do VM2 (`vm-web`) cung cấp. Nhóm 2 phụ trách vận hành Heartbeat trên VM2.

## 2. Đồng bộ cấu hình và xác minh runtime

Bản tham chiếu là commit `fdfb03d7858f83c65e0983b4f345ef4a92bd5c08`. Lúc kiểm tra ban đầu ngày 21/12, `prometheus.yml` và `alertmanager.yml` khớp bản tham chiếu. File `alert_rules.yml` đang chạy vẫn là bản 16 rule. Sau khi sao lưu bản đang chạy, tôi kiểm tra file ứng viên bằng `promtool check rules`, áp dụng và kiểm tra toàn bộ cấu hình bằng `promtool check config`, sau đó reload Prometheus.

| File trên VM1 | SHA256 đối chiếu |
| --- | --- |
| `/etc/prometheus/prometheus.yml` | `076017606721ddbef8246d8c5eefa037d7f8f5e3965e1ac01fd767a9914a9853` |
| `/etc/prometheus/alert_rules.yml` | `f9be0a8170147b70771e25edee8e2d2f5ce2bfecded83efffc427e0dad8d8043` |
| `/etc/alertmanager/alertmanager.yml` | `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e` |

Lần reload lúc **10:23:09 giờ Việt Nam** thành công. Prometheus Rules API xác nhận **17/17 rule có `health=ok`**.

| Rule | Trạng thái lúc kiểm tra | Nhãn đáng chú ý |
| --- | --- | --- |
| `Watchdog` | `firing` | `host=vm-monitoring`, `site=site-01`, `rack=rack-01`, `role=monitoring`, `severity=none` |
| `HeartbeatStale` | `inactive` | `host=vm-web`, `site=site-01`, `rack=rack-02`, `role=monitoring`, `severity=warning` |

Cả hai rule đều không khai báo nhãn `environment` trong kết quả API.

## 3. Kiểm tra đầu vào prototype

- **Prometheus và Grafana.** Truy vấn `up{job="node",host="vm-monitoring"}` trả `1`. Grafana hiển thị dữ liệu tài nguyên của `vm-monitoring` với bộ lọc Môi trường `All`, Site `site-01`, Rack `rack-01` và máy chủ `vm-monitoring`.
- **Heartbeat sau khi VM2 bật.** Prometheus nhận đủ năm metric Heartbeat. Hai lần đo xác nhận timestamp tiếp tục cập nhật và tuổi mẫu đều dưới 60 giây.

| Chỉ số | 11:26:40 +07 | 11:27:15 +07 |
| --- | --- | --- |
| Node Exporter `up` | 1 | 1 |
| `heartbeat_last_check_timestamp_seconds` | 1797827188.306761 | 1797827218.510658 |
| Tuổi timestamp | 12,3 giây | 17,1 giây |
| `heartbeat_status` | 1 | 1 |
| `heartbeat_alerting_enabled` | 0 | 0 |
| `heartbeat_telegram_up` | 1 | 1 |
| `heartbeat_telegram_failures_total` | 0 | 0 |

Timestamp tăng khoảng **30,2 giây**. Cờ `heartbeat_alerting_enabled=0` ghi nhận chế độ phát cảnh báo Heartbeat đang tắt tại thời điểm kiểm tra. Phần xác nhận Heartbeat trên VM2 đọc được Watchdog từ VM1 cần được Nhóm 2 ghi nhận khi đối chiếu kết quả. [PR #74 — HeartbeatStale và nhãn Watchdog](https://github.com/MayaThao/hkdn-monitoring/pull/74)

## Minh chứng

| Tệp | Nội dung |
| --- | --- |
| [01-vm1-17-alert-rules-loaded.png](../../monitoring/evidence/21-12-2026/Scrum-111/01-vm1-17-alert-rules-loaded.png) | SHA256, reload và danh sách rule đang chạy |
| [02-vm1-prometheus-node-metrics.png](../../monitoring/evidence/21-12-2026/Scrum-111/02-vm1-prometheus-node-metrics.png) | Truy vấn Prometheus cho Node Exporter VM1 |
| [03-vm1-grafana-metrics-validation.png](../../monitoring/evidence/21-12-2026/Scrum-111/03-vm1-grafana-metrics-validation.png) | Grafana với bộ lọc của VM1 |
| [04-vm2-heartbeat-metrics-validation.png](../../monitoring/evidence/21-12-2026/Scrum-111/04-vm2-heartbeat-metrics-validation.png) | Hai mẫu Heartbeat của VM2 |
