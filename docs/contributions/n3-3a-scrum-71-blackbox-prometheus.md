# N3-3A – Tích hợp Blackbox Exporter với Prometheus trên VM1

| Thông tin | Chi tiết |
|---|---|
| Jira Issue | SCRUM-71 |
| Nhóm thực hiện | N3-3A |
| Người thực hiện | Tuyền |
| Ngày thực hiện | 08/12/2026 |
| Công cụ giám sát | Prometheus 3.16.0 và Blackbox Exporter 0.26.0 |
| Máy chủ triển khai | VM1 – Monitoring Server |
| Trạng thái | Đã triển khai và kiểm tra |

## 1. Mục tiêu

Tích hợp Blackbox Exporter với Prometheus trên VM1 Monitoring Server nhằm giám sát khả năng truy cập mạng và trạng thái dịch vụ trên VM2 và VM3.

Triển khai ba phương thức kiểm tra:

- **ICMP:** Kiểm tra khả năng kết nối mạng đến VM2 và VM3.
- **HTTP:** Kiểm tra dịch vụ Nginx trên VM2.
- **TCP:** Kiểm tra khả năng kết nối đến dịch vụ MySQL trên VM3.

Prometheus sử dụng Blackbox Exporter để thực hiện các phép kiểm tra thông qua endpoint `/probe`, sau đó xác nhận trạng thái targets và metric `probe_success`.

Ngoài ra, kiểm tra metric `mysql_up` để xác nhận Prometheus tiếp tục thu thập trạng thái MySQL thông qua MySQL Exporter.

## 2. Môi trường triển khai

| Thành phần | Thông tin |
|---|---|
| Máy chủ giám sát | VM1 – `vm1-monitoring` |
| Hệ điều hành | Ubuntu Server 26.04.1 LTS |
| Prometheus | 3.16.0 |
| Blackbox Exporter | 0.26.0 |
| Máy chủ Web | VM2 – `100.96.202.53` |
| Máy chủ Database | VM3 – `100.75.248.109` |
| Giao thức kết nối | Tailscale |
| Cổng Prometheus | 9090 |
| Cổng Blackbox Exporter | 9115 (localhost) |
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
- VM1 kết nối TCP đến cổng 3306 trên VM3 thành công sau khi điều chỉnh cấu hình MySQL và firewall.

### 3.2. Điều chỉnh cấu hình MySQL trên VM3

Để VM1 có thể kiểm tra kết nối TCP đến MySQL trên VM3 qua Tailscale, điều chỉnh cấu hình MySQL tại:

`/etc/mysql/mysql.conf.d/mysqld.cnf`

Cấu hình sau khi điều chỉnh:

```ini
bind-address         = 0.0.0.0
mysqlx-bind-address  = 127.0.0.1
```

Trong đó:

- MySQL lắng nghe trên tất cả địa chỉ IPv4.
- MySQL X Protocol vẫn giới hạn tại localhost.

Khởi động lại và kiểm tra dịch vụ:

```bash
sudo systemctl restart mysql
sudo systemctl restart mysqld_exporter
sudo systemctl is-active mysql
sudo systemctl is-active mysqld_exporter
```

**Kết quả thực tế:**

- MySQL và `mysqld_exporter` đều ở trạng thái `active`.
- Cấu hình `bind-address` là `0.0.0.0`.
- Cấu hình `mysqlx-bind-address` là `127.0.0.1`.

Kiểm tra các cổng MySQL đang lắng nghe:

```bash
sudo ss -lntp | grep -E '3306|33060'
```

**Kết quả thực tế:** Cổng MySQL 3306 lắng nghe trên địa chỉ IPv4, trong khi MySQL X Protocol 33060 vẫn giới hạn tại localhost.

Kiểm tra metric `mysql_up` trên Prometheus bằng truy vấn:

```promql
mysql_up{job="mysql",host="vm-db"}
```

**Kết quả thực tế:** Prometheus trả về giá trị `1`, xác nhận MySQL Exporter có thể thu thập trạng thái MySQL trên VM3 thành công.

Các labels trả về gồm:

- `host=vm-db`
- `instance=vm3-database-mysql`
- `site=site-01`
- `rack=rack-02`
- `environment=Data Center Simulation`
- `role=database`

### 3.3. Giới hạn truy cập MySQL bằng UFW trên VM3

Do MySQL sử dụng `bind-address = 0.0.0.0`, cần giới hạn nguồn truy cập đến cổng 3306 bằng UFW.

Kiểm tra trạng thái firewall:

```bash
sudo ufw status verbose
```

**Kết quả thực tế:**

- UFW đang hoạt động (`Status: active`).
- Chính sách mặc định: `deny (incoming)`, `allow (outgoing)`.
- SSH được phép truy cập thông qua OpenSSH.
- TCP port 3306 chỉ cho phép địa chỉ VM1 `100.88.182.70` truy cập.

Các rule được hiển thị:

```text
22/tcp (OpenSSH)  ALLOW IN  Anywhere
3306/tcp          ALLOW IN  100.88.182.70
```

UFW đã được cấu hình rule cho phép VM1 truy cập TCP port 3306. Tuy nhiên, qua kiểm tra thực tế, rule ACCEPT tổng quát của Tailscale trong chain ts-input được xử lý trước các rule UFW. Vì vậy, UFW chưa đủ để ngăn các thiết bị Tailscale khác truy cập MySQL. Cần kết hợp thêm rule tại chain ts-input như trình bày ở Mục 9.

### 3.4. Kiểm tra Blackbox Exporter trên VM1

Blackbox Exporter phiên bản 0.26.0 được cài đặt trên VM1 và chạy dưới dạng systemd service.

| Thành phần | Đường dẫn / Thông tin |
|---|---|
| Binary | `/usr/bin/prometheus-blackbox-exporter` |
| File cấu hình | `/etc/prometheus/blackbox.yml` |
| Systemd service | `prometheus-blackbox-exporter` |
| Cổng dịch vụ | `9115` – localhost |
| System user | `prometheus` |

Các module sử dụng:

- `icmp`
- `http_2xx`
- `tcp_connect`

**Kết quả thực tế:** Blackbox Exporter hoạt động bình thường trên VM1 và sẵn sàng nhận yêu cầu kiểm tra từ Prometheus.

### 3.5. Cấu hình Blackbox Exporter trong Prometheus

Bổ sung ba job vào cấu hình Prometheus trên VM1 tại:

`/etc/prometheus/prometheus.yml`

**Job 1: `blackbox-icmp`**

Sử dụng module `icmp` để kiểm tra khả năng kết nối mạng đến VM2 và VM3.

| Target | Host | Environment |
|---|---|---|
| `100.96.202.53` | vm-web | Server |
| `100.75.248.109` | vm-db | Server |

**Job 2: `blackbox-http`**

Sử dụng module `http_2xx` để kiểm tra dịch vụ HTTP trên VM2.

| Target | Host | Environment |
|---|---|---|
| `100.96.202.53` | vm-web | Data Center Simulation |

**Job 3: `blackbox-tcp`**

Sử dụng module `tcp_connect` để kiểm tra kết nối đến MySQL trên VM3.

| Target | Host | Environment |
|---|---|---|
| `100.75.248.109:3306` | vm-db | Data Center Simulation |

Các job sử dụng endpoint `/probe` và module tương ứng của Blackbox Exporter.

Cấu hình `relabel_configs` thực hiện:

1. Chuyển địa chỉ target ban đầu sang tham số `__param_target`.
2. Giữ địa chỉ target gốc trong nhãn `instance`.
3. Chuyển địa chỉ scrape đến `localhost:9115` để Prometheus gửi yêu cầu kiểm tra đến Blackbox Exporter.

Các labels được sử dụng trên scrape targets gồm:

- `host`: Phân biệt máy chủ Web và Database.
- `site`: Khu vực triển khai.
- `rack`: Vị trí rack của máy chủ.
- `environment`: Phân loại môi trường giám sát.
- `role`: Vai trò của máy chủ.

Không gắn nhãn `scenario` trực tiếp vào scrape targets theo yêu cầu review PR. Nhãn `scenario` chỉ được sử dụng trong alert rules khi cần thiết.


### 3.6. Kiểm tra cấu hình Prometheus

Thực hiện kiểm tra cú pháp cấu hình:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

**Kết quả thực tế:**

- Prometheus xác nhận file `prometheus.yml` hợp lệ.
- Prometheus tìm thấy một rule file.
- File `alert_rules.yml` có 12 rules và được kiểm tra thành công.

## 4. Kiểm tra hoạt động

### 4.1. Kiểm tra trạng thái Targets

Kiểm tra các job Blackbox Exporter trên giao diện Prometheus tại:

`http://<IP-VM1>:9090/targets`

| Job | Số lượng targets | Trạng thái |
|---|---:|---|
| `blackbox-icmp` | 2 | 2/2 UP |
| `blackbox-http` | 1 | 1/1 UP |
| `blackbox-tcp` | 1 | 1/1 UP |
| **Tổng cộng** | **4** | **4/4 UP** |

**Kết quả thực tế:** Cả ba job đều hoạt động bình thường, toàn bộ 4 targets ở trạng thái `UP`, không có lỗi scrape được ghi nhận tại thời điểm kiểm tra.

### 4.2. Kiểm tra metric `probe_success`

Thực hiện truy vấn PromQL:

```promql
probe_success{job=~"blackbox-.*"}
```

**Kết quả thực tế:** Truy vấn trả về 4 series tương ứng với 4 targets. Tất cả đều có giá trị `1`.

| Job | Target | Giá trị |
|---|---|---:|
| `blackbox-icmp` | `100.96.202.53` | 1 |
| `blackbox-icmp` | `100.75.248.109` | 1 |
| `blackbox-http` | `100.96.202.53` | 1 |
| `blackbox-tcp` | `100.75.248.109:3306` | 1 |

Giá trị `1` cho biết phép kiểm tra tương ứng thành công tại thời điểm truy vấn.

### 4.3. Kiểm tra metric `mysql_up`

Thực hiện truy vấn PromQL:

```promql
mysql_up{job="mysql",host="vm-db"}
```

**Kết quả thực tế:** Prometheus trả về một series có giá trị `1`.

Metric này xác nhận MySQL Exporter đang được Prometheus thu thập và trạng thái kết nối đến MySQL được báo thành công tại thời điểm truy vấn.

Lưu ý: `mysql_up` là metric của MySQL Exporter, không phải metric của Blackbox Exporter. Việc kiểm tra kết nối TCP bằng Blackbox được xác nhận riêng thông qua job `blackbox-tcp` và metric `probe_success`.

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
| 8 | Kiểm tra trạng thái targets | 4/4 UP |
| 9 | Truy vấn `probe_success` | 4/4 có giá trị 1 |
| 10 | Kiểm tra metric `mysql_up` | Giá trị 1 |
| 11 | Cấu hình UFW cho MySQL | Đã cấu hình rule cho phép VM1 truy cập TCP 3306 |
| 12 | Giới hạn truy cập MySQL qua Tailscale | VM1 được phép, VM2 bị chặn bằng rule trong chain ts-input |
| 13 | Kiểm tra cổng MySQL đang lắng nghe | Đã kiểm tra |

## 6. Các đường dẫn quan trọng

| Thành phần | Đường dẫn |
|---|---|
| Blackbox Exporter binary | `/usr/bin/prometheus-blackbox-exporter` |
| Blackbox Exporter config trên VM1 | `/etc/prometheus/blackbox.yml` |
| Prometheus config trên VM1 | `/etc/prometheus/prometheus.yml` |
| Prometheus config trong repository | `monitoring/prometheus/prometheus.yml` |
| MySQL config trên VM3 | `/etc/mysql/mysql.conf.d/mysqld.cnf` |
| Thư mục minh chứng | `monitoring/evidence/2026-12-08/blackbox-prometheus-integration-vm1/` |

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

**Kiểm tra metric `probe_success`:**

```bash
curl -sG 'http://localhost:9090/api/v1/query' \
  --data-urlencode 'query=probe_success{job=~"blackbox-.*"}'
```

**Kiểm tra metric `mysql_up`:**

```bash
curl -sG 'http://localhost:9090/api/v1/query' \
  --data-urlencode 'query=mysql_up{job="mysql",host="vm-db"}'
```

## 8. Minh chứng

Các ảnh minh chứng được lưu trong repository tại:

`monitoring/evidence/2026-12-08/blackbox-prometheus-integration-vm1/`

| STT | Tên file | Nội dung |
|---:|---|---|
| 01 | `01-vm1-connectivity-checks.png` | Kiểm tra kết nối HTTP, ICMP và TCP từ VM1. |
| 02 | `02-vm3-mysql-bind-address.png` | Cấu hình `bind-address` của MySQL trên VM3. |
| 03 | `03-blackbox-exporter-service.png` | Trạng thái dịch vụ Blackbox Exporter. |
| 04 | `04-blackbox-exporter-modules.png` | Các module được cấu hình trong Blackbox Exporter. |
| 05 | `05-prometheus-blackbox-config.png` | Cấu hình job `blackbox-icmp` trong Prometheus. |
| 06 | `06-prometheus-blackbox-config.png` | Cấu hình hai job `blackbox-http` và `blackbox-tcp` trong Prometheus. |
| 07 | `07-promtool-config-validation.png` | Kết quả kiểm tra cấu hình Prometheus và alert rules bằng `promtool`. |
| 08 | `08-prometheus-targets-4-up.png` | Giao diện Prometheus hiển thị 4 targets ở trạng thái UP. |
| 09 | `09-prometheus-probe-success.png` | Kết quả truy vấn cho thấy 4 probes đều có giá trị `1`. |
| 10 | `10-vm3-ufw-mysql-restriction.png` | Cấu hình UFW cho phép VM1 truy cập TCP port 3306 trên VM3. |
| 11 | `11-prometheus-mysql-up.png` | Kết quả truy vấn `mysql_up` trả về giá trị `1`. |
| 12 | `12-vm3-mysql-listening-ports.png` | Kiểm tra các cổng MySQL đang lắng nghe trên VM3. |

## 9. MySQL Access Control over Tailscale (VM3)

### 9.1. Mục tiêu

Giới hạn quyền truy cập MySQL trên VM3 (`100.75.248.109:3306`) chỉ cho VM1 (`100.88.182.70`), nơi triển khai Prometheus và các thành phần giám sát.

VM2 (`100.96.202.53`) không được phép truy cập trực tiếp MySQL port 3306 trên VM3.

### 9.2. Nguyên nhân

Qua kiểm tra firewall trên VM3, phát hiện chain `ts-input` của Tailscale có rule ACCEPT lưu lượng từ interface `tailscale0` trước khi xử lý các rule UFW.

Do đó, rule UFW giới hạn TCP 3306 theo địa chỉ nguồn VM1 chưa đủ để ngăn các thiết bị Tailscale khác truy cập MySQL.

### 9.3. Giải pháp

Bổ sung hai rule vào chain `ts-input` trên VM3:

- ACCEPT: cho phép VM1 (`100.88.182.70`) truy cập VM3 (`100.75.248.109`) qua TCP port 3306.
- DROP: chặn các nguồn khác đi qua `tailscale0` truy cập TCP port 3306 trên VM3.

Hai rule được đặt trước rule ACCEPT tổng quát của Tailscale để bảo đảm thứ tự xử lý chính xác.

### 9.4. Tự động khôi phục rule sau reboot

Tạo script:

`/usr/local/sbin/restrict-mysql-tailscale.sh`

Tạo systemd service:

`/etc/systemd/system/restrict-mysql-tailscale.service`

Service được cấu hình chạy sau `tailscaled.service` và được enable để tự khởi động cùng hệ thống.

Script kiểm tra chain `ts-input`, loại bỏ các rule trùng nếu có, sau đó thêm lại hai rule kiểm soát TCP 3306.

### 9.5. Kết quả kiểm tra

| Nội dung | Kết quả |
|---|---|
| VM1 → VM3:3306 | Thành công |
| VM2 → VM3:3306 | Connection timed out |
| Prometheus `mysql_up{job="mysql",host="vm-db"}` | `1` |
| Systemd service sau reboot | `active (exited)` |
| Script thực thi | `status=0/SUCCESS` |
| Firewall rules sau reboot | Hai rule vẫn tồn tại và đúng thứ tự |

### 9.6. Evidence

Evidence được lưu tại:

`monitoring/evidence/2026-12-10/mysql-tailscale-access-control-vm3/`

- `01-vm3-tailscale-input-rules.png`
- `02-vm2-mysql-access-blocked.png`
- `03-vm1-mysql-access-allowed.png`
- `04-prometheus-mysql-up.png`
- `05-systemd-service-enabled.png`
- `06-systemd-service-after-reboot.png`

## 10. Kết luận

Đã hoàn thành việc tích hợp Blackbox Exporter với Prometheus trên VM1 Monitoring Server.

Hệ thống triển khai ba phương thức giám sát ICMP, HTTP và TCP đối với VM2 và VM3. Prometheus thu thập kết quả kiểm tra thông qua Blackbox Exporter tại cổng 9115.

Kết quả kiểm tra xác nhận cả 4 targets đều ở trạng thái `UP` và metric `probe_success` đều trả về giá trị `1` tại thời điểm thực hiện. Metric `mysql_up` cũng trả về giá trị `1`, xác nhận MySQL Exporter đang thu thập trạng thái MySQL thành công.

Truy cập MySQL TCP port 3306 trên VM3 được kiểm soát bằng UFW kết hợp với các rule trong chain ts-input của Tailscale. VM1 được phép kết nối, trong khi VM2 bị chặn theo kết quả kiểm tra thực tế. Các rule được tự động khôi phục sau khi VM3 khởi động lại thông qua systemd service.

Kết quả triển khai được ghi nhận để phục vụ Jira Issue **SCRUM-71** trong dự án HKDN Monitoring.