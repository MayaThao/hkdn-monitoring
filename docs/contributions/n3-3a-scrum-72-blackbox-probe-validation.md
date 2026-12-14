# N3-3A – Kiểm thử HTTP, ICMP, TCP và hoàn thiện minh chứng Blackbox Exporter

| Thông tin | Chi tiết |
|---|---|
| Jira Issue | SCRUM-72 |
| Nhóm thực hiện | N3-3A |
| Người thực hiện | Tuyền |
| Ngày thực hiện | 11/12/2026 |
| Công cụ giám sát | Prometheus 3.16.0 và Blackbox Exporter 0.26.0 |
| Máy chủ kiểm thử | VM1 – `vm1-monitoring` |
| Phạm vi kiểm thử | HTTP, ICMP, TCP |
| Trạng thái | Đã thực hiện kiểm thử và hoàn thiện minh chứng |

## 1. Mục tiêu

Thực hiện kiểm thử hoạt động của các job Blackbox Exporter đã tích hợp với Prometheus trên VM1, xác nhận khả năng giám sát các dịch vụ và máy chủ trong hệ thống HKDN Monitoring.

Các nội dung kiểm thử bao gồm:

- **HTTP:** Kiểm tra trạng thái phản hồi HTTP của dịch vụ Nginx trên VM2.
- **ICMP:** Kiểm tra khả năng kết nối mạng đến VM2 và VM3, đồng thời kiểm tra các metric liên quan đến thời gian phản hồi ICMP.
- **TCP:** Kiểm tra khả năng thiết lập kết nối TCP đến MySQL trên VM3 thông qua cổng 3306.
- **Probe duration:** Kiểm tra thời gian thực hiện các phép kiểm tra của Blackbox Exporter.
- **Probe success:** Xác nhận kết quả thành công của toàn bộ các targets đang được giám sát.

Công việc SCRUM-72 kế thừa kết quả cài đặt từ SCRUM-70 và cấu hình tích hợp Prometheus từ SCRUM-71. Không thực hiện lại các bước cài đặt và cấu hình đã hoàn thành ở hai nhiệm vụ trước.

## 2. Môi trường kiểm thử

| Thành phần | Thông tin |
|---|---|
| Máy chủ giám sát | VM1 – `vm1-monitoring` |
| Hệ điều hành VM1 | Ubuntu Server 26.04.1 LTS |
| Prometheus | 3.16.0 |
| Blackbox Exporter | 0.26.0 |
| Máy chủ Web | VM2 – `vm2-webserver` |
| IP Tailscale VM2 | `100.96.202.53` |
| Máy chủ Database | VM3 – `vm3-database` |
| IP Tailscale VM3 | `100.75.248.109` |
| Dịch vụ HTTP | Nginx – VM2 |
| Dịch vụ TCP | MySQL – VM3 |
| Cổng HTTP | 80 |
| Cổng MySQL | 3306 |
| Giao diện Prometheus | `http://100.88.182.70:9090/graph` |

## 3. Phạm vi kiểm thử

Prometheus sử dụng ba job Blackbox Exporter đã được cấu hình trong SCRUM-71:

| Job | Module | Target | Nội dung kiểm tra |
|---|---|---|---|
| `blackbox-http` | `http_2xx` | `100.96.202.53` | Kiểm tra phản hồi HTTP của Nginx VM2 |
| `blackbox-icmp` | `icmp` | `100.96.202.53` | Kiểm tra kết nối ICMP đến VM2 |
| `blackbox-icmp` | `icmp` | `100.75.248.109` | Kiểm tra kết nối ICMP đến VM3 |
| `blackbox-tcp` | `tcp_connect` | `100.75.248.109:3306` | Kiểm tra kết nối TCP đến MySQL VM3 |

Tổng cộng có 4 targets được kiểm tra thông qua 3 job Blackbox Exporter.

## 4. Kết quả kiểm thử

Các truy vấn được thực hiện trực tiếp trên giao diện Prometheus tại mục Graph, sử dụng chế độ Table để quan sát các metric và labels trả về.

### 4.1. Kiểm tra trạng thái thành công của các probe

**Truy vấn PromQL:**

```promql
probe_success
```

**Kết quả thực tế:**

Prometheus trả về 4 series tương ứng với 4 targets. Tất cả đều có giá trị `1`.

| Job | Target | Giá trị |
|---|---|---:|
| `blackbox-http` | `100.96.202.53` | 1 |
| `blackbox-icmp` | `100.96.202.53` | 1 |
| `blackbox-icmp` | `100.75.248.109` | 1 |
| `blackbox-tcp` | `100.75.248.109:3306` | 1 |

**Đánh giá:**

- HTTP probe đến VM2 thành công.
- ICMP probe đến VM2 và VM3 thành công.
- TCP probe đến MySQL VM3 thành công.
- Cả 4 targets đều có `probe_success = 1` tại thời điểm kiểm tra.

Minh chứng: `01-prometheus-probe-success.png`.

### 4.2. Kiểm tra HTTP status code trên VM2

**Truy vấn PromQL:**

```promql
probe_http_status_code{job="blackbox-http"}
```

**Kết quả thực tế:**

| Metric | Target | Giá trị |
|---|---|---:|
| `probe_http_status_code` | `100.96.202.53` | 200 |

**Đánh giá:**

- Blackbox Exporter gửi yêu cầu HTTP đến dịch vụ Nginx trên VM2.
- Máy chủ phản hồi HTTP status code `200`.
- Kết quả xác nhận dịch vụ HTTP trên VM2 có thể truy cập thành công tại thời điểm kiểm tra.

Minh chứng: `02-prometheus-http-status.png`.

### 4.3. Kiểm tra thời gian xử lý HTTP

**Truy vấn PromQL:**

```promql
probe_http_duration_seconds{job="blackbox-http"}
```

**Kết quả thực tế:**

| STT | Phase | Thời gian (giây) |
|---:|---|---:|
| 1 | Connect | 0.090693008 |
| 2 | Processing | 0.091402698 |
| 3 | Resolve | 0.000020695 |
| 4 | TLS | 0 |
| 5 | Transfer | 0.000218728 |

**Đánh giá:** Prometheus thu thập được 5 metric phase của HTTP probe. Phase TLS bằng 0 do target đang sử dụng HTTP thay vì HTTPS.

**Minh chứng:** `03-prometheus-http-duration.png`.

### 4.4. Kiểm tra các metric ICMP của VM2 và VM3

**Truy vấn PromQL:**

```promql
{__name__=~"probe_icmp_.*"}
```

**Kết quả thực tế:**

| STT | Máy chủ | IP | Metric | Phase / Thuộc tính | Giá trị |
|---:|---|---|---|---|---:|
| 1 | VM2 (`vm-web`) | `100.96.202.53` | `probe_icmp_duration_seconds` | resolve | 0.000023120 |
| 2 | VM2 (`vm-web`) | `100.96.202.53` | `probe_icmp_duration_seconds` | rtt | 0.099734224 |
| 3 | VM2 (`vm-web`) | `100.96.202.53` | `probe_icmp_duration_seconds` | setup | 0.000125365 |
| 4 | VM2 (`vm-web`) | `100.96.202.53` | `probe_icmp_reply_hop_limit` | - | 64 |
| 5 | VM3 (`vm-db`) | `100.75.248.109` | `probe_icmp_duration_seconds` | resolve | 0.000012901 |
| 6 | VM3 (`vm-db`) | `100.75.248.109` | `probe_icmp_duration_seconds` | rtt | 0.008332086 |
| 7 | VM3 (`vm-db`) | `100.75.248.109` | `probe_icmp_duration_seconds` | setup | 0.000072513 |
| 8 | VM3 (`vm-db`) | `100.75.248.109` | `probe_icmp_reply_hop_limit` | - | 64 |

**Đánh giá:**

- Cả VM2 và VM3 đều có các metric ICMP.
- RTT của VM2 là khoảng 99.73 ms.
- RTT của VM3 là khoảng 8.33 ms.
- Hop limit của cả hai máy đều bằng 64.

**Minh chứng:** `04-prometheus-icmp-metrics.png`.

### 4.5. Kiểm tra tổng thời gian thực hiện probe

**Truy vấn PromQL:**

```promql
probe_duration_seconds{job=~"blackbox-http|blackbox-icmp|blackbox-tcp"}
```

**Kết quả thực tế:**

| STT | Job | Máy chủ | Target | Thời gian (giây) |
|---:|---|---|---|---:|
| 1 | `blackbox-http` | VM2 (`vm-web`) | `100.96.202.53` | 0.186856694 |
| 2 | `blackbox-icmp` | VM2 (`vm-web`) | `100.96.202.53` | 0.084648934 |
| 3 | `blackbox-icmp` | VM3 (`vm-db`) | `100.75.248.109` | 0.010224671 |
| 4 | `blackbox-tcp` | VM3 (`vm-db`) | `100.75.248.109:3306` | 0.008502350 |

**Đánh giá:**

- Prometheus ghi nhận thời gian thực hiện của cả 4 phép kiểm tra.
- TCP probe đến MySQL VM3 có thời gian thực hiện khoảng 8.50 ms tại thời điểm chụp.
- Các giá trị có thể thay đổi theo từng lần scrape.

**Minh chứng:** `05-prometheus-probe-duration.png`.

### 4.6. Kiểm tra chi tiết TCP probe đến MySQL VM3

**Truy vấn PromQL:**

```promql
{job="blackbox-tcp"}
```

**Target kiểm tra:** `100.75.248.109:3306`

**Kết quả thực tế:**

| STT | Metric | Giá trị |
|---:|---|---:|
| 1 | `probe_dns_lookup_time_seconds` | 0.000024358 |
| 2 | `probe_duration_seconds` | 0.024477214 |
| 3 | `probe_failed_due_to_regex` | 0 |
| 4 | `probe_ip_addr_hash` | 617715367 |
| 5 | `probe_ip_protocol` | 4 |
| 6 | `probe_success` | 1 |
| 7 | `up` | 1 |
| 8 | `scrape_duration_seconds` | 0.030516422 |
| 9 | `scrape_samples_scraped` | 6 |
| 10 | `scrape_samples_post_metric_relabeling` | 6 |
| 11 | `scrape_series_added` | 0 |

**Đánh giá kết quả:**

| Metric | Giá trị | Ý nghĩa |
|---|---:|---|
| `probe_success` | 1 | TCP probe đến MySQL VM3 thành công |
| `up` | 1 | Prometheus scrape endpoint của Blackbox Exporter thành công |
| `probe_duration_seconds` | 0.024477214 | Thời gian thực hiện phép kiểm tra TCP |
| `probe_ip_protocol` | 4 | Sử dụng IPv4 |
| `probe_failed_due_to_regex` | 0 | Không ghi nhận lỗi kiểm tra regex |

**Lưu ý:** Module `tcp_connect` hiện tại không phát sinh metric có tiền tố `probe_tcp_`. Kết quả TCP được xác nhận thông qua các metric thực tế mà exporter cung cấp, đặc biệt là `probe_success` và `probe_duration_seconds`.

Cần phân biệt:

| Metric | Ý nghĩa |
|---|---|
| `up = 1` | Prometheus scrape được exporter |
| `probe_success = 1` | Phép kiểm tra kết nối đến target thành công |

**Minh chứng:** `06-prometheus-tcp-probe-metrics.png`.

## 5. Tổng kết kết quả kiểm thử

| STT | Hạng mục | Kết quả thực tế | Đánh giá |
|---:|---|---|---|
| 1 | HTTP probe đến VM2 | `probe_success = 1` | Thành công |
| 2 | HTTP status code VM2 | 200 | Thành công |
| 3 | HTTP duration metrics | Thu thập được các phase | Đạt |
| 4 | ICMP probe VM2 | `probe_success = 1` | Thành công |
| 5 | ICMP probe VM3 | `probe_success = 1` | Thành công |
| 6 | ICMP RTT và hop limit | Thu thập được metrics | Đạt |
| 7 | TCP probe đến MySQL VM3 | `probe_success = 1` | Thành công |
| 8 | Prometheus scrape Blackbox Exporter | `up = 1` | Thành công |
| 9 | Tổng số targets kiểm thử | 4/4 | Đạt |

**Kết luận kiểm thử:** Cả 4 targets HTTP, ICMP và TCP đều trả về `probe_success = 1` trong các lần kiểm tra đã ghi nhận. Prometheus thu thập được các metrics phục vụ đánh giá trạng thái và thời gian phản hồi của các phép kiểm tra.

## 6. Minh chứng kế thừa từ các nhiệm vụ trước

SCRUM-72 sử dụng lại các minh chứng đã được lưu trong SCRUM-70 và SCRUM-71. Các ảnh này không được sao chép sang thư mục SCRUM-72 để tránh trùng lặp.

### 6.1. Minh chứng từ SCRUM-70 – Cài đặt và cấu hình Blackbox Exporter

Thư mục:

| SCRUM-70 – Cài đặt Blackbox Exporter trên VM1 | [Xem tài liệu SCRUM-70](n3-3a-scrum-70-blackbox-exporter-vm1.md) |

| Tên file | Nội dung được kế thừa |
|---|---|
| `01-vm1-system-info.png` | Thông tin hệ thống VM1 |
| `02-blackbox-installation.png` | Cài đặt Blackbox Exporter |
| `03-blackbox-service-status.png` | Trạng thái systemd service |
| `04-blackbox-listening-port.png` | Kiểm tra cổng 9115 |
| `05-blackbox-config-modules.png` | Cấu hình các module |
| `06-blackbox-config-loaded.png` | Kiểm tra cấu hình đã được nạp |
| `07-blackbox-http-probe.png` | Kiểm tra HTTP probe cục bộ |
| `08-blackbox-icmp-probe.png` | Kiểm tra ICMP probe cục bộ |
| `09-blackbox-tcp-probe.png` | Kiểm tra TCP probe cục bộ |
| `10-blackbox-probe-logs.png` | Log hoạt động của Blackbox Exporter |

### 6.2. Minh chứng từ SCRUM-71 – Tích hợp Blackbox Exporter với Prometheus

Thư mục:

| SCRUM-71 – Tích hợp Blackbox Exporter với Prometheus | [Xem tài liệu SCRUM-71](n3-3a-scrum-71-blackbox-prometheus.md) |

| Tên file | Nội dung được kế thừa |
|---|---|
| `01-vm1-connectivity-checks.png` | Kiểm tra kết nối từ VM1 |
| `02-vm3-mysql-bind-address.png` | Cấu hình MySQL trên VM3 |
| `03-blackbox-exporter-service.png` | Trạng thái Blackbox Exporter |
| `04-blackbox-exporter-modules.png` | Các module Blackbox Exporter |
| `05-prometheus-blackbox-config.png` | Cấu hình job Blackbox trong Prometheus |
| `06-prometheus-blackbox-config.png` | Cấu hình các job HTTP và TCP |
| `07-promtool-config-validation.png` | Kiểm tra cấu hình bằng promtool |
| `08-prometheus-targets-4-up.png` | Trạng thái 4 targets trên Prometheus |
| `09-prometheus-probe-success.png` | Kết quả probe success của 4 targets |
| `10-vm3-ufw-mysql-restriction.png` | Giới hạn truy cập MySQL bằng firewall |
| `11-prometheus-mysql-up.png` | Metric `mysql_up` |
| `12-vm3-mysql-listening-ports.png` | Kiểm tra cổng MySQL trên VM3 |

## 7. Minh chứng kiểm thử bổ sung SCRUM-72

Các ảnh chụp màn hình được lưu tại:

`monitoring/evidence/2026-12-11/blackbox-probe-validation-vm1/`

| STT | Tên file | Nội dung |
|---:|---|---|
| 01 | `01-prometheus-probe-success.png` | Kết quả `probe_success` của cả 4 targets |
| 02 | `02-prometheus-http-status.png` | HTTP status code của VM2 |
| 03 | `03-prometheus-http-duration.png` | Các phase thời gian xử lý HTTP |
| 04 | `04-prometheus-icmp-metrics.png` | Các metric ICMP của VM2 và VM3 |
| 05 | `05-prometheus-probe-duration.png` | Thời gian thực hiện các phép probe |
| 06 | `06-prometheus-tcp-probe-metrics.png` | Chi tiết metrics TCP đến MySQL VM3 |

Các ảnh được chụp trực tiếp trên giao diện Prometheus Graph ở chế độ Table, thể hiện câu truy vấn PromQL và kết quả trả về.

## 8. Các đường dẫn cấu hình liên quan

| Thành phần | Đường dẫn |
|---|---|
| Blackbox Exporter binary trên VM1 | `/usr/bin/prometheus-blackbox-exporter` |
| Blackbox Exporter config trên VM1 | `/etc/prometheus/blackbox.yml` |
| Prometheus config trên VM1 | `/etc/prometheus/prometheus.yml` |
| Blackbox config trong repository | `monitoring/blackbox/blackbox.yml` |
| Prometheus config trong repository | `monitoring/prometheus/prometheus.yml` |
| Minh chứng SCRUM-70 | `monitoring/evidence/2026-12-07/blackbox-exporter-vm1/` |
| Minh chứng SCRUM-71 | `monitoring/evidence/2026-12-08/blackbox-prometheus-integration-vm1/` |
| Minh chứng SCRUM-72 | `monitoring/evidence/2026-12-11/blackbox-probe-validation-vm1/` |

## 9. Kết luận

Đã hoàn thành kiểm thử các phép giám sát HTTP, ICMP và TCP của Blackbox Exporter được tích hợp với Prometheus trên VM1.

Kết quả kiểm tra ghi nhận:

- HTTP probe đến Nginx VM2 thành công với HTTP status code `200`.
- ICMP probe đến VM2 và VM3 thành công, thu thập được các metric RTT và hop limit.
- TCP probe đến MySQL VM3 tại cổng 3306 thành công.
- Cả 4 targets đều có `probe_success = 1`.
- Prometheus scrape được Blackbox Exporter với `up = 1`.

Các minh chứng cài đặt và tích hợp từ SCRUM-70, SCRUM-71 được kế thừa thông qua đường dẫn trong repository. Sáu ảnh kiểm thử bổ sung của SCRUM-72 được lưu riêng trong thư mục ngày 11/12/2026.

Công việc SCRUM-72 hoàn thiện phần kiểm thử và minh chứng cho hệ thống giám sát Blackbox Exporter trong dự án HKDN Monitoring.