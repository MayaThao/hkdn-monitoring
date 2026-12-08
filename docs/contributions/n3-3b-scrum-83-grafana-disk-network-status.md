# [N3-3B] Grafana VM1 – Dashboard Disk, Network và trạng thái hệ thống

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-83  
**Thời gian thực hiện:** 08/12/2026

## 1. Mục tiêu công việc

- Hoàn thiện dashboard **Linux Server Monitoring** trên Grafana VM1 với các chỉ số Disk, Network và trạng thái hệ thống.
- Theo dõi tổng quan 3 máy chủ, các dịch vụ chính và cảnh báo đang bật trên cùng một màn hình.
- Lưu dashboard JSON và tài liệu vào repository để có thể import lại khi cần.

Các panel Disk Usage, Network Usage, Network Traffic và Trạng thái máy chủ đã được xây dựng từ tuần 5 (SCRUM-58). Tuần này bổ sung phần trạng thái toàn hệ thống (máy chủ, dịch vụ, cảnh báo) và chỉnh lại các panel hiện có.

## 2. Bố cục dashboard

Dashboard được chia thành 2 hàng:

| Hàng | Phạm vi | Panel |
|---|---|---|
| Tổng quan hệ thống | Cả 3 máy, không phụ thuộc biến Máy chủ | Số VM đang UP, Trạng thái máy chủ, Trạng thái dịch vụ, Cảnh báo đang bật |
| Chi tiết máy chủ: `$server` | Máy chủ được chọn ở biến Máy chủ | CPU Usage, RAM Usage, Disk Usage, Network Usage, CPU Performance, Memory Performance, Network Traffic, Trạng thái máy chủ |

Dashboard tự làm mới sau mỗi 30 giây.

## 3. Hàng "Tổng quan hệ thống"

### 3.1. Số VM đang UP

| Nội dung | Giá trị |
|---|---|
| Truy vấn | `count(max by (host) (up{job="node"}) == 1) or vector(0)` |
| Hiển thị | Dạng `x / 3` (tổng số VM theo BL-16.1) |
| Màu | Xanh khi đủ 3 máy, cam khi thiếu máy, đỏ khi không máy nào hoạt động |

`or vector(0)` giúp panel hiển thị 0 thay vì "No data" khi không máy nào trả lời.

### 3.2. Trạng thái máy chủ

| Nội dung | Giá trị |
|---|---|
| Truy vấn | `max by (host) (up{job="node"})` |
| Value mapping | `1` → ONLINE (xanh), `0` → OFFLINE (đỏ) |

### 3.3. Trạng thái dịch vụ

| Ô | Truy vấn | Nguồn dữ liệu |
|---|---|---|
| Prometheus (VM1) | `max by (host) (up{job="prometheus"})` | Prometheus tự giám sát |
| Alertmanager (VM1) | `max by (host) (up{job="alertmanager"})` | Prometheus |
| MySQL (VM3) · mysql_up | `max by (host) (mysql_up{job="mysql"}) or max by (host) (up{job="mysql"}) * 0` | MySQL Exporter |
| Web Nginx (VM2) · HTTP | `max by (host) (probe_success{job="blackbox-http"}) or max by (host) (up{job="blackbox-http"}) * 0` | Blackbox Exporter (3A) |
| MySQL (VM3) · TCP 3306 | `max by (host) (probe_success{job="blackbox-tcp"}) or max by (host) (up{job="blackbox-tcp"}) * 0` | Blackbox Exporter (3A) |
| Ping vm-web, Ping vm-db · ICMP | `max by (host) (probe_success{job="blackbox-icmp"}) or max by (host) (up{job="blackbox-icmp"}) * 0` | Blackbox Exporter (3A) |

Value mapping: `1` → UP (xanh), `0` → DOWN (đỏ).

Phần `or ... up * 0` dùng khi exporter không thu thập được: lúc đó metric `mysql_up` hoặc `probe_success` không còn, ô vẫn hiển thị DOWN thay vì biến mất.

### 3.4. Cảnh báo đang bật

| Nội dung | Giá trị |
|---|---|
| Truy vấn | `ALERTS{alertstate="firing", alertname!="Watchdog"}` (Format: Table, Type: Instant) |
| Cột hiển thị | Cảnh báo (`alertname`), Máy (`host`), Mức độ (`severity`), Tình huống (`scenario`) |
| Mức độ | `critical` tô đỏ, `warning` tô cam |
| Tình huống | Value mapping mã AS-xx sang tên tiếng Việt, kèm tên gốc trong alert-scenarios.md |

Watchdog là cảnh báo luôn bật (`vector(1)`) để kiểm tra hệ thống cảnh báo còn hoạt động, không phải sự cố, nên được ẩn khỏi bảng.

| Mã | Hiển thị trên dashboard |
|---|---|
| AS-01 | CPU sử dụng cao (CPU Usage High) |
| AS-02 | RAM khả dụng thấp (Memory Available Low) |
| AS-03 | Ổ đĩa sử dụng cao (Disk Usage High) |
| AS-04 | Máy chủ mất kết nối (Host Down) |
| AS-05 | Website ngừng hoạt động (Web Service Down) |
| AS-06 | Website phản hồi chậm (Web Response Time High) |
| AS-07 | Không kết nối được CSDL (Database Unreachable) |
| AS-08 | Quá nhiều kết nối CSDL (Database Connections High) |
| AS-09 | Không thu thập được số liệu (Prometheus Scrape Target Failure) |
| AS-10 | Gửi thông báo thất bại (Alertmanager Notification Failure) |

## 4. Điều chỉnh hàng "Chi tiết máy chủ"

| Panel | Thay đổi | Lý do |
|---|---|---|
| CPU Usage | Ngưỡng đỏ 90% → 95% (vàng giữ 80%) | Thống nhất BL-21 và rule CPU Critical (góp ý review PR #41) |
| RAM Usage, Memory Performance, Disk Usage | Gộp truy vấn theo `host` (`avg by (host)`) | Xem mục 4.1 |
| Trạng thái máy chủ | Gộp truy vấn theo `host` (`max by (host)`) | Xem mục 4.1 |
| Network Traffic | Chú giải đổi RX/TX thành Nhận/Gửi; mỗi card mạng một màu | Đồng bộ với nhãn trục "Nhận (+) / Gửi (−)", dễ phân biệt enp0s3 và tailscale0 |

### 4.1. Gộp truy vấn theo `host`

Ngày 08/12/2026, job `node` và `mysql` trên VM1 chuyển sang đọc danh sách máy từ file service discovery (`/etc/prometheus/file_sd/targets.yml`) và có thêm các nhãn `site`, `rack`, `role`, `env`. Khi bộ nhãn của một target thay đổi, Prometheus tạo chuỗi số liệu mới, trong khi chuỗi cũ vẫn còn trong khung thời gian đang xem. Vì vậy một số panel hiển thị 2 giá trị cho cùng một máy.

Các truy vấn được gộp theo `host` để mỗi máy luôn chỉ có một giá trị, không phụ thuộc vào việc thêm hoặc đổi các nhãn khác. Dashboard chỉ phụ thuộc vào 2 nhãn `job` và `host`.

## 5. Kết quả kiểm tra (08/12/2026)

| Nội dung | Kết quả |
|---|---|
| Datasource Prometheus | `http://localhost:9090`, kết nối thành công |
| Prometheus Targets | 8 job đều UP, trong đó `node (3/3 up)` |
| Số VM đang UP | 3 / 3 |
| Trạng thái máy chủ | vm-monitoring, vm-web, vm-db đều ONLINE |
| Trạng thái dịch vụ | 7/7 dịch vụ UP |
| Cảnh báo đang bật | `DiskUsageHighWarning` trên vm-monitoring (AS-03), khớp với Disk Usage vm-monitoring 90.4% (ngưỡng warning 85%) |

**Phát hiện sự cố:** trong lúc kiểm tra, ô MySQL (VM3) · mysql_up hiển thị DOWN và bảng cảnh báo có `MySQLUnavailable` (critical, AS-07), trong khi ô MySQL TCP 3306 vẫn UP. Nguyên nhân là MySQL Exporter không kết nối được MySQL sau khi thay đổi `bind-address` trên VM3 (đã nêu trong review PR #46). Sau khi cấu hình được sửa, ô chuyển lại UP và cảnh báo tự hết (ảnh 08 và ảnh 02).

## 6. Ghi chú

- **Datasource UID trên VM1:** Grafana trên VM1 đang dùng datasource với UID tự sinh `cg4w0aj168we8b`, chưa dùng UID cố định `prometheus` như file provisioning trong repository. Bản JSON trong repository giữ UID `prometheus`; khi import lên VM1 hiện tại cần thay UID tương ứng. Việc áp dụng provisioning để dashboard và datasource tự nạp khi dựng lại thuộc STT 14 (Tuần 11).
- Dashboard chỉ tính 3 máy chủ của job `node` (BL-16.1). Các đối tượng mô phỏng thuộc job khác không được tính vào "Số VM đang UP".
- Tên tiếng Việt của tình huống chỉ dùng để hiển thị; mã AS-xx và tên gốc vẫn theo alert-scenarios.md.

## 7. Lưu trữ cấu hình và minh chứng

| Nội dung | Đường dẫn |
|---|---|
| Dashboard JSON | `monitoring/grafana/dashboards/linux-server-monitoring.json` |
| Báo cáo | `docs/contributions/n3-3b-scrum-83-grafana-disk-network-status.md` |
| Ảnh minh chứng | `monitoring/evidence/2026-12-08/scrum-83-grafana-disk-network-status/` |

| Ảnh | Nội dung |
|---|---|
| `01-datasource-uid.png` | Datasource Prometheus trên VM1 và UID hiện tại |
| `02-overview-3-vm-online.png` | Hàng tổng quan: 3/3 VM, 3 máy ONLINE, 7 dịch vụ UP, bảng cảnh báo |
| `03-prometheus-targets-up.png` | Prometheus Targets, các job đều UP |
| `04-detail-vm-monitoring.png` | Hàng chi tiết của vm-monitoring |
| `05-cpu-threshold-95.png` | Ngưỡng panel CPU Usage: vàng 80, đỏ 95 |
| `06-alert-table-value-mappings.png` | Truy vấn ALERTS và value mapping AS-01 đến AS-10 |
| `07-dashboard-full.png` | Toàn bộ dashboard |
| `08-overview-mysql-down.png` | Dashboard phát hiện MySQL DOWN và cảnh báo MySQLUnavailable (AS-07), chụp trước khi đổi tên tình huống sang tiếng Việt |

## 8. Phụ thuộc

- 3A (Tuyền) – SCRUM-71, PR #46: các job `blackbox-icmp`, `blackbox-http`, `blackbox-tcp` làm dữ liệu cho panel Trạng thái dịch vụ.
- 3C (Đức) – PR #34: alert rules với nhãn `severity`, `scenario` làm dữ liệu cho bảng Cảnh báo đang bật.
- Nhóm 1: ngưỡng Warning/Critical (dự thảo) và tên tình huống AS-xx trong alert-scenarios.md; quy ước nhãn tuần 6 (PR #47).

## 9. Kết luận

Dashboard Linux Server Monitoring đã có phần tổng quan trạng thái máy chủ, dịch vụ và cảnh báo đang bật, bên cạnh các panel CPU, RAM, Disk, Network theo từng máy. Kết quả kiểm tra trên 3 máy chủ cho thấy dashboard hiển thị đúng trạng thái và đã phát hiện được sự cố MySQL thực tế trong quá trình kiểm tra. Các truy vấn được gộp theo `host` để dashboard ổn định khi nhóm tiếp tục thay đổi nhãn trên Prometheus.

Nội dung này đóng góp trước cho các chức năng STT 9, 10, 12 (hiển thị) và STT 23 (cấu hình lưu trong Git) trong danh sách chức năng N4.7.
