# SCRUM-90 – Cấu hình và kiểm thử Alertmanager Inhibition

- **Nhóm:** N3 – Monitoring
- **Phụ trách:** N3-3C – Lê Minh Đức
- **Thời gian thực hiện:** 15/12 – 17/12/2026
- **Môi trường:** VM1 – Monitoring
- **Trạng thái:** Hoàn thành kiểm thử hồi quy inhibition và Telegram template candidate v3 với 21/21 test case PASS; chưa triển khai cấu hình candidate trên hệ thống chính thức.

## 1. Mục tiêu

- Bổ sung inhibition IH-1 theo Alert Scenarios v0.2.
- Kiểm tra hoạt động của inhibition IH-2 và giới hạn phạm vi áp dụng trong các scenario AS để tránh chặn nhầm cảnh báo không có scenario.
- Xác nhận cảnh báo phụ bị chặn đúng điều kiện và không chặn nhầm cảnh báo ngoài phạm vi.
- Kiểm tra việc bỏ inhibition khi cảnh báo nguyên nhân gốc kết thúc.
- Đảm bảo quá trình kiểm thử không ảnh hưởng đến hệ thống giám sát chính thức.
- Xác minh khả năng gửi thông báo Telegram Firing/Resolved và đối chiếu nội dung thông báo với yêu cầu chức năng.
- Chuẩn hóa dòng tiêu đề thông báo Telegram theo NFR-14 và hiển thị số lượng cảnh báo khi một nhóm có nhiều cảnh báo.

### 1.1. Tài liệu tham chiếu

| Tài liệu | Nội dung liên quan |
|---|---|
| [Alert Scenarios](../requirements/alert-scenarios.md) | Mục 8.1, 8.2, 9.4 và 10 |
| [Baseline](../requirements/baseline.md) | BL-03, BL-13.10, BL-17, BL-18, BL-19 |
| [Functional and Non-functional Requirements](../requirements/requirements-fr-nfr.md) | FR-22, FR-23, FR-24, FR-25, FR-26, NFR-14 |
| [Requirements Traceability Matrix](../requirements/requirements-traceability-matrix.md) | FR-24, AC11 |
| [RD-2 và RD-3 Specification](../design/rd2-rd3-specification.md) | Inhibition và tương quan cảnh báo |
| [Alert Rules](../../monitoring/prometheus/alert_rules.yml) | AS-01 đến AS-10 |

## 2. Rà soát cấu hình hiện tại

Alertmanager chính thức trên VM1 sử dụng phiên bản 0.35.1 và hoạt động tại cổng 9093.

Kết quả kiểm tra cấu hình ban đầu:

- Cấu hình hợp lệ khi kiểm tra bằng `amtool check-config`.
- Có 1 inhibition rule (IH-2).
- Có 2 receivers: `null-receiver` và `telegram-group`.
- Watchdog được định tuyến đến `null-receiver`.
- Chưa có inhibition IH-1.

Cấu hình grouping hiện tại:

| Tham số | Giá trị |
|---|---|
| group_by | alertname, host, severity |
| group_wait | 30s |
| group_interval | 1m |
| repeat_interval | 4h |
| send_resolved | true |

Các tham số grouping, routing, định tuyến receiver và send_resolved được giữ nguyên trong thay đổi của SCRUM-90. Nội dung Telegram message template được cập nhật để đáp ứng yêu cầu về thông tin cảnh báo và định dạng thông báo.

Tại thời điểm kiểm tra, HostDown (AS-04), WebServiceDown (AS-05) và ScrapeTargetFailure (AS-09) trên `vm-web` đều ở trạng thái active. Điều này cho thấy cấu hình hiện tại chưa áp dụng IH-1 để chặn các cảnh báo phụ cùng host.

## 3. Bổ sung inhibition rules

File cấu hình được cập nhật trong repository:

`monitoring/alertmanager/alertmanager.yml`

### 3.1. IH-1 – Host Down chặn cảnh báo phụ

```yaml
- source_matchers:
    - scenario="AS-04"
  target_matchers:
    - scenario=~"AS-05|AS-07|AS-09"
    - role!="monitoring"
  equal: ['host']
```

Khi AS-04 firing, Alertmanager thực hiện inhibition đối với AS-05, AS-07 và AS-09 có cùng nhãn `host`, ngoại trừ cảnh báo có `role="monitoring"`.

Các cảnh báo thuộc host khác hoặc scenario ngoài danh sách trên không bị IH-1 chặn.

Ngày 16/12/2026, Nhóm 1 xác nhận bổ sung matcher `role!="monitoring"` để thể hiện đầy đủ ngoại lệ theo FR-24.

Thay đổi giúp tránh chặn nhầm cảnh báo của thành phần monitoring nếu phạm vi giám sát Host Down được mở rộng trong tương lai.

Nhóm 1 sẽ cập nhật cấu hình mẫu tại Alert Scenarios mục 8.1 tương ứng.

### 3.2. IH-2 – Critical chặn Warning trong phạm vi AS

```yaml
- source_matchers:
    - severity="critical"
    - scenario=~"AS-.+"
  target_matchers:
    - severity="warning"
    - scenario=~"AS-.+"
  equal: ['scenario', 'host']
```

IH-2 chặn cảnh báo Warning khi có cảnh báo Critical cùng scenario và host, với điều kiện cả cảnh báo nguồn và cảnh báo đích đều có scenario phù hợp với biểu thức `AS-.+`.

Trong cấu hình ban đầu và candidate v2, IH-2 chỉ sử dụng severity và điều kiện equal theo scenario, host. Khi cả hai cảnh báo không có nhãn scenario, Alertmanager có thể xem giá trị nhãn bị thiếu là tương đương, dẫn đến nguy cơ inhibition ngoài phạm vi các scenario AS.

Ngày 17/12/2026, theo yêu cầu review của Nhóm 1 tại PR #70, matcher `scenario=~"AS-.+"` được bổ sung vào cả source_matchers và target_matchers.

Thay đổi nhằm tránh chặn nhầm các cảnh báo không thuộc scenario AS, bao gồm HeartbeatStale.

Các test case TC-19, TC-20 và TC-21 được bổ sung để kiểm tra giới hạn scenario của IH-2.

### 3.3. Kiểm tra cấu hình

File cấu hình từ repository được sao chép sang VM1 dưới dạng candidate riêng để kiểm tra bằng `amtool check-config`.

Kết quả:

- SUCCESS.
- 2 inhibition rules.
- 2 receivers.
- 0 templates.

Cấu hình candidate chưa được áp dụng vào `/etc/alertmanager/alertmanager.yml`.

Ngày 16/12/2026, cấu hình candidate v2 được kiểm tra lại sau khi bổ sung matcher loại trừ monitoring và Telegram message template.

Kết quả `amtool check-config`:

- SUCCESS.
- 2 inhibition rules.
- 2 receivers.
- 0 templates bên ngoài (Telegram template được khai báo trực tiếp trong cấu hình).

Candidate v2 chưa được áp dụng lên Alertmanager chính thức.

Ngày 17/12/2026, cấu hình candidate v3 được kiểm tra lại sau khi cập nhật IH-2 và chuẩn hóa dòng tiêu đề Telegram theo NFR-14.

File candidate trên VM1: `~/scrum90-alertmanager-candidate-v3.yml`.

Kết quả `amtool check-config`:

- SUCCESS.
- 2 inhibition rules.
- 2 receivers.
- 0 templates bên ngoài.

Kiểm tra nội dung cấu hình xác nhận:

- IH-1 giữ nguyên matcher loại trừ monitoring.
- IH-2 có matcher `scenario=~"AS-.+"` ở cả source_matchers và target_matchers.
- Telegram message template có dòng tiêu đề theo NFR-14.
- Số lượng cảnh báo được hiển thị khi nhóm có nhiều hơn một cảnh báo.

Candidate v3 chưa được áp dụng lên Alertmanager chính thức.

## 4. Môi trường kiểm thử

Để không ảnh hưởng đến các nhóm đang sử dụng môi trường chung, một instance Alertmanager độc lập được tạo trên VM1.

| Thành phần | Giá trị |
|---|---|
| Alertmanager chính thức | Port 9093 |
| Alertmanager kiểm thử | 127.0.0.1:19093 |
| Inhibition rules kiểm thử | IH-1 và IH-2 |
| Receiver kiểm thử | test-null |
| Phương thức gửi cảnh báo | POST /api/v2/alerts |
| Phương thức kiểm tra | GET /api/v2/alerts |

Các cảnh báo giả lập được gửi trực tiếp vào API của instance kiểm thử. Không dừng máy chủ, không dừng dịch vụ MySQL hoặc Nginx và không gửi thông báo kiểm thử đến Telegram.

Các trường được sử dụng để đánh giá kết quả gồm:

- `alertname`, `scenario`, `host`, `severity`.
- `fingerprint`.
- `status.state`.
- `status.inhibitedBy`.

Trạng thái `suppressed` kết hợp với fingerprint trong `inhibitedBy` được sử dụng để xác nhận cảnh báo bị inhibition bởi đúng cảnh báo nguồn.

Trong quá trình kiểm thử, VM1 khởi động lại khiến instance kiểm thử và dữ liệu tạm trong `/tmp` không còn tồn tại. Môi trường kiểm thử được khôi phục trong thư mục home, kiểm tra lại đủ 2 inhibition rules và tiếp tục từ TC-06.

### 4.1. Môi trường kiểm thử hồi quy ngày 16/12

Một instance Alertmanager độc lập mới được tạo từ cấu hình candidate v2.

| Thành phần | Giá trị |
|---|---|
| Alertmanager version | 0.35.1 |
| Thư mục kiểm thử | ~/scrum90-inhibition-v2.Hbod5b |
| Địa chỉ kiểm thử | 127.0.0.1:19093 |
| PID kiểm thử | 4790 |
| PID Alertmanager chính thức | 1037 |
| Receiver | test-null |
| Inhibition rules | IH-1 v2 và IH-2 |
| Script kiểm thử | test_inhibition.py |
| File kết quả | inhibition-test-results.txt |

Cấu hình kiểm thử được tạo bằng cách lấy trực tiếp phần `inhibit_rules` từ candidate v2 và sử dụng receiver `test-null`.

Cả Alertmanager chính thức và instance kiểm thử đều trả về OK tại readiness endpoint.

Script Python gửi cảnh báo giả lập qua API, kiểm tra trạng thái và danh sách `inhibitedBy`, sau đó resolve các cảnh báo của từng test case.

Quá trình kiểm thử không gửi thông báo đến Telegram và không thay đổi cấu hình Alertmanager chính thức.

### 4.2. Môi trường kiểm thử hồi quy ngày 17/12

Một instance Alertmanager độc lập được tạo từ phần inhibit_rules của candidate v3 để kiểm thử lại toàn bộ các tình huống inhibition.

| Thành phần | Giá trị |
|---|---|
| Alertmanager version | 0.35.1 |
| Thư mục kiểm thử | ~/scrum90-inhibition-v3.WfjehA |
| Địa chỉ kiểm thử | 127.0.0.1:19093 |
| PID kiểm thử | 5457 |
| PID Alertmanager chính thức | 1041 |
| Receiver | test-null |
| Inhibition rules | IH-1 v2 và IH-2 v3 |
| Script kiểm thử | test_inhibition.py |
| File kết quả | inhibition-test-results.txt |

Cấu hình kiểm thử sử dụng trực tiếp phần inhibit_rules từ candidate v3 và receiver test-null.

Cả hai instance Alertmanager đều trả về OK tại readiness endpoint trước khi kiểm thử.

Script kiểm thử được cập nhật để:

- Xác nhận cảnh báo nguồn ở trạng thái active trước khi đánh giá inhibition.
- Kiểm tra trạng thái cảnh báo đích qua nhiều lần truy vấn liên tiếp.
- Đối chiếu danh sách inhibitedBy với cảnh báo nguồn.
- Không tạo nhãn scenario đối với các cảnh báo giả lập không có scenario.
- Resolve các cảnh báo sau mỗi test case.

Quá trình kiểm thử sử dụng cảnh báo giả lập, không gửi thông báo đến Telegram và không thay đổi cấu hình Alertmanager chính thức.

## 5. Kết quả kiểm thử

| Test case | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| TC-01 | AS-04 và AS-05 cùng host | AS-05 suppressed | PASS |
| TC-02 | AS-04 và AS-07 cùng host | AS-07 suppressed | PASS |
| TC-03 | AS-04 và AS-09 cùng host | AS-09 suppressed | PASS |
| TC-04 | AS-04 và AS-05 khác host | Cả hai active | PASS |
| TC-05 | AS-07 firing độc lập | AS-07 active | PASS |
| TC-06 | Critical và Warning cùng scenario, cùng host | Warning suppressed | PASS |
| TC-07 | AS-04 resolved, AS-05 vẫn firing | AS-05 chuyển từ suppressed sang active | PASS |
| TC-08 | Critical và Warning cùng scenario, khác host | Không inhibition | PASS |
| TC-09 | Critical và Warning khác scenario, cùng host | Không inhibition | PASS |
| TC-10 | AS-04 và AS-06 cùng host | AS-06 active | PASS |
| TC-11 | AS-04 và AS-08 cùng host | AS-08 active | PASS |

**Tổng kết ngày 15/12: 11/11 test case PASS trong môi trường kiểm thử độc lập với candidate ban đầu.**

### 5.1. Kết quả IH-1

- AS-04 chặn đúng AS-05, AS-07 và AS-09 cùng host.
- Các cảnh báo thuộc host khác không bị chặn.
- AS-07 vẫn active khi không có AS-04.
- AS-06 và AS-08 không thuộc phạm vi target matcher của IH-1.

TC-10 và TC-11 kiểm tra giới hạn matcher bằng dữ liệu giả lập, không đại diện cho sự cố mất kết nối máy chủ thực tế.

### 5.2. Kết quả IH-2

- Critical chặn Warning cùng scenario và host.
- Warning không bị chặn khi khác host hoặc khác scenario.
- Việc bổ sung IH-1 không làm thay đổi kết quả kiểm thử IH-2.

### 5.3. Kiểm tra bỏ inhibition

Trong TC-07, trước khi HostDown kết thúc:

- HostDown có trạng thái active.
- WebServiceDown có trạng thái suppressed.
- Fingerprint của HostDown: `2c7d0519451e1b7b`.
- Fingerprint của WebServiceDown: `4dad74e198ed838f`.

Sau khi chỉ resolve HostDown:

- Còn 1 cảnh báo firing là WebServiceDown.
- WebServiceDown chuyển sang trạng thái active.
- `inhibitedBy` trở thành danh sách rỗng.
- Fingerprint của WebServiceDown không thay đổi.

Kết quả xác nhận việc bỏ inhibition khi cảnh báo nguồn kết thúc.

### 5.4. Kiểm thử hồi quy inhibition v2 ngày 16/12

Sau khi bổ sung matcher `role!="monitoring"`, thực hiện kiểm thử hồi quy 11 nhóm tình huống trước đó và bổ sung TC-18 theo yêu cầu của Nhóm 1. Trong lần kiểm thử này, TC-04 sử dụng AS-07 thay cho AS-05 để xác minh nguyên tắc không inhibition giữa các host khác nhau.

| Test case | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| TC-01 | AS-04 và AS-05 cùng host | Inhibited | PASS |
| TC-02 | AS-04 và AS-07 cùng host | Inhibited | PASS |
| TC-03 | AS-04 và AS-09 cùng host | Inhibited | PASS |
| TC-04 | AS-04 và AS-07 khác host | Active | PASS |
| TC-05 | AS-07 firing độc lập | Active | PASS |
| TC-06 | Critical và Warning cùng scenario, cùng host | Inhibited | PASS |
| TC-07 | AS-04 resolved, AS-05 vẫn firing | Giải phóng inhibition | PASS |
| TC-08 | Critical và Warning khác host | Active | PASS |
| TC-09 | Critical và Warning khác scenario | Active | PASS |
| TC-10 | AS-04 và AS-06 cùng host | Active | PASS |
| TC-11 | AS-04 và AS-08 cùng host | Active | PASS |
| TC-18 | AS-04 và AS-09 cùng host, AS-09 có role monitoring | Active | PASS |

Trong bảng trên, Inhibited biểu thị cảnh báo có danh sách `inhibitedBy` không rỗng.

Kết quả kiểm thử TC-18:

- Alertname: ScrapeTargetFailure.
- Scenario: AS-09.
- Host: vm-web.
- Severity: warning.
- Role: monitoring.
- Expected: active.
- Actual: active.
- InhibitedBy: [].
- Result: PASS.

TC-18 sử dụng dữ liệu giả lập để kiểm tra ngoại lệ monitoring, không đại diện cho một target monitoring thực tế trên VM2.

Tổng kết:

- Tổng số test case inhibition: 12.
- PASS: 12.
- FAIL: 0.

Việc bổ sung ngoại lệ monitoring không làm thay đổi kết quả của các test case hồi quy đã thực hiện.

TC-18 xác nhận cảnh báo không bị inhibition, chưa xác nhận thông báo được gửi đến Telegram thực tế.

### 5.5. Kiểm thử hồi quy inhibition v3 ngày 17/12

Sau khi bổ sung matcher scenario vào IH-2, thực hiện lại 12 test case inhibition của candidate v2 và bổ sung 3 test case kiểm tra giới hạn scenario.

| Test case | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| TC-01 | AS-04 và AS-05 cùng host | Inhibited | PASS |
| TC-02 | AS-04 và AS-07 cùng host | Inhibited | PASS |
| TC-03 | AS-04 và AS-09 cùng host | Inhibited | PASS |
| TC-04 | AS-04 và AS-07 khác host | Active | PASS |
| TC-05 | AS-07 firing độc lập | Active | PASS |
| TC-06 | Critical và Warning cùng AS-01, cùng host | Inhibited | PASS |
| TC-07 | AS-04 resolved, AS-05 vẫn firing | Giải phóng inhibition | PASS |
| TC-08 | Critical và Warning khác host | Active | PASS |
| TC-09 | Critical và Warning khác scenario | Active | PASS |
| TC-10 | AS-04 và AS-06 cùng host | Active | PASS |
| TC-11 | AS-04 và AS-08 cùng host | Active | PASS |
| TC-18 | AS-04 và AS-09 cùng host, AS-09 có role monitoring | Active | PASS |
| TC-19 | Critical và HeartbeatStale cùng host, cả hai không có scenario | HeartbeatStale active | PASS |
| TC-20 | Critical có AS-01, Warning không có scenario, cùng host | Warning active | PASS |
| TC-21 | Critical không có scenario, Warning có AS-01, cùng host | Warning active | PASS |

#### Kết quả TC-19 – Ngoại lệ HeartbeatStale

Cảnh báo nguồn:

- Alertname: SyntheticCritical.
- Host: vm-web.
- Role: webserver.
- Severity: critical.
- Không có nhãn scenario.
- Trạng thái: active.

Cảnh báo đích:

- Alertname: HeartbeatStale.
- Host: vm-web.
- Role: webserver.
- Severity: warning.
- Không có nhãn scenario.

Kết quả:

- Expected: active.
- Actual: active.
- InhibitedBy: [].
- Result: PASS.

TC-19 xác nhận cảnh báo Critical không có scenario không chặn HeartbeatStale cùng host theo cấu hình IH-2 v3.

#### Kết quả TC-20 và TC-21 – Giới hạn scenario

Cả hai test case đều xác nhận cảnh báo nguồn đang active và cảnh báo đích không bị inhibition khi một trong hai cảnh báo không có scenario.

Kết quả:

- TC-20: active, InhibitedBy: [], PASS.
- TC-21: active, InhibitedBy: [], PASS.

Hai test case này kiểm tra hành vi tại giới hạn scenario của cấu hình hoàn chỉnh, bao gồm cả điều kiện equal theo scenario và host.

#### Tổng kết kiểm thử inhibition v3

- Thời gian bắt đầu: 18:57:34 ngày 17/12/2026 (UTC+7).
- Thời gian kết thúc: 18:59:06 ngày 17/12/2026 (UTC+7).
- Tổng số test case: 15.
- PASS: 15.
- FAIL: 0.
- Exit code: 0.

Việc cập nhật IH-2 không làm thay đổi kết quả kiểm thử hồi quy IH-1 và các tình huống IH-2 trong phạm vi AS.

Kết quả TC-19, TC-20 và TC-21 xác nhận hành vi không inhibition đối với các trường hợp không có scenario đã kiểm thử.

Các kết quả trên sử dụng cảnh báo giả lập và chưa thay thế kiểm thử tích hợp trên hệ thống chính thức.

## 6. Kiểm tra điều kiện triển khai IH-1

Theo Alert Scenarios, cần xác minh ICMP probe ổn định tối thiểu 1 giờ trước khi bật IH-1 trên hệ thống chính thức.

### 6.1. Kết quả kiểm tra ban đầu

| Host | probe_success | Tỷ lệ thành công trong 1 giờ | Số mẫu |
|---|---:|---:|---:|
| vm-web | 0 | 0% | 239 |
| vm-db | 1 | 100% | 240 |

VM2 đang tắt tại thời điểm kiểm tra. Do đó, kết quả 0% của `vm-web` không đủ cơ sở để kết luận ICMP probe không ổn định.

### 6.2. Kết quả kiểm tra sau khi VM2 phục hồi

Sau khi VM2 hoạt động trở lại, thực hiện kiểm tra bằng các biểu thức PromQL:

```promql
probe_success{job="blackbox-icmp"}

min_over_time(probe_success{job="blackbox-icmp"}[1h])

100 * avg_over_time(probe_success{job="blackbox-icmp"}[1h])

count_over_time(probe_success{job="blackbox-icmp"}[1h])
```

Kết quả:

| Host | probe_success | Giá trị nhỏ nhất trong 1 giờ | Tỷ lệ thành công trong 1 giờ | Số mẫu |
|---|---:|---:|---:|---:|
| vm-web | 1 | 0 | 85.71% | 224 |
| vm-db | 1 | 1 | 100% | 223 |

Cả hai ICMP target đều có `probe_success = 1` tại thời điểm kiểm tra.

Trong khoảng thời gian 1 giờ gần nhất, `vm-web` có 192 mẫu thành công và 32 mẫu thất bại. Khoảng thời gian này bao gồm thời điểm VM2 đang tắt.

Với scrape interval 15s, số mẫu kỳ vọng trong 1 giờ là khoảng 240. Số mẫu thực tế thấp hơn kỳ vọng; VM1 đã khởi động lại trong quá trình thực hiện, nhưng chưa xác minh đầy đủ nguyên nhân của toàn bộ khoảng trống dữ liệu.

Kết quả xác nhận khả năng kết nối ICMP đã phục hồi, nhưng chưa đủ cơ sở xác nhận điều kiện ổn định liên tục tối thiểu 1 giờ.

### 6.3. Trạng thái Alertmanager sau khi VM2 phục hồi

Kiểm tra API `/api/v2/alerts` của Alertmanager chính thức.

Kết quả:

- HostDown (AS-04) trên `vm-web` không còn xuất hiện trong danh sách cảnh báo.
- WebServiceDown (AS-05) trên `vm-web` không còn xuất hiện trong danh sách cảnh báo.
- ScrapeTargetFailure (AS-09) trên `vm-web` không còn xuất hiện trong danh sách cảnh báo.
- Chỉ còn cảnh báo Watchdog trên `vm-monitoring` ở trạng thái active.
- Tổng số cảnh báo trả về: 1.

Kết quả phù hợp với trạng thái phục hồi của VM2. Việc các cảnh báo không còn xuất hiện trong API không được sử dụng riêng lẻ để kết luận Telegram đã nhận thông báo Resolved.

### 6.4. Thống nhất điều kiện triển khai với Nhóm 1

Ngày 16/12/2026, Nhóm 1 xác nhận:

- Bổ sung matcher `role!="monitoring"` vào target_matchers của IH-1 theo FR-24.
- Bổ sung test case AS-09 có role monitoring cùng host với AS-04 đang firing.
- Giữ nguyên yêu cầu xác minh ICMP ổn định tối thiểu 1 giờ trước khi triển khai IH-1 trên VM1.

Matcher loại trừ monitoring đã được bổ sung và kiểm thử thành công trong TC-18.

### 6.5. Kiểm tra lại ICMP ngày 16/12

Thực hiện kiểm tra ICMP trong khoảng 1 giờ gần nhất vào khoảng 21:08 ngày 16/12/2026.

| Host | probe_success | Giá trị nhỏ nhất trong 1 giờ | Tỷ lệ thành công | Số mẫu |
|---|---:|---:|---:|---:|
| vm-web | 1 | 0 | 72.05% | 229 |
| vm-db | 1 | 1 | 100% | 231 |

Trong 229 mẫu của vm-web có 165 mẫu thành công và 64 mẫu thất bại.

Sử dụng biểu thức PromQL để xác định thời điểm mẫu ICMP thất bại gần nhất:

max_over_time((timestamp(probe_success{job="blackbox-icmp",host="vm-web"} == 0))[1h:15s])

Kết quả:

- Thời điểm thất bại gần nhất: 20:40:00 ngày 16/12/2026 (UTC+7).
- Thời gian đã trôi qua tại thời điểm kiểm tra: khoảng 28 phút.
- Chưa đáp ứng điều kiện ổn định tối thiểu 1 giờ.

Cả hai ICMP target đã phục hồi tại thời điểm kiểm tra, nhưng chưa đủ cơ sở xác nhận kết nối ổn định liên tục.

Nguyên nhân của các lần mất kết nối và khoảng trống dữ liệu chưa được xác minh đầy đủ.

Tiếp tục theo dõi ICMP trước khi quyết định triển khai IH-1.

### 6.6. Xác nhận điều kiện ổn định ICMP trước triển khai

Thực hiện kiểm tra lại vào lúc 21:48:42 ngày 16/12/2026 (UTC+7).

| Host | probe_success | Giá trị nhỏ nhất trong 1 giờ | Tỷ lệ thành công | Số mẫu | Giá trị nhỏ nhất của up |
|---|---:|---:|---:|---:|---:|
| vm-web | 1 | 1 | 100% | 240 | 1 |
| vm-db | 1 | 1 | 100% | 240 | 1 |

Kết quả:

- Cả hai ICMP target đều có probe_success = 1.
- Không ghi nhận mẫu ICMP thất bại trong cửa sổ 1 giờ.
- Tỷ lệ thành công của cả hai target đạt 100%.
- Số mẫu thực tế đạt 240/240 mẫu kỳ vọng với scrape interval 15s.
- Không ghi nhận mẫu scrape thất bại trong cửa sổ kiểm tra.

Kết quả xác nhận ICMP probe của VM2 và VM3 đáp ứng điều kiện ổn định tối thiểu 1 giờ theo Alert Scenarios và yêu cầu triển khai IH-1 của Nhóm 1.

Đánh giá: PASS.

Điều kiện về độ ổn định ICMP đã được đáp ứng tại thời điểm kiểm tra. Tuy nhiên, cấu hình candidate vẫn chưa được triển khai lên Alertmanager chính thức do cần hoàn thành review và merge theo P-31.

Cần kiểm tra lại trạng thái ICMP ngay trước thời điểm triển khai chính thức.

## 7. Dọn môi trường kiểm thử

Sau khi hoàn thành 11 test case, instance Alertmanager kiểm thử được dừng riêng bằng PID đã xác minh.

Kết quả sau khi dọn:

- Port 19093 không còn listener.
- Alertmanager chính thức vẫn active.
- Port 9093 vẫn LISTEN.
- Cấu hình chính thức kiểm tra bằng amtool: SUCCESS.
- Cấu hình chính thức vẫn có 1 inhibition rule và 2 receivers.
- Readiness endpoint trả về OK.

Thư mục cấu hình và log kiểm thử được giữ lại trong home để phục vụ đối chiếu khi cần.

### 7.1. Dọn môi trường kiểm thử v2 ngày 16/12

Sau khi hoàn thành 12/12 test case inhibition, tiến trình Alertmanager kiểm thử PID 4790 được xác minh và dừng riêng.

Kết quả:

- Port 19093 không còn listener.
- Alertmanager chính thức PID 1037 vẫn hoạt động tại port 9093.
- Service status: active.
- Readiness: OK.
- amtool check-config: SUCCESS.
- Cấu hình chính thức vẫn có 1 inhibition rule và 2 receivers.

Thư mục kiểm thử v2, script Python và file kết quả được giữ lại trong home để phục vụ đối chiếu.

Không triển khai hoặc reload cấu hình candidate lên Alertmanager chính thức.

### 7.2. Dọn môi trường kiểm thử v3 ngày 17/12

Sau khi hoàn thành 15/15 test case inhibition, instance Alertmanager kiểm thử v3 được dừng riêng.

Kiểm tra lại lúc 19:03:37 ngày 17/12/2026 (UTC+7).

Kết quả:

- Port 19093 không còn listener.
- Alertmanager chính thức PID 1041 vẫn hoạt động tại port 9093.
- Service status: active.
- Readiness: OK.
- amtool check-config: SUCCESS.
- Cấu hình chính thức vẫn có 1 inhibition rule và 2 receivers.

Thư mục kiểm thử v3, script Python và file kết quả được giữ lại trong home để phục vụ đối chiếu.

Không triển khai hoặc reload cấu hình candidate lên Alertmanager chính thức.

## 8. Xác minh thông báo Telegram thực tế

### 8.1. Phương pháp xác minh

Sử dụng lịch sử thông báo thực tế trong nhóm Telegram HKDN Monitoring Alerts ngày 15/12/2026 để kiểm tra khả năng gửi cảnh báo và thông báo phục hồi của Alertmanager.

Không chủ động tạo thêm sự cố trên các VM trong quá trình thu thập minh chứng.

Các thông báo được đối chiếu theo tên cảnh báo, host, scenario, severity, job và trạng thái Firing/Resolved.

### 8.2. Kết quả thu thập thông báo

| Scenario | Alertname | Host | Severity | Job | Firing | Resolved |
|---|---|---|---|---|---|---|
| AS-04 | HostDown | vm-web | critical | blackbox-icmp | 18:04:16 | 18:08:16 |
| AS-05 | WebServiceDown | vm-web | critical | blackbox-http | 18:04:18 | 18:12:18 |
| AS-07 | MySQLUnavailable | vm-db | critical | blackbox-tcp | 21:07:19 | 21:13:25 |
| AS-09 | ScrapeTargetFailure | vm-db | warning | node | 21:13:25 | 21:14:25 |

Các mốc thời gian trong bảng là thời điểm gửi thông báo Telegram ngày 15/12/2026, theo múi giờ UTC+7.

Đối với AS-09, thông báo lúc 21:13:25 có cả trạng thái Firing của job `node` và Resolved của job `mysql`. Minh chứng được đối chiếu theo cùng job `node`.

Các mốc thời gian gửi tin nhắn không được sử dụng thay cho `startsAt` và `endsAt` để tính thời lượng sự cố hoặc độ trễ gửi cảnh báo.

### 8.3. Đánh giá nội dung thông báo

Đối chiếu nội dung Telegram với FR-22, FR-23 và chức năng 20:

| Nội dung kiểm tra | Kết quả |
|---|---|
| Tên cảnh báo (alertname) | Có |
| Tên máy chủ (host) | Có |
| Mức độ cảnh báo (severity) | Có |
| Thời điểm phát sinh cảnh báo (startsAt) | Chưa hiển thị tường minh |
| Trạng thái Firing | Có |
| Trạng thái Resolved | Có |
| Scenario | Có |
| Summary và Description | Có |
| Đường dẫn nguồn Prometheus | Có |

Các thông báo thu thập được xác nhận khả năng gửi Telegram khi cảnh báo phát sinh và phục hồi.

Tuy nhiên, thời gian gửi tin nhắn Telegram không đồng nghĩa với thời điểm bắt đầu cảnh báo. Do đó, chưa đủ cơ sở xác nhận đáp ứng đầy đủ yêu cầu nội dung của chức năng 20.

Nhãn `environment` của AS-04 trên vm-web là `Server`, trong khi AS-05 trên cùng host sử dụng `Data Center Simulation`.

Sự khác biệt này phù hợp với cách phân loại environment theo từng loại probe trong cấu hình scrape đã được đối chiếu tại SCRUM-89.

### 8.4. Phạm vi kết quả

Các thông báo Telegram được thu thập khi Alertmanager chính thức chưa áp dụng IH-1.

AS-04 và AS-05 trên `vm-web` có thông báo Firing được gửi gần nhau, minh họa tình trạng nhiều cảnh báo cùng host được gửi trước khi triển khai IH-1.

Kết quả này được sử dụng làm minh chứng gửi thông báo Telegram và dữ liệu đối chiếu trước khi triển khai inhibition.

Kết quả không thay thế kiểm thử tích hợp IH-1 hoặc nghiệm thu AC11.

Dữ liệu JSON xuất từ Telegram là lịch sử thông báo, không phải webhook payload gốc của Alertmanager phục vụ dịch vụ tương quan cảnh báo.

### 8.5. Bổ sung Telegram message template

Từ kết quả đối chiếu thông báo thực tế, nội dung Telegram được cập nhật trong file `monitoring/alertmanager/alertmanager.yml` để bổ sung thời điểm phát sinh cảnh báo theo FR-22 và chức năng 20.

Các thay đổi:

- Sử dụng parse_mode HTML.
- Giữ nội dung Labels và Annotations.
- Bổ sung StartsAt cho từng cảnh báo Firing và Resolved.
- Bổ sung EndsAt cho từng cảnh báo Resolved.
- Giữ đường dẫn Source khi GeneratorURL tồn tại.
- Giữ nguyên send_resolved và các tham số grouping hiện tại.

Template được khai báo trực tiếp trong cấu hình Alertmanager, không sử dụng file template bên ngoài.

### 8.6. Kiểm thử Telegram message template

Sử dụng `amtool template render` với dữ liệu JSON giả lập và chế độ HTML để kiểm tra nội dung thông báo.

| Test case | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| TC-12 | Một cảnh báo Firing | Hiển thị StartsAt, không hiển thị EndsAt | PASS |
| TC-13 | Một cảnh báo Resolved | Hiển thị StartsAt và EndsAt | PASS |
| TC-14 | Nhiều cảnh báo Firing | Hiển thị thông tin riêng của từng cảnh báo | PASS |
| TC-15 | Firing và Resolved trong cùng thông báo | Phân tách đúng hai trạng thái | PASS |
| TC-16 | Labels và Annotations chứa ký tự đặc biệt | Ký tự được escape khi render HTML | PASS |
| TC-17 | Không có GeneratorURL | Không hiển thị Source | PASS |

Tổng kết: 6/6 test case Telegram template PASS.

Kết quả xác nhận khả năng render nội dung thông báo từ dữ liệu giả lập.

Chưa xác nhận việc gửi và hiển thị template mới trên Telegram thực tế do candidate chưa được triển khai.

Các timestamp trong dữ liệu kiểm thử được sử dụng để xác minh định dạng và nội dung template, không đại diện cho thời điểm phát sinh sự cố thực tế.

### 8.7. Chuẩn hóa Telegram message template theo NFR-14

Ngày 17/12/2026, theo yêu cầu review của Nhóm 1 tại PR #70, dòng tiêu đề Telegram được cập nhật theo định dạng:

```text
[STATUS][SEVERITY] Alertname – Host
```

Khi một nhóm có nhiều hơn một cảnh báo, bổ sung số lượng cảnh báo vào cuối tiêu đề:

```text
[STATUS][SEVERITY] Alertname – Host (N cảnh báo)
```

Dòng tiêu đề được khai báo trong Telegram message template:

```gotemplate
<b>[{{ .Status | toUpper }}][{{ .CommonLabels.severity | toUpper }}] {{ .CommonLabels.alertname }} – {{ .CommonLabels.host }}{{ if gt (len .Alerts) 1 }} ({{ len .Alerts }} cảnh báo){{ end }}</b>
```

Các thông tin alertname, host và severity được lấy từ CommonLabels, phù hợp với cấu hình group_by hiện tại.

Các thay đổi:

- Hiển thị Status và Severity bằng chữ in hoa.
- Hiển thị Alertname và Host trên dòng tiêu đề.
- Hiển thị số lượng cảnh báo khi nhóm có nhiều hơn một cảnh báo.
- Tách dòng tiêu đề khỏi các section Alerts Firing và Alerts Resolved.
- Giữ nguyên Labels, StartsAt, EndsAt, Annotations và Source.
- Giữ nguyên parse_mode HTML, send_resolved và các tham số grouping.

Template được khai báo trực tiếp trong cấu hình candidate v3.

### 8.8. Kiểm thử hồi quy Telegram template v3 ngày 17/12

Sử dụng lại 6 test case Telegram template đã thực hiện trước đó.

Dữ liệu kiểm thử được sao chép sang thư mục `~/scrum90-telegram-test-v3` và cập nhật CommonLabels dựa trên các nhãn có cùng giá trị trong toàn bộ cảnh báo của từng nhóm.

Đối với TC-14 và TC-15, nhãn job không thuộc CommonLabels do các cảnh báo có giá trị job khác nhau.

Template được trích xuất trực tiếp từ file `~/scrum90-alertmanager-candidate-v3.yml`.

Sử dụng `amtool template render` với chế độ HTML và script `test_telegram_template.py` để tự động kiểm tra kết quả.

| Test case | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| TC-12 | Một cảnh báo Firing | Tiêu đề FIRING, không hiển thị số lượng | PASS |
| TC-13 | Một cảnh báo Resolved | Tiêu đề RESOLVED, có StartsAt và EndsAt | PASS |
| TC-14 | Nhiều cảnh báo Firing | Tiêu đề có (2 cảnh báo), đủ hai cảnh báo | PASS |
| TC-15 | Firing và Resolved trong cùng nhóm | Tiêu đề FIRING, có (2 cảnh báo), đủ hai section | PASS |
| TC-16 | Ký tự đặc biệt trong dữ liệu | HTML escaping của test_label thành công | PASS |
| TC-17 | Không có GeneratorURL | Không hiển thị Source | PASS |

Kết quả tiêu đề:

```text
TC-12: [FIRING][CRITICAL] HostDown – vm-web
TC-13: [RESOLVED][CRITICAL] HostDown – vm-web
TC-14: [FIRING][WARNING] ScrapeTargetFailure – vm-db (2 cảnh báo)
TC-15: [FIRING][WARNING] ScrapeTargetFailure – vm-db (2 cảnh báo)
TC-16: [FIRING][CRITICAL] HostDown – vm-web
TC-17: [FIRING][CRITICAL] HostDown – vm-web
```

Các điều kiện kiểm tra tự động:

- Tiêu đề đúng định dạng và nội dung mong đợi.
- Hiển thị đúng section Alerts Firing và Alerts Resolved.
- Số lượng Labels, StartsAt, EndsAt và Annotations phù hợp với dữ liệu kiểm thử.
- Số lượng Source phù hợp với GeneratorURL.
- Tiêu đề nằm trên dòng riêng biệt.
- HTML escaping đối với test_label trong TC-16.
- Không hiển thị Source trong TC-17.

Tổng kết:

- Thời gian kiểm thử: 19:13:11 ngày 17/12/2026 (UTC+7).
- Python syntax validation: PASS.
- Tổng số test case: 6.
- PASS: 6.
- FAIL: 0.
- Exit code: 0.

Kết quả render HTML của từng test case và file `telegram-test-results.txt` được lưu trong thư mục kiểm thử v3.

Kết quả xác nhận template v3 đáp ứng định dạng tiêu đề NFR-14 trong các tình huống giả lập đã kiểm thử.

Chưa xác nhận khả năng gửi và hiển thị template v3 trên Telegram thực tế do cấu hình candidate chưa được triển khai.

## 9. Minh chứng

### 9.1. Minh chứng ngày 15/12/2026

| STT | Minh chứng | Nội dung |
|---|---|---|
| 01 | [Alertmanager config validation](../../monitoring/evidence/15-12-2026/Scrum-90/01-alertmanager-config-validation.png) | Phiên bản, service và cấu hình ban đầu |
| 02 | [Inhibition config before](../../monitoring/evidence/15-12-2026/Scrum-90/02-inhibition-config-before.png) | Cấu hình trước khi bổ sung IH-1 |
| 03 | [Active alerts before inhibition](../../monitoring/evidence/15-12-2026/Scrum-90/03-active-alerts-before-inhibition.png) | Cảnh báo active trên hệ thống chính thức |
| 04 | [ICMP stability check](../../monitoring/evidence/15-12-2026/Scrum-90/04-icmp-stability-check.png) | Kiểm tra ICMP trong 1 giờ |
| 05 | [IH-1 config validation](../../monitoring/evidence/15-12-2026/Scrum-90/05-alertmanager-ih1-config-validation.png) | Candidate có 2 inhibition rules |
| 06 | [Isolated test environment](../../monitoring/evidence/15-12-2026/Scrum-90/06-isolated-alertmanager-test-environment.png) | Instance kiểm thử độc lập |
| 07 | [TC-01](../../monitoring/evidence/15-12-2026/Scrum-90/07-tc01-hostdown-inhibits-webdown.png) | AS-04 chặn AS-05 |
| 08 | [TC-02 và TC-03](../../monitoring/evidence/15-12-2026/Scrum-90/08-tc02-tc03-hostdown-inhibits-mysql-scrape.png) | AS-04 chặn AS-07 và AS-09 |
| 09 | [TC-04](../../monitoring/evidence/15-12-2026/Scrum-90/09-tc04-different-hosts-no-inhibition.png) | Không inhibition khác host |
| 10 | [TC-05](../../monitoring/evidence/15-12-2026/Scrum-90/10-tc05-independent-mysql-no-inhibition.png) | AS-07 firing độc lập |
| 11 | [TC-06](../../monitoring/evidence/15-12-2026/Scrum-90/11-tc06-critical-inhibits-warning.png) | Critical chặn Warning |
| 12 | [TC-07](../../monitoring/evidence/15-12-2026/Scrum-90/12-tc07-inhibition-release-after-hostdown-resolved.png) | Bỏ inhibition khi AS-04 resolved |
| 13 | [TC-08 và TC-09](../../monitoring/evidence/15-12-2026/Scrum-90/13-tc08-tc09-ih2-no-cross-inhibition.png) | Giới hạn điều kiện IH-2 |
| 14 | [TC-10 và TC-11](../../monitoring/evidence/15-12-2026/Scrum-90/14-tc10-tc11-ih1-scenario-boundary.png) | Giới hạn scenario của IH-1 |
| 15 | [Test cleanup](../../monitoring/evidence/15-12-2026/Scrum-90/15-isolated-test-cleanup-live-alertmanager.png) | Dọn instance kiểm thử và xác nhận service chính thức |
| 16 | [ICMP recovery check](../../monitoring/evidence/15-12-2026/Scrum-90/16-icmp-recovery-check.png) | Kiểm tra ICMP sau khi VM2 phục hồi |
| 17 | [Alertmanager alerts after recovery](../../monitoring/evidence/15-12-2026/Scrum-90/17-alertmanager-alerts-after-recovery.png) | Trạng thái cảnh báo sau khi VM2 phục hồi |
| 18 | [Telegram AS-04 Firing/Resolved](../../monitoring/evidence/15-12-2026/Scrum-90/18-telegram-as04-firing-resolved.png) | Thông báo HostDown trên vm-web |
| 19 | [Telegram AS-05 Firing/Resolved](../../monitoring/evidence/15-12-2026/Scrum-90/19-telegram-as05-firing-resolved.png) | Thông báo WebServiceDown trên vm-web |
| 20 | [Telegram AS-07 Firing/Resolved](../../monitoring/evidence/15-12-2026/Scrum-90/20-telegram-as07-firing-resolved.png) | Thông báo MySQLUnavailable trên vm-db |
| 21 | [Telegram AS-09 Firing/Resolved](../../monitoring/evidence/15-12-2026/Scrum-90/21-telegram-as09-firing-resolved.png) | Thông báo ScrapeTargetFailure trên vm-db, job node |
| 22 | [TC-12 Telegram Firing](../../monitoring/evidence/15-12-2026/Scrum-90/22-tc12-telegram-firing-template.png) | Render thông báo Firing |
| 23 | [TC-13 Telegram Resolved](../../monitoring/evidence/15-12-2026/Scrum-90/23-tc13-telegram-resolved-template.png) | Render thông báo Resolved |
| 24 | [TC-14 Multiple Firing](../../monitoring/evidence/15-12-2026/Scrum-90/24-tc14-telegram-multiple-firing-template.png) | Nhiều cảnh báo Firing |
| 25 | [TC-15 Mixed Status](../../monitoring/evidence/15-12-2026/Scrum-90/25-tc15-telegram-mixed-status-template.png) | Firing và Resolved |
| 26 | [TC-16 HTML Escape](../../monitoring/evidence/15-12-2026/Scrum-90/26-tc16-telegram-html-escape-template.png) | Escape ký tự đặc biệt |
| 27 | [TC-17 No GeneratorURL](../../monitoring/evidence/15-12-2026/Scrum-90/27-tc17-telegram-no-generator-url-template.png) | Không có đường dẫn nguồn |

### 9.2. Minh chứng ngày 16/12/2026

| STT | Minh chứng | Nội dung |
|---|---|---|
| 01 | [ICMP stability recheck](../../monitoring/evidence/16-12-2026/Scrum-90/01-icmp-stability-recheck.png) | Kiểm tra lại độ ổn định ICMP |
| 02 | [ICMP last failure timestamp](../../monitoring/evidence/16-12-2026/Scrum-90/02-icmp-last-failure-timestamp.png) | Thời điểm ICMP thất bại gần nhất |
| 03 | [IH-1 role exclusion validation](../../monitoring/evidence/16-12-2026/Scrum-90/03-alertmanager-ih1-role-exclusion-validation.png) | Matcher monitoring và kiểm tra candidate v2 |
| 04 | [Isolated Alertmanager v2](../../monitoring/evidence/16-12-2026/Scrum-90/04-isolated-alertmanager-v2-environment.png) | Môi trường kiểm thử hồi quy |
| 05 | [Inhibition v2 regression](../../monitoring/evidence/16-12-2026/Scrum-90/05-inhibition-v2-regression-results.png) | Kết quả 12/12 test case |
| 06 | [TC-18 Monitoring role exclusion](../../monitoring/evidence/16-12-2026/Scrum-90/06-tc18-monitoring-role-exclusion.png) | Không inhibition cảnh báo monitoring |
| 07 | [Isolated Alertmanager v2 cleanup](../../monitoring/evidence/16-12-2026/Scrum-90/07-isolated-alertmanager-v2-cleanup.png) | Dọn instance kiểm thử và xác nhận service chính thức |
| 08 | [ICMP stability 1h PASS](../../monitoring/evidence/16-12-2026/Scrum-90/08-icmp-stability-1h-pass.png) | Xác nhận ICMP ổn định tối thiểu 1 giờ trên VM2 và VM3 |

### 9.3. Minh chứng ngày 17/12/2026

| STT | Minh chứng | Nội dung |
|---|---|---|
| 01 | [Alertmanager v3 config validation](../../monitoring/evidence/17-12-2026/Scrum-90/01-alertmanager-v3-config-validation.png) | Kiểm tra candidate v3, IH-2 và tiêu đề Telegram |
| 02 | [Isolated Alertmanager v3](../../monitoring/evidence/17-12-2026/Scrum-90/02-isolated-alertmanager-v3-environment.png) | Môi trường kiểm thử độc lập v3 |
| 03 | [Inhibition v3 regression](../../monitoring/evidence/17-12-2026/Scrum-90/03-inhibition-v3-regression-results.png) | Kết quả 15/15 test case inhibition |
| 04 | [TC-19 Heartbeat exclusion](../../monitoring/evidence/17-12-2026/Scrum-90/04-tc19-heartbeat-no-scenario-exclusion.png) | Critical không có scenario không chặn HeartbeatStale |
| 05 | [TC-20 và TC-21 Scenario boundary](../../monitoring/evidence/17-12-2026/Scrum-90/05-tc20-tc21-ih2-scenario-boundary.png) | Kiểm tra giới hạn scenario của IH-2 |
| 06 | [Isolated Alertmanager v3 cleanup](../../monitoring/evidence/17-12-2026/Scrum-90/06-isolated-alertmanager-v3-cleanup.png) | Dọn instance kiểm thử và xác nhận service chính thức |
| 07 | [Telegram v3 regression](../../monitoring/evidence/17-12-2026/Scrum-90/07-telegram-v3-regression-results.png) | Kết quả 6/6 test case Telegram template |
| 08 | [TC-12 và TC-13 NFR-14](../../monitoring/evidence/17-12-2026/Scrum-90/08-tc12-tc13-nfr14-firing-resolved.png) | Tiêu đề FIRING và RESOLVED theo NFR-14 |
| 09 | [TC-14 và TC-15 Multiple alerts](../../monitoring/evidence/17-12-2026/Scrum-90/09-tc14-tc15-multiple-alerts-header.png) | Tiêu đề có số lượng cảnh báo và nhóm mixed status |
| 10 | [TC-16 và TC-17 Template boundary](../../monitoring/evidence/17-12-2026/Scrum-90/10-tc16-tc17-telegram-template-boundary.png) | HTML escaping và trường hợp không có GeneratorURL |

## 10. Kết luận

### 10.1. Kết quả đã đạt được

- Bổ sung IH-1 theo Alert Scenarios v0.2 và ngoại lệ monitoring theo FR-24.
- Cập nhật IH-2 với matcher `scenario=~"AS-.+"` ở cả source_matchers và target_matchers.
- Giữ nguyên grouping, routing, định tuyến receiver và send_resolved.
- Kiểm tra cấu hình candidate v3 bằng amtool: SUCCESS, 2 inhibition rules và 2 receivers.
- Kiểm thử inhibition ban đầu: 11/11 test case PASS.
- Kiểm thử hồi quy inhibition v2: 12/12 test case PASS.
- Kiểm thử hồi quy inhibition v3: 15/15 test case PASS.
- Xác nhận TC-18 không chặn cảnh báo có role monitoring.
- Xác nhận TC-19 không chặn HeartbeatStale khi cả cảnh báo nguồn và cảnh báo đích không có scenario.
- Kiểm tra giới hạn scenario của IH-2 qua TC-20 và TC-21.
- Xác nhận cảnh báo phụ được bỏ inhibition khi cảnh báo nguồn kết thúc.
- Xác minh thông báo Telegram Firing/Resolved thực tế của AS-04, AS-05, AS-07 và AS-09 trước khi triển khai IH-1.
- Bổ sung StartsAt và EndsAt vào Telegram message template.
- Chuẩn hóa tiêu đề Telegram theo NFR-14 và hiển thị số lượng cảnh báo khi nhóm có nhiều hơn một cảnh báo.
- Kiểm thử hồi quy Telegram template v3: 6/6 test case PASS.
- Dọn các instance kiểm thử, không thay đổi cấu hình Alertmanager chính thức.
- Xác minh ICMP của VM2 và VM3 ổn định tối thiểu 1 giờ tại thời điểm kiểm tra ngày 16/12, tỷ lệ thành công 100% và đủ 240/240 mẫu trên mỗi target.
- Thu thập 45 ảnh minh chứng trong ba ngày 15/12, 16/12 và 17/12.

### 10.2. Tổng hợp kết quả kiểm thử

| Nhóm kiểm thử | Tổng test case | PASS | FAIL |
|---|---:|---:|---:|
| Inhibition v3 (TC-01 đến TC-11, TC-18 đến TC-21) | 15 | 15 | 0 |
| Telegram template v3 (TC-12 đến TC-17) | 6 | 6 | 0 |
| Tổng cộng | 21 | 21 | 0 |

Kết quả kiểm thử inhibition ban đầu, inhibition v2 và Telegram template trước khi cập nhật NFR-14 được lưu làm dữ liệu đối chiếu, không tính trùng vào tổng số 21 test case của candidate v3.

### 10.3. Các nội dung còn lại

- Hoàn thành review và merge cấu hình trước khi triển khai lên VM1 theo P-31.
- Kiểm tra lại độ ổn định ICMP ngay trước khi triển khai.
- Triển khai candidate trên Alertmanager chính thức.
- Xác minh thông báo Telegram sử dụng template mới trên hệ thống thực tế, bao gồm tiêu đề NFR-14 và thời điểm phát sinh cảnh báo.
- Phối hợp với Nhóm 4 kiểm thử end-to-end theo AC11, bao gồm xác nhận cảnh báo phụ cùng host bị chặn, cảnh báo monitoring không bị chặn bởi IH-1 và cảnh báo dịch vụ độc lập vẫn được gửi.
- Xác minh HeartbeatStale không bị IH-2 chặn ngoài phạm vi scenario AS trên hệ thống thực tế.

### 10.4. Đánh giá chung

Cấu hình IH-1 và IH-2 của candidate v3 đã được xác minh về cú pháp và logic trong môi trường kiểm thử độc lập.

Telegram message template v3 đã được cập nhật theo NFR-14 và kiểm thử render thành công với dữ liệu giả lập.

Khả năng gửi thông báo Telegram Firing/Resolved được xác minh thông qua lịch sử cảnh báo thực tế trước khi triển khai IH-1.

Điều kiện ICMP ổn định tối thiểu 1 giờ đã được xác minh thành công vào lúc 21:48:42 ngày 16/12/2026. Cần kiểm tra lại điều kiện này ngay trước khi triển khai chính thức.

Tại thời điểm cập nhật tài liệu ngày 17/12/2026, cấu hình candidate v3 chưa được triển khai trên Alertmanager chính thức.

Kết quả 21/21 test case PASS chưa thay thế kiểm thử tích hợp, kiểm thử gửi Telegram với template mới và nghiệm thu AC11.
