# SCRUM-30 – Cấu hình Prometheus giám sát VM2 Webserver

## 1. Mục tiêu

Cấu hình Prometheus trên VM1 Monitoring Server để thu thập và giám sát các metrics từ Node Exporter đang chạy trên VM2 Webserver.

Các mục tiêu chính:

- Kết nối Prometheus trên VM1 đến Node Exporter trên VM2 thông qua Tailscale.
- Cấu hình Prometheus scrape metrics từ VM2.
- Kiểm tra tính hợp lệ của cấu hình Prometheus.
- Kiểm tra trạng thái dịch vụ Prometheus và trạng thái target VM2.
- Sử dụng PromQL để xác nhận Prometheus thu thập dữ liệu thành công.

## 2. Môi trường triển khai sau migration

| Thành phần | Thông tin |
|---|---|
| Monitoring Server | VM1 – `vm1-monitoring` |
| Hệ điều hành | Ubuntu |
| Tailscale IP của VM1 | `100.88.182.70` |
| Prometheus | `2.53.5+ds1` |
| Webserver được giám sát | VM2 – `vm2-webserver` |
| Tailscale IP của VM2 | `100.96.202.53` |
| Node Exporter port | `9100` |
| Metrics endpoint | `http://100.96.202.53:9100/metrics` |
| Prometheus job name | `vm2-node` |

Prometheus được triển khai tập trung trên VM1. VM2 cung cấp dữ liệu giám sát thông qua Node Exporter. Hai máy chủ kết nối với nhau qua mạng Tailscale.

## 3. Kiểm tra kết nối đến Node Exporter trên VM2

Node Exporter cung cấp các metrics về tài nguyên hệ thống của VM2, bao gồm CPU, RAM, ổ đĩa và hoạt động mạng.

Endpoint kiểm tra:

```bash
curl http://100.96.202.53:9100/metrics
```

Nếu kết nối thành công, endpoint trả về dữ liệu metrics ở định dạng Prometheus.

## 4. Cấu hình Prometheus scrape VM2

File cấu hình:

```bash
/etc/prometheus/prometheus.yml
```

Prometheus được cấu hình thêm job `vm2-node` để thu thập metrics từ Node Exporter trên VM2.

Cấu hình target:

```yaml
- job_name: 'vm2-node'
  static_configs:
    - targets: ['100.96.202.53:9100']
```

Sau khi cập nhật cấu hình, kiểm tra tính hợp lệ:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Kết quả mong đợi:

```text
SUCCESS
```

Lệnh này giúp phát hiện lỗi cú pháp hoặc lỗi cấu trúc trong file cấu hình trước khi khởi động lại dịch vụ.

## 5. Kiểm tra dịch vụ Prometheus

Khởi động lại Prometheus sau khi cập nhật cấu hình:

```bash
sudo systemctl restart prometheus
```

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status prometheus
```

Trạng thái mong đợi:

```text
Active: active (running)
```

Nếu dịch vụ hoạt động bình thường, Prometheus có thể tiếp tục thực hiện chu kỳ scrape theo cấu hình.

## 6. Kiểm tra target VM2 trên Prometheus

Truy cập giao diện Prometheus:

```text
http://100.88.182.70:9090/targets
```

Tìm job:

```text
vm2-node
```

Các thông tin cần kiểm tra:

- Endpoint: `100.96.202.53:9100`.
- Job: `vm2-node`.
- Health: `UP`.
- Last Scrape: thời điểm Prometheus lấy metrics gần nhất.
- Scrape Duration: thời gian hoàn thành một lần scrape.

Khi target có trạng thái `UP`, Prometheus đã scrape endpoint thành công tại lần kiểm tra gần nhất.

## 7. Kiểm tra dữ liệu bằng PromQL

Truy cập giao diện Prometheus tại:

```text
http://100.88.182.70:9090
```

Thực hiện truy vấn:

```promql
up{job="vm2-node"}
```

Ý nghĩa kết quả:

| Giá trị | Ý nghĩa |
|---|---|
| `1` | Prometheus scrape target thành công |
| `0` | Prometheus không scrape target thành công |

Lưu ý: `up = 0` thể hiện lần scrape thất bại, không đủ để kết luận chắc chắn máy chủ VM2 đã tắt. Cần kiểm tra thêm kết nối mạng, Node Exporter và dịch vụ liên quan.

## 8. Kiểm tra lại sau migration ngày 03/12/2026

Sau khi chuyển cấu hình giám sát sang VM1, thực hiện kiểm tra lại các thành phần liên quan:

- Kiểm tra trạng thái dịch vụ Prometheus trên VM1.
- Kiểm tra danh sách targets trên giao diện Prometheus.
- Kiểm tra target VM2 bằng job `vm2-node`.
- Kiểm tra trạng thái đồng bộ thời gian của VM1 bằng `chrony`.
- Kiểm tra thời gian hệ thống bằng `timedatectl`.

Các lệnh kiểm tra thời gian:

```bash
chronyc tracking
timedatectl status
```

Hai lệnh này được sử dụng để kiểm tra trạng thái đồng bộ thời gian và cấu hình thời gian hệ thống. Việc lưu lại kết quả giúp theo dõi vấn đề lệch thời gian sau khi máy chủ khởi động lại.

## 9. Minh chứng

Các ảnh minh chứng được lưu trong thư mục `monitoring/evidence/`, phân loại theo ngày thực hiện và nội dung kiểm tra.

### 9.1. Kiểm tra Node Exporter và cấu hình Prometheus

Thư mục: `monitoring/evidence/2026-11-23/prometheus-scrape-vm2/`

| Minh chứng | Nội dung |
|---|---|
| [01-node-exporter-http.png](../../monitoring/evidence/2026-11-23/prometheus-scrape-vm2/01-node-exporter-http.png) | Kiểm tra endpoint Node Exporter trên VM2 |
| [02-promtool-check.png](../../monitoring/evidence/2026-11-23/prometheus-scrape-vm2/02-promtool-check.png) | Kiểm tra tính hợp lệ của cấu hình Prometheus |
| [03-prometheus-service-status.png](../../monitoring/evidence/2026-11-23/prometheus-scrape-vm2/03-prometheus-service-status.png) | Kiểm tra trạng thái dịch vụ Prometheus |
| [04-prometheus-targets-vm2.png](../../monitoring/evidence/2026-11-23/prometheus-scrape-vm2/04-prometheus-targets-vm2.png) | Kiểm tra trạng thái target VM2 |
| [05-prometheus-query-vm2.png](../../monitoring/evidence/2026-11-23/prometheus-scrape-vm2/05-prometheus-query-vm2.png) | Kiểm tra dữ liệu bằng PromQL |

### 9.2. Cấu hình DNS trên VM1

Thư mục: `monitoring/evidence/2026-11-27/prometheus-scrape-vm2/`

| Minh chứng | Nội dung |
|---|---|
| [06-netplan-dns-config.jpg](../../monitoring/evidence/2026-11-27/prometheus-scrape-vm2/06-netplan-dns-config.jpg) | Cấu hình DNS bằng Netplan trên VM1 |

### 9.3. Kiểm tra lại sau migration ngày 03/12/2026

Thư mục: `monitoring/evidence/2026-12-03/vm1-revalidation/`

| Minh chứng | Nội dung |
|---|---|
| [05-prometheus-all-targets.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/05-prometheus-all-targets.png) | Kiểm tra danh sách Prometheus targets |
| [06-prometheus-all-targets.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/06-prometheus-all-targets.png) | Minh chứng kiểm tra trạng thái targets |
| [07-prometheus-all-targets.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/07-prometheus-all-targets.png) | Minh chứng kiểm tra lại targets |
| [08-chrony-tracking.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/08-chrony-tracking.png) | Kiểm tra trạng thái đồng bộ thời gian bằng Chrony |
| [09-timedatectl-status.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/09-timedatectl-status.png) | Kiểm tra trạng thái thời gian hệ thống |
| [10-prometheus-service-status.png](../../monitoring/evidence/2026-12-03/vm1-revalidation/10-prometheus-service-status.png) | Kiểm tra trạng thái dịch vụ Prometheus sau migration |

## 10. Kết quả thực hiện

Đã thực hiện các nội dung thuộc công việc 3A – SCRUM-30:

- Cấu hình Prometheus trên VM1 để giám sát Node Exporter của VM2.
- Khai báo target VM2 tại địa chỉ `100.96.202.53:9100` với job `vm2-node`.
- Kiểm tra cú pháp cấu hình bằng `promtool`.
- Kiểm tra trạng thái dịch vụ Prometheus.
- Kiểm tra target và dữ liệu giám sát trên giao diện Prometheus.
- Lưu trữ minh chứng kiểm tra sau migration vào thư mục evidence theo ngày.

**Kết luận:** Công việc SCRUM-30 tập trung vào việc cấu hình và xác minh khả năng Prometheus trên VM1 thu thập metrics từ VM2 Webserver. Các kết quả kiểm tra sau migration được lưu lại để phục vụ việc rà soát và nghiệm thu công việc.