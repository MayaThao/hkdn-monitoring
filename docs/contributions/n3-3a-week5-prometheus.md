
# SCRUM-50 – Triển khai và kiểm tra Prometheus trên VM1 Monitoring Server

## 1. Mục tiêu

Triển khai và kiểm tra Prometheus trên VM1 Monitoring Server sau khi chuyển hệ thống giám sát từ máy chủ cá nhân sang máy chủ dùng chung của nhóm.

Các mục tiêu chính:

- Duy trì Prometheus hoạt động trên VM1 Monitoring Server.
- Cấu hình Prometheus thu thập metrics từ VM1, VM2 và VM3 thông qua Node Exporter.
- Cấu hình thu thập metrics từ MySQL thông qua mysqld_exporter trên VM3.
- Kiểm tra trạng thái các targets trên Prometheus.
- Kiểm tra tính hợp lệ của cấu hình và các alert rules.
- Kiểm tra hoạt động của Watchdog và khả năng tích hợp với Alertmanager.
- Lưu trữ cấu hình và ảnh minh chứng phục vụ Jira Issue SCRUM-50.

## 2. Môi trường triển khai

| Thành phần | Thông tin |
|---|---|
| Monitoring Server | VM1 – `vm1-monitoring` |
| Hệ điều hành | Ubuntu |
| Tailscale IP của VM1 | `100.88.182.70` |
| Prometheus | `2.53.5+ds1` |
| Alertmanager | Chạy trên VM1 |
| Webserver được giám sát | VM2 – `vm2-webserver` |
| Tailscale IP của VM2 | `100.96.202.53` |
| Database Server | VM3 – `vm3-database` |
| Tailscale IP của VM3 | `100.75.248.109` |
| Node Exporter port | `9100` |
| mysqld_exporter port | `9104` |
| Prometheus Web UI | `http://100.88.182.70:9090` |

Prometheus được triển khai tập trung trên VM1. Các máy chủ VM1, VM2 và VM3 cung cấp metrics thông qua các exporter tương ứng. Các máy chủ kết nối với nhau thông qua mạng Tailscale.

## 3. Cấu hình Prometheus

File cấu hình trên VM1:

```bash
/etc/prometheus/prometheus.yml
```

File cấu hình được lưu trong repository tại:

```text
monitoring/prometheus/prometheus.yml
```

### 3.1. Cấu hình chung

Các thông số scrape và evaluation được thiết lập như sau:

```yaml
global:
  scrape_interval: 15s
  scrape_timeout: 10s
  evaluation_interval: 15s
```

Prometheus thực hiện thu thập metrics theo chu kỳ 15 giây và đánh giá các alert rules theo chu kỳ tương ứng.

### 3.2. Cấu hình Alertmanager

Prometheus được cấu hình gửi cảnh báo đến Alertmanager đang chạy trên cùng VM1:

```yaml
alerting:
  alertmanagers:
    - static_configs:
        - targets: ['localhost:9093']
```

### 3.3. Cấu hình các targets giám sát

Prometheus sử dụng các job sau để thu thập metrics:

| Job | Target | Thành phần |
|---|---|---|
| `prometheus` | `localhost:9090` | Prometheus |
| `alertmanager` | `localhost:9093` | Alertmanager |
| `node` | `localhost:9100` | Node Exporter trên VM1 |
| `node` | `100.96.202.53:9100` | Node Exporter trên VM2 |
| `node` | `100.75.248.109:9100` | Node Exporter trên VM3 |
| `mysql` | `100.75.248.109:9104` | mysqld_exporter trên VM3 |

Các target được gắn labels để phân biệt máy chủ và môi trường giám sát.

### 3.4. Cấu hình alert rules

Prometheus sử dụng file rules:

```yaml
rule_files:
  - "/etc/prometheus/alert_rules.yml"
```

File này được Prometheus sử dụng để nạp và đánh giá các quy tắc cảnh báo.

## 4. Kiểm tra cấu hình và dịch vụ Prometheus

### 4.1. Kiểm tra trạng thái dịch vụ

Sử dụng lệnh:

```bash
sudo systemctl status prometheus --no-pager
```

**Kết quả thực tế:** Dịch vụ Prometheus trên VM1 hoạt động với trạng thái `active (running)`.

### 4.2. Kiểm tra tính hợp lệ của cấu hình

Sử dụng lệnh:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

**Kết quả kiểm tra:** Cấu hình Prometheus được kiểm tra thành công.

### 4.3. Kiểm tra các alert rules

Sử dụng lệnh:

```bash
sudo promtool check rules /etc/prometheus/alert_rules.yml
```

**Kết quả thực tế:** Kiểm tra thành công 12 alert rules.

## 5. Kiểm tra khả năng thu thập metrics

### 5.1. Kiểm tra danh sách targets

Truy cập giao diện Prometheus:

```text
http://100.88.182.70:9090/targets
```

Kiểm tra trạng thái các targets được cấu hình trên VM1.

**Kết quả thực tế:** Có 6/6 targets ở trạng thái `UP`, bao gồm Prometheus, Alertmanager, Node Exporter trên VM1, VM2, VM3 và mysqld_exporter trên VM3.

### 5.2. Kiểm tra dữ liệu bằng PromQL

Truy vấn tổng quát:

```promql
up
```

Giá trị `1` cho biết target được scrape thành công tại lần kiểm tra gần nhất; giá trị `0` cho biết lần scrape tương ứng thất bại.

**Kết quả thực tế:** Các targets được cấu hình đều trả về trạng thái hoạt động bình thường tại thời điểm kiểm tra.

## 6. Kiểm tra Watchdog và Alertmanager

### 6.1. Kiểm tra trạng thái dịch vụ Alertmanager

Sử dụng lệnh:

```bash
sudo systemctl status alertmanager --no-pager
```

**Kết quả thực tế:** Dịch vụ Alertmanager hoạt động trên VM1.

### 6.2. Kiểm tra tích hợp Prometheus với Alertmanager

Prometheus được cấu hình gửi cảnh báo đến Alertmanager thông qua địa chỉ:

```text
localhost:9093
```

Kiểm tra trạng thái tích hợp và khả năng tiếp nhận cảnh báo của Alertmanager.

### 6.3. Kiểm tra Watchdog

Watchdog là alert rule dùng để xác nhận hệ thống cảnh báo vẫn hoạt động.

**Kết quả thực tế:** Watchdog xuất hiện ở trạng thái firing trên Prometheus.

### 6.4. Kiểm tra API Alertmanager từ VM2

Thực hiện kiểm tra khả năng truy cập API Alertmanager thông qua kết nối Tailscale từ VM2.

**Kết quả thực tế:** API trả về HTTP `200`, xác nhận endpoint có thể truy cập thành công tại thời điểm kiểm tra.

## 7. Minh chứng

Các ảnh minh chứng được lưu trong repository tại thư mục:

```text
monitoring/evidence/2026-12-05/week5-prometheus-vm1/
```

### 7.1. Kiểm tra dịch vụ và targets

| Minh chứng | Nội dung |
|---|---|
| [01-prometheus-service-status.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/01-prometheus-service-status.png) | Trạng thái dịch vụ Prometheus trên VM1 |
| [02-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/02-prometheus-targets-up.png) | Kiểm tra trạng thái targets |
| [03-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/03-prometheus-targets-up.png) | Minh chứng kiểm tra targets |
| [04-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/04-prometheus-targets-up.png) | Minh chứng kiểm tra targets |
| [05-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/05-prometheus-targets-up.png) | Minh chứng kiểm tra targets |
| [06-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/06-prometheus-targets-up.png) | Minh chứng kiểm tra targets |
| [07-prometheus-targets-up.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/07-prometheus-targets-up.png) | Minh chứng kiểm tra targets |

### 7.2. Kiểm tra cấu hình và alert rules

| Minh chứng | Nội dung |
|---|---|
| [08-prometheus-scrape-configuration.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/08-prometheus-scrape-configuration.png) | Cấu hình scrape của Prometheus |
| [09-check-config-alert-rule.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/09-check-config-alert-rule.png) | Kiểm tra cấu hình và alert rules bằng promtool |

### 7.3. Kiểm tra Alertmanager và Watchdog

| Minh chứng | Nội dung |
|---|---|
| [10-alertmanager-service-status.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/10-alertmanager-service-status.png) | Trạng thái dịch vụ Alertmanager |
| [11-alertmanager-integration.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/11-alertmanager-integration.png) | Kiểm tra tích hợp Prometheus và Alertmanager |
| [12-watchdog-alert-firing.jpg](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/12-watchdog-alert-firing.jpg) | Watchdog ở trạng thái firing |
| [13-vm2-alertmanager-api-tailscale.png](../../monitoring/evidence/2026-12-05/week5-prometheus-vm1/13-vm2-alertmanager-api-tailscale.png) | Kiểm tra API Alertmanager qua kết nối Tailscale từ VM2 |

## 8. Kết quả thực hiện

Đã thực hiện các nội dung thuộc công việc N3-3A – SCRUM-50:

- Triển khai và kiểm tra Prometheus trên VM1 Monitoring Server sau migration.
- Cấu hình Prometheus thu thập metrics từ VM1, VM2 và VM3 thông qua Node Exporter.
- Cấu hình thu thập metrics từ mysqld_exporter trên VM3.
- Kiểm tra tính hợp lệ của file cấu hình Prometheus bằng promtool.
- Kiểm tra thành công 12 alert rules.
- Xác nhận 6/6 targets ở trạng thái `UP`.
- Kiểm tra trạng thái Watchdog và tích hợp Alertmanager.
- Kiểm tra khả năng truy cập API Alertmanager qua Tailscale.
- Lưu file cấu hình Prometheus và 13 ảnh minh chứng vào repository.

## 9. Kết luận

Đã hoàn thành các nội dung triển khai và kiểm tra Prometheus thuộc phạm vi công việc N3-3A – SCRUM-50 trên VM1 Monitoring Server.

Prometheus thu thập metrics từ các máy chủ và exporter đã cấu hình. Các targets đều ở trạng thái `UP` tại thời điểm kiểm tra, 12 alert rules được kiểm tra thành công và Watchdog đã xuất hiện ở trạng thái firing.

File cấu hình và ảnh minh chứng được lưu trong repository để phục vụ việc rà soát, nghiệm thu và theo dõi tiến độ công việc.
