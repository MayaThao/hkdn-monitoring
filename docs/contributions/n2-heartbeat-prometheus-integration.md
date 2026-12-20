# Báo cáo tích hợp và kiểm thử Heartbeat trên VM1

## 1. Thông tin nhiệm vụ

| Nội dung | Thông tin |
|---|---|
| Dự án | N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu |
| Nhóm thực hiện | Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm |
| Người thực hiện | Chung Tiểu Phi |
| Mã Jira | SCRUM-102 |
| Nhiệm vụ | Task 2 – Tích hợp và kiểm thử Heartbeat trên VM1 |
| Tuần thực hiện | Tuần 7 |
| Ngày báo cáo | 17/12/2026 |
| Nhánh thực hiện | `feat/n2-SCRUM-102-heartbeat-prometheus-integration` |
| Trạng thái | Hoàn thành kiểm thử, chờ review và triển khai chính thức |

## 2. Mục tiêu

Tích hợp cơ chế giám sát Heartbeat vào hệ thống Prometheus trên VM1 theo đặc tả RD-2, đảm bảo hệ thống có khả năng phát hiện khi bộ Heartbeat trên VM2 ngừng cập nhật dữ liệu.

Các mục tiêu cụ thể:

- Xây dựng Alert Rule `HeartbeatStale`.
- Chuẩn hóa labels và annotations theo quy định dự án.
- Kiểm tra tính hợp lệ của cấu hình bằng promtool.
- Thu thập metrics Heartbeat từ VM2 thông qua Node Exporter.
- Kiểm chứng quá trình chuyển đổi trạng thái Inactive, Pending, Firing và Recovery.
- Kiểm chứng thông báo sự cố và khôi phục qua Telegram.
- Phối hợp kiểm thử các trạng thái OK, STALE và UNREACHABLE.
- Đảm bảo không gây ảnh hưởng kéo dài đến các chức năng giám sát hiện có.

## 3. Phạm vi thực hiện

### 3.1. Trong phạm vi

- Cấu hình Alert Rule HeartbeatStale trên VM1.
- Xây dựng bộ kiểm thử tự động bằng promtool.
- Kiểm tra khả năng thu thập metrics từ VM2.
- Triển khai thử nghiệm Alert Rule trên VM1.
- Kiểm thử kịch bản HB-5 theo đặc tả RD-2.
- Kiểm tra định tuyến thông báo qua Alertmanager.
- Phối hợp với thành viên phụ trách VM2 kiểm thử tích hợp Heartbeat.
- Kiểm tra hồi quy và khôi phục cấu hình sau thử nghiệm.
- Thu thập ảnh minh chứng.

### 3.2. Ngoài phạm vi

- Thay đổi kiến trúc dịch vụ tương quan cảnh báo RD-3.
- Thay đổi cấu hình Telegram Bot hiện có.
- Xây dựng lại Dashboard Grafana.
- Thực hiện toàn bộ nghiệm thu HB-1 đến HB-6 của Nhóm 4.
- Triển khai chính thức trước khi Pull Request được phê duyệt.

## 4. Tài liệu tham chiếu

| Tài liệu | Nội dung tham chiếu |
|---|---|
| [SCRUM-102](https://hkdn-monitoring.atlassian.net/browse/SCRUM-102) | Yêu cầu nhiệm vụ |
| [SCRUM-101](https://hkdn-monitoring.atlassian.net/browse/SCRUM-101) | Xây dựng logic Heartbeat |
| [Đặc tả RD-2 và RD-3](../design/rd2-rd3-specification.md) | Kiến trúc, metrics, Alert Rule và kịch bản kiểm thử |
| [PR #67](https://github.com/MayaThao/hkdn-monitoring/pull/67) | Mã nguồn logic Heartbeat |
| `monitoring/prometheus/prometheus.yml` | Cấu hình thu thập metrics |
| `monitoring/prometheus/alert_rules.yml` | Cấu hình Alert Rules |
| `monitoring/alertmanager/alertmanager.yml` | Cấu hình định tuyến cảnh báo |

Tại thời điểm kiểm tra tài liệu, đặc tả RD-2 trên nhánh main là phiên bản 0.2.

Các nội dung liên quan trực tiếp đến nhiệm vụ gồm mục 3.3, 3.4, 3.5, 3.7 và 4.9 của đặc tả.

## 5. Môi trường triển khai

### 5.1. Hạ tầng máy chủ

| Máy chủ | Địa chỉ Tailscale | Vai trò |
|---|---|---|
| VM1 – Monitoring Server | `100.88.182.70` | Prometheus, Alertmanager, Grafana |
| VM2 – Web Server | `100.96.202.53` | Heartbeat Runner, Node Exporter, Nginx |
| VM3 – Database Server | `100.75.248.109` | MySQL, Node Exporter, MySQL Exporter |

### 5.2. Các dịch vụ liên quan

| Dịch vụ | Máy chủ | Cổng |
|---|---|---:|
| Prometheus | VM1 | 9090 |
| Alertmanager | VM1 | 9093 |
| Grafana | VM1 | 3000 |
| Blackbox Exporter | VM1 | 9115 |
| Node Exporter | VM2 | 9100 |
| Heartbeat Runner | VM2 | Không yêu cầu cổng lắng nghe riêng |

### 5.3. Các đường dẫn sử dụng

| Đường dẫn | Mục đích |
|---|---|
| `monitoring/prometheus/alert_rules.yml` | Mã nguồn Alert Rule |
| `tests/prometheus/heartbeat_stale_test.yml` | Bộ kiểm thử promtool |
| `/etc/prometheus/alert_rules.yml` | Alert Rules trên VM1 |
| `/var/lib/heartbeat/metrics/heartbeat.prom` | Metrics Heartbeat trên VM2 |
| `/var/backups/scrum-102/alert_rules.yml.before-test` | Bản sao lưu trước thử nghiệm |
| `infra/evidence/17-12-2026/` | Thư mục ảnh minh chứng |

## 6. Kiến trúc tích hợp Heartbeat

### 6.1. Nguyên lý hoạt động

Bộ Heartbeat chạy trên VM2 và định kỳ kiểm tra trạng thái Watchdog thông qua API của Alertmanager trên VM1.

Sau mỗi chu kỳ, Heartbeat cập nhật metrics vào file textfile trên VM2. Node Exporter đọc file này và cung cấp dữ liệu cho Prometheus trên VM1.

Prometheus sử dụng thời điểm cập nhật cuối cùng để phát hiện bộ Heartbeat ngừng hoạt động.

```mermaid
flowchart TD
    subgraph VM1["VM1 - Monitoring Server"]
        P["Prometheus"]
        A["Alertmanager"]
        R["HeartbeatStale Rule"]
        P --> A
        P --> R
        R --> A
    end

    subgraph VM2["VM2 - Web Server"]
        H["Heartbeat Runner"]
        M["heartbeat.prom"]
        N["Node Exporter"]
        H --> M
        M --> N
    end

    H -->|"Watchdog API"| A
    P -->|"Scrape metrics"| N
    H -->|"Telegram Bot API"| T["Telegram"]
    A -->|"HeartbeatStale"| T
```

### 6.2. Phân biệt hai cơ chế cảnh báo

| Cơ chế | Thành phần phát hiện | Đối tượng được giám sát |
|---|---|---|
| Heartbeat Incident | Heartbeat trên VM2 | Hoạt động của hệ thống giám sát VM1 |
| HeartbeatStale | Prometheus trên VM1 | Hoạt động của bộ Heartbeat trên VM2 |

Heartbeat trên VM2 gửi thông báo trực tiếp qua Telegram Bot API khi phát hiện sự cố của VM1.

Alert Rule HeartbeatStale trên VM1 gửi thông báo thông qua Alertmanager khi phát hiện timestamp của bộ Heartbeat không được cập nhật.

Hai cơ chế bổ sung cho nhau và không sử dụng `heartbeat_status` làm điều kiện cảnh báo Prometheus nhằm hạn chế thông báo trùng lặp.

### 6.3. Các metrics Heartbeat

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| `heartbeat_last_check_timestamp_seconds` | Gauge | Thời điểm kiểm tra gần nhất |
| `heartbeat_status` | Gauge | 1 = OK, 0 = lỗi |
| `heartbeat_alerting_enabled` | Gauge | 1 = bật cảnh báo, 0 = tắt cảnh báo |

Hai metrics đầu tiên được yêu cầu trong đặc tả RD-2. Metric thứ ba được bổ sung trong quá trình phát triển logic Heartbeat để phản ánh trạng thái cho phép gửi cảnh báo.

## 7. Xây dựng Alert Rule HeartbeatStale

### 7.1. Nội dung Alert Rule

Bổ sung nhóm rule `heartbeat-alerts` vào file `monitoring/prometheus/alert_rules.yml`.

```yaml
  # ==========================================
  # RD-2: Heartbeat Stale
  # Timestamp older than 90 seconds for 1 minute
  # ==========================================
  - name: heartbeat-alerts
    rules:
      - alert: HeartbeatStale
        expr: time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90
        for: 1m
        labels:
          severity: warning
          role: monitoring
          host: vm-web
          site: site-01
          rack: rack-02
        annotations:
          summary: "Heartbeat stale on {{ $labels.host }}"
          description: "Heartbeat on {{ $labels.host }} has not updated its timestamp for more than 90 seconds."
```

### 7.2. Giải thích điều kiện cảnh báo

Biểu thức:

```promql
time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90
```

Trong đó:

- `time()` trả về thời gian đánh giá hiện tại theo Unix timestamp.
- `heartbeat_last_check_timestamp_seconds` là thời điểm Heartbeat cập nhật gần nhất.
- max without (environment) loại bỏ environment khỏi kết quả biểu thức và chọn timestamp mới nhất giữa các series chỉ khác nhãn environment. Hiệu của hai giá trị biểu thị tuổi dữ liệu Heartbeat.
- Khi tuổi dữ liệu vượt quá 90 giây, điều kiện cảnh báo được thỏa mãn.
- Nếu điều kiện tiếp tục đúng trong 1 phút, cảnh báo chuyển sang Firing.

Ngưỡng 90 giây tương ứng với ba chu kỳ Heartbeat, mỗi chu kỳ 30 giây.

Thời gian phát hiện dự kiến lớn hơn 150 giây tính từ lần cập nhật cuối cùng và phụ thuộc vào chu kỳ đánh giá của Prometheus.

Ngưỡng này khác với ngưỡng 150 giây dùng để kiểm tra độ mới của Watchdog trong logic Heartbeat trên VM2.

### 7.3. Chuẩn hóa labels

| Label | Giá trị |
|---|---|
| `alertname` | HeartbeatStale |
| `severity` | warning |
| `role` | monitoring |
| `host` | vm-web |
| `site` | site-01 |
| `rack` | rack-02 |
| `environment` | Không gắn vào alert |
| `job` | node |

Labels host, site và rack được khai báo trong rule theo VM2. Labels job và instance được kế thừa từ metric. Metric gốc vẫn giữ environment=Server.

Label `role` được ghi đè thành `monitoring` vì đây là cảnh báo liên quan đến chính hệ thống giám sát.

Không bổ sung scenario và environment theo quy ước cảnh báo tự giám sát tại mục 8.1 Alert Scenarios v0.3 (PR #80).

### 7.4. Định tuyến cảnh báo

HeartbeatStale được định tuyến đến Telegram thông qua Alertmanager.

Theo đặc tả RD-2 và RD-3, cảnh báo có `role="monitoring"` không phụ thuộc vào dịch vụ tương quan cảnh báo.

Trong phạm vi thử nghiệm, cấu hình Alertmanager hiện có được giữ nguyên.

## 8. Kiểm thử Alert Rule bằng promtool

### 8.1. Kiểm tra cú pháp

Sử dụng promtool để kiểm tra file Alert Rules trước khi triển khai.

```bash
promtool check rules monitoring/prometheus/alert_rules.yml
```

Kết quả: cấu hình Alert Rules hợp lệ.

### 8.2. Xây dựng bộ kiểm thử

File kiểm thử:

```text
tests/prometheus/heartbeat_stale_test.yml
```

Bộ kiểm thử sử dụng dữ liệu metrics giả lập với chu kỳ đánh giá 15 giây.

Các trường hợp được kiểm tra:

| STT | Trường hợp | Kết quả |
|---:|---|---|
| 1 | Heartbeat cập nhật bình thường | PASS |
| 2 | Timestamp đạt 90 giây | PASS |
| 3 | Timestamp cũ nhưng chưa đủ thời gian duy trì | PASS |
| 4 | Timestamp cũ và đủ thời gian Firing | PASS |
| 5 | Cảnh báo trước khi Heartbeat khôi phục | PASS |
| 6 | Heartbeat cập nhật trở lại | PASS |
| 7 | Metric timestamp không tồn tại | PASS |

Trường hợp metric không tồn tại được kiểm thử nhằm xác nhận hành vi hiện tại của biểu thức PromQL. Rule không phát cảnh báo nếu chuỗi thời gian hoàn toàn không tồn tại.

### 8.3. Thực hiện kiểm thử

```bash
promtool test rules tests/prometheus/heartbeat_stale_test.yml
```

Kết quả ghi nhận trong quá trình kiểm thử: **7/7 PASS**.

Bộ kiểm thử cũng xác nhận labels và annotations của cảnh báo phù hợp với cấu hình mong đợi.

## 9. Kiểm tra kết nối và thu thập metrics

### 9.1. Kiểm tra kết nối VM1 đến VM2

Thực hiện trên VM1:

```bash
ping -c 4 100.96.202.53
nc -zv 100.96.202.53 9100
```

Kết quả:

- VM1 kết nối được đến VM2 qua Tailscale.
- Ping thành công 4/4 gói tin.
- Cổng Node Exporter 9100 có thể truy cập.

### 9.2. Kiểm tra metrics tại Node Exporter

```bash
curl -s http://100.96.202.53:9100/metrics | grep '^heartbeat_'
```

Node Exporter cung cấp đầy đủ các metrics Heartbeat.

### 9.3. Kiểm tra trên Prometheus

Các truy vấn sử dụng:

```promql
heartbeat_last_check_timestamp_seconds
```

```promql
heartbeat_status
```

```promql
heartbeat_alerting_enabled
```

```promql
time() - heartbeat_last_check_timestamp_seconds
```

Kết quả:

- Prometheus thu thập được metrics từ VM2.
- Metric timestamp được cập nhật định kỳ.
- `heartbeat_status = 1` khi Heartbeat hoạt động bình thường.
- Tuổi dữ liệu Heartbeat nằm dưới ngưỡng cảnh báo trong các lần kiểm tra bình thường.

Không cần tạo scrape job riêng cho Heartbeat vì metrics đã được cung cấp thông qua Node Exporter của VM2.

## 10. Backup và triển khai thử nghiệm trên VM1

### 10.1. Kiểm tra trạng thái ban đầu

Trước khi triển khai thử nghiệm, kiểm tra các dịch vụ giám sát, dung lượng ổ đĩa, cấu hình Prometheus và trạng thái Alertmanager.

Kết quả ghi nhận:

- Các dịch vụ giám sát liên quan hoạt động bình thường.
- Ổ đĩa VM1 có dung lượng khoảng 33 GB, sử dụng khoảng 31%.
- Cấu hình Prometheus hợp lệ.
- Có 11/11 scrape targets hoạt động.
- Tổng số rules đang được nạp là 21, bao gồm các file rules bổ sung phục vụ thử nghiệm.

### 10.2. Sao lưu Alert Rules

```bash
sudo mkdir -p /var/backups/scrum-102

sudo cp -a --no-clobber \
  /etc/prometheus/alert_rules.yml \
  /var/backups/scrum-102/alert_rules.yml.before-test
```

Kiểm tra SHA256:

```bash
sha256sum /etc/prometheus/alert_rules.yml
sha256sum /var/backups/scrum-102/alert_rules.yml.before-test
```

Giá trị SHA256 trước thử nghiệm:

```text
2746c0c8986a10c34ae72457b885eea1bf6f87736ec3415c753bda46691975c5
```

Bản sao lưu và file cấu hình đang sử dụng có nội dung giống nhau.

### 10.3. Kiểm tra cấu hình thử nghiệm

Alert Rule HeartbeatStale được bổ sung vào bản cấu hình thử nghiệm, không loại bỏ các rules hiện có.

Số lượng rules:

| Nội dung | Trước thử nghiệm | Trong thử nghiệm |
|---|---:|---:|
| Rules trong `alert_rules.yml` | 16 | 17 |
| Tổng rules trong cấu hình VM1 | 21 | 22 |

Cấu hình được kiểm tra bằng promtool trước khi áp dụng.

### 10.4. Triển khai thử nghiệm

Quá trình triển khai thử nghiệm được thực hiện trong phạm vi cho phép của trưởng nhóm.

Sau khi áp dụng file Alert Rules đã kiểm tra:

```bash
sudo systemctl reload prometheus
```

Kiểm tra trạng thái:

```bash
systemctl is-active prometheus
```

```promql
prometheus_config_last_reload_successful
```

Kết quả:

- Prometheus vẫn ở trạng thái active.
- Reload thành công.
- Metric `prometheus_config_last_reload_successful = 1`.
- Tiến trình Prometheus không bị thay thế trong quá trình reload.
- Alert Rule HeartbeatStale được nạp thành công.
- 22/22 rules có trạng thái healthy.
- 11/11 scrape targets tiếp tục hoạt động.

Đây là triển khai thử nghiệm có rollback, không phải triển khai chính thức.

## 11. Kiểm thử kịch bản HB-5

### 11.1. Mục tiêu

Kiểm chứng khả năng phát hiện bộ Heartbeat trên VM2 ngừng cập nhật metrics trong khi VM1 và Node Exporter vẫn hoạt động.

### 11.2. Trạng thái bình thường

Trước khi tạo sự cố:

- Heartbeat Runner hoạt động.
- Node Exporter hoạt động.
- Timestamp được cập nhật định kỳ.
- `heartbeat_status = 1`.
- HeartbeatStale ở trạng thái Inactive.

### 11.3. Tạo sự cố có kiểm soát

Phối hợp với thành viên phụ trách VM2 để dừng Heartbeat Runner:

```bash
sudo systemctl stop heartbeat-runner.service
```

Kiểm tra:

```bash
systemctl is-active heartbeat-runner.service
systemctl is-active prometheus-node-exporter
cat /var/lib/heartbeat/metrics/heartbeat.prom
```

Kết quả:

- Heartbeat Runner ngừng hoạt động.
- Node Exporter vẫn hoạt động.
- File metrics được giữ nguyên.
- Timestamp không tiếp tục cập nhật.

Điều này tạo điều kiện kiểm thử chính xác Alert Rule HeartbeatStale mà không cần dừng toàn bộ VM2.

### 11.4. Trạng thái Pending

Khi tuổi dữ liệu vượt quá 90 giây, cảnh báo chuyển sang Pending.

Trong lần kiểm thử, ghi nhận giá trị tuổi dữ liệu khoảng 115,26 giây và cảnh báo đang ở trạng thái Pending.

Kết quả phù hợp với điều kiện biểu thức và thời gian duy trì `for: 1m`.

### 11.5. Trạng thái Firing

Khi điều kiện tiếp tục đúng đủ thời gian quy định, HeartbeatStale chuyển sang Firing.

Sử dụng truy vấn lịch sử:

```promql
max_over_time(
  ALERTS{
    alertname="HeartbeatStale",
    alertstate="firing"
  }[30m]
)
```

Kết quả trả về giá trị 1, xác nhận cảnh báo đã ở trạng thái Firing trong khoảng thời gian kiểm thử.

Ảnh minh chứng số 20 là kết quả truy vấn lịch sử Firing, không phải ảnh chụp trực tiếp trạng thái Firing tại thời điểm phát sinh.

### 11.6. Khôi phục Heartbeat Runner

```bash
sudo systemctl start heartbeat-runner.service
```

Kiểm tra lại:

```bash
systemctl is-active heartbeat-runner.service
```

Sau khi Heartbeat Runner hoạt động trở lại:

- Timestamp tiếp tục cập nhật.
- Tuổi dữ liệu giảm xuống dưới ngưỡng cảnh báo.
- HeartbeatStale trở về Inactive.
- Alertmanager gửi thông báo Resolved.

### 11.7. Kết quả kiểm thử HB-5

| Trạng thái | Kết quả |
|---|---|
| Inactive trước sự cố | PASS |
| Pending | PASS |
| Firing | PASS |
| Telegram Firing | PASS |
| Khởi động lại Heartbeat Runner | PASS |
| Recovery và Inactive | PASS |
| Telegram Resolved | PASS |

Kịch bản HB-5 đạt yêu cầu trong phạm vi thử nghiệm tích hợp.

## 12. Kiểm thử thông báo Telegram

### 12.1. Thông báo Firing

Khi Alert Rule HeartbeatStale chuyển sang Firing, Alertmanager gửi thông báo đến nhóm Telegram hiện có của dự án.

Thông báo được ghi nhận khoảng 21:45 trong phiên thử nghiệm ngày 16/12/2026.

Kết quả xác nhận Alertmanager có thể gửi cảnh báo HeartbeatStale đến Telegram.

### 12.2. Thông báo Resolved

Sau khi Heartbeat Runner được khởi động lại và timestamp tiếp tục cập nhật, Alertmanager gửi thông báo Resolved.

Thông báo được ghi nhận khoảng 21:52 trong cùng phiên thử nghiệm.

### 12.3. Phân biệt nguồn thông báo

Thông báo HeartbeatStale được gửi bởi Alertmanager trên VM1.

Thông báo INCIDENT và RECOVERY của chương trình Heartbeat trên VM2 sử dụng cơ chế Telegram trực tiếp, với tiền tố `[HEARTBEAT]` để phân biệt nguồn gửi.

Trong nhiệm vụ này, thông báo Firing và Resolved của Alertmanager được kiểm chứng bằng Telegram thật. Logic gửi INCIDENT và RECOVERY của bản Heartbeat mới được kiểm thử bổ sung bằng môi trường giả lập.

## 13. Kiểm tra hồi quy và rollback

### 13.1. Kiểm tra sau thử nghiệm

Sau khi hoàn thành kịch bản HB-5:

- Heartbeat Runner hoạt động trở lại.
- Node Exporter tiếp tục cung cấp metrics.
- HeartbeatStale trở về Inactive.
- 22/22 rules có trạng thái healthy.
- 11/11 scrape targets hoạt động.

Không ghi nhận lỗi hồi quy tại các hạng mục được kiểm tra.

### 13.2. Khôi phục cấu hình ban đầu

Thực hiện rollback Alert Rules trên VM1:

```bash
sudo cp -a \
  /var/backups/scrum-102/alert_rules.yml.before-test \
  /etc/prometheus/alert_rules.yml
```

Kiểm tra cấu hình:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Reload Prometheus:

```bash
sudo systemctl reload prometheus
```

### 13.3. Xác minh tính toàn vẹn

```bash
sha256sum /etc/prometheus/alert_rules.yml
sha256sum /var/backups/scrum-102/alert_rules.yml.before-test
```

Giá trị SHA256 sau rollback:

```text
2746c0c8986a10c34ae72457b885eea1bf6f87736ec3415c753bda46691975c5
```

Giá trị SHA256 trước và sau thử nghiệm giống nhau.

Kết quả xác nhận file Alert Rules đã được khôi phục về nội dung ban đầu.

### 13.4. Trạng thái sau rollback

| Hạng mục | Kết quả |
|---|---|
| Prometheus | active |
| Reload cấu hình | Thành công |
| Rules trong `alert_rules.yml` | 16 |
| Tổng rules healthy | 21/21 |
| Scrape targets UP | 11/11 |
| HeartbeatStale | Không còn được nạp |
| Watchdog | Tiếp tục hoạt động |
| SHA256 | Khớp bản sao lưu |

Quá trình rollback hoàn thành thành công.

### 13.5. Thời gian thử nghiệm

| Hoạt động | Thời gian ngày 16/12/2026 |
|---|---|
| Reload cấu hình thử nghiệm | 21:19:29 |
| Dừng Heartbeat lần 1 | 21:39:51 |
| Khởi động lại lần 1 | 21:41:04 |
| Dừng Heartbeat lần 2 | 21:42:46 |
| Khởi động lại lần 2 | 21:51:48 |
| Xác nhận rollback cuối cùng | 22:09:25 |

Khoảng thời gian từ lúc reload cấu hình thử nghiệm đến lúc xác nhận rollback là 49 phút 56 giây.

Đây là thời gian của phiên thử nghiệm cấu hình, không phải thời gian gián đoạn Prometheus.

Lần dừng Heartbeat thứ hai kéo dài 9 phút 02 giây, vượt khoảng thời gian dự kiến ban đầu khoảng 5 phút. Dịch vụ đã được khởi động lại và xác nhận hoạt động bình thường sau thử nghiệm.

## 14. Phối hợp kiểm thử tích hợp Heartbeat trên VM2

### 14.1. Phân công phối hợp

| Thành viên | Nội dung |
|---|---|
| Chung Tiểu Phi | Logic Heartbeat, Alert Rule, Prometheus và kiểm thử tích hợp |
| Sương | Telegram Sender, Metrics Writer, Heartbeat Runner và môi trường VM2 |

Hai thành viên phối hợp kiểm tra khả năng tích hợp giữa logic Heartbeat, ghi metrics, gửi thông báo và vận hành dịch vụ.

### 14.2. Kiểm thử tích hợp ban đầu

Thực hiện kiểm thử các thành phần Heartbeat trong môi trường thử nghiệm VM2.

| Nhóm kiểm thử | Kết quả |
|---|---|
| Kiểm thử tích hợp | 8/8 PASS |
| Kiểm thử Heartbeat Runner | 3/3 PASS |
| Tổng cộng | 11/11 PASS |

Các trường hợp lỗi giả lập được sử dụng để kiểm tra khả năng xử lý lỗi của chương trình.

### 14.3. Kiểm thử phân loại trạng thái HTTP API

Sử dụng HTTP Server giả lập trên localhost để kiểm tra các phản hồi API mà không làm gián đoạn VM1.

| Trường hợp | Kết quả mong đợi | Kết quả |
|---|---|---|
| Watchdog active và còn mới | OK | PASS |
| Watchdog quá thời gian cho phép | STALE | PASS |
| Không tìm thấy Watchdog | STALE | PASS |
| API trả HTTP 503 | UNREACHABLE | PASS |
| API hoạt động trở lại | OK | PASS |

Tổng kết: **5/5 PASS**.

### 14.4. Đồng bộ phiên bản Heartbeat mới

Thành viên phụ trách VM2 đồng bộ mã nguồn logic Heartbeat tại commit:

```text
99d066d1da21d1afce0832e6fd09fdec7c7889fe
```

Mã nguồn được tích hợp với Telegram Sender, Metrics Writer và Heartbeat Runner trong thư mục thử nghiệm riêng:

```text
/home/suong/heartbeat-official-99d066d-fX81Ch
```

Kiểm tra nhật ký regression test trên Ubuntu VM2 ghi nhận:

```text
Ran 149 tests in 0.154s

OK
```

Không ghi nhận ResourceWarning trong kết quả nhật ký đã kiểm tra.

Kết quả 149/149 PASS trên Windows được thành viên phụ trách VM2 báo cáo. Kết quả trên Ubuntu được đối chiếu qua nhật ký kiểm thử.

Bản tích hợp mới chưa được triển khai đè lên dịch vụ Heartbeat Runner đang hoạt động.

### 14.5. Kiểm thử Incident và Recovery

Thực hiện kiểm thử bổ sung với bản Heartbeat mới trong môi trường cô lập.

Sử dụng HTTP Server giả lập, Telegram Sender giả lập và thư mục override tạm thời.

Hai kịch bản:

- Heartbeat chuyển từ OK sang STALE, sau đó khôi phục.
- Heartbeat chuyển từ OK sang UNREACHABLE, sau đó khôi phục.

Mỗi kịch bản gồm sáu chu kỳ:

| Chu kỳ | Trạng thái | Số lỗi liên tiếp | Sự kiện mong đợi |
|---:|---|---:|---|
| 1 | OK | 0 | Không gửi |
| 2 | STALE hoặc UNREACHABLE | 1 | Không gửi |
| 3 | STALE hoặc UNREACHABLE | 2 | Không gửi |
| 4 | STALE hoặc UNREACHABLE | 3 | INCIDENT |
| 5 | STALE hoặc UNREACHABLE | 4 | Không gửi INCIDENT trùng |
| 6 | OK | 0 | RECOVERY |

Ngoài trạng thái và sự kiện, bài kiểm thử xác nhận dữ liệu metrics, số lần gọi Telegram Sender giả lập và tiền tố `[HEARTBEAT]`.

Kết quả:

```text
=== FINAL RESULT ===
Scenarios: 2/2 PASS
Heartbeat cycles: 12/12 PASS
Incident and Recovery validation: PASS
```

Bài kiểm thử không gửi tin nhắn Telegram thật, không ghi đè metrics đang hoạt động và không thay đổi các dịch vụ systemd trên VM2.

### 14.6. Kiểm tra trạng thái VM2 cuối cùng

Thực hiện:

```bash
systemctl is-active heartbeat-runner.service
systemctl is-active prometheus-node-exporter
date
cat /var/lib/heartbeat/metrics/heartbeat.prom
```

Kết quả ghi nhận lúc 00:52:39 ngày 17/12/2026:

```text
active
active

# TYPE heartbeat_last_check_timestamp_seconds gauge
heartbeat_last_check_timestamp_seconds 1797443537.884741

# TYPE heartbeat_status gauge
heartbeat_status 1

# TYPE heartbeat_alerting_enabled gauge
heartbeat_alerting_enabled 0
```

Heartbeat Runner và Node Exporter đều hoạt động bình thường.

Giá trị `heartbeat_alerting_enabled = 0` phù hợp với thời điểm kiểm tra nằm ngoài khung giờ cảnh báo 16:15–22:50.

Việc tắt gửi cảnh báo theo lịch không làm dừng quá trình kiểm tra và cập nhật metrics.

## 15. Tổng hợp kết quả kiểm thử

### 15.1. Kết quả kiểm thử kỹ thuật

| STT | Nội dung | Kết quả |
|---:|---|---|
| 1 | Kiểm tra cú pháp Alert Rules | PASS |
| 2 | Kiểm thử promtool | 7/7 PASS |
| 3 | Chuẩn hóa labels và annotations | PASS |
| 4 | Kết nối VM1 đến VM2 | PASS |
| 5 | Thu thập metrics Heartbeat | PASS |
| 6 | Cập nhật timestamp định kỳ | PASS |
| 7 | Reload cấu hình Prometheus | PASS |
| 8 | Kiểm thử HB-5 | PASS |
| 9 | Telegram Firing thực tế | PASS |
| 10 | Telegram Resolved thực tế | PASS |
| 11 | Kiểm tra hồi quy trong thử nghiệm | 22/22 rules healthy, 11/11 targets UP |
| 12 | Rollback cấu hình VM1 | PASS |
| 13 | Kiểm tra SHA256 | PASS |
| 14 | Kiểm thử tích hợp ban đầu trên VM2 | 11/11 PASS |
| 15 | Kiểm thử HTTP API giả lập | 5/5 PASS |
| 16 | Regression test bản tích hợp mới trên Ubuntu | 149/149 PASS |
| 17 | Kiểm thử Incident và Recovery giả lập | 2/2 kịch bản, 12/12 chu kỳ PASS |
| 18 | Kiểm tra dịch vụ VM2 cuối cùng | PASS |

Các nhóm kiểm thử có phạm vi và phiên bản mã nguồn khác nhau, có thể bao gồm các trường hợp kiểm thử trùng lặp. Vì vậy, không cộng các số liệu trên thành một tổng số test case độc lập.

### 15.2. Đối chiếu yêu cầu Jira

| Yêu cầu SCRUM-102 | Kết quả |
|---|---|
| Xây dựng Alert Rule HeartbeatStale | Hoàn thành |
| Chuẩn hóa labels và annotations | Hoàn thành |
| Kiểm tra bằng promtool | Hoàn thành |
| Thu thập hai metrics Heartbeat | Hoàn thành |
| Kiểm thử OK, STALE và UNREACHABLE | Hoàn thành trong môi trường kiểm thử |
| Kiểm thử thông báo sự cố và khôi phục | Hoàn thành trong phạm vi kiểm thử thực tế và giả lập |
| Kiểm tra trạng thái Alert Rule | Hoàn thành |
| Thu thập ảnh minh chứng | 29 ảnh |
| Kiểm tra ảnh hưởng đến hệ thống hiện có | Hoàn thành trong phạm vi kiểm tra hồi quy |
| Triển khai chính thức VM1 | Chờ review và phê duyệt PR |

## 16. Ảnh minh chứng

Toàn bộ 29 ảnh được lưu tại `infra/evidence/17-12-2026/`, gồm 27 ảnh PNG và 2 ảnh JPG.

### 16.1. Kiểm tra cấu hình và Alert Rules

**Ảnh 01 – Kiểm tra trạng thái ban đầu VM1**

![Kiểm tra trạng thái ban đầu VM1](../../infra/evidence/17-12-2026/01-vm1-heartbeat-baseline-validation.png)

**Ảnh 02 – Kiểm tra Alert Rule HeartbeatStale**

![Kiểm tra Alert Rule](../../infra/evidence/17-12-2026/02-heartbeat-alert-rule-validation.png)

**Ảnh 03 – Kiểm thử promtool**

![Kiểm thử promtool](../../infra/evidence/17-12-2026/03-heartbeat-stale-unit-test-success.png)

**Ảnh 04 – Kiểm tra cấu hình trước triển khai**

![Kiểm tra cấu hình trước triển khai](../../infra/evidence/17-12-2026/04-vm1-pre-deployment-config-validation.png)

**Ảnh 05 – Kiểm tra labels**

![Kiểm tra labels](../../infra/evidence/17-12-2026/05-heartbeat-label-validation-success.png)

**Ảnh 06 – Kiểm tra định tuyến Alertmanager**

![Kiểm tra Alertmanager](../../infra/evidence/17-12-2026/06-alertmanager-routing-validation.png)

### 16.2. Kiểm tra kết nối và metrics

**Ảnh 07 – Kết nối VM1 đến VM2**

![Kết nối VM1 đến VM2](../../infra/evidence/17-12-2026/07-vm1-to-vm2-connectivity.png)

**Ảnh 08 – Metrics Heartbeat trên VM2**

![Metrics Heartbeat trên VM2](../../infra/evidence/17-12-2026/08-vm2-heartbeat-metrics.png)

**Ảnh 09 – Prometheus thu thập metrics Heartbeat**

![Prometheus thu thập metrics](../../infra/evidence/17-12-2026/09-prometheus-heartbeat-metrics.png)

**Ảnh 10 – Kiểm tra cập nhật timestamp định kỳ**

![Cập nhật timestamp định kỳ](../../infra/evidence/17-12-2026/10-heartbeat-timestamp-periodic-update.png)

### 16.3. Backup và triển khai thử nghiệm

**Ảnh 11 – SHA256 trước thử nghiệm**

![SHA256 trước thử nghiệm](../../infra/evidence/17-12-2026/11-alert-rules-sha256-before-test.png)

**Ảnh 12 – Kiểm tra cấu hình thử nghiệm**

![Kiểm tra cấu hình thử nghiệm](../../infra/evidence/17-12-2026/12-heartbeat-stale-deployment-config-validation.png)

**Ảnh 13 – Reload Prometheus thành công**

![Reload Prometheus](../../infra/evidence/17-12-2026/13-prometheus-reload-success.png)

**Ảnh 14 – HeartbeatStale được nạp thành công**

![HeartbeatStale được nạp](../../infra/evidence/17-12-2026/14-heartbeat-stale-rule-loaded.png)

**Ảnh 15 – Kiểm tra hồi quy sau triển khai thử nghiệm**

![Kiểm tra hồi quy](../../infra/evidence/17-12-2026/15-post-deployment-regression-validation.png)

### 16.4. Kiểm thử Heartbeat Runner

**Ảnh 16 – Kiểm tra Heartbeat Runner và metrics**

![Heartbeat Runner và metrics](../../infra/evidence/17-12-2026/16-vm2-heartbeat-runner-and-metrics-validation.png)

**Ảnh 17 – Kiểm tra trạng thái OK**

![Heartbeat OK](../../infra/evidence/17-12-2026/17-heartbeat-ok-state-validation.png)

**Ảnh 18 – Dừng Heartbeat Runner và giữ nguyên metrics**

![Dừng Heartbeat Runner](../../infra/evidence/17-12-2026/18-heartbeat-runner-stopped-metrics-retained.png)

### 16.5. Kiểm thử cảnh báo và Telegram

**Ảnh 19 – HeartbeatStale Pending**

![HeartbeatStale Pending](../../infra/evidence/17-12-2026/19-heartbeat-stale-pending.png)

**Ảnh 20 – Lịch sử HeartbeatStale Firing**

![Lịch sử Firing](../../infra/evidence/17-12-2026/20-heartbeat-stale-firing-history.png)

**Ảnh 21 – Thông báo Telegram Firing**

![Telegram Firing](../../infra/evidence/17-12-2026/21-heartbeat-stale-telegram-firing.jpg)

**Ảnh 22 – Khởi động lại Heartbeat Runner**

![Khởi động lại Heartbeat Runner](../../infra/evidence/17-12-2026/22-heartbeat-runner-restart-success.png)

**Ảnh 23 – HeartbeatStale trở về Inactive**

![HeartbeatStale Inactive](../../infra/evidence/17-12-2026/23-heartbeat-stale-recovery-inactive.png)

**Ảnh 24 – Thông báo Telegram Resolved**

![Telegram Resolved](../../infra/evidence/17-12-2026/24-heartbeat-stale-telegram-resolved.jpg)

### 16.6. Kiểm tra hồi quy và rollback

**Ảnh 25 – Kiểm tra hồi quy sau thử nghiệm Heartbeat**

![Kiểm tra hồi quy sau thử nghiệm](../../infra/evidence/17-12-2026/25-post-heartbeat-test-regression-validation.png)

**Ảnh 26 – SHA256 sau rollback**

![SHA256 sau rollback](../../infra/evidence/17-12-2026/26-alert-rules-sha256-after-rollback.png)

### 16.7. Kiểm thử tích hợp bổ sung

**Ảnh 27 – Kiểm thử tích hợp và Heartbeat Runner trên VM2**

![Kiểm thử tích hợp VM2](../../infra/evidence/17-12-2026/27-heartbeat-vm2-integration-runner-tests.png)

**Ảnh 28 – Kiểm thử HTTP API giả lập**

![Kiểm thử HTTP API](../../infra/evidence/17-12-2026/28-heartbeat-isolated-http-api-tests.png)

**Ảnh 29 – Kiểm thử Incident và Recovery trong môi trường cô lập**

![Kiểm thử Incident và Recovery](../../infra/evidence/17-12-2026/29-heartbeat-isolated-incident-recovery-tests.png)

### 16.8. Cập nhật labels theo RD-2 v0.7

#### a. Chuẩn hóa Alert Rules

- Watchdog: giữ vector(1), severity=none, host=vm-monitoring; bổ sung site=site-01, rack=rack-01 và role=monitoring.
- Không gắn environment và scenario cho Watchdog.
- Giữ nguyên routing null-receiver.
- HeartbeatStale: host=vm-web, site=site-01, rack=rack-02, role=monitoring.
- Đồng bộ AS-10 theo baseline origin/main.

#### b. Kiểm thử candidate

| Hạng mục | Kết quả |
|---|---|
| SHA256 Windows và VM1 | PASS |
| Promtool check rules | SUCCESS - 17 rules |
| HeartbeatStale unit test (9 TC) | SUCCESS |
| AS-10 regression test (2 TC) | SUCCESS |
| AS-10 test SHA256 Windows và VM1 | PASS |
| Git diff --check | PASS |

#### c. Xác minh dữ liệu thực tế

- Prometheus thu thập thành công heartbeat_last_check_timestamp_seconds từ VM2.
- Metric thực tế có environment=Server, role=webserver, host=vm-web, site=site-01 và rack=rack-02.
- Timestamp age tại thời điểm kiểm tra: 29.33 giây, chưa vượt ngưỡng 90 giây.
- Prometheus ghi nhận 11/11 scrape targets UP.
- Tại lần kiểm tra ban đầu, Node Exporter VM2 cung cấp 3 metrics Heartbeat.
- Sau khi VM2 được cập nhật lên RD-2 v0.7 theo commit 88bfe55, Node Exporter và Prometheus đều ghi nhận đầy đủ 5/5 metrics Heartbeat.
- heartbeat_alerting_enabled = 1.
- heartbeat_status = 1.
- heartbeat_last_check_timestamp_seconds được cập nhật.
- heartbeat_telegram_up = 1.
- heartbeat_telegram_failures_total = 10 tại lần kiểm tra sau.
- node_textfile_scrape_error = 0.
- increase(heartbeat_telegram_failures_total[5m]) = 0 trong hai lần kiểm tra.

Theo kết quả đối chiếu journal VM2 do thành viên phụ trách cung cấp, 10 lỗi tích lũy phát sinh khi gửi INCIDENT do lỗi kết nối hoặc timeout Telegram trong khoảng 17:07–17:14 ngày 19/12/2026. Telegram gửi thành công trở lại lúc 17:14:37.

Journal VM1 ghi nhận ICMP, HTTP và kết nối Node Exporter tới VM2 gặp timeout từ khoảng 17:06. Thời điểm sự cố có tương quan với lỗi Telegram, nhưng chưa đủ bằng chứng xác định nguyên nhân gốc.

#### d. Minh chứng bổ sung

**Ảnh 30 - Watchdog Label Validation**

![Watchdog Label Validation](../../infra/evidence/17-12-2026/30-heartbeat-v07-watchdog-label-validation.png)

**Ảnh 31 - HeartbeatStale Promtool Test**

![HeartbeatStale Promtool Test](../../infra/evidence/17-12-2026/31-heartbeat-v07-stale-label-promtool-test.png)

**Ảnh 32 - Live Metric Labels**

![Live Metric Labels](../../infra/evidence/17-12-2026/32-heartbeat-v07-live-metric-labels.png)

**Ảnh 33 - Timestamp Freshness**

![Timestamp Freshness](../../infra/evidence/17-12-2026/33-heartbeat-v07-timestamp-freshness.png)

**Ảnh 34 - Target Regression**

![Target Regression](../../infra/evidence/17-12-2026/34-heartbeat-v07-target-regression.png)

**Ảnh 35 - RD-2 v0.7 Node Exporter Metrics**

![Node Exporter Metrics](../../infra/evidence/17-12-2026/35-heartbeat-v07-node-exporter-metrics.png)

**Ảnh 36 - RD-2 v0.7 Prometheus Metrics**

![Prometheus Metrics](../../infra/evidence/17-12-2026/36-heartbeat-v07-prometheus-metrics.png)

**Ảnh 37 - Telegram Health Validation**

![Telegram Health Validation](../../infra/evidence/17-12-2026/37-heartbeat-v07-telegram-health-validation.png)

**Ảnh 38 - VM2 Connectivity Correlation**

![VM2 Connectivity Correlation](../../infra/evidence/17-12-2026/38-heartbeat-v07-vm2-connectivity-correlation.png)


**Ảnh 39 - AS-10 Regression Validation**

![AS-10 Regression Validation](../../infra/evidence/17-12-2026/39-heartbeat-v07-as10-regression-validation.png)

Kiểm thử hồi quy sử dụng Unit Test AS-10 nguyên bản từ baseline origin/main (24903db).

- Candidate Alert Rules: SUCCESS - 17 rules.
- HeartbeatStale: 7 TC PASS.
- AS-10: 2 TC PASS.
- SHA256 Unit Test AS-10 trên Windows và VM1 trùng khớp.
- Kiểm thử trong môi trường độc lập /tmp/hbtask2.
- Không thay đổi cấu hình Prometheus live.


#### e. Các vấn đề cần thống nhất

- My đã xác nhận loại bỏ environment và scenario khỏi HeartbeatStale; giữ role=monitoring và host, site, rack của VM2.
- Đã xác minh đầy đủ 5/5 metrics Heartbeat v0.7. Tiếp tục phối hợp xác định nguyên nhân gốc của sự cố kết nối VM2 và Telegram.
- Candidate có 17 rules; cấu hình live được kiểm tra trước đó có 16 rules.
- Chưa triển khai candidate lên VM1.

#### f. Kiểm thử cuối cùng theo quy ước PR #80

Ngày 19/12/2026, My xác nhận chuẩn hóa cảnh báo tự giám sát theo mục 8.1 Alert Scenarios v0.3.

Biểu thức HeartbeatStale cuối cùng:

    time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90

- Giữ ngưỡng 90 giây và for: 1m.
- Không gắn environment và scenario vào alert.
- Giữ role=monitoring, host=vm-web, site=site-01 và rack=rack-02.
- Không thay đổi scrape config hoặc relabel config.
- Metric gốc vẫn giữ environment=Server.
- Đồng bộ origin/main và giữ nguyên AS-10.

##### Kiểm tra SHA256

| File hoặc phiên bản | SHA256 |
|---|---|
| Candidate trước cập nhật | EF9E5C616C33D9A80A75F2836CB495167BE73115F2D1228A2EFE8303327B9A2F |
| Candidate cuối cùng | F9BE0A8170147B70771E25EDEE8E2D2F5CE2BFECDED83EFFFC427E0DAD8D8043 |
| HeartbeatStale unit test | 91C9529A90E145D94ECD0E3F8180AA2DC644EC514CDA5DC724D922AF7D37780F |
| AS-10 unit test | 12C3796959D1C76D8A0ACDDBB678639127EF262F050C5D214A54A4159E816541 |
| Alert Rules live trước và sau kiểm thử | e944922b9174772842d69c9f0508f5a464c223a7210d659f1e12f6322ef207e4 |

Ba file candidate và unit test có SHA256 trùng khớp giữa Windows và VM1.

##### Kết quả kiểm thử

| Hạng mục | Kết quả |
|---|---|
| Promtool check rules | SUCCESS - 17 rules |
| HeartbeatStale unit test | 9/9 PASS |
| AS-10 regression test | 2/2 PASS |
| API Alert Validation | 5/5 PASS |
| SHA256 Windows và VM1 | 3/3 PASS |
| SHA256 Alert Rules live | Không thay đổi |
| Dọn dẹp môi trường kiểm thử | PASS |

TC07 xác nhận environment bị loại bỏ khỏi alert và role được ghi đè thành monitoring.

TC08 xác nhận hai series stale chỉ khác environment tạo ra một cảnh báo.

TC09 xác nhận timestamp mới nhất được sử dụng, không phát cảnh báo khi còn timestamp hợp lệ và metric gốc vẫn giữ environment.

**Ảnh 40 - Environment Removal Unit Test**

![Environment Removal Unit Test](../../infra/evidence/17-12-2026/40-heartbeat-v07-environment-removal-unit-test.png)

##### Kiểm thử API trên VM1

Sử dụng Prometheus độc lập tại 127.0.0.1:19090 và HTTP mock exporter tại 127.0.0.1:19100. Metric giả lập chứa environment=Server và timestamp cũ để kích hoạt HeartbeatStale.

Kết quả truy vấn /api/v1/alerts:

| Điều kiện | Kết quả |
|---|---|
| Chỉ có một HeartbeatStale alert | PASS |
| Alert state firing | PASS |
| Không có environment | PASS |
| Không có scenario | PASS |
| Các labels đúng quy ước | PASS |

Đây là kiểm thử bằng metric giả lập trên VM1, không phải kích hoạt cảnh báo trên Prometheus live. Không gửi thông báo Telegram từ môi trường kiểm thử này.

Hai tiến trình kiểm thử đã được dừng, các cổng được giải phóng và SHA256 Alert Rules live không thay đổi.

**Ảnh 41 - API Alert Label Validation**

![API Alert Label Validation](../../infra/evidence/17-12-2026/41-heartbeat-v07-api-alert-label-validation.png)

##### Kiểm tra hồi quy hệ thống live

Tại 20:07:13 ngày 19/12/2026 (UTC+7):

- Prometheus thu thập đủ 5/5 metrics Heartbeat.
- heartbeat_alerting_enabled = 1.
- heartbeat_status = 1.
- heartbeat_telegram_up = 1.
- Timestamp age = 13.60 giây.
- Cả năm metrics vẫn có environment=Server.
- heartbeat_telegram_failures_total = 7.
- Scrape targets: 9/11 UP; Node Exporter và MySQL Exporter của VM3 tạm thời DOWN.

Kiểm tra lúc 20:09 xác nhận ping VM3 thành công 3/3, không mất gói. Các cổng 9100, 9104 và 3306 đều kết nối được. Hai exporter đã trở lại UP mà không cần can thiệp cấu hình hoặc restart dịch vụ trong đợt kiểm tra này. Chưa xác định nguyên nhân gốc.

Tại 20:10:42, kiểm tra cuối cùng ghi nhận:

| Hạng mục | Kết quả |
|---|---|
| Scrape targets | 11/11 UP |
| Blackbox probes | 4/4 thành công |
| Prometheus live | active |
| SHA256 Alert Rules live | OK |
| resets(heartbeat_telegram_failures_total[1h]) | 0 |

Counter Telegram trước đó được ghi nhận là 10 và tại lần kiểm tra sau là 7. Truy vấn resets trong một giờ cuối không ghi nhận lần giảm counter nào. Chưa đủ bằng chứng xác định nguyên nhân chênh lệch này.

**Ảnh 42 - Post-test Live Regression**

![Post-test Live Regression](../../infra/evidence/17-12-2026/42-heartbeat-v07-post-test-live-regression.png)

Candidate cuối cùng đã vượt qua các kiểm thử độc lập. Chưa triển khai candidate lên Prometheus live. Việc triển khai chính thức cần được phê duyệt sau review PR #74.


## 17. Hạn chế và công việc tiếp theo

### 17.1. Hạn chế

- Alert Rule HeartbeatStale phụ thuộc vào việc Prometheus vẫn hoạt động và có thể thu thập metric timestamp.
- Nếu metric timestamp hoàn toàn không tồn tại, biểu thức hiện tại không phát cảnh báo HeartbeatStale.
- Nếu VM1 và VM2 cùng ngừng hoạt động, cơ chế giám sát Heartbeat không thể đảm bảo gửi thông báo.
- Trạng thái UNREACHABLE không phân biệt chính xác giữa lỗi VM1, lỗi Alertmanager và mất kết nối mạng.
- Kịch bản HB-5 đã được kiểm thử thực tế, nhưng các kịch bản HB-1, HB-2 và HB-3 chưa được thực hiện đầy đủ bằng cách tạo sự cố thật trong phạm vi nhiệm vụ này.
- Kiểm thử HTTP API và Incident/Recovery bổ sung sử dụng môi trường giả lập, không thay thế toàn bộ nghiệm thu thực tế RD-2.
- Kịch bản HB-4 và HB-6 chưa được nghiệm thu trong nhiệm vụ này.
- Minh chứng Firing ban đầu dựa trên truy vấn lịch sử và Telegram. Kiểm thử bổ sung xác nhận trực tiếp trạng thái firing qua API Prometheus độc lập, chưa thay thế nghiệm thu live.
- VM2 đã chạy Heartbeat RD-2 v0.7 theo commit 88bfe55. Candidate Alert Rules cuối cùng trên PR #74 chưa được triển khai live.
- Alert Rule trên VM1 đã được rollback sau thử nghiệm.

### 17.2. Công việc tiếp theo

- Rà soát mã nguồn, báo cáo và ảnh minh chứng.
- Tiếp tục theo dõi nhánh main; đã đồng bộ baseline 24903db.
- Hoàn thiện và cập nhật Pull Request #74 cho SCRUM-102.
- Tiếp nhận và xử lý phản hồi của người review.
- Triển khai Alert Rule HeartbeatStale chính thức sau khi được phê duyệt.
- Phối hợp với thành viên phụ trách VM2 rà soát code chung theo commit 88bfe55 và kết quả triển khai RD-2 v0.7.
- Kiểm tra lại metrics, Alert Rules và trạng thái hệ thống sau triển khai chính thức.
- Hỗ trợ Nhóm 4 thực hiện các kịch bản nghiệm thu RD-2 theo kế hoạch.

## 18. Kết luận

Nhiệm vụ SCRUM-102 đã hoàn thành các nội dung xây dựng Alert Rule, kiểm thử promtool, tích hợp thử nghiệm trên VM1, kiểm tra metrics Heartbeat từ VM2 và kiểm chứng quá trình phát hiện, thông báo và khôi phục sự cố.

Kịch bản HB-5 được kiểm thử thành công với đầy đủ các trạng thái Pending, Firing và Recovery. Thông báo Firing và Resolved được ghi nhận trên Telegram.

Các kiểm thử tích hợp bổ sung xác nhận khả năng phân loại trạng thái OK, STALE và UNREACHABLE, đồng thời kiểm chứng logic Incident và Recovery của phiên bản Heartbeat mới.

Kiểm thử cuối cùng ghi nhận 9/9 HeartbeatStale unit test, 2/2 AS-10 regression test và 5/5 điều kiện API Validation đạt yêu cầu. Hệ thống live ghi nhận đủ 5/5 metrics Heartbeat, 11/11 scrape targets UP và 4/4 Blackbox probes thành công tại lần kiểm tra cuối. Hai exporter VM3 từng DOWN tạm thời nhưng đã phục hồi. SHA256 xác nhận Alert Rules live không thay đổi trong đợt kiểm thử bổ sung.

Kết quả thực hiện được lưu cùng 42 ảnh minh chứng, phục vụ quá trình review và đối chiếu yêu cầu của dự án.

Nhiệm vụ đã sẵn sàng chuyển sang giai đoạn review Pull Request. Việc triển khai chính thức sẽ được thực hiện sau khi có phê duyệt của trưởng nhóm.