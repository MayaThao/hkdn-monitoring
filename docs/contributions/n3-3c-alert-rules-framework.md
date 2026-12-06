# Khung Alert Rules cho các tình huống cảnh báo

**Phụ trách:** N3-3C  
**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Ngày cập nhật:** 04/12/2026  
**Trạng thái:** Đã hoàn thiện khung Alert Rules và kiểm tra cấu hình trong repository. Cấu hình hiện có trên VM1 đã được xác minh với 12 Alert Rules. Phiên bản mới trong repository sẽ được triển khai sau khi PR #40 và PR #34 được merge. Các tình huống AS-04, AS-05, AS-06 và TCP probe tổng quát cho AS-07 tiếp tục chờ Blackbox Exporter trong tuần 6.

---

## 1. Mục đích

Tài liệu ghi nhận khung thiết kế và kết quả triển khai Alert Rules cho 10 tình huống cảnh báo (AS-01 đến AS-10), làm cơ sở cấu hình Prometheus Alert Rules và Alertmanager.

Nội dung bao gồm:

- Metric và điều kiện kích hoạt của từng tình huống.
- Ngưỡng cảnh báo, thời gian duy trì (`for`) và mức độ (`severity`).
- Quy ước nhãn `host`, `instance`, `job`, `scenario`.
- Kiểm tra cú pháp và xác minh trạng thái rule trên Prometheus.
- Cấu hình Grouping, Inhibition và các thông số thời gian của Alertmanager.

**Phân biệt trạng thái:** Kết quả triển khai và xác minh 12 Alert Rules phản ánh cấu hình đang có trên VM1 tại ngày 04/12/2026, không đồng nghĩa phiên bản mới nhất trong repository đã được triển khai. Phiên bản trong repository sẽ được triển khai sau khi cả PR #40 và PR #34 được merge. Sau khi triển khai, sẽ bổ sung Evidence gồm ảnh trang Rules trên Prometheus và kết quả `promtool check rules`.

## 2. Phạm vi và mức độ ưu tiên

| Alert ID | Scenario | Mức độ ưu tiên | Trạng thái tại 04/12/2026 |
|---|---|---|---|
| AS-01 | CPU Usage High | Must | Đã triển khai Warning/Critical |
| AS-02 | Memory Available Low | Must | Đã triển khai Warning/Critical |
| AS-03 | Disk Usage High | Must | Đã triển khai Warning/Critical |
| AS-04 | Host Down | Must | Chưa triển khai – chờ Blackbox Exporter, tuần 6 |
| AS-05 | Web Service Down | Must | Chưa triển khai – chờ Blackbox Exporter, tuần 6 |
| AS-06 | Web Response Time High | Should | Chưa triển khai – chờ Blackbox Exporter, tuần 6 |
| AS-07 | Database Unreachable | Must | Đã triển khai kiểm tra MySQL bằng `mysql_up`; TCP probe tổng quát chờ tuần 6 |
| AS-08 | Database Connections High | Should | Đã triển khai cho MySQL VM3; ngưỡng đang sử dụng là giá trị đề xuất |
| AS-09 | Prometheus Scrape Target Failure | Must | Đã triển khai rule tổng quát cho 6 targets hiện có |
| AS-10 | Alertmanager Notification Failure | Should | Đã triển khai theo dõi lỗi gửi Telegram |

**Phạm vi triển khai hiện tại:** Prometheus và Alertmanager đang chạy trên VM1. Prometheus đang scrape 6 targets:

- Prometheus trên VM1.
- Alertmanager trên VM1.
- Node Exporter trên VM1.
- Node Exporter trên VM2.
- Node Exporter trên VM3.
- MySQL Exporter trên VM3.

Các target đã được kiểm tra bằng metric `up` và đều trả về giá trị `1` tại thời điểm 04/12/2026.

## 3. Quy ước tham số

| Tham số | Ý nghĩa |
|---|---|
| `Y_*` | Ngưỡng kích hoạt cảnh báo, ví dụ `Y_CPU`, `Y_RAM`, `Y_DISK`. |
| `F_*` | Thời gian điều kiện phải duy trì trước khi Alert chuyển sang Firing; tương ứng với `for` trong Prometheus. |
| `X_*` | Giới hạn thời gian phát hiện hoặc nhận notification theo tiêu chí nghiệm thu end-to-end. Không đồng nghĩa với `for`. |
| `W_*` | Điều kiện/thời gian khôi phục theo tiêu chí nghiệm thu; cần nhóm xác định cách đo và áp dụng. |

### 3.1. Giá trị đang triển khai và giá trị đề xuất

| Tình huống | Warning | Critical | `for` |
|---|---:|---:|---:|
| AS-01 CPU | >80% | >95% | 5 phút |
| AS-02 RAM Usage | >85% | >95% | 5 phút |
| AS-03 Disk Usage | >85% | >95% | 2 phút |
| AS-07 MySQL unavailable | Không áp dụng | `mysql_up == 0` | 1 phút |
| AS-08 MySQL connection usage | >80% | >90% | 5 phút |
| AS-09 Scrape target failure | Warning | Chưa tách Critical | 2 phút |
| AS-10 Telegram notification failure | Warning | Chưa tách Critical | Không đặt `for` |

**Lưu ý về mức độ thống nhất:**

- Các ngưỡng Warning và Critical được cấu hình độc lập. Warning chỉ xác định điều kiện vượt ngưỡng Warning, không đặt giới hạn trên bằng ngưỡng Critical.
- Khi giá trị vượt ngưỡng Critical, rule Critical được kích hoạt. Nếu đồng thời tồn tại Warning và Critical trên cùng `scenario`, `host`, Alertmanager sẽ áp dụng Inhibition để hạn chế gửi thông báo Warning trùng lặp.
- Ngưỡng AS-08 Warning >80% và Critical >90% theo Baseline BL-11.1 và BL-21.4.

## 4. Khung chi tiết các kịch bản cảnh báo

### 4.1. AS-01 – CPU Usage High

- **Metric:** CPU Usage (%) dẫn xuất từ `node_cpu_seconds_total`.
- **PromQL đang triển khai:**

```promql
100 * (
  1 - avg by (instance, job, host, environment) (
    rate(node_cpu_seconds_total{job="node", mode="idle"}[1m])
  )
)
```

- **Warning:** CPU Usage >80% liên tục 5 phút.
- **Critical:** CPU Usage >95% liên tục 5 phút.
- **Severity:** `warning`, `critical`.
- **Rules:** `CPUUsageHighWarning`, `CPUUsageHighCritical`.
- **Host label:** Giữ nhãn `host` được khai báo trên scrape target.
- **Trạng thái:** Đã triển khai và được Prometheus nạp.
- **Kiểm tra ngày 04/12/2026:** PromQL trả về dữ liệu cho cả VM1, VM2 và VM3:
  - VM1 (`vm-monitoring`): khoảng 16,05%.
  - VM2 (`vm-web`): khoảng 3,15%.
  - VM3 (`vm-db`): khoảng 17,65%.
- **Đánh giá:** Các giá trị tại thời điểm kiểm tra đều dưới ngưỡng Warning. Hai rule không active là phù hợp. Chưa chủ động tạo tải CPU trên hạ tầng dùng chung.

### 4.2. AS-02 – Memory Available Low / RAM Usage High

- **Metric:** `node_memory_MemAvailable_bytes`, `node_memory_MemTotal_bytes`.
- **PromQL RAM Usage (%):**

```promql
100 * (
  1 -
  node_memory_MemAvailable_bytes{job="node"}
  /
  node_memory_MemTotal_bytes{job="node"}
)
```

- **Warning:** RAM Usage >85% liên tục 5 phút.
- **Critical:** RAM Usage >95% liên tục 5 phút.
- **Severity:** `warning`, `critical`.
- **Rules:** `RAMUsageHighWarning`, `RAMUsageHighCritical`.
- **Host label:** Giữ nhãn `host` được khai báo trên scrape target.
- **Trạng thái:** Đã triển khai và được Prometheus nạp.
- **Kiểm tra ngày 04/12/2026:** PromQL trả về dữ liệu cho cả ba máy:
  - VM1 (`vm-monitoring`): khoảng 37,82%.
  - VM2 (`vm-web`): khoảng 13,62%.
  - VM3 (`vm-db`): khoảng 32,75%.
- **Đánh giá:** Các giá trị tại thời điểm kiểm tra đều dưới ngưỡng Warning. Chưa chủ động tạo tải bộ nhớ trên hạ tầng dùng chung.

### 4.3. AS-03 – Disk Usage High

- **Metric:** `node_filesystem_size_bytes`, `node_filesystem_avail_bytes`.
- **Phạm vi hiện tại:** Filesystem gốc `/`, loại trừ `fstype="rootfs"`.
- **PromQL Disk Usage (%):**

```promql
100 * (
  1 -
  (
    node_filesystem_avail_bytes{
      job="node",
      mountpoint="/",
      fstype!="rootfs"
    }
    /
    node_filesystem_size_bytes{
      job="node",
      mountpoint="/",
      fstype!="rootfs"
    }
  )
)
```

- **Warning:** Disk Usage >85% liên tục 2 phút.
- **Critical:** Disk Usage >95% liên tục 2 phút.
- **Severity:** `warning`, `critical`.
- **Rules:** `DiskUsageHighWarning`, `DiskUsageHighCritical`.
- **Host label:** Giữ nhãn `host` được khai báo trên scrape target.
- **Trạng thái:** Đã triển khai và được Prometheus nạp.
- **Kiểm tra ngày 04/12/2026:** PromQL trả về dữ liệu cho filesystem `/` trên cả ba máy:
  - VM1 (`vm-monitoring`): khoảng 80,05%.
  - VM2 (`vm-web`): khoảng 52,35%.
  - VM3 (`vm-db`): khoảng 49,97%.
- **Đánh giá:** Các giá trị tại thời điểm kiểm tra đều dưới ngưỡng Warning. VM1 có mức sử dụng cao nhất và cần tiếp tục theo dõi. Chưa tạo file lớn để tăng dung lượng sử dụng trên máy chủ dùng chung.

### 4.4. AS-04 – Host Down

- **Metric dự kiến:** `probe_success` từ Blackbox Exporter khi thực hiện ICMP probe.
- **Trigger:** ICMP probe thất bại liên tục trong `F_HOST`.
- **Severity dự kiến:** `critical`.
- **Trạng thái:** Chưa triển khai trong tuần 5. Blackbox Exporter dự kiến do thành viên 3A triển khai trong tuần 6.
- **Lưu ý:** `up = 0` của Node Exporter chỉ thể hiện Prometheus scrape exporter thất bại, không đủ để kết luận máy chủ đã tắt. Cần phân biệt lỗi scrape với lỗi kết nối thực tế đến host.

### 4.5. AS-05 – Web Service Down

- **Dịch vụ trong phạm vi hiện tại:** Nginx trên VM2 (`vm-web`).
- **Trạng thái dịch vụ đã kiểm tra trước đó:** `nginx.service` đang ở trạng thái `active (running)`; cấu hình Nginx hợp lệ; HTTP tại `http://localhost` trả về `200 OK`; cổng 80 đang lắng nghe.
- **Metric dự kiến:** `probe_success` từ HTTP probe; metric hỗ trợ `probe_http_status_code`.
- **Trigger:** HTTP probe thất bại liên tục trong `F_WEB_DOWN`.
- **Severity dự kiến:** `critical`.
- **Trạng thái giám sát:** Chưa có Prometheus target/job riêng cho Nginx hoặc Blackbox Exporter trong danh sách 6 targets đang hoạt động. Chưa triển khai Alert Rule AS-05 trong tuần 5; chờ Blackbox Exporter ở tuần 6.
- **Lưu ý:** Nginx đang chạy và trả HTTP 200 chỉ xác nhận dịch vụ tại VM2 hoạt động tại thời điểm kiểm tra, chưa chứng minh Prometheus đang giám sát HTTP. `up` của Blackbox Exporter chỉ thể hiện Prometheus scrape được exporter, không chứng minh HTTP probe thành công. Cần phân biệt lỗi Web Service với lỗi Blackbox Exporter.

### 4.6. AS-06 – Web Response Time High

- **Metric dự kiến:** `probe_http_duration_seconds` hoặc `probe_duration_seconds`.
- **Trigger:** Thời gian phản hồi vượt `Y_WEB_TIME` trong `F_WEB_TIME`, đồng thời probe vẫn thành công.
- **Severity dự kiến:** `warning`.
- **Trạng thái:** Chưa triển khai trong tuần 5, chờ Blackbox Exporter ở tuần 6.
- **Lưu ý:** Ngưỡng thời gian phản hồi phải thấp hơn probe timeout. Cần phân biệt Web phản hồi chậm với Web Service Down.

### 4.7. AS-07 – Database Unreachable

- **Metric triển khai hiện tại:** `mysql_up` từ MySQL Exporter trên VM3.
- **Biểu thức:**

```promql
mysql_up{job="mysql", host="vm-db"} == 0
```

- **Trigger:** MySQL Exporter không thể kết nối đến MySQL liên tục 1 phút.
- **Severity:** `critical`.
- **Host:** `vm-db`.
- **Rule:** `MySQLUnavailable`.
- **Trạng thái:** Đã triển khai và nạp vào Prometheus.
- **Kiểm tra ngày 04/12/2026:** `mysql_up{job="mysql", host="vm-db"}` trả về `1`, xác nhận MySQL Exporter kết nối được đến MySQL tại thời điểm kiểm tra.
- **Phân biệt:** `mysql_up == 0` cho biết exporter không kết nối được đến MySQL; `up{job="mysql"} == 0` cho biết Prometheus không scrape được chính MySQL Exporter. Hai tình huống không đồng nghĩa.
- **Phần còn lại:** TCP probe tổng quát đến cổng Database vẫn chờ Blackbox Exporter tuần 6. Kiểm tra hiện tại chỉ áp dụng cho MySQL VM3, không đại diện cho mọi loại Database.

### 4.8. AS-08 – Database Connections High

- **Metric thực tế:** `mysql_global_status_threads_connected` và `mysql_global_variables_max_connections`.
- **PromQL Connection Usage (%):**

```promql
(
  100 *
  mysql_global_status_threads_connected{job="mysql", host="vm-db"}
  /
  on(instance, job)
  mysql_global_variables_max_connections{job="mysql", host="vm-db"}
)
```

- **Warning:** Connection Usage >80% liên tục 5 phút.
- **Critical:** Connection Usage >90% liên tục 5 phút.
- **Severity:** `warning`, `critical`.
- **Rules:** `MySQLConnectionsHighWarning`, `MySQLConnectionsHighCritical`.
- **Trạng thái:** Đã triển khai cho MySQL VM3. Ngưỡng Warning >80%, Critical >90% theo Baseline BL-11.1 và BL-21.4.
- **Host:** `vm-db`.
- **Kiểm tra ngày 04/12/2026:** Biểu thức Connection Usage trả về khoảng 1,32%, thấp hơn ngưỡng Warning.
- **Lưu ý:** MySQL Exporter dùng `job="mysql"`, khác với Node Exporter của cùng máy chủ dùng `job="node"`. Rule sử dụng nhãn `host="vm-db"` và ghép metric theo `(instance, job)`.

### 4.9. AS-09 – Prometheus Scrape Target Failure

- **Metric:** `up`.
- **Trigger:** `up == 0` liên tục 2 phút đối với các target thuộc phạm vi giám sát.
- **Severity hiện tại:** `warning`.
- **Rule:** `ScrapeTargetFailure`.
- **Trạng thái:** Đã triển khai rule tổng quát cho 6 targets hiện có.

**Biểu thức đang triển khai:**
```promql
up{job=~"node|mysql|prometheus|alertmanager"} == 0
```

**Phạm vi target hiện tại:**
| Job | Instance | Host | Environment |
|---|---|---|---|
| `prometheus` | `localhost:9090` | `vm-monitoring` | Không khai báo |
| `alertmanager` | `localhost:9093` | `vm-monitoring` | Không khai báo |
| `node` | `localhost:9100` | `vm-monitoring` | `Server` |
| `node` | `100.96.202.53:9100` | `vm-web` | `Server` |
| `node` | `100.75.248.109:9100` | `vm-db` | `Server` |
| `mysql` | `100.75.248.109:9104` | `vm-db` | `Data Center Simulation` |

**Quy ước nhãn Host:**
- Các nhãn `host` và `environment` của Node Exporter và MySQL Exporter được khai báo trực tiếp trong `static_configs` của từng scrape target trong `prometheus.yml`.
- Hai job `prometheus` và `alertmanager` sử dụng nhãn `host: vm-monitoring` được khai báo trực tiếp trong `static_configs`; đồng thời giữ nhãn `role: monitoring`.
- Hai job `prometheus` và `alertmanager` không khai báo nhãn `environment`.
- Alert Rule `ScrapeTargetFailure` sử dụng nhãn `host` có sẵn từ metric `up`, không cần dùng `label_replace()` để bổ sung nhãn.
**Lưu ý:**
- `up = 0` chỉ cho biết Prometheus không scrape target thành công, không mặc định có nghĩa Host Down.
- Nguyên nhân có thể là exporter dừng, dịch vụ gặp lỗi, kết nối mạng bị gián đoạn hoặc cấu hình target sai.
- Nhãn `host` giúp Alertmanager phân biệt máy chủ khi Grouping và Inhibition.
**Kiểm tra ngày 04/12/2026:**
- Cả 6 targets đều có `up = 1`.
- Truy vấn tìm các target có `up == 0` trả về kết quả rỗng.
- Rule `ScrapeTargetFailure` không có Alert active tại thời điểm kiểm tra.
**Giới hạn kiểm thử:** Chưa chủ động dừng exporter trên hạ tầng dùng chung để kiểm thử lỗi scrape.

### 4.10. AS-10 – Alertmanager Notification Failure

- **Metric:** `alertmanager_notifications_failed_total`, lọc `integration="telegram"`.
- **Biểu thức:**

```promql
sum(
  increase(
    alertmanager_notifications_failed_total{integration="telegram"}[5m]
  )
) > 0
```

- **Trigger:** Có số lượng notification Telegram thất bại tăng trong cửa sổ 5 phút.
- **Severity:** `warning`.
- **Rule:** `AlertmanagerTelegramNotificationFailure`.
- **Host:** `vm-monitoring`.
- **Thời gian `for`:** Không đặt `for` để không trì hoãn phát hiện lỗi tăng counter trong cửa sổ 5 phút.
- **Trạng thái:** Đã triển khai và nạp vào Prometheus.
- **Kiểm tra ngày 04/12/2026:** Biểu thức theo dõi lỗi Telegram trả về `0`, không ghi nhận notification thất bại trong cửa sổ kiểm tra.
- **Lưu ý:** Metric phản ánh lỗi gửi notification do Alertmanager ghi nhận; không chứng minh người nhận đã đọc tin nhắn.
- Nếu Telegram API hoặc kết nối mạng gặp sự cố, Alertmanager có thể ghi nhận lỗi gửi notification. Tuy nhiên, chính cảnh báo AS-10 cũng có thể không gửi được thông báo nếu Telegram đang là receiver duy nhất.
- Để bảo đảm khả năng phát hiện sự cố độc lập, cần xem xét bổ sung receiver dự phòng qua một kênh thông báo khác hoặc cơ chế giám sát Alertmanager từ bên ngoài.
- Không cố tình gây lỗi Telegram trên hạ tầng dùng chung để kiểm thử.

## 5. Quy ước nhãn Alert

Các nhãn được sử dụng để nhận diện máy chủ, lọc dữ liệu, Grouping và làm điều kiện Inhibition.

| Label | Ý nghĩa | Ví dụ |
|---|---|---|
| `alertname` | Tên Alert Rule | `CPUUsageHighWarning` |
| `host` | Tên máy chủ được giám sát | `vm-web` |
| `instance` | Địa chỉ target và port | `100.96.202.53:9100` |
| `job` | Tên scrape job trong Prometheus | `node` |
| `severity` | Mức độ cảnh báo | `warning`, `critical` |
| `scenario` | Mã tình huống cảnh báo | `AS-01`, `AS-09` |

### 5.1. Quy tắc ánh xạ host hiện tại

Bảng dưới đây phân biệt dịch vụ/thành phần thực tế trên từng VM với Prometheus job đang scrape. Một dịch vụ đang chạy không đồng nghĩa đã có job giám sát riêng.

| Host | Dịch vụ / thành phần | Prometheus job | Instance / cổng | Trạng thái xác minh |
|---|---|---|---|---|
| `vm-monitoring` | Prometheus | `prometheus` | `localhost:9090` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-monitoring` | Node Exporter | `node` | `localhost:9100` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-monitoring` | Alertmanager | `alertmanager` | `localhost:9093` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-web` | Node Exporter | `node` | `100.96.202.53:9100` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-web` | Nginx | Chưa có job riêng | HTTP port `80` | Service đã được kiểm tra hoạt động trước đó; chưa được xác nhận giám sát HTTP bằng Prometheus |
| `vm-db` | Node Exporter | `node` | `100.75.248.109:9100` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-db` | MySQL Exporter | `mysql` | `100.75.248.109:9104` | Target `up = 1`; có nhãn host trực tiếp |
| `vm-db` | MySQL Server | Chưa có job scrape riêng | Cổng MySQL | Được theo dõi thông qua MySQL Exporter và metric `mysql_up` |

**Kết quả kiểm tra Prometheus ngày 04/12/2026:**

Có 6 targets đang hoạt động thuộc 4 scrape jobs: `prometheus`, `alertmanager`, `node` và `mysql`. Cả 6 targets đều có `up = 1`.

**Quy tắc ánh xạ nhãn:**

- AS-01, AS-02 và AS-03 sử dụng nhãn `host` từ các series Node Exporter được khai báo trong `prometheus.yml`.
- AS-07 và AS-08 sử dụng `job="mysql"` và `host="vm-db"` từ MySQL Exporter.
- AS-09 sử dụng nhãn `host` có sẵn trên metric `up` của các scrape target. Cả 4 scrape jobs trong phạm vi AS-09 đều sử dụng nhãn `host` được khai báo trực tiếp trong `prometheus.yml`.
- Hai job `prometheus` và `alertmanager` sử dụng `host="vm-monitoring"` và giữ nhãn `role="monitoring"`. Hai job này không khai báo `environment`.
- AS-10 và Watchdog gắn `host="vm-monitoring"` và `environment="Server"` trực tiếp trong Alert Rule.
- Nginx trên VM2 hiện là dịch vụ đã xác minh hoạt động trước đó, nhưng chưa có Prometheus job/target giám sát HTTP riêng. Việc kiểm tra HTTP bằng Blackbox Exporter được để trong kế hoạch tuần 6.

**Lưu ý về nhãn:**
- Nhãn `host` được khai báo trực tiếp trong `static_configs` của các scrape target thuộc phạm vi giám sát. Với hai job `prometheus` và `alertmanager`, nhãn `host` có giá trị `vm-monitoring`; nhãn `role` vẫn được giữ để nhận diện vai trò monitoring. Hai job này không có nhãn `environment`.
- AS-09 sử dụng nhãn `host` từ metric `up`, không sử dụng `label_replace()` để tạo hoặc bổ sung nhãn.
- `job` là tên scrape job, không phải tên host. Trong cấu hình hiện tại, Node Exporter trên cả ba VM dùng chung `job="node"`; MySQL Exporter dùng `job="mysql"`.

## 6. Grouping và Inhibition

### 6.1. Grouping

Grouping gom các Alert có cùng nhãn được chọn thành nhóm notification, hạn chế gửi quá nhiều thông báo riêng lẻ.

**Cấu hình Alertmanager đang áp dụng:**

```yaml
route:
  receiver: telegram-group
  group_by: ['alertname', 'host', 'severity']
  group_wait: 30s
  group_interval: 1m
  repeat_interval: 4h
```

Ý nghĩa:

- `alertname`: gom các Alert cùng tên.
- `host`: tách nhóm theo máy chủ.
- `severity`: tách nhóm theo mức độ nghiêm trọng.

Ví dụ: CPU Warning trên VM1 và CPU Warning trên VM2 thuộc hai nhóm khác nhau; CPU Warning và CPU Critical trên cùng host cũng thuộc hai nhóm khác nhau.

**Xác minh:** Cấu hình đã được kiểm tra bằng `amtool check-config` và trả về `SUCCESS`. API `/api/v2/status` trả về `group_by` gồm `alertname`, `host`, `severity`. Service Alertmanager ở trạng thái `active`; endpoint `/-/healthy` trả HTTP `200 OK`.

### 6.2. Inhibition

Inhibition cho phép Alertmanager hạn chế gửi các cảnh báo phụ khi một cảnh báo nguyên nhân có mức độ nghiêm trọng cao hơn đang tồn tại.

**Cấu hình Inhibition đang áp dụng:**

```yaml
inhibit_rules:
  - source_matchers:
      - severity="critical"
    target_matchers:
      - severity="warning"
    equal: ['scenario', 'host']
```

Ý nghĩa:

- Alert có `severity="critical"` là nguồn ức chế.
- Alert có `severity="warning"` là mục tiêu có thể bị ức chế.
- Hai Alert phải có cùng `scenario` và `host`.
- Khi Critical và Warning cùng tồn tại với cùng `scenario`, `host`, Alertmanager sẽ suppress Warning tương ứng.

**Ví dụ:** CPU Critical trên `vm-web` có thể suppress CPU Warning trên chính `vm-web`, nhưng không suppress CPU Warning trên `vm-db` hoặc một scenario khác.

**Kiểm thử:** Đã thực hiện kiểm tra với Alert Critical và Warning cùng `scenario`, `host`; kết quả Critical ở trạng thái Active và Warning ở trạng thái Suppressed.

**Lưu ý:** Inhibition hiện là quy tắc tổng quát theo `severity`, `scenario`, `host`. Các quan hệ cụ thể giữa AS-04 Host Down với AS-05 Web Service Down, AS-07 Database Unreachable và AS-09 Scrape Target Failure chưa được cấu hình riêng. Cần tiếp tục đánh giá quan hệ nguyên nhân và sự thống nhất nhãn khi triển khai Blackbox Exporter tuần 6.

### 6.3. Route riêng cho Watchdog

Watchdog được cấu hình chuyển đến receiver `null-receiver` để không gửi notification định kỳ vào Telegram group.

```yaml
routes:
  - matchers:
      - alertname="Watchdog"
    receiver: null-receiver
```

Watchdog vẫn được Prometheus duy trì ở trạng thái Firing để xác nhận hệ thống đánh giá Alert Rules hoạt động; route riêng giúp loại trừ notification Watchdog khỏi receiver Telegram.

## 7. Các thông số thời gian của Alertmanager

| Tham số | Giá trị hiện tại | Ý nghĩa |
|---|---:|---|
| `resolve_timeout` | `5m` | Thời gian mặc định liên quan đến việc đánh dấu Alert resolved khi không nhận được cập nhật. |
| `group_wait` | `30s` | Thời gian chờ trước notification đầu tiên của một nhóm mới. |
| `group_interval` | `1m` | Khoảng chờ trước khi gửi cập nhật cho nhóm đã tồn tại. |
| `repeat_interval` | `4h` | Khoảng thời gian gửi nhắc lại khi Alert vẫn chưa được giải quyết. |

Theo xác nhận của nhóm trưởng, Alert chưa được giải quyết sau 4 giờ sẽ được gửi thông báo nhắc lại. Giá trị `repeat_interval: 4h` đã có trong cấu hình thực tế.

**Phân biệt:** `for` trong Prometheus quyết định điều kiện phải duy trì bao lâu trước khi Alert chuyển sang Firing. `group_wait`, `group_interval`, `repeat_interval` là các tham số định tuyến notification của Alertmanager; chúng không thay thế `for`.

## 8. Kết quả kiểm tra và xác minh triển khai

### 8.1. Kiểm tra cú pháp

Các lệnh đã chạy trên VM1:

```bash
sudo promtool check rules /etc/prometheus/alert_rules.yml
sudo promtool check config /etc/prometheus/prometheus.yml
sudo amtool check-config /etc/alertmanager/alertmanager.yml
```

Kết quả ghi nhận:

- `promtool check rules`: `SUCCESS: 12 rules found`.
- `promtool check config`: cấu hình Prometheus hợp lệ; sử dụng 1 rule file là `/etc/prometheus/alert_rules.yml`.
- `amtool check-config`: `SUCCESS`; có 1 inhibit rule và 2 receivers (`null-receiver`, `telegram-group`).

### 8.2. Trạng thái 12 rules trên Prometheus

Kết quả kiểm tra trang Prometheus Alerts ngày 04/12/2026:

| Group | Alert rule | Trạng thái quan sát |
|---|---|---|
| `alertmanager-notification-alerts` | `AlertmanagerTelegramNotificationFailure` | 0 active |
| `as01-cpu-alerts` | `CPUUsageHighWarning` | 0 active |
| `as01-cpu-alerts` | `CPUUsageHighCritical` | 0 active |
| `as02-ram-alerts` | `RAMUsageHighWarning` | 0 active |
| `as02-ram-alerts` | `RAMUsageHighCritical` | 0 active |
| `as03-disk-alerts` | `DiskUsageHighWarning` | 0 active |
| `as03-disk-alerts` | `DiskUsageHighCritical` | 0 active |
| `as07-database-alerts` | `MySQLUnavailable` | 0 active |
| `as08-database-connections-alerts` | `MySQLConnectionsHighWarning` | 0 active |
| `as08-database-connections-alerts` | `MySQLConnectionsHighCritical` | 0 active |
| `as09-scrape-target-alerts` | `ScrapeTargetFailure` | 0 active |
| `watchdog-alerts` | `Watchdog` | 1 active |

**Đánh giá:**

- Tổng cộng 12 rules đã được Prometheus nạp và hiển thị.
- 11 rules nghiệp vụ không có Alert active tại thời điểm kiểm tra; phù hợp với dữ liệu metric và ngưỡng hiện tại.
- Watchdog có 1 Alert active theo thiết kế vì biểu thức là `vector(1)`.
- Trạng thái không active của các rule nghiệp vụ không đồng nghĩa rule bị lỗi. Đây là trạng thái bình thường khi điều kiện cảnh báo chưa xảy ra.

### 8.3. Kiểm tra runtime bổ sung

Kết quả truy vấn Prometheus ngày 04/12/2026:

- Metric `up` xác nhận cả 6/6 targets đều trả về `1`.
- Biểu thức AS-01 trả về CPU Usage cho cả ba VM: VM1 khoảng 16,05%; VM2 khoảng 3,15%; VM3 khoảng 17,65%.
- Biểu thức AS-02 trả về RAM Usage cho cả ba VM: VM1 khoảng 37,82%; VM2 khoảng 13,62%; VM3 khoảng 32,75%.
- Biểu thức AS-03 trả về Disk Usage cho filesystem `/`: VM1 khoảng 80,05%; VM2 khoảng 52,35%; VM3 khoảng 49,97%.
- `mysql_up{job="mysql", host="vm-db"}` trả về `1`.
- Biểu thức Connection Usage của AS-08 trả về khoảng 1,32%.
- Hai truy vấn tìm target lỗi `up == 0` trong AS-09 trả về kết quả rỗng, phù hợp với việc cả 6 targets đều đang UP.
- Biểu thức theo dõi lỗi Telegram của AS-10 trả về `0`.
- Alertmanager đang hoạt động; cấu hình Grouping, Inhibition và route Watchdog đã được kiểm tra.

**Giới hạn kiểm thử:** Chưa chủ động dừng exporter, tắt MySQL, tạo tải CPU/RAM/Disk hoặc gây lỗi Telegram trên hạ tầng dùng chung. Vì vậy, các kết quả trên xác nhận cú pháp, dữ liệu hiện tại, việc nạp rule và trạng thái dịch vụ; chưa chứng minh toàn bộ tình huống đã được kích hoạt thực tế trong điều kiện lỗi. Riêng Inhibition đã có kiểm thử với kết quả Critical Active và Warning Suppressed.

### 8.4. Danh sách Evidence

Thư mục lưu minh chứng:

`monitoring/evidence/04-12-2026/SCRUM-48/`

Các minh chứng hiện có:

| STT | Tên Evidence | Nội dung |
|---|---|---|
| 01 | `01-alertmanager-target-up` | Target Alertmanager hoạt động |
| 02 | `02-as10-telegram-failure-metric` | Metric theo dõi lỗi gửi Telegram |
| 03 | `03-as10-telegram-notification-total` | Metric tổng số notification Telegram |
| 04 | `04-as10-alert-rule-loaded` | Rule AS-10 đã được nạp |
| 05 | `05-as10-alert-rule-config` | Cấu hình Alert Rule AS-10 |
| 06 | `06-week5-alert-rules-loaded` | Các Alert Rules tuần 5 đã được nạp |
| 07 | `07-bl16-1-node-host-count-validation` | Kiểm tra số lượng Node Exporter và nhãn host |
| 08 | `08-prometheus-alertmanager-validation` | Kiểm tra cấu hình Prometheus và Alertmanager |
| 09 | `09-prometheus-alert-rules-loaded` | Kiểm tra Alert Rules đã được nạp |
| 10 | `10-alertmanager-inhibition-test` | Kiểm thử Critical Active và Warning Suppressed |
| 11 | `11-as09-vm2-scrape-recovery` | VM2 phục hồi kết nối scrape; Node Exporter trở lại UP |

Các Evidence trên hỗ trợ xác minh việc triển khai, kiểm tra cấu hình, Inhibition và phục hồi scrape. Kết quả truy vấn runtime ngày 04/12/2026 được ghi nhận bổ sung trong tài liệu; cần bổ sung ảnh minh chứng tương ứng nếu reviewer yêu cầu bằng chứng trực quan cho từng metric.

## 9. Kế hoạch tiếp theo và các nội dung còn lại

1. Hoàn thiện tài liệu đóng góp SCRUM-48 và rà soát danh sách Evidence.
2. Theo dõi việc merge PR #40 và PR #34; sau đó phối hợp triển khai phiên bản cấu hình mới lên VM1 và bổ sung Evidence xác minh.
3. Phối hợp triển khai Blackbox Exporter trong tuần 6 để xây dựng AS-04, AS-05, AS-06 và TCP probe cho AS-07.
4. Sau khi AS-04 có metric và nhãn `host` phù hợp, tiếp tục xem xét các quan hệ Inhibition theo nguyên nhân giữa Host Down và các cảnh báo phụ thuộc.
5. Xác định cách giám sát độc lập khi Telegram receiver gặp lỗi trong AS-10.
6. Xác định tiêu chí nghiệm thu end-to-end `X_*` và điều kiện/thời gian phục hồi `W_*`.
7. Cập nhật Git branch, Pull Request và trạng thái Jira sau khi tài liệu và minh chứng được hoàn thiện.

## 10. Danh sách nội dung cần xác nhận

- [ ] Nhóm xác nhận chính thức ngưỡng CPU, RAM, Disk và thời gian `for`.
- [x] Ngưỡng AS-08: Warning >80%, Critical >90%, `for: 5m` theo Baseline BL-11.1 và BL-21.4.
- [x] Thời gian `for: 2m` cho AS-09 theo Baseline BL-12.
- [ ] Xác nhận target và module probe cho ICMP, HTTP và TCP khi Blackbox Exporter được triển khai.
- [ ] Xác nhận phạm vi Database ngoài MySQL VM3 nếu có.
- [ ] Xác định cách giám sát độc lập lỗi notification của Alertmanager trong AS-10.
- [ ] Xác nhận quy ước nhãn `host`, `instance`, `job`, `severity`, `scenario`; bảo đảm cả 4 scrape jobs thuộc AS-09 đều có nhãn `host` trực tiếp trên target.
- [ ] Tiếp tục xem xét Inhibition theo quan hệ nguyên nhân sau khi AS-04 được triển khai.
- [ ] Xác định tiêu chí đo thời gian end-to-end `X_*` và thời gian/điều kiện phục hồi `W_*`.

---

**Trạng thái tài liệu:** Ghi nhận cả thiết kế và phần triển khai thực tế đến ngày 04/12/2026. Những tình huống chưa có exporter/metric cần thiết được giữ ở trạng thái chờ triển khai, không xem là đã hoàn thành chỉ dựa trên thiết kế.