# N3-3A – Cài đặt và cấu hình Blackbox Exporter trên VM1

| Thông tin | Chi tiết |
|---|---|
| Jira Issue | SCRUM-70 |
| Nhóm thực hiện | N3-3A |
| Người thực hiện | Thanh Tuyền |
| Ngày thực hiện | 07/12/2026 |
| Công cụ giám sát | Prometheus Blackbox Exporter 0.26.0 |
| Máy chủ triển khai | VM1 – vm1-monitoring |
| Trạng thái | Đã cài đặt và kiểm tra hoạt động trên VM1 |

## 1. Mục tiêu

Cài đặt Blackbox Exporter trên máy chủ VM1 để phục vụ việc kiểm tra khả năng truy cập và trạng thái hoạt động của các dịch vụ, máy chủ thông qua những giao thức như HTTP, TCP và ICMP.

Đồng thời cấu hình Blackbox Exporter chạy dưới dạng systemd service, kiểm tra cổng dịch vụ và thực hiện các probe thử nghiệm để xác nhận exporter hoạt động bình thường.

## 2. Môi trường triển khai

| Thành phần | Thông tin |
|---|---|
| Máy chủ triển khai | VM1 – vm1-monitoring |
| Hệ điều hành | Ubuntu Server 26.04.1 LTS |
| Kiến trúc | x86_64 |
| Công cụ giám sát | Prometheus |
| Blackbox Exporter | 0.26.0 |
| Phương thức cài đặt | Ubuntu APT package |
| System user | prometheus |
| Giao thức kiểm tra | HTTP, TCP, ICMP |
| Cổng dịch vụ | 9115 |
| File cấu hình | `/etc/prometheus/blackbox.yml` |

## 3. Quá trình cài đặt

### 3.1. Chuẩn bị môi trường

- Kết nối SSH đến máy chủ VM1 bằng tài khoản `vboxuser`.
- Kiểm tra thông tin hệ điều hành và kiến trúc máy chủ.
- Kiểm tra trạng thái các dịch vụ giám sát đang hoạt động trên VM1.
- Cập nhật danh sách gói phần mềm bằng APT.

### 3.2. Cài đặt Blackbox Exporter

Thực hiện cập nhật danh sách gói và cài đặt Blackbox Exporter:

```bash
sudo apt update
sudo apt install prometheus-blackbox-exporter -y
```

Kiểm tra phiên bản chương trình:

```bash
prometheus-blackbox-exporter --version
```

**Kết quả thực tế:** Cài đặt thành công Blackbox Exporter phiên bản `0.26.0` từ Ubuntu APT package.

### 3.3. Kiểm tra và cấu hình dịch vụ systemd

Blackbox Exporter được cài đặt kèm systemd service:

`/usr/lib/systemd/system/prometheus-blackbox-exporter.service`

File cấu hình mặc định:

`/etc/prometheus/blackbox.yml`

Dịch vụ sử dụng tài khoản hệ thống `prometheus` để chạy chương trình.

Kiểm tra và bật dịch vụ:

```bash
sudo systemctl enable prometheus-blackbox-exporter
sudo systemctl start prometheus-blackbox-exporter
```

Kiểm tra trạng thái:

```bash
sudo systemctl status prometheus-blackbox-exporter --no-pager
```

**Kết quả thực tế:** Dịch vụ có trạng thái `active (running)` và đã được thiết lập tự khởi động cùng hệ thống (`enabled`).

## 4. Kiểm tra hoạt động

### 4.1. Kiểm tra trạng thái dịch vụ

Sử dụng lệnh:

```bash
sudo systemctl status prometheus-blackbox-exporter --no-pager
```

**Kết quả thực tế:** Blackbox Exporter hoạt động bình thường với trạng thái `active (running)`.

Ảnh minh chứng: `03-blackbox-service-status.png`

### 4.2. Kiểm tra cổng dịch vụ

Sử dụng lệnh:

```bash
sudo ss -lntup | grep 9115
```

**Kết quả thực tế:** Blackbox Exporter đang lắng nghe trên cổng TCP 9115.

Ảnh minh chứng: `04-blackbox-listening-port.png`

### 4.3. Kiểm tra file cấu hình và các module

File cấu hình được sử dụng:

`/etc/prometheus/blackbox.yml`

Blackbox Exporter hiện có 11 module kiểm tra mặc định:

- `http_2xx`
- `http_post_2xx`
- `tcp_connect`
- `pop3s_banner`
- `grpc`
- `grpc_plain`
- `ssh_banner`
- `ssh_banner_extract`
- `irc_banner`
- `icmp`
- `icmp_ttl5`

**Kết quả thực tế:** File cấu hình đã được nạp thành công. Giá trị metric `blackbox_exporter_config_last_reload_successful` trả về `1`.

Ảnh minh chứng:
- `05-blackbox-config-modules.png`
- `06-blackbox-config-loaded.png`

### 4.4. Kiểm tra HTTP probe

Thực hiện kiểm tra khả năng truy cập HTTP đến Prometheus Web endpoint trên VM1:

```bash
curl -sG 'http://127.0.0.1:9115/probe' \
  --data-urlencode 'target=http://127.0.0.1:9090/-/healthy' \
  --data-urlencode 'module=http_2xx'
```

**Kết quả thực tế:**
- HTTP status code: `200`.
- `probe_success`: `1`.
- Blackbox Exporter kiểm tra endpoint HTTP thành công.

Ảnh minh chứng: `07-blackbox-http-probe.png`

### 4.5. Kiểm tra ICMP probe

Thực hiện kiểm tra ICMP đến địa chỉ loopback:

```bash
curl -sG 'http://127.0.0.1:9115/probe' \
  --data-urlencode 'target=127.0.0.1' \
  --data-urlencode 'module=icmp'
```

**Kết quả thực tế:** Metric `probe_success` trả về `1`, cho biết kiểm tra ICMP thành công.

Ảnh minh chứng: `08-blackbox-icmp-probe.png`

### 4.6. Kiểm tra TCP probe

Thực hiện kiểm tra kết nối TCP đến cổng Prometheus 9090:

```bash
curl -sG 'http://127.0.0.1:9115/probe' \
  --data-urlencode 'target=127.0.0.1:9090' \
  --data-urlencode 'module=tcp_connect'
```

**Kết quả thực tế:** Metric `probe_success` trả về `1`, cho biết Blackbox Exporter kết nối TCP đến cổng 9090 thành công.

Ảnh minh chứng: `09-blackbox-tcp-probe.png`

### 4.7. Kiểm tra log hoạt động

Theo dõi log dịch vụ bằng lệnh:

```bash
sudo journalctl -u prometheus-blackbox-exporter --no-pager
```

**Kết quả thực tế:** Log ghi nhận các probe HTTP, ICMP và TCP được thực hiện thành công với thông báo `Probe succeeded`.

Ảnh minh chứng: `10-blackbox-probe-logs.png`

## 5. Tổng kết kết quả

| STT | Hạng mục kiểm tra | Kết quả |
|---:|---|---|
| 1 | Cài đặt Blackbox Exporter 0.26.0 | Thành công |
| 2 | Cấu hình systemd service | Thành công |
| 3 | Thiết lập tự khởi động cùng hệ thống | Thành công |
| 4 | Trạng thái dịch vụ `active (running)` | Đạt |
| 5 | Cổng TCP 9115 đang lắng nghe | Đạt |
| 6 | Nạp file cấu hình Blackbox Exporter | Thành công |
| 7 | Kiểm tra HTTP probe | `probe_success = 1` |
| 8 | Kiểm tra ICMP probe | `probe_success = 1` |
| 9 | Kiểm tra TCP probe | `probe_success = 1` |
| 10 | Log ghi nhận probe thành công | Đạt |

**Phạm vi thực hiện:** Công việc SCRUM-70 tập trung vào cài đặt, cấu hình và kiểm tra hoạt động độc lập của Blackbox Exporter trên VM1. Việc khai báo Blackbox Exporter thành scrape target trong Prometheus và cấu hình các mục tiêu giám sát sẽ được thực hiện ở công việc tích hợp tiếp theo.

## 6. Các đường dẫn quan trọng

| Thành phần | Đường dẫn |
|---|---|
| Blackbox Exporter binary | `/usr/bin/prometheus-blackbox-exporter` |
| File cấu hình | `/etc/prometheus/blackbox.yml` |
| File cấu hình tham số dịch vụ | `/etc/default/prometheus-blackbox-exporter` |
| Systemd service | `/usr/lib/systemd/system/prometheus-blackbox-exporter.service` |
| Cổng dịch vụ | `9115` |
| File cấu hình trong repository | `monitoring/blackbox/blackbox.yml` |

## 7. Các lệnh quản trị thường dùng

**Kiểm tra trạng thái:**

```bash
sudo systemctl status prometheus-blackbox-exporter
```

**Khởi động dịch vụ:**

```bash
sudo systemctl start prometheus-blackbox-exporter
```

**Dừng dịch vụ:**

```bash
sudo systemctl stop prometheus-blackbox-exporter
```

**Khởi động lại dịch vụ:**

```bash
sudo systemctl restart prometheus-blackbox-exporter
```

**Kiểm tra dịch vụ tự khởi động:**

```bash
sudo systemctl is-enabled prometheus-blackbox-exporter
```

**Theo dõi log:**

```bash
sudo journalctl -u prometheus-blackbox-exporter -f
```

**Kiểm tra metrics của exporter:**

```bash
curl http://127.0.0.1:9115/metrics
```

## 8. Minh chứng

Các ảnh minh chứng được lưu trong repository tại thư mục:

`monitoring/evidence/2026-12-07/blackbox-exporter-vm1/`

| Tên file | Nội dung |
|---|---|
| `01-vm1-system-info.png` | Thông tin hệ điều hành và máy chủ VM1 |
| `02-blackbox-installation.png` | Quá trình cài đặt và phiên bản Blackbox Exporter |
| `03-blackbox-service-status.png` | Trạng thái systemd service |
| `04-blackbox-listening-port.png` | Kiểm tra cổng dịch vụ 9115 |
| `05-blackbox-config-modules.png` | File cấu hình và danh sách module |
| `06-blackbox-config-loaded.png` | Kiểm tra cấu hình đã được nạp thành công |
| `07-blackbox-http-probe.png` | Kết quả kiểm tra HTTP probe |
| `08-blackbox-icmp-probe.png` | Kết quả kiểm tra ICMP probe |
| `09-blackbox-tcp-probe.png` | Kết quả kiểm tra TCP probe |
| `10-blackbox-probe-logs.png` | Log ghi nhận các probe thành công |

## 9. Kết luận

Đã hoàn thành việc cài đặt Blackbox Exporter phiên bản 0.26.0 trên máy chủ VM1 (Ubuntu Server 26.04.1 LTS), thiết lập systemd service và kiểm tra hoạt động cơ bản.

Blackbox Exporter đã khởi chạy thành công, tự động khởi động cùng hệ thống, lắng nghe trên cổng 9115 và nạp file cấu hình thành công.

Các phép kiểm tra HTTP, ICMP và TCP đều trả về `probe_success = 1`, xác nhận Blackbox Exporter hoạt động bình thường trên VM1.

File cấu hình và các ảnh minh chứng đã được lưu vào repository để phục vụ việc quản lý cấu hình và theo dõi tiến độ dự án HKDN Monitoring.

Kết quả triển khai được ghi nhận cho Jira Issue **SCRUM-70** trong dự án HKDN Monitoring.