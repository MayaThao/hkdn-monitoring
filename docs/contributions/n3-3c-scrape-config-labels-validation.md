
# SCRUM-89 – Xác minh cấu hình Scrape và Target Labels

- Phụ trách: N3-3C – Lê Minh Đức
- Thời gian thực hiện: 15/12/2026 – 16/12/2026
- Jira: SCRUM-89
- Phạm vi: Tuần 7

## 1. Mục tiêu

- Đối chiếu cấu hình scrape của Prometheus với Baseline và cấu hình bàn giao của Nhóm 2.
- Xác minh các nhãn host, site, rack, environment và role.
- Kiểm tra cấu hình File SD và các static targets.
- Xác minh job tự giám sát Blackbox Exporter phục vụ AS-09.
- Kiểm tra tính hợp lệ của cấu hình và trạng thái hoạt động của các targets trên VM1.
- Chuẩn hóa nhãn cảnh báo AS-10 theo quy ước của thành phần monitoring và yêu cầu lọc Dashboard.

## 2. Tài liệu tham chiếu

- Baseline, mục 2.5 – Quy ước nhãn.
- Alert Scenarios v0.2 – AS-04, AS-05, AS-07, AS-09 và AS-10.
- Yêu cầu bổ sung của Nhóm 1 ngày 16/12/2026 về chuẩn hóa nhãn AS-10.
- Tài liệu cấu hình Monitoring VM1 của Nhóm 2.
- PR #56 – Cấu hình File SD.
- PR #58 – Quản lý dynamic targets trên VM2.
- PR #61 và PR #63 – Alert Rules và evidence bổ sung của SCRUM-88.

## 3. Xác minh cấu hình Scrape

### 3.1. Cấu hình chung

| Tham số | Giá trị |
| --- | --- |
| scrape_interval | 15s |
| scrape_timeout | 10s |
| evaluation_interval | 15s |
| Alertmanager endpoint | localhost:9093 |
| File SD refresh_interval | 30s |

Cấu hình được đối chiếu giữa repository và VM1 sau khi đồng bộ branch SCRUM-89 với origin/main ngày 16/12/2026.

### 3.2. Danh sách Scrape Jobs

| Job | Đối tượng giám sát | Số target |
| --- | --- | ---: |
| prometheus | Prometheus trên VM1 | 1 |
| alertmanager | Alertmanager trên VM1 | 1 |
| node | Node Exporter trên VM1, VM2 và VM3 | 3 |
| mysql | MySQL Exporter trên VM3 | 1 |
| blackbox-icmp | ICMP VM2 và VM3 | 2 |
| blackbox-http | HTTP Nginx trên VM2 | 1 |
| blackbox-tcp | TCP cổng 3306 trên VM3 | 1 |
| blackbox | Blackbox Exporter trên VM1 | 1 |
| **Tổng cộng** | | **11** |

Job blackbox sử dụng endpoint localhost:9115 để giám sát trạng thái scrape của chính Blackbox Exporter.

Job này cung cấp metric up phục vụ cảnh báo ScrapeTargetFailure (AS-09), phân biệt với metric probe_success dùng để đánh giá kết quả probe của các đối tượng được giám sát.

### 3.3. Xác minh File SD

File cấu hình:

- Repository: monitoring/prometheus/file_sd/targets.yml
- VM1: /etc/prometheus/file_sd/targets.yml

Kết quả đối chiếu ngày 16/12/2026:

- File targets.yml trên origin/main có nội dung [].
- File targets.yml trên branch của PR #58 có nội dung [].
- Không có khác biệt giữa hai file.
- File targets.yml trên VM1 có cùng mã SHA256 với file trong repository.

SHA256:

```text
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570
```

Theo cấu hình bàn giao của Nhóm 2, VM1, VM2 và VM3 được giữ dưới dạng static targets.

File SD được sử dụng cho các dynamic targets thuộc môi trường Cloud Simulation.

Tại thời điểm kiểm tra, chưa có dynamic target được khai báo trong File SD. Không phát hiện target trùng lặp trong danh sách active targets.

## 4. Xác minh Target Labels

### 4.1. Kết quả kiểm tra

| Job | Host | Site | Rack | Environment | Role |
| --- | --- | --- | --- | --- | --- |
| prometheus | vm-monitoring | site-01 | rack-01 | — | monitoring |
| alertmanager | vm-monitoring | site-01 | rack-01 | — | monitoring |
| blackbox | vm-monitoring | site-01 | rack-01 | Server | monitoring |
| node | vm-monitoring | site-01 | rack-01 | Server | monitoring |
| node | vm-web | site-01 | rack-02 | Server | webserver |
| node | vm-db | site-01 | rack-02 | Server | database |
| mysql | vm-db | site-01 | rack-02 | Data Center Simulation | database |
| blackbox-icmp | vm-web | site-01 | rack-02 | Server | webserver |
| blackbox-icmp | vm-db | site-01 | rack-02 | Server | database |
| blackbox-http | vm-web | site-01 | rack-02 | Data Center Simulation | webserver |
| blackbox-tcp | vm-db | site-01 | rack-02 | Data Center Simulation | database |

Dấu — thể hiện target không có nhãn environment.

### 4.2. Đánh giá

- Tất cả 11 targets đều có nhãn host, site, rack và role.
- Node Exporter và ICMP Probe sử dụng environment="Server".
- HTTP Probe, TCP Probe và MySQL Exporter sử dụng environment="Data Center Simulation".
- Prometheus và Alertmanager không khai báo environment, phù hợp với quy ước dành cho các thành phần monitoring trong Baseline.
- Nhãn instance được giữ theo địa chỉ target trong cấu hình hiện tại.
- Nhãn host được sử dụng để định danh máy và hỗ trợ grouping, inhibition và tương quan cảnh báo.
- Không bổ sung nhãn scenario ở cấp scrape target.


Job `blackbox` tự giám sát Blackbox Exporter tại thời điểm kiểm tra có `environment="Server"`, theo cấu hình đã tích hợp qua PR #56 của Nhóm 2.

Ngày 16/12/2026, Nhóm 1 xác nhận quy ước thành phần monitoring không gắn nhãn environment khi yêu cầu chuẩn hóa nhãn AS-10.

Nhãn environment của job `blackbox` được ghi nhận theo trạng thái cấu hình thực tế. SCRUM-89 chưa thay đổi job này và cần xác nhận lại phạm vi chuẩn hóa với Nhóm 1.


## 5. Kiểm tra tính hợp lệ và đồng bộ cấu hình

### 5.1. Kiểm tra bằng promtool

Thực hiện trên VM1:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Kết quả: SUCCESS.

Các rule files được kiểm tra:

| Rule file | Số rules | Kết quả |
| --- | ---: | --- |
| alert_rules.yml | 16 | SUCCESS |
| ram_simulation_rules.yml | 2 | SUCCESS |
| as03_test_rules.yml | 2 | SUCCESS |
| as04_test_rules.yml | 1 | SUCCESS |
| **Tổng cộng** | **21** | **SUCCESS** |

### 5.2. Đối chiếu repository và VM1

Sử dụng lệnh:

```bash
sudo diff -u -w -B \
  "$HOME/scrum89-prometheus-main.yml" \
  /etc/prometheus/prometheus.yml
```

Kết quả xác nhận phần scrape_configs trên VM1 trùng khớp với cấu hình trong repository.

Khác biệt về nội dung chỉ nằm ở rule_files:

- /etc/prometheus/ram_simulation_rules.yml
- /etc/prometheus/as03_test_rules.yml
- /etc/prometheus/as04_test_rules.yml

Ba file trên đang được khai báo thêm trên VM1 để phục vụ kiểm thử.

SCRUM-89 không thực hiện gỡ bỏ các rule files này nhằm tránh ảnh hưởng đến hoạt động kiểm thử của Nhóm 4.

Không thực hiện ghi đè, restart hoặc reload Prometheus trong quá trình xác minh ngày 16/12/2026.

## 6. Kết quả kiểm tra thực tế

### 6.1. Trạng thái Prometheus Targets

Kết quả kiểm tra khoảng 20:20 ngày 16/12/2026:

| Chỉ số | Kết quả |
| --- | ---: |
| Tổng số active targets | 11 |
| Targets UP | 11 |
| Targets DOWN | 0 |
| Tỷ lệ UP | 100% |

Kết quả xác nhận Prometheus scrape thành công toàn bộ 11 targets tại thời điểm kiểm tra.

### 6.2. Kết quả Blackbox Probe

Kết quả kiểm tra khoảng 20:24 ngày 16/12/2026:

| Job | Host | probe_success | Kết quả |
| --- | --- | ---: | --- |
| blackbox-icmp | vm-web | 1 | PASS |
| blackbox-icmp | vm-db | 1 | PASS |
| blackbox-http | vm-web | 1 | PASS |
| blackbox-tcp | vm-db | 1 | PASS |

Tổng cộng: 4/4 probe thành công.

Lưu ý:

- Trạng thái UP của một Blackbox scrape target chỉ xác nhận Prometheus scrape được Blackbox Exporter.
- Metric probe_success xác nhận kết quả kiểm tra đối tượng được giám sát.
- Kết quả trên phản ánh trạng thái tại thời điểm kiểm tra, không chứng minh kết nối ổn định liên tục.

### 6.3. Kiểm tra kết nối VM2

Trong quá trình xác minh, kết nối giữa VM1 và VM2 có thời điểm không ổn định.

Các hiện tượng ghi nhận:

- ICMP ping thông thường có 100% packet loss.
- HTTP và Node Exporter có thời điểm timeout sau 5 giây.
- Blackbox ICMP và HTTP có thời điểm trả về probe_success = 0.

Kết quả kiểm tra trực tiếp Blackbox Exporter:

| Thời điểm | Probe | Timeout kiểm thử | Duration | Kết quả |
| --- | --- | --- | --- | --- |
| 20:22:26 | ICMP VM2 | 119,5s | 5,1997s | PASS |
| 20:23:11 | ICMP VM2 | 5s | 0,1255s | PASS |
| 20:23:20 | HTTP VM2 | 5s | 1,0320s | PASS, HTTP 200 |

Đến khoảng 20:24, cả bốn Blackbox Probe định kỳ đều trả về probe_success = 1.

Chưa xác định được nguyên nhân gốc của tình trạng kết nối không ổn định. Không thực hiện thay đổi timeout hoặc ngưỡng cảnh báo để xử lý hiện tượng này.

Điều kiện ICMP ổn định tối thiểu một giờ trước khi triển khai IH-1 được theo dõi riêng trong SCRUM-90.


### 6.4. Xác minh Blackbox Timeout

Theo Baseline BL-01.2, probe timeout được xác định là 5 giây, lớn hơn ngưỡng Web response 1 giây và nhỏ hơn scrape timeout 10 giây.

Kết quả kiểm tra API cấu hình Blackbox Exporter trên VM1 cho thấy ba module đang sử dụng chưa khai báo timeout riêng:

- `icmp`.
- `http_2xx`.
- `tcp_connect`.

Các Blackbox jobs trên Prometheus hiện có:

- `scrape_interval: 15s`.
- `scrape_timeout: 10s`.

Trong quá trình debug, timeout 5 giây được thiết lập bằng header `X-Prometheus-Scrape-Timeout-Seconds` với giá trị 5.5.

Kết quả kiểm thử:

| Probe | Timeout kiểm thử | Duration | Kết quả |
| --- | --- | --- | --- |
| ICMP VM2 | 5s | 0,1255s | PASS |
| HTTP VM2 | 5s | 1,0320s | PASS, HTTP 200 |

Kết quả xác nhận hai probe có thể phản hồi thành công trong giới hạn 5 giây tại thời điểm kiểm tra. Tuy nhiên, timeout của các probe định kỳ chưa được cấu hình tường minh theo BL-01.2.

Ngày 16/12/2026, N3-3A xác nhận cần bổ sung `timeout: 5s` cho các module đang sử dụng.

Nội dung này được chuyển cho N3-3A xử lý trong cấu hình Blackbox Exporter. SCRUM-89 ghi nhận sai lệch và không trực tiếp thay đổi cấu hình module.

### 6.5. Chuẩn hóa nhãn cảnh báo AS-10

Ngày 16/12/2026, Nhóm 1 yêu cầu bổ sung các nhãn site, rack và role cho cảnh báo AlertmanagerTelegramNotificationFailure (AS-10), đồng thời loại bỏ nhãn environment theo quy ước dành cho thành phần monitoring.

Theo phản hồi của Nhóm 1, việc thiếu nhãn site và rack khiến cảnh báo AS-10 không xuất hiện khi Dashboard lọc theo rack-01.

File được cập nhật:

- `monitoring/prometheus/alert_rules.yml`.

#### 6.5.1. Nội dung thay đổi

| Label | Trước thay đổi | Sau thay đổi |
| --- | --- | --- |
| severity | warning | warning |
| scenario | AS-10 | AS-10 |
| host | vm-monitoring | vm-monitoring |
| environment | Server | Không khai báo |
| site | Không khai báo | site-01 |
| rack | Không khai báo | rack-01 |
| role | Không khai báo | monitoring |

Cấu hình labels sau thay đổi:

```yaml
labels:
  severity: warning
  scenario: AS-10
  host: vm-monitoring
  site: site-01
  rack: rack-01
  role: monitoring
```

Chỉ thay đổi labels của AS-10. Expression, severity, scenario và annotations được giữ nguyên. Không thay đổi Watchdog hoặc các alert rules khác.

#### 6.5.2. Kiểm tra tính hợp lệ

File candidate được chuyển lên thư mục home trên VM1 để kiểm tra độc lập.

```bash
promtool check rules "$HOME/scrum89-alert-rules-candidate.yml"
```

Kết quả lúc 22:38:55 ngày 16/12/2026 (UTC+7):

- SUCCESS: 16 rules found.
- AS-10 có đầy đủ các nhãn site, rack và role.
- Không còn khai báo nhãn environment trong AS-10.

#### 6.5.3. Unit test

Sử dụng `promtool test rules` với dữ liệu metric giả lập để xác minh logic cảnh báo và tập nhãn đầu ra của AS-10.

```bash
promtool test rules "$HOME/scrum89-as10-test.yml"
```

| Test case | Điều kiện | Kết quả mong đợi | Kết quả |
| --- | --- | --- | --- |
| TC01 | Counter lỗi gửi Telegram tăng | AS-10 firing với đầy đủ labels mới, không có environment | PASS |
| TC02 | Counter lỗi gửi Telegram không tăng | AS-10 không firing | PASS |

Kết quả lúc 22:40:17 ngày 16/12/2026 (UTC+7): SUCCESS, 2/2 test case PASS.

File unit test được lưu trong repository tại:

- `monitoring/prometheus/tests/as10_labels_test.yml`.

Có thể tái hiện kết quả kiểm thử bằng cách chạy lệnh sau từ thư mục gốc repository trên môi trường có cài đặt promtool:

```bash
promtool test rules monitoring/prometheus/tests/as10_labels_test.yml
```

Unit test xác nhận việc chuẩn hóa nhãn không làm thay đổi logic phát hiện lỗi gửi Telegram trong hai trường hợp kiểm thử.

#### 6.5.4. Phạm vi xác minh

Các bước kiểm tra được thực hiện trên file candidate, không thay đổi cấu hình Prometheus đang chạy trên VM1.

Không thay token Telegram, không restart hoặc reload Prometheus.

Kết quả unit test không thay thế kiểm thử nghiệm thu AC22 hoặc kiểm thử bộ lọc Dashboard thực tế.

Việc triển khai chính thức và xác minh cảnh báo AS-10 khi lọc site-01, rack-01 trên Dashboard sẽ được thực hiện sau khi PR được review và merge.

## 7. Các nội dung đối chiếu và theo dõi

| STT | Nội dung | Kết quả đối chiếu | Hướng xử lý |
| --- | --- | --- | --- |
| 1 | Environment của job `blackbox` | Cấu hình tại thời điểm kiểm tra có environment="Server" theo PR #56 | Chưa thay đổi; xác nhận lại quy ước với Nhóm 1 |
| 2 | Timeout của các Blackbox module | Chưa khai báo tường minh timeout 5s theo BL-01.2 | N3-3A xác nhận cần bổ sung; chờ cập nhật |
| 3 | Labels của AS-10 | Thiếu site, rack, role và có environment="Server" | Đã chỉnh sửa candidate theo yêu cầu Nhóm 1; unit test 2/2 PASS; chờ review và triển khai |

SCRUM-89 không thực hiện thay đổi cấu hình module Blackbox Exporter nhằm tránh chồng chéo với phạm vi phụ trách của N3-3A.

Thay đổi Alert Rules trong SCRUM-89 chỉ giới hạn ở việc chuẩn hóa labels của AS-10 theo yêu cầu bổ sung ngày 16/12/2026.

## 8. Evidence

### 8.1. Evidence ngày 15/12/2026

Thư mục: monitoring/evidence/15-12-2026/Scrum-89/

| STT | Evidence | Nội dung |
| --- | --- | --- |
| 01 | [01-scrape-config.png](../../monitoring/evidence/15-12-2026/Scrum-89/01-scrape-config.png) | Cấu hình scrape tại thời điểm kiểm tra ban đầu |
| 02 | [02-blackbox-exporter-target.png](../../monitoring/evidence/15-12-2026/Scrum-89/02-blackbox-exporter-target.png) | Target tự giám sát Blackbox Exporter |
| 03 | [03-prometheus-targets-up.png](../../monitoring/evidence/15-12-2026/Scrum-89/03-prometheus-targets-up.png) | Trạng thái targets ngày 15/12 |
| 04 | [04-promtool-config-validation.png](../../monitoring/evidence/15-12-2026/Scrum-89/04-promtool-config-validation.png) | Kiểm tra cấu hình bằng promtool |

Các evidence ngày 15/12 phản ánh quá trình kiểm tra ban đầu, trước khi đồng bộ lại cấu hình bàn giao mới nhất của Nhóm 2.

### 8.2. Evidence ngày 16/12/2026

Thư mục: monitoring/evidence/16-12-2026/Scrum-89/

| STT | Evidence | Nội dung |
| --- | --- | --- |
| 01 | [01-file-sd-repository-validation.png](../../monitoring/evidence/16-12-2026/Scrum-89/01-file-sd-repository-validation.png) | Đối chiếu File SD giữa main và PR #58 |
| 02 | [02-prometheus-config-validation.png](../../monitoring/evidence/16-12-2026/Scrum-89/02-prometheus-config-validation.png) | Kiểm tra promtool và SHA256 |
| 03 | [03-prometheus-config-diff.png](../../monitoring/evidence/16-12-2026/Scrum-89/03-prometheus-config-diff.png) | Đối chiếu cấu hình repository và VM1 |
| 04 | [04-prometheus-targets-up.png](../../monitoring/evidence/16-12-2026/Scrum-89/04-prometheus-targets-up.png) | Xác nhận 11/11 targets UP |
| 05 | [05-prometheus-target-labels.png](../../monitoring/evidence/16-12-2026/Scrum-89/05-prometheus-target-labels.png) | Xác minh target labels |
| 06 | [06-blackbox-probe-success.png](../../monitoring/evidence/16-12-2026/Scrum-89/06-blackbox-probe-success.png) | Xác nhận 4/4 Blackbox Probe thành công |
| 07 | [07-as10-labels-rule-validation.png](../../monitoring/evidence/16-12-2026/Scrum-89/07-as10-labels-rule-validation.png) | Xác minh labels AS-10 sau thay đổi và promtool check rules thành công |
| 08 | [08-as10-labels-unit-test.png](../../monitoring/evidence/16-12-2026/Scrum-89/08-as10-labels-unit-test.png) | Unit test AS-10 với kết quả 2/2 PASS |

## 9. Kết luận

SCRUM-89 đã thực hiện các nội dung sau:

- Cấu hình Prometheus hợp lệ qua promtool.
- Phần scrape_configs trên VM1 đồng nhất với repository tại thời điểm đối chiếu.
- File SD đồng nhất giữa repository và VM1.
- Giữ nguyên static targets của VM1, VM2 và VM3 theo cấu hình bàn giao của Nhóm 2.
- Xác minh các target labels theo cấu hình hiện có.
- Xác nhận job tự giám sát Blackbox Exporter phục vụ AS-09.
- Ghi nhận 11/11 targets UP và 4/4 Blackbox Probe thành công tại các thời điểm kiểm tra tương ứng.
- Chuẩn hóa labels của AS-10 theo yêu cầu bổ sung của Nhóm 1 ngày 16/12/2026.
- Xác minh file Alert Rules candidate bằng promtool với 16/16 rules hợp lệ.
- Kiểm thử logic và labels đầu ra của AS-10 với kết quả 2/2 unit test PASS.

Không cần khôi phục cấu hình scrape cũ do các nội dung cần thiết đã có trong origin/main.

Nhãn environment của job `blackbox` được ghi nhận theo cấu hình thực tế tại thời điểm kiểm tra và chưa được thay đổi. Quy ước nhãn của job này cần được xác nhận lại với Nhóm 1.

Phát hiện các Blackbox module chưa khai báo timeout 5 giây theo BL-01.2. N3-3A đã xác nhận cần bổ sung và nội dung này được theo dõi riêng trong phần cấu hình Blackbox Exporter.

SCRUM-89 đã hoàn thành xác minh cấu hình scrape, File SD, target labels và kiểm thử candidate chuẩn hóa labels của AS-10.

Cấu hình AS-10 mới chưa được triển khai lên Prometheus chính thức. Việc xác minh trên Dashboard thực tế sẽ được thực hiện sau khi PR #71 được review và merge.

**Trạng thái:** Hoàn thành xác minh và kiểm thử candidate, chờ review PR #71 và triển khai chính thức.