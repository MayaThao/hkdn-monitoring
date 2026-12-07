
# N3-3A – Tích hợp Blackbox Exporter với Prometheus trên VM1

| Thông tin | Chi tiết |
|---|---|
| Jira Issue | SCRUM-71 |
| Nhóm thực hiện | N3-3A |
| Người thực hiện | Thanh Tuyền |
| Ngày thực hiện | 07/12/2026 |
| Công cụ giám sát | Prometheus và Blackbox Exporter 0.26.0 |
| Máy chủ triển khai | VM1 Monitoring Server |
| Trạng thái | Đã triển khai và kiểm tra thành công |

## 1. Mục tiêu

Tích hợp Blackbox Exporter với Prometheus trên VM1 Monitoring Server nhằm mở rộng khả năng giám sát trạng thái truy cập của các máy chủ và dịch vụ trong hệ thống.

Triển khai các phương thức kiểm tra:

- ICMP: Kiểm tra khả năng kết nối mạng đến VM2 và VM3.
- HTTP: Kiểm tra khả năng truy cập dịch vụ Web trên VM2.
- TCP: Kiểm tra khả năng kết nối đến dịch vụ MySQL trên VM3.

Đồng thời cấu hình các job trong Prometheus, kiểm tra trạng thái targets và truy vấn metrics `probe_success` để xác nhận hoạt động.

## 2. Môi trường triển khai

| Thành phần | Thông tin |
|---|---|
| Máy chủ giám sát | VM1 – Monitoring Server |
| Hệ điều hành | Ubuntu Server |
| Prometheus | 2.53.5+ds1 |
| Blackbox Exporter | 0.26.0 |
| Máy chủ Web | VM2 – `100.96.202.53` |
| Máy chủ Database | VM3 – `100.75.248.109` |
| Giao thức kết nối | Tailscale |
| Cổng Prometheus | 9090 |
| Cổng Blackbox Exporter | 9115 |
| Cổng MySQL | 3306 |

## 3. Quá trình cấu hình

### 3.1. Kiểm tra khả năng kết nối từ VM1

Trước khi tích hợp Blackbox Exporter, thực hiện kiểm tra kết nối từ VM1 đến các máy chủ đích.

Kiểm tra HTTP trên VM2:

```bash
curl -I --max-time 5 http://100.96.202.53/
```

Kiểm tra ICMP đến VM2 và VM3:

```bash
ping -c 4 100.96.202.53
ping -c 4 100.75.248.109
```

Kiểm tra kết nối TCP đến MySQL trên VM3:

```bash
nc -vz -w 5 100.75.248.109 3306
```

**Kết quả thực tế:**

- VM1 truy cập HTTP trên VM2 thành công.
- VM1 ping đến VM2 và VM3 thành công.
- Sau khi điều chỉnh cấu hình MySQL trên VM3, kết nối TCP đến cổng 3306 thành công.

![Kiểm tra kết nối từ VM1](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/01-vm1-connectivity-checks.png)

### 3.2. Điều chỉnh cấu hình MySQL trên VM3

Ban đầu, MySQL trên VM3 chỉ lắng nghe tại địa chỉ localhost nên VM1 chưa thể kết nối đến cổng 3306.

Thực hiện sao lưu file cấu hình MySQL trước khi điều chỉnh.

Thay đổi `bind-address` thành địa chỉ Tailscale của VM3:

```ini
bind-address = 100.75.248.109
```

Sau đó khởi động lại dịch vụ MySQL:

```bash
sudo systemctl restart mysql
```

Kiểm tra cổng đang lắng nghe:

```bash
sudo ss -lntp | grep 3306
```

**Kết quả thực tế:**

MySQL lắng nghe tại địa chỉ `100.75.248.109:3306`, cho phép VM1 thực hiện kiểm tra kết nối TCP qua Tailscale.

MySQL X Protocol tại cổng 33060 vẫn giữ cấu hình localhost.

![Cấu hình bind-address MySQL](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/02-vm3-mysql-bind-address.png)

### 3.3. Kiểm tra Blackbox Exporter trên VM1

Blackbox Exporter phiên bản 0.26.0 được cài đặt trên VM1 và chạy dưới dạng systemd service.

Các thành phần chính:

| Thành phần | Đường dẫn / Thông tin |
|---|---|
| Binary | `/usr/bin/prometheus-blackbox-exporter` |
| File cấu hình | `/etc/prometheus/blackbox.yml` |
| Systemd service | `prometheus-blackbox-exporter` |
| Cổng dịch vụ | `9115` |
| System user | `prometheus` |

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status prometheus-blackbox-exporter --no-pager
```

Kiểm tra các module được cấu hình:

```bash
sudo cat /etc/prometheus/blackbox.yml
```

Các module sử dụng trong task:

- `icmp`
- `http_2xx`
- `tcp_connect`

**Kết quả thực tế:** Blackbox Exporter hoạt động bình thường trên VM1 và sẵn sàng nhận yêu cầu kiểm tra từ Prometheus.

![Blackbox Exporter service](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/03-blackbox-exporter-service.png)

![Blackbox Exporter modules](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/04-blackbox-exporter-modules.png)

### 3.4. Cấu hình Blackbox Exporter trong Prometheus

Bổ sung các job vào file cấu hình:

`monitoring/prometheus/prometheus.yml`

Các job được triển khai:

**Job 1: `blackbox-icmp`**

Sử dụng module `icmp` để kiểm tra khả năng kết nối mạng đến VM2 và VM3.

| Target | Host | Scenario |
|---|---|---|
| `100.96.202.53` | vm-web | AS-04 |
| `100.75.248.109` | vm-db | AS-04 |

**Job 2: `blackbox-http`**

Sử dụng module `http_2xx` để kiểm tra dịch vụ HTTP trên VM2.

| Target | Host | Scenario |
|---|---|---|
| `http://100.96.202.53/` | vm-web | AS-05 |

**Job 3: `blackbox-tcp`**

Sử dụng module `tcp_connect` để kiểm tra kết nối đến MySQL trên VM3.

| Target | Host | Scenario |
|---|---|---|
| `100.75.248.109:3306` | vm-db | AS-07 |

Các job sử dụng endpoint `/probe` và module tương ứng của Blackbox Exporter.

Cấu hình `relabel_configs` thực hiện các nhiệm vụ:

1. Chuyển địa chỉ target ban đầu sang tham số `__param_target`.
2. Giữ địa chỉ target gốc trong nhãn `instance`.
3. Chuyển địa chỉ scrape đến `localhost:9115` để Prometheus gửi yêu cầu kiểm tra đến Blackbox Exporter.

Các nhãn được sử dụng:

- `host`: Phân biệt máy chủ Web và Database.
- `environment`: Phân loại môi trường triển khai.
- `scenario`: Liên kết với mã kịch bản giám sát.

![Cấu hình Prometheus Blackbox phần 1](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/05-prometheus-blackbox-config.png)

![Cấu hình Prometheus Blackbox phần 2](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/06-prometheus-blackbox-config.png)

### 3.5. Kiểm tra và nạp lại cấu hình Prometheus

Sau khi cập nhật cấu hình, thực hiện kiểm tra cú pháp:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Kiểm tra các rule:

```bash
sudo promtool check rules /etc/prometheus/alert_rules.yml
```

Sau khi kiểm tra thành công, nạp lại cấu hình Prometheus.

**Kết quả thực tế:**

- Cấu hình Prometheus được kiểm tra thành công.
- Các rule hiện có vẫn được kiểm tra thành công.
- Prometheus tải lại cấu hình mới thành công.

![Promtool config validation](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/07-promtool-config-validation.png)

## 4. Kiểm tra hoạt động

### 4.1. Kiểm tra trạng thái Targets

Truy cập giao diện Prometheus tại:

`http://<IP-VM1>:9090/targets`

Kiểm tra ba job Blackbox Exporter:

| Job | Số lượng targets | Trạng thái |
|---|---:|---|
| `blackbox-icmp` | 2 | 2/2 UP |
| `blackbox-http` | 1 | 1/1 UP |
| `blackbox-tcp` | 1 | 1/1 UP |
| **Tổng cộng** | **4** | **4/4 UP** |

**Kết quả thực tế:** Cả ba job đều hoạt động bình thường, toàn bộ 4 targets ở trạng thái `UP`.

![Prometheus targets 4 UP](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/08-prometheus-targets-4-up.png)

### 4.2. Kiểm tra metrics probe_success

Thực hiện truy vấn PromQL:

```promql
probe_success
```

**Kết quả thực tế:** Truy vấn trả về 4 series tương ứng với 4 targets. Tất cả đều có giá trị `1`.

| Job | Target | Giá trị |
|---|---|---:|
| `blackbox-icmp` | `100.96.202.53` | 1 |
| `blackbox-icmp` | `100.75.248.109` | 1 |
| `blackbox-http` | `http://100.96.202.53/` | 1 |
| `blackbox-tcp` | `100.75.248.109:3306` | 1 |

Giá trị `1` cho biết phép kiểm tra tương ứng thành công tại thời điểm truy vấn.

![Prometheus probe_success](../../monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/09-prometheus-probe-success.png)

## 5. Tổng kết kết quả

| STT | Hạng mục kiểm tra | Kết quả |
|---:|---|---|
| 1 | Cài đặt Blackbox Exporter 0.26.0 trên VM1 | Thành công |
| 2 | Kiểm tra trạng thái systemd service | Đạt |
| 3 | Cấu hình module ICMP | Thành công |
| 4 | Cấu hình module HTTP 2xx | Thành công |
| 5 | Cấu hình module TCP Connect | Thành công |
| 6 | Tích hợp 3 job Blackbox vào Prometheus | Thành công |
| 7 | Kiểm tra cấu hình bằng `promtool check config` | Đạt |
| 8 | Nạp lại cấu hình Prometheus | Thành công |
| 9 | Kiểm tra trạng thái targets | 4/4 UP |
| 10 | Truy vấn `probe_success` | 4/4 có giá trị 1 |

## 6. Các đường dẫn quan trọng

| Thành phần | Đường dẫn |
|---|---|
| Blackbox Exporter binary | `/usr/bin/prometheus-blackbox-exporter` |
| Blackbox Exporter config trên VM1 | `/etc/prometheus/blackbox.yml` |
| Prometheus config trên VM1 | `/etc/prometheus/prometheus.yml` |
| Prometheus config trong repository | `monitoring/prometheus/prometheus.yml` |
| MySQL config trên VM3 | `/etc/mysql/mysql.conf.d/mysqld.cnf` |
| Thư mục minh chứng | `monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/` |

## 7. Các lệnh quản trị thường dùng

**Kiểm tra trạng thái Blackbox Exporter:**

```bash
sudo systemctl status prometheus-blackbox-exporter
```

**Khởi động lại Blackbox Exporter:**

```bash
sudo systemctl restart prometheus-blackbox-exporter
```

**Theo dõi log Blackbox Exporter:**

```bash
sudo journalctl -u prometheus-blackbox-exporter -f
```

**Kiểm tra cấu hình Prometheus:**

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

**Theo dõi log Prometheus:**

```bash
sudo journalctl -u prometheus -f
```

**Kiểm tra metrics probe_success:**

```bash
curl -sG 'http://localhost:9090/api/v1/query' \
  --data-urlencode 'query=probe_success'
```

## 8. Minh chứng

Các ảnh minh chứng được lưu trong repository tại:

`monitoring/evidence/2026-12-07/blackbox-prometheus-integration-vm1/`

| Tên file | Nội dung |
|---|---|
| `01-vm1-connectivity-checks.png` | Kiểm tra kết nối HTTP, ICMP và TCP từ VM1 |
| `02-vm3-mysql-bind-address.png` | Cấu hình bind-address của MySQL trên VM3 |
| `03-blackbox-exporter-service.png` | Trạng thái dịch vụ Blackbox Exporter |
| `04-blackbox-exporter-modules.png` | Các module Blackbox Exporter |
| `05-prometheus-blackbox-config.png` | Phần đầu cấu hình các job Blackbox trong Prometheus |
| `06-prometheus-blackbox-config.png` | Phần tiếp theo của cấu hình các job Blackbox |
| `07-promtool-config-validation.png` | Kết quả kiểm tra cấu hình Prometheus |
| `08-prometheus-targets-4-up.png` | Trạng thái 4 targets trên Prometheus |
| `09-prometheus-probe-success.png` | Kết quả truy vấn metrics `probe_success` |

## 9. Kết luận

Đã hoàn thành việc tích hợp Blackbox Exporter với Prometheus trên VM1 Monitoring Server.

Hệ thống đã triển khai thành công ba phương thức giám sát ICMP, HTTP và TCP đối với VM2 và VM3. Prometheus thu thập kết quả kiểm tra thông qua Blackbox Exporter tại cổng 9115.

Kết quả kiểm tra cho thấy cả 4 targets đều ở trạng thái `UP` và metrics `probe_success` đều trả về giá trị `1` tại thời điểm thực hiện.

Kết quả triển khai được ghi nhận để phục vụ Jira Issue **SCRUM-71** trong dự án HKDN Monitoring.
