# Alert Scenarios – Danh mục tình huống cảnh báo

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-78  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 21/11/2026  
**Ngày cập nhật:** 18/12/2026  
**Người review:** Lê Minh Đức (3C)  
**Phiên bản:** 0.3  
**Trạng thái:** Draft – Tuần 7

---

## 1. Mục đích

Tài liệu này xác định các tình huống cảnh báo dự kiến cho Prototype N4.7, bao gồm điều kiện phát sinh cảnh báo, nguồn Metrics, mức độ nghiêm trọng, kết quả mong đợi, phương pháp kiểm thử và điều kiện phục hồi.

Alert Scenarios là đầu vào cho:

- Xây dựng Alert Rules trong Prometheus.
- Thiết kế cấu hình Alertmanager và cơ chế gửi thông báo.
- Xây dựng Dashboard theo dõi trạng thái cảnh báo.
- Xây dựng Test Plan và Test Case cho Nhóm 4.
- Xác định mối quan hệ giữa các cảnh báo và hạn chế cảnh báo trùng lặp.

Mục 4 – 7 mô tả tình huống ở mức phân tích. Từ phiên bản 0.2, mục 9.3 là đặc tả Alert Rule để Nhóm 3 cấu hình và Nhóm 4 kiểm thử: biểu thức PromQL, `for`, severity, label, điều kiện Resolved và mã Baseline tương ứng. Mục 8 là quy tắc inhibition đã chốt cho FR-24. Giá trị ngưỡng lấy từ `baseline.md`; khi Baseline đổi thì mục 9.3 đổi theo.

## 2. Phạm vi và giả định

### 2.1. Phạm vi tình huống cảnh báo

| Nhóm       | Nội dung cảnh báo                                                           | Nguồn Metrics dự kiến                        |
| ---------- | --------------------------------------------------------------------------- | -------------------------------------------- |
| Host       | CPU Usage cao, RAM khả dụng thấp, Disk Usage cao, Host Down                 | Node Exporter, Prometheus, Blackbox Exporter |
| Web        | Web Service không truy cập được, Web Response Time cao                      | Blackbox Exporter                            |
| Database   | Database không thể kết nối, số lượng kết nối cao                            | Blackbox Exporter, Database Exporter         |
| Monitoring | Prometheus không scrape được target, Alertmanager gửi notification thất bại | Prometheus, Alertmanager                     |

### 2.2. Giả định và giới hạn

- Prototype dự kiến sử dụng Ubuntu Server làm môi trường máy chủ.
- Prometheus thu thập Metrics và đánh giá Alert Rules.
- Alertmanager tiếp nhận Alert từ Prometheus, thực hiện group, route, inhibition và gửi notification.
- Node Exporter cung cấp Metrics cấp hệ điều hành Linux.
- Blackbox Exporter thực hiện các probe HTTP, TCP hoặc ICMP.
- Database là MySQL (QĐ-02), Metrics lấy qua `mysqld_exporter`.
- Kênh thông báo là Telegram.
- Ngưỡng và thời gian duy trì lấy theo `baseline.md` (BL-04 – BL-12, BL-21). Giá trị hiện là đề xuất, chưa đo trên môi trường thực tế.
- Các phương pháp kiểm thử trong tài liệu là đề xuất, chưa có nghĩa đã được thực hiện trên môi trường thực tế.

## 3. Nguyên tắc xây dựng Alert

### 3.1. Phân biệt điều kiện cảnh báo và Alert Policy

Cần phân biệt:

- **Trigger Condition:** Điều kiện Metrics khiến tình huống cảnh báo được xem là xảy ra.
- **Alert Policy:** Quy định về ngưỡng, thời gian duy trì, mức độ nghiêm trọng và cách xử lý cảnh báo.
- **Notification:** Thông báo được Alertmanager gửi đến kênh nhận đã cấu hình.
- **Recovery:** Trạng thái cảnh báo được chuyển về Resolved khi điều kiện gây cảnh báo không còn tồn tại.

Một Metric vượt ngưỡng trong thời gian ngắn không nhất thiết phải tạo cảnh báo ngay lập tức. Với những tình huống cần loại bỏ biến động nhất thời, cần quy định thời gian duy trì điều kiện.

### 3.2. Các trạng thái cảnh báo

| Trạng thái | Ý nghĩa                                                                                                                          |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Inactive   | Điều kiện cảnh báo chưa được thỏa mãn                                                                                            |
| Pending    | Điều kiện đã được thỏa mãn nhưng chưa đủ thời gian duy trì theo cấu hình `for`                                                   |
| Firing     | Điều kiện cảnh báo đã thỏa mãn và đủ thời gian duy trì                                                                           |
| Resolved   | Điều kiện kích hoạt không còn thỏa mãn; Alert không còn ở trạng thái Firing và có thể phát sinh thông báo phục hồi tùy cấu hình. |

Lưu ý:

- Inactive, Pending và Firing là các trạng thái trong quá trình đánh giá Alert Rule của Prometheus.
- Alertmanager tiếp nhận các Alert từ Prometheus để thực hiện grouping, routing, inhibition và gửi notification.
- Alert chuyển sang Firing không đồng nghĩa notification đã được gửi thành công.
- Khi điều kiện cảnh báo không còn thỏa mãn, Prometheus ngừng gửi Alert ở trạng thái Firing; Alertmanager có thể gửi notification Resolved tùy cấu hình.

### 3.3. Mức độ nghiêm trọng (Severity)

| Mức độ   | Ý nghĩa                                                                                             | Cách sử dụng dự kiến                                 |
| -------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Critical | Sự cố nghiêm trọng, ảnh hưởng trực tiếp đến khả năng hoạt động của hệ thống hoặc dịch vụ quan trọng | Host Down hoặc dịch vụ quan trọng không thể truy cập |
| Warning  | Tình trạng bất thường cần theo dõi hoặc xử lý trước khi trở thành sự cố nghiêm trọng                | CPU, RAM, Disk hoặc Connection vượt ngưỡng           |

Severity của từng rule nằm ở mục 9.3. AS-01, AS-02, AS-03 và AS-08 có hai mức: Warning theo ngưỡng `Y_*`, Critical theo ngưỡng BL-21. Alertmanager chặn Warning khi Critical cùng tình huống, cùng máy đang firing.

### 3.4. Nguyên tắc xác định thời gian cảnh báo

Thời gian cảnh báo phụ thuộc vào quá trình thu thập Metrics, đánh giá Alert Rule và xử lý notification của Alertmanager.

Các thành phần cần xem xét:

- Scrape Interval: Khoảng thời gian giữa các lần Prometheus thu thập Metrics.
- Evaluation Interval: Khoảng thời gian giữa các lần Prometheus đánh giá Alert Rules.
- `for`: Thời gian điều kiện cảnh báo phải duy trì trước khi Alert chuyển sang Firing.
- `group_wait`: Thời gian Alertmanager chờ trước khi gửi notification đầu tiên của một nhóm Alert mới.
- `group_interval`: Khoảng thời gian chờ trước khi gửi notification cập nhật cho một nhóm Alert đã tồn tại.
- `repeat_interval`: Khoảng thời gian trước khi gửi lại notification đối với Alert vẫn đang tiếp diễn.
- Notification Delivery Delay: Thời gian xử lý và truyền notification đến receiver.

Công thức ước lượng Detection Time:

`Detection Time ≈ Scrape Delay + Evaluation Delay + for Duration`

Thời gian gửi notification còn phụ thuộc vào trạng thái nhóm Alert:

- Với nhóm Alert mới, Alertmanager có thể chờ theo `group_wait`.
- Với nhóm Alert đã tồn tại, notification cập nhật có thể chịu ảnh hưởng của `group_interval`.
- `repeat_interval` áp dụng cho việc gửi lại notification, không phải thời gian chờ mặc định của notification đầu tiên.

Do đó, không nên cộng máy móc tất cả các thành phần vào một công thức duy nhất. Thời gian thực tế cần được đo trong quá trình kiểm thử.

Cần phân biệt:

- **Detection Time:** Thời gian từ khi sự cố bắt đầu đến khi Alert chuyển sang Firing.
- **Notification Time:** Thời gian từ khi sự cố bắt đầu đến khi thông báo được nhận tại kênh nhận.
- **Recovery Time:** Thời gian từ khi khắc phục sự cố đến khi nhận được thông báo Resolved.

### 3.5. Quy ước tham số cảnh báo

| Ký hiệu | Ý nghĩa                                                                      | Ví dụ                                                                                             |
| ------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `Y_*`   | Ngưỡng kích hoạt cảnh báo                                                    | `Y_CPU`, `Y_RAM`, `Y_DISK`                                                                        |
| `F_*`   | Thời gian điều kiện cảnh báo phải duy trì liên tục, tương ứng cấu hình `for` | `F_CPU`, `F_RAM`, `F_DISK`, `F_HOST`, `F_WEB_DOWN`, `F_WEB_TIME`, `F_DB`, `F_DB_CONN`, `F_SCRAPE` |
| `X_*`   | Thời gian tối đa được phép theo Acceptance Criteria                          | Thời gian phát hiện hoặc nhận notification                                                        |
| `W_*`   | Thời gian tối đa để nhận notification phục hồi theo Acceptance Criteria      | Recovery Notification Time                                                                        |

Các giá trị cụ thể của tham số sẽ được xác định trong giai đoạn Baseline và thống nhất với Acceptance Criteria.

Lưu ý:

- `F_*` là thời gian duy trì điều kiện kích hoạt Alert Rule, không phải tổng thời gian phát hiện sự cố.
- `X_*` và `W_*` là các giới hạn nghiệm thu, không phải tham số cấu hình Prometheus.
- Ngưỡng phục hồi cần được xác định riêng khi cần áp dụng cơ chế hysteresis.

## 4. Host Alert Scenarios

### 4.1. AS-01 – CPU Usage High

**Mục đích:** Phát hiện tình trạng CPU sử dụng cao kéo dài trên máy chủ.

| Thuộc tính         | Nội dung                                                                                                                              |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-01                                                                                                                                 |
| Tên tình huống     | CPU Usage High                                                                                                                        |
| Mô tả              | CPU Usage vượt ngưỡng trong một khoảng thời gian liên tục, có thể ảnh hưởng đến khả năng xử lý của hệ thống và các dịch vụ đang chạy. |
| Metric chính       | CPU Usage (%) – Derived từ `node_cpu_seconds_total`                                                                                   |
| Metric hỗ trợ      | `node_load1`, `node_load5`, `node_load15`                                                                                             |
| Trigger Condition  | CPU Usage vượt ngưỡng Y_CPU% liên tục trong F_CPU phút.                                                                               |
| Severity           | Warning theo `Y_*`; Critical khi vượt ngưỡng BL-21                                                                                    |
| Expected Result    | Prometheus chuyển Alert sang Firing và Alertmanager gửi thông báo đến kênh nhận đã cấu hình.                                          |
| Test Method        | Sử dụng `stress-ng` tạo tải CPU có kiểm soát, ghi nhận thời điểm bắt đầu và thời điểm nhận cảnh báo.                                  |
| Recovery Condition | CPU Usage giảm xuống dưới ngưỡng phục hồi đã thống nhất và Alert chuyển sang Resolved.                                                |
| Related Problem    | PRB01 – CPU utilization cao                                                                                                           |

Lưu ý:

- Không nên cảnh báo chỉ vì CPU tăng cao trong một thời điểm ngắn.
- Cần sử dụng thời gian duy trì để hạn chế cảnh báo do spike nhất thời.
- CPU Usage và Load Average là hai chỉ số khác nhau, không nên thay thế trực tiếp cho nhau.
- `keep_firing_for` có thể giữ Alert ở trạng thái Firing thêm một khoảng thời gian sau khi điều kiện không còn đúng; đây không phải cơ chế hysteresis.

### 4.2. AS-02 – Memory Available Low

**Mục đích:** Phát hiện tình trạng bộ nhớ khả dụng thấp trên máy chủ.

| Thuộc tính         | Nội dung                                                                                                                               |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-02                                                                                                                                  |
| Tên tình huống     | Memory Available Low                                                                                                                   |
| Mô tả              | Lượng RAM khả dụng giảm xuống dưới ngưỡng, có thể khiến hệ thống tăng sử dụng Swap hoặc gặp tình trạng thiếu bộ nhớ.                   |
| Metric chính       | RAM Usage (%) – Derived từ `node_memory_MemAvailable_bytes` và `node_memory_MemTotal_bytes`                                            |
| Metric hỗ trợ      | `node_memory_SwapFree_bytes`, `node_memory_SwapTotal_bytes`                                                                            |
| Trigger Condition  | RAM Usage = `100 * (1 - MemAvailable / MemTotal)` vượt Y_RAM% liên tục trong F_RAM phút. Chỉ dùng một phương pháp này (P-07, BL-05.1). |
| Severity           | Warning theo `Y_*`; Critical khi vượt ngưỡng BL-21                                                                                     |
| Expected Result    | Prometheus phát sinh Alert và Alertmanager gửi thông báo về tình trạng RAM khả dụng thấp.                                              |
| Test Method        | Sử dụng công cụ tạo tải bộ nhớ có kiểm soát, theo dõi MemAvailable và trạng thái cảnh báo.                                             |
| Recovery Condition | Chỉ số được sử dụng trong Trigger Condition trở về vùng an toàn theo ngưỡng phục hồi đã thống nhất.                                    |
| Related Problem    | PRB02 – RAM utilization cao                                                                                                            |

Lưu ý:

- RAM Usage cao không tự động đồng nghĩa hệ thống sẽ bị OOM Killer.
- Cần xem xét MemAvailable, Swap và xu hướng bộ nhớ theo thời gian.
- `MemAvailable` phù hợp hơn `MemFree` khi đánh giá khả năng cấp phát bộ nhớ trên Linux.

### 4.3. AS-03 – Disk Usage High

**Mục đích:** Phát hiện filesystem có dung lượng khả dụng thấp.

| Thuộc tính         | Nội dung                                                                                                                                 |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-03                                                                                                                                    |
| Tên tình huống     | Disk Usage High                                                                                                                          |
| Mô tả              | Dung lượng filesystem sử dụng vượt ngưỡng, có thể khiến Database không ghi được dữ liệu hoặc dịch vụ không thể tạo file log và file tạm. |
| Metric chính       | Disk Usage (%) – Derived từ `node_filesystem_size_bytes` và `node_filesystem_avail_bytes`                                                |
| Metric hỗ trợ      | `node_filesystem_avail_bytes`, `node_filesystem_free_bytes`                                                                              |
| Trigger Condition  | Disk Usage vượt ngưỡng Y_DISK% trên filesystem thuộc phạm vi giám sát liên tục trong F_DISK phút.                                        |
| Severity           | Warning theo `Y_*`; Critical khi vượt ngưỡng BL-21                                                                                       |
| Expected Result    | Prometheus phát sinh Alert và Alertmanager gửi thông báo về filesystem có dung lượng sử dụng cao.                                        |
| Test Method        | Tạo file có dung lượng lớn trong filesystem thử nghiệm để tăng mức sử dụng Disk có kiểm soát.                                            |
| Recovery Condition | Disk Usage giảm xuống dưới ngưỡng phục hồi đã thống nhất sau khi giải phóng dung lượng.                                                  |
| Related Problem    | PRB03 – Disk utilization cao                                                                                                             |

Lưu ý:

- Cần xác định filesystem nào thuộc phạm vi giám sát.
- Không nên mặc định mọi filesystem đều cần tạo cảnh báo.
- Không thực hiện phép thử làm đầy filesystem hệ điều hành hoặc filesystem chứa dữ liệu quan trọng.
- Disk đầy có thể ảnh hưởng đến việc ghi dữ liệu hoặc log nhưng không có nghĩa hệ điều hành sẽ lập tức dừng hoạt động.

### 4.4. AS-04 – Host Down

**Mục đích:** Phát hiện máy chủ không còn khả năng phản hồi kiểm tra kết nối từ vị trí giám sát.

| Thuộc tính         | Nội dung                                                                                                               |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-04                                                                                                                  |
| Tên tình huống     | Host Down                                                                                                              |
| Mô tả              | Máy chủ không phản hồi kiểm tra kết nối, có thể do máy chủ tắt, mất mạng hoặc không thể truy cập từ hệ thống giám sát. |
| Metric chính       | `probe_success` (ICMP)                                                                                                 |
| Metric hỗ trợ      | `up` của Node Exporter                                                                                                 |
| Trigger Condition  | ICMP probe thất bại liên tục trong khoảng thời gian F_HOST.                                                            |
| Severity           | Critical                                                                                                               |
| Expected Result    | Hệ thống phát hiện Host không phản hồi và gửi cảnh báo Host Down.                                                      |
| Test Method        | Tắt VM được giám sát hoặc ngắt kết nối mạng có kiểm soát, sau đó kiểm tra kết quả probe và thời gian nhận cảnh báo.    |
| Recovery Condition | Host phản hồi lại ICMP probe và trạng thái cảnh báo chuyển sang Resolved.                                              |
| Related Problem    | PRB04 – Host down                                                                                                      |

Lưu ý:

- `up = 0` chỉ chứng minh Prometheus không scrape được target, không đủ để kết luận Host đã tắt.
- ICMP probe cung cấp tín hiệu kiểm tra độc lập với Node Exporter.
- ICMP có thể bị chặn bởi firewall hoặc chính sách mạng, vì vậy cần xác nhận môi trường cho phép probe.
- Blackbox Exporter có thể cần quyền phù hợp như `CAP_NET_RAW` hoặc cấu hình quyền ICMP tương ứng.
- AC03 dự kiến áp dụng cho các VM được giám sát, không mặc định áp dụng cho chính VM chạy Prometheus nếu không có cơ chế giám sát độc lập.

## 5. Web Alert Scenarios

### 5.1. AS-05 – Web Service Down

**Mục đích:** Phát hiện Web Service không thể truy cập qua HTTP/HTTPS.

| Thuộc tính         | Nội dung                                                                                            |
| ------------------ | --------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-05                                                                                               |
| Tên tình huống     | Web Service Down                                                                                    |
| Mô tả              | Web Service không phản hồi hoặc không trả về mã HTTP được chấp nhận theo cấu hình probe.            |
| Metric chính       | `probe_success` (HTTP)                                                                              |
| Metric hỗ trợ      | `probe_http_status_code`, `up` của Blackbox Exporter                                                |
| Trigger Condition  | HTTP probe thất bại liên tục trong khoảng thời gian F_WEB_DOWN.                                     |
| Severity           | Critical                                                                                            |
| Expected Result    | Hệ thống phát hiện Web Service không thể truy cập và gửi cảnh báo.                                  |
| Test Method        | Dừng Nginx hoặc làm dịch vụ không thể truy cập qua HTTP, sau đó kiểm tra kết quả probe và cảnh báo. |
| Recovery Condition | HTTP probe thành công trở lại và Alert chuyển sang Resolved.                                        |
| Related Problem    | PRB05 – Web service down                                                                            |

Lưu ý:

- `probe_success` phụ thuộc vào module HTTP probe và các mã trạng thái được chấp nhận.
- HTTP 200 không đảm bảo toàn bộ chức năng nghiệp vụ của ứng dụng hoạt động bình thường.
- `up` của Blackbox Exporter thể hiện Prometheus scrape được exporter, không chứng minh HTTP probe thành công.
- Cần phân biệt lỗi Web Service với lỗi bản thân Blackbox Exporter.

### 5.2. AS-06 – Web Response Time High

**Mục đích:** Phát hiện Web Service phản hồi chậm kéo dài dù vẫn có thể truy cập.

| Thuộc tính         | Nội dung                                                                                                         |
| ------------------ | ---------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-06                                                                                                            |
| Tên tình huống     | Web Response Time High                                                                                           |
| Mô tả              | Web Service vẫn phản hồi HTTP nhưng thời gian phản hồi vượt ngưỡng, có thể ảnh hưởng đến trải nghiệm người dùng. |
| Metric chính       | `probe_duration_seconds` (job `blackbox-http`)                                                                   |
| Metric hỗ trợ      | `probe_http_status_code`, `probe_success`                                                                        |
| Trigger Condition  | Thời gian phản hồi vượt ngưỡng Y_WEB_TIME trong F_WEB_TIME phút và probe vẫn thành công.                         |
| Severity           | Warning                                                                                                          |
| Expected Result    | Hệ thống phát hiện tình trạng Web phản hồi chậm và gửi cảnh báo.                                                 |
| Test Method        | Tạo độ trễ phản hồi có kiểm soát trong môi trường thử nghiệm; kiểm tra thời gian probe và trạng thái Alert.      |
| Recovery Condition | Thời gian phản hồi giảm xuống dưới ngưỡng phục hồi đã thống nhất.                                                |
| Related Problem    | PRB06 – Web response time cao                                                                                    |

Lưu ý:

- Cần phân biệt Web Response Time High với Web Service Down.
- Ngưỡng thời gian phản hồi phải thấp hơn probe timeout.
- Nếu probe timeout xảy ra, tình huống có thể chuyển thành probe failure và cần được phân tích cùng AS-05.
- Không nên sử dụng thời gian phản hồi của một lần probe đơn lẻ để kết luận dịch vụ chậm kéo dài.
- Phương pháp tạo độ trễ cần được đánh giá về khả năng thực hiện và mức độ an toàn trước khi đưa vào Test Plan chính thức.

## 6. Database Alert Scenarios

### 6.1. AS-07 – Database Unreachable

**Mục đích:** Không thể thiết lập kết nối TCP đến cổng dịch vụ Database từ vị trí giám sát.

| Thuộc tính         | Nội dung                                                                                                              |
| ------------------ | --------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-07                                                                                                                 |
| Tên tình huống     | Database Unreachable                                                                                                  |
| Mô tả              | Không thể thiết lập kết nối đến cổng dịch vụ Database hoặc Database không thể cung cấp dữ liệu cho exporter.          |
| Metric chính       | `probe_success` (TCP)                                                                                                 |
| Metric hỗ trợ      | `up` của Database Exporter; SQL Availability Check nếu được triển khai                                                |
| Trigger Condition  | TCP probe đến cổng Database thất bại liên tục trong khoảng thời gian F_DB.                                            |
| Severity           | Critical                                                                                                              |
| Expected Result    | Hệ thống phát hiện Database không thể kết nối và gửi cảnh báo.                                                        |
| Test Method        | Dừng Database hoặc chặn kết nối đến cổng dịch vụ trong môi trường thử nghiệm; kiểm tra kết quả TCP probe và cảnh báo. |
| Recovery Condition | TCP probe thành công trở lại và Alert chuyển sang Resolved.                                                           |
| Related Problem    | PRB07 – Database unreachable                                                                                          |

Lưu ý:

- Phạm vi tối thiểu của tình huống này là kiểm tra TCP đến cổng Database.
- TCP probe thành công không chứng minh Database đăng nhập hoặc thực hiện truy vấn SQL thành công.
- `up = 0` của Database Exporter chỉ thể hiện Prometheus không scrape được exporter.
- Nếu cần xác nhận Database thực sự xử lý được truy vấn, cần bổ sung SQL Availability Check.
- Không bắt buộc SQL Availability Check trong phạm vi tối thiểu của tình huống nếu nhóm chưa thống nhất triển khai.

### 6.2. AS-08 – Database Connections High

**Mục đích:** Phát hiện số lượng kết nối Database tăng cao so với giới hạn hoặc khả năng xử lý.

| Thuộc tính         | Nội dung                                                                                                       |
| ------------------ | -------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-08                                                                                                          |
| Tên tình huống     | Database Connections High                                                                                      |
| Mô tả              | Số lượng kết nối Database vượt ngưỡng, có thể khiến các kết nối mới phải chờ hoặc không thể thiết lập kết nối. |
| Metric chính       | Active Connections từ Database Exporter                                                                        |
| Metric hỗ trợ      | Maximum Connections; Connection Usage (%)                                                                      |
| Trigger Condition  | Số lượng kết nối hoặc Connection Usage vượt ngưỡng Y_DB_CONN trong F_DB_CONN phút.                             |
| Severity           | Warning theo `Y_*`; Critical khi vượt ngưỡng BL-21                                                             |
| Expected Result    | Hệ thống phát hiện số lượng kết nối Database cao và gửi cảnh báo.                                              |
| Test Method        | Tạo nhiều kết nối Database có kiểm soát, theo dõi số lượng kết nối và trạng thái Alert.                        |
| Recovery Condition | Số lượng kết nối giảm xuống dưới ngưỡng phục hồi đã thống nhất.                                                |
| Related Problem    | PRB08 – Database connection count cao                                                                          |

Lưu ý:

- Số lượng kết nối cao không đồng nghĩa tất cả kết nối đều đang thực hiện transaction.
- Có thể tồn tại các kết nối Idle.
- Cần phân biệt số lượng kết nối hiện tại với số transaction đang xử lý.
- Tên Metric và cách tính Connection Usage phụ thuộc loại Database và exporter được lựa chọn.
- Không nên tạo tải kết nối vượt quá giới hạn an toàn của môi trường thử nghiệm.

## 7. Monitoring Alert Scenarios

### 7.1. AS-09 – Prometheus Scrape Target Failure

**Mục đích:** Phát hiện Prometheus không thể thu thập Metrics từ một scrape target đã cấu hình.

| Thuộc tính         | Nội dung                                                                                                     |
| ------------------ | ------------------------------------------------------------------------------------------------------------ |
| Alert ID           | AS-09                                                                                                        |
| Tên tình huống     | Prometheus Scrape Target Failure                                                                             |
| Mô tả              | Prometheus không thể scrape Metrics từ target, khiến dữ liệu giám sát của target đó không được cập nhật.     |
| Metric chính       | `up`                                                                                                         |
| Metric hỗ trợ      | `scrape_duration_seconds`, `scrape_samples_scraped`                                                          |
| Trigger Condition  | `up = 0` liên tục trong khoảng thời gian F_SCRAPE đối với target thuộc phạm vi giám sát.                     |
| Severity           | Warning. Máy ngừng hoạt động đã có AS-04 (Critical); AS-09 đứng riêng thường là lỗi exporter.                |
| Expected Result    | Prometheus phát hiện scrape thất bại và phát sinh Alert cho target tương ứng.                                |
| Test Method        | Dừng exporter hoặc chặn kết nối đến exporter trong môi trường thử nghiệm; kiểm tra `up` và trạng thái Alert. |
| Recovery Condition | Prometheus scrape target thành công trở lại và Alert chuyển sang Resolved.                                   |
| Related Problem    | PRB09 – Prometheus scrape target fail                                                                        |

Lưu ý:

- `up = 0` chỉ cho biết lần scrape gần nhất thất bại.
- Không được mặc định mọi scrape failure đều là Host Down.
- Nguyên nhân có thể do exporter dừng, lỗi mạng, cấu hình sai hoặc target không phản hồi.
- Nếu chính Prometheus ngừng hoạt động, Prometheus không thể tự phát cảnh báo về sự cố của chính nó.
- Cần có cơ chế giám sát độc lập nếu muốn phát hiện trường hợp toàn bộ Monitoring Server ngừng hoạt động.

### 7.2. AS-10 – Alertmanager Notification Failure

**Mục đích:** Phát hiện lỗi xảy ra trong quá trình gửi notification từ Alertmanager đến receiver.

| Thuộc tính         | Nội dung                                                                                                                          |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| Alert ID           | AS-10                                                                                                                             |
| Tên tình huống     | Alertmanager Notification Failure                                                                                                 |
| Mô tả              | Prometheus đã phát sinh Alert nhưng Alertmanager gặp lỗi trong quá trình gửi notification đến receiver.                           |
| Metric chính       | `alertmanager_notifications_failed_total`                                                                                         |
| Metric hỗ trợ      | `alertmanager_notifications_total`                                                                                                |
| Trigger Condition  | Tốc độ tăng của Counter notification thất bại vượt điều kiện đã thống nhất trong khoảng thời gian theo dõi.                       |
| Severity           | Warning                                                                                                                           |
| Expected Result    | Hệ thống phát hiện lỗi gửi notification và cung cấp thông tin để người vận hành nhận biết.                                        |
| Test Method        | Mô phỏng lỗi kết nối đến receiver hoặc cấu hình receiver thử nghiệm không gửi được thông báo; kiểm tra Metrics và trạng thái lỗi. |
| Recovery Condition | Alertmanager gửi notification thành công trở lại và tình trạng lỗi không còn xuất hiện theo điều kiện đã thống nhất.              |
| Related Problem    | PRB10 – Alertmanager notification fail                                                                                            |

Lưu ý:

- Cần phân biệt lỗi phát hiện Alert với lỗi gửi notification.
- Prometheus có thể đã chuyển Alert sang Firing nhưng Alertmanager không gửi được thông báo.
- Counter notification thất bại là dữ liệu tích lũy, cần sử dụng `rate()` hoặc `increase()` để phân tích trong một khoảng thời gian.
- Việc gửi notification thành công không chứng minh người nhận cuối cùng đã đọc thông báo.
- Cần kiểm thử end-to-end nếu muốn xác nhận notification thực sự đến kênh nhận.
- Nếu receiver đang gặp lỗi gửi notification, Alert AS-10 có thể được phát hiện nhưng không đảm bảo notification được gửi thành công qua chính receiver đó.
- Muốn phát hiện và thông báo độc lập khi kênh notification chính gặp sự cố, cần xem xét một receiver hoặc cơ chế giám sát độc lập.

## 8. Quy tắc Alert Inhibition

Alert Inhibition chặn notification của cảnh báo phụ khi cảnh báo gốc trên cùng máy đang firing. Mục này hiện thực FR-24 và là căn cứ kiểm thử AC11.

### 8.1. Quy tắc đã chốt

| Mã   | Cảnh báo gốc (source)                    | Cảnh báo bị chặn (target)                   | Label so khớp (`equal`) | Lý do                                                                                                                              |
| ---- | ---------------------------------------- | ------------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| IH-1 | AS-04 Host Down                          | AS-05, AS-07, AS-09 có `role!="monitoring"` | `host`                  | Máy ngừng thì Web, Database và scrape trên máy đó đều lỗi theo. Cảnh báo của thành phần giám sát không bị chặn (thống nhất 16/12). |
| IH-2 | Severity `critical`, `scenario=~"AS-.+"` | Severity `warning`, `scenario=~"AS-.+"`     | `scenario`, `host`      | Một tình huống trên một máy chỉ cần một tin ở mức cao nhất. Chỉ áp dụng cho cảnh báo AS (thống nhất 16/12).                        |

Cấu hình Alertmanager tương ứng:

```yaml
inhibit_rules:
  # IH-1 – FR-24: Host Down chặn Web Down, Database Unreachable, Scrape Failure cùng máy
  - source_matchers:
      - scenario="AS-04"
    target_matchers:
      - scenario=~"AS-05|AS-07|AS-09"
      - role!="monitoring"
    equal: ["host"]

  # IH-2 – Critical chặn Warning cùng tình huống, cùng máy, chỉ trong cảnh báo AS
  - source_matchers:
      - severity="critical"
      - scenario=~"AS-.+"
    target_matchers:
      - severity="warning"
      - scenario=~"AS-.+"
    equal: ["scenario", "host"]
```

Cấu hình trên `main` khớp khối trên từ PR #70 (merge 17/12/2026); 3C đã triển khai lên VM1 cùng ngày.

Quy ước nhãn của cảnh báo tự giám sát (`Watchdog`, `CorrelatorDown`, `HeartbeatStale` và các cảnh báo cùng loại sau này): **không** gắn `scenario`, gắn `role: monitoring` cùng `host`, `site`, `rack` của máy chạy thành phần đó, không gắn `environment`. Nhờ vậy IH-1 và IH-2 không chặn nhầm các cảnh báo này. AS-09, AS-10 có `scenario` nên vẫn thuộc phạm vi inhibition; `role!="monitoring"` ở IH-1 giữ cho AS-09 của chính thành phần giám sát không bị chặn.

AS-06 và AS-08 không cần đưa vào IH-1. Khi máy ngừng, rule AS-06 không khớp vì có điều kiện `probe_success == 1`, còn `mysqld_exporter` không trả Metric kết nối nên AS-08 không có dữ liệu để firing.

### 8.2. Điều kiện để inhibition hoạt động đúng

- Mọi Alert liên quan phải có label `host` cùng giá trị cho cùng một máy: `vm-web`, `vm-db`, `vm-monitoring`. Label lấy từ target trong `prometheus.yml` (Baseline mục 2.5), không gán cứng trong rule.
- Rule không được làm mất label `host`. Không dùng `on(...)` hoặc `by (...)` bỏ sót `host` (xem mục 9.4, lỗi của AS-08 hiện tại).
- `scenario` gắn trong rule, không gắn trên target (QĐ-10). Nếu target có `scenario`, mọi Metric của target đó mang nhãn tình huống sai, ví dụ `up` của job ICMP mang `AS-04`.
- AS-04 phải tới Alertmanager trước khi nhóm của AS-05 hoặc AS-07 gửi tin đầu tiên. AS-04, AS-05, AS-07 cùng `for: 1m` và cùng `group_wait` 30 s (BL-03), nên chỉ cần AS-04 firing chậm hơn không quá 30 s. Không đặt `F_HOST` lớn hơn `F_WEB_DOWN` hoặc `F_DB`. AS-09 có `for: 2m` nên luôn đến sau AS-04.
- VM1 (`vm-monitoring`) không có ICMP probe từ chính nó. VM1 ngừng thì Prometheus và Alertmanager cùng ngừng; trường hợp này do heartbeat RD-2 phát hiện, không thuộc inhibition.
- Nhóm 4 kiểm thử cả hai chiều: tắt VM3 thì chỉ nhận AS-04 cho `vm-db`; dừng riêng MySQL trong khi VM3 vẫn chạy thì vẫn nhận AS-07.

### 8.3. Quan hệ với correlator RD-3

Inhibition chạy trong Alertmanager trước khi route, nên ở kịch bản Host Down correlator chỉ nhận AS-04. Quy tắc R1, R2 trong `rd2-rd3-specification.md` dựa trên AS-04 nên không bị ảnh hưởng. Nếu sau này bỏ IH-1 để correlator tự xử lý, phải sửa cùng lúc mục này và bảng CR trong đặc tả RD-3.

## 9. Bảng tổng hợp Alert Scenarios

### 9.1. Quy ước mức độ ưu tiên

| Mức độ | Ý nghĩa                                                      |
| ------ | ------------------------------------------------------------ |
| Must   | Tình huống bắt buộc cần được hỗ trợ trong phạm vi Prototype. |
| Should | Tình huống nên có nếu đủ thời gian và điều kiện kỹ thuật.    |
| Could  | Tình huống mở rộng, có thể triển khai nếu còn nguồn lực.     |

### 9.2. Bảng tổng hợp

| Alert ID | Tình huống                        | Metric chính                              | PRB liên quan | Priority | Severity         | Trạng thái |
| -------- | --------------------------------- | ----------------------------------------- | ------------- | -------- | ---------------- | ---------- |
| AS-01    | CPU Usage High                    | CPU Usage (%)                             | PRB01         | Must     | Warning/Critical | Đã đặc tả  |
| AS-02    | Memory Available Low              | RAM Usage (%)                             | PRB02         | Must     | Warning/Critical | Đã đặc tả  |
| AS-03    | Disk Usage High                   | Disk Usage (%)                            | PRB03         | Must     | Warning/Critical | Đã đặc tả  |
| AS-04    | Host Down                         | `probe_success` (ICMP)                    | PRB04         | Must     | Critical         | Đã đặc tả  |
| AS-05    | Web Service Down                  | `probe_success` (HTTP)                    | PRB05         | Must     | Critical         | Đã đặc tả  |
| AS-06    | Web Response Time High            | `probe_duration_seconds`                  | PRB06         | Should   | Warning          | Đã đặc tả  |
| AS-07    | Database Unreachable              | `probe_success` (TCP)                     | PRB07         | Must     | Critical         | Đã đặc tả  |
| AS-08    | Database Connections High         | Active Connections                        | PRB08         | Should   | Warning/Critical | Đã đặc tả  |
| AS-09    | Prometheus Scrape Target Failure  | `up`                                      | PRB09         | Must     | Warning          | Đã đặc tả  |
| AS-10    | Alertmanager Notification Failure | `alertmanager_notifications_failed_total` | PRB10         | Should   | Warning          | Đã đặc tả  |

| Alert ID | Acceptance Criteria liên quan             |
| :------- | :---------------------------------------- |
| AS-01    | AC04, AC09, AC10, AC15                    |
| AS-02    | AC05, AC09, AC10, AC15                    |
| AS-03    | AC06, AC09, AC10, AC15                    |
| AS-04    | AC03, AC09 – AC11, AC15, AC27             |
| AS-05    | AC07, AC09 – AC11, AC15, AC27             |
| AS-06    | AC20, AC09, AC10                          |
| AS-07    | AC08, AC09 – AC11, AC15, AC27             |
| AS-08    | AC21, AC09, AC10                          |
| AS-09    | AC19, AC01, AC09 – AC11, AC14, AC15, AC27 |
| AS-10    | AC22, AC16                                |

Ghi chú:

- Priority được kế thừa từ mức ưu tiên của Problem Survey.
- Severity theo mục 9.3.
- Không nên đồng nhất Priority của yêu cầu với Severity của Alert.
- `probe_success` được sử dụng cho nhiều loại probe; cần phân biệt bằng `job`, `instance` và các Labels phù hợp.
- Bảng ánh xạ theo `acceptance_criteria.md` 0.4 mục 8.1. AC đầu tiên của mỗi dòng là tiêu chí trực tiếp của tình huống; các AC sau là tiêu chí dùng chung.
- AC09 và AC10 áp dụng chung cho notification và thông báo phục hồi; AC15 cho các tình huống AC03 – AC08 và AS-09; AC27 cho tình huống đi qua dịch vụ tương quan (RD-3).
- AC11 (IH-1) áp dụng cho AS-04, AS-05, AS-07, AS-09; không áp dụng cho AS-06, AS-08 (mục 8.1).
- AS-06, AS-08, AS-10 có tiêu chí trực tiếp AC20, AC21, AC22 ở mức Nên có; AS-09 có AC19 mức Bắt buộc.

### 9.3. Đặc tả Alert Rule

Giá trị lấy theo `baseline.md`. Thời gian phát hiện ước lượng = trễ scrape (≤ 15 s) + trễ đánh giá (≤ 15 s) + `for`; thời gian thông báo cộng thêm `group_wait` 30 s. Với CPU cộng thêm độ trễ của cửa sổ `rate([1m])`.

| AS    | Tên Alert                                                     | Nguồn Metric (job)                                        | Điều kiện firing                                            | `for` | Severity           | Mã Baseline                      | Thông báo ước lượng / giới hạn                                             |
| ----- | ------------------------------------------------------------- | --------------------------------------------------------- | ----------------------------------------------------------- | ----- | ------------------ | -------------------------------- | -------------------------------------------------------------------------- |
| AS-01 | `CPUUsageHighWarning`, `CPUUsageHighCritical`                 | `node`                                                    | CPU Usage > 80 % / > 95 %                                   | 5m    | warning / critical | BL-04.1, BL-04.2, BL-20, BL-21.1 | ≈ 7 phút / `X_CPU` 8 phút                                                  |
| AS-02 | `RAMUsageHighWarning`, `RAMUsageHighCritical`                 | `node`                                                    | RAM Usage > 85 % / > 95 %                                   | 5m    | warning / critical | BL-05.1, BL-05.2, BL-21.2        | ≈ 6 phút / `X_RAM` 7 phút                                                  |
| AS-03 | `DiskUsageHighWarning`, `DiskUsageHighCritical`               | `node`                                                    | Disk Usage `/`, `/mnt/testfs` > 85 % / > 95 %               | 2m    | warning / critical | BL-06.1, BL-06.2, BL-21.3        | ≈ 3 phút / `X_DISK` 4 phút                                                 |
| AS-04 | `HostDown`                                                    | `blackbox-icmp`                                           | `probe_success == 0`                                        | 1m    | critical           | BL-07                            | ≈ 2 phút / `X_HOST` 3 phút                                                 |
| AS-05 | `WebServiceDown`                                              | `blackbox-http`                                           | `probe_success == 0`                                        | 1m    | critical           | BL-08                            | ≈ 2 phút / `X_WEB` 3 phút                                                  |
| AS-06 | `WebResponseTimeHigh`                                         | `blackbox-http`                                           | `probe_duration_seconds > 1` và probe thành công            | 5m    | warning            | BL-09.1, BL-09.2                 | ≈ 6 phút / `X_WEB_TIME` 7 phút                                             |
| AS-07 | `MySQLUnavailable`                                            | `blackbox-tcp` (cổng 3306)                                | `probe_success == 0`                                        | 1m    | critical           | BL-10                            | ≈ 2 phút / `X_DB` 3 phút                                                   |
| AS-07 | `MySQLExporterCannotConnect`                                  | `mysql`, `blackbox-tcp`                                   | `mysql_up == 0` trong khi TCP 3306 vẫn thành công           | 2m    | warning            | BL-10                            | ≈ 3 phút / không có `X_*` riêng                                            |
| AS-08 | `MySQLConnectionsHighWarning`, `MySQLConnectionsHighCritical` | `mysql`                                                   | Threads_connected / max_connections > 80 % / > 90 %         | 5m    | warning / critical | BL-11.1, BL-11.2, BL-21.4        | ≈ 6 phút / `X_DB_CONN` 7 phút                                              |
| AS-09 | `ScrapeTargetFailure`                                         | `node`, `mysql`, `prometheus`, `alertmanager`, `blackbox` | `up == 0`                                                   | 2m    | warning            | BL-12                            | ≈ 3 phút / `X_SCRAPE` 4 phút                                               |
| AS-10 | `AlertmanagerTelegramNotificationFailure`                     | `alertmanager`                                            | `increase(...failed_total{integration="telegram"}[5m]) > 0` | 0m    | warning            | BL-12.1                          | Không có `X_*` (P-04)                                                      |
| –     | `Watchdog`                                                    | –                                                         | `vector(1)`, luôn firing                                    | –     | none               | –                                | Không gửi Telegram; dùng cho RD-2. Nhãn theo quy ước tự giám sát (mục 8.1) |

Biểu thức tham chiếu. Nhóm 3 giữ tên Alert như trên để Nhóm 4 và correlator RD-3 không phải đổi theo. Rule Critical dùng cùng biểu thức, chỉ đổi ngưỡng.

```yaml
# AS-01 – giữ mọi label của target (host, environment, site, rack)
- alert: CPUUsageHighWarning
  expr: 100 * (1 - avg without (cpu, mode) (rate(node_cpu_seconds_total{job="node", mode="idle"}[1m]))) > 80
  for: 5m
  labels: { severity: warning, scenario: AS-01 }

# AS-02
- alert: RAMUsageHighWarning
  expr: 100 * (1 - node_memory_MemAvailable_bytes{job="node"} / node_memory_MemTotal_bytes{job="node"}) > 85
  for: 5m
  labels: { severity: warning, scenario: AS-02 }

# AS-03 – filesystem gốc và filesystem thử nghiệm /mnt/testfs (loop device riêng trên VM2, BL-06.1)
- alert: DiskUsageHighWarning
  expr: 100 * (1 - node_filesystem_avail_bytes{job="node", mountpoint=~"/|/mnt/testfs", fstype!~"tmpfs|overlay|squashfs|rootfs"} / node_filesystem_size_bytes{job="node", mountpoint=~"/|/mnt/testfs", fstype!~"tmpfs|overlay|squashfs|rootfs"}) > 85
  for: 2m
  labels: { severity: warning, scenario: AS-03 }

# AS-04
- alert: HostDown
  expr: probe_success{job="blackbox-icmp"} == 0
  for: 1m
  labels: { severity: critical, scenario: AS-04 }

# AS-05
- alert: WebServiceDown
  expr: probe_success{job="blackbox-http"} == 0
  for: 1m
  labels: { severity: critical, scenario: AS-05 }

# AS-06 – chỉ tính khi probe thành công, tránh trùng với AS-05 khi probe timeout
- alert: WebResponseTimeHigh
  expr: probe_duration_seconds{job="blackbox-http"} > 1 and probe_success{job="blackbox-http"} == 1
  for: 5m
  labels: { severity: warning, scenario: AS-06 }

# AS-07 – nguồn chính là TCP 3306 từ VM1, không phụ thuộc mysqld_exporter
- alert: MySQLUnavailable
  expr: probe_success{job="blackbox-tcp"} == 0
  for: 1m
  labels: { severity: critical, scenario: AS-07 }

# AS-07 bổ sung – cổng 3306 mở nhưng mysqld_exporter không đăng nhập hoặc truy vấn được MySQL.
# Đã xảy ra thật ngày 08/12/2026 khi đổi bind-address trên VM3 (PR #50 mục 5).
# "and on(host)" giữ nguyên label của vế trái (mysql_up), nên không mất host.
- alert: MySQLExporterCannotConnect
  expr: mysql_up{job="mysql"} == 0 and on(host) probe_success{job="blackbox-tcp"} == 1
  for: 2m
  labels: { severity: warning, scenario: AS-07 }

# AS-08 – không dùng on(...), để giữ label host
- alert: MySQLConnectionsHighWarning
  expr: 100 * mysql_global_status_threads_connected{job="mysql"} / mysql_global_variables_max_connections{job="mysql"} > 80
  for: 5m
  labels: { severity: warning, scenario: AS-08 }

# AS-09 – job blackbox là scrape /metrics của chính Blackbox Exporter trên VM1 (đã có trên main, mục 9.4 dòng 6).
# up{job="blackbox-*"} của các job probe không dùng ở đây: up = 1 chỉ cho biết Prometheus gọi được /probe, kết quả probe nằm ở probe_success (AS-04, AS-05, AS-07).
- alert: ScrapeTargetFailure
  expr: up{job=~"node|mysql|prometheus|alertmanager|blackbox"} == 0
  for: 2m
  labels: { severity: warning, scenario: AS-09 }

# AS-10 – sum() làm mất label, nên gán nhãn tự giám sát trong rule (không gắn environment)
- alert: AlertmanagerTelegramNotificationFailure
  expr: sum(increase(alertmanager_notifications_failed_total{integration="telegram"}[5m])) > 0
  labels:
    {
      severity: warning,
      scenario: AS-10,
      host: vm-monitoring,
      site: site-01,
      rack: rack-01,
      role: monitoring,
    }
```

Điều kiện Resolved:

| AS                  | Resolved khi                                                             | Ghi chú                                                                                                    |
| ------------------- | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| AS-01, AS-02, AS-03 | Giá trị xuống dưới ngưỡng ở một lần đánh giá                             | Chưa dùng hysteresis. Nếu kiểm thử thấy cảnh báo bật tắt liên tục quanh ngưỡng, bổ sung `keep_firing_for`. |
| AS-04, AS-05, AS-07 | Probe thành công trở lại                                                 | Tin Resolved đến sau khoảng `group_interval` 1 phút (BL-17), trong giới hạn `W` 4 phút.                    |
| AS-06               | Thời gian phản hồi ≤ 1 s, hoặc probe thất bại (khi đó AS-05 firing thay) | AS-06 chuyển Resolved khi Web ngừng hẳn là hành vi đúng, không phải lỗi.                                   |
| AS-08               | Tỷ lệ kết nối ≤ ngưỡng, hoặc `mysqld_exporter` không còn trả Metric      |                                                                                                            |
| AS-09               | `up == 1` trở lại                                                        |                                                                                                            |
| AS-10               | Không còn lỗi gửi Telegram trong 5 phút                                  | Resolved chậm tối thiểu 5 phút do cửa sổ `increase`. Vượt `W`, nhưng AS-10 không thuộc AC10.               |

Lưu ý về AS-07 và AS-10:

- AS-07 dùng TCP probe làm nguồn chính vì `mysql_up` phụ thuộc `mysqld_exporter`. Khi exporter ngừng, `mysql_up` mất dữ liệu và AS-07 dựa trên `mysql_up` sẽ không firing.
- Giới hạn của TCP probe: probe thành công chỉ xác nhận cổng 3306 nhận kết nối, không chứng minh MySQL xác thực được tài khoản hoặc chạy được truy vấn. Trường hợp này do `MySQLExporterCannotConnect` (warning) phát hiện. Rule này cũng báo khi exporter mất quyền đăng nhập, vì khi đó AS-08 không còn dữ liệu. Kiểm tra truy vấn SQL thật (FR-06) vẫn là Could.
- Hai rule AS-07 không firing cùng lúc: `MySQLExporterCannotConnect` chỉ khớp khi TCP thành công.
- AS-10 gửi qua chính Telegram. Nếu Telegram lỗi hoàn toàn, tin AS-10 cũng không tới. AS-10 chỉ có ích khi lỗi một phần hoặc lỗi tạm thời; bằng chứng kiểm thử lấy từ giao diện Alertmanager hoặc Grafana, không lấy từ Telegram.

### 9.4. Chênh lệch với cấu hình trên `main` (ghi 09/12/2026, kiểm lại 18/12/2026)

Đối chiếu `monitoring/prometheus/alert_rules.yml` và `monitoring/alertmanager/alertmanager.yml` trên `main`. Nhóm 3 sửa theo mục 9.3 và mục 8. Ngày 18/12/2026 (`main` tại `8754e1c`) cả 8 mục đã xử lý; chi tiết đối chiếu ở `docs/design/validation/doi-chieu-trien-khai-tuan-7.md`.

| #   | Chênh lệch                                                                          | Ảnh hưởng                                                                                                                                               | Trạng thái 18/12                                                          |
| --- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| 1   | Chưa có rule AS-04, AS-05, AS-06. Các PR đang mở tính đến 09/12 cũng không bổ sung. | Không kiểm thử được AC03, AC07, AC11. Job Blackbox ở PR #46 chỉ thu Metric, không sinh cảnh báo.                                                        | Đã xử lý (PR #61): có HostDown, WebServiceDown, WebResponseTimeHigh       |
| 2   | AS-07 dùng `mysql_up{host="vm-db"} == 0`.                                           | Exporter ngừng thì AS-07 im lặng. Đổi sang `probe_success{job="blackbox-tcp"} == 0`.                                                                    | Đã xử lý (PR #61)                                                         |
| 3   | AS-08 dùng `on(instance, job)` khi chia hai Metric.                                 | Kết quả chỉ còn label `instance`, `job`; mất `host`. Tin nhắn hiện `{{ $labels.host }}` rỗng, `group_by` và inhibition theo `host` không khớp.          | Đã xử lý (PR #61): AS-08 không dùng `on(...)`                             |
| 4   | AS-07, AS-08 gán cứng `host="vm-db"` trong selector.                                | Thừa khi target đã có label `host`. Bỏ để rule dùng được cho nhiều máy Database sau này.                                                                | Đã xử lý (PR #61)                                                         |
| 5   | AS-01 dùng `avg by (instance, job, host, environment)`.                             | Mất `site`, `rack` (QĐ-10). Đổi sang `avg without (cpu, mode)`.                                                                                         | Đã xử lý (PR #61): `avg without (cpu, mode)`                              |
| 6   | AS-09 không có job `blackbox`.                                                      | Blackbox Exporter ngừng thì AS-04, AS-05, AS-07 cùng mất dữ liệu mà không có cảnh báo nào. Cần thêm job scrape `localhost:9115/metrics` tên `blackbox`. | Đã xử lý: job `blackbox` có trên `main`, không gắn `environment` (PR #71) |
| 7   | `alertmanager.yml` chưa có IH-1.                                                    | Chưa đáp ứng FR-24, AC11.                                                                                                                               | Đã xử lý (PR #70), kèm `role!="monitoring"`                               |
| 8   | Chưa có rule `MySQLExporterCannotConnect`.                                          | Sự cố ngày 08/12 (cổng mở, exporter không kết nối được) sẽ không có cảnh báo khi AS-07 chuyển sang TCP.                                                 | Đã xử lý (PR #61)                                                         |

Ngoài ra, cấu hình đang chạy trên VM1 lệch với `main` (3C kiểm tra ngày 09/12, PR #50 mục 4.1):

- AS-01 Critical trên VM1 là > 90 %, trên `main` là > 95 % (BL-21.1).
- VM1 có job `node-file-sd` và nhãn `role`, `env` chưa có trong repository. Một số series trùng `host` nhưng khác `instance`, nên rule dùng `without (cpu, mode)` có thể sinh hai Alert cho một máy. Nhóm thay đổi cấu hình VM1 mở PR đưa `prometheus.yml` và file `file_sd` về repository; Baseline mục 2.5 quy định target động thuộc job `node`.
- Nguyên tắc: sửa trong repository qua PR rồi mới áp dụng lên VM1, không sửa trực tiếp trên VM1.
- Cập nhật 18/12: job `node-file-sd`, nhãn `env` và job tạm đã gỡ khỏi VM1 (PR #56, #63). Tình trạng VM1 so với `main` sau Tuần 7 ghi ở file đối chiếu nêu trên (mục 2, 3.5).

Nhóm 3 chạy `promtool check rules` và `promtool check config` trước khi mở PR. Sau khi áp dụng, kiểm tra trên Prometheus UI (Alerts) rằng mỗi Alert có đúng bộ nhãn của cảnh báo đó theo mục 9.3 và quy ước ở mục 8.1: cảnh báo AS có `host`, `scenario`, `severity` và `environment` theo job (AS-09 của job `blackbox`, AS-10 không có `environment`); cảnh báo tự giám sát không có `scenario`, `environment`.

## 10. Những điểm cần xác nhận

| Nội dung                                              | Trạng thái    | Hướng xử lý                                                                                                                                                                                                                    | Người phụ trách | Thời hạn      |
| :---------------------------------------------------- | :------------ | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------- | :------------ |
| Ngưỡng và `for` của AS-01, AS-02, AS-03, AS-06, AS-08 | Giữ nguyên    | 3C đo 7 ngày (SCRUM-69, review PR #51): RAM không vượt 85 %; CPU vượt 80 % trong 5 phút trên cả 3 VM, chủ yếu khi chạy thử tải; Disk VM1 đã > 85 % (12 GB, dùng khoảng 91 %). Giữ ngưỡng, theo dõi tiếp CPU và Disk VM1.       | Nhóm 1 / Nhóm 4 | Tuần 7        |
| Thời gian phát hiện Host Down                         | Đã đề xuất    | `for: 1m`, probe timeout 5 s (BL-01.2, BL-07). Đo thực tế khi tắt VM2, VM3.                                                                                                                                                    | Nhóm 4          | Tuần 7        |
| ICMP probe qua Tailscale                              | Đã xác minh   | 3C kiểm `probe_success` và `up` của job `blackbox-icmp` trên `vm-web`, `vm-db` liên tục 1 giờ trước khi bật IH-1 (17/12): mỗi chuỗi 240/240 mẫu thành công, không khoảng trống (PR #70). IH-1 end-to-end (AC11) vẫn chưa kiểm. | Nhóm 3 / Nhóm 4 | Tuần 8 (AC11) |
| HTTP module                                           | Đã chốt       | `http_2xx`, phương thức GET, chấp nhận 2xx (BL-08).                                                                                                                                                                            | –               | –             |
| Database                                              | Đã chốt       | MySQL (QĐ-02).                                                                                                                                                                                                                 | –               | –             |
| Metric Database Connections                           | Đã chốt       | `mysql_global_status_threads_connected` / `mysql_global_variables_max_connections`.                                                                                                                                            | –               | –             |
| MySQL mở cổng nhưng từ chối đăng nhập hoặc truy vấn   | Đã triển khai | Rule `MySQLExporterCannotConnect` có trên `main` (PR #61), không đưa vào dịch vụ tương quan (RD-3 mục 4.5). Kiểm tra truy vấn SQL (FR-06) vẫn là Could.                                                                        | –               | –             |
| Kênh gửi notification                                 | Đã chốt       | Telegram.                                                                                                                                                                                                                      | –               | –             |
| Label chung cho inhibition                            | Đã chốt       | `host` (Baseline mục 2.5, QĐ-10).                                                                                                                                                                                              | –               | –             |
| Phát hiện Monitoring Server ngừng                     | Đã chốt       | Heartbeat RD-2 (`rd2-rd3-specification.md`).                                                                                                                                                                                   | –               | –             |
| Job `blackbox` cho AS-09                              | Đã làm        | Có trên `main`, không gắn `environment` (PR #71); triển khai VM1 17/12.                                                                                                                                                        | –               | –             |
| AC cho AS-06, AS-08, AS-09, AS-10                     | Đã có         | AC19 – AC22 trong tiêu chí nghiệm thu 0.4 (PR #72; AC20 – AC22 mức Nên có).                                                                                                                                                    | –               | –             |

## 11. Tài liệu tham khảo

1. Prometheus – Alerting Rules: https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
2. Prometheus – Alerting Overview: https://prometheus.io/docs/alerting/latest/overview/
3. Prometheus – Query Functions: https://prometheus.io/docs/prometheus/latest/querying/functions/
4. Prometheus – Jobs and Instances: https://prometheus.io/docs/concepts/jobs_instances/
5. Alertmanager Documentation: https://prometheus.io/docs/alerting/latest/alertmanager/
6. Alertmanager Configuration: https://prometheus.io/docs/alerting/latest/configuration/
7. Blackbox Exporter Repository: https://github.com/prometheus/blackbox_exporter
8. Node Exporter Repository: https://github.com/prometheus/node_exporter
9. Prometheus MySQL Exporter: https://github.com/prometheus/mysqld_exporter
10. Prometheus PostgreSQL Exporter: https://github.com/prometheus-community/postgres_exporter

Ghi chú:

- Các tài liệu cần được đối chiếu với phiên bản công cụ mà nhóm thực tế sử dụng.
- Các điều kiện và Metric trong tài liệu là đề xuất phân tích, chưa đồng nghĩa đã được triển khai và xác minh.
- Cần bổ sung cấu hình và kết quả kiểm thử thực tế khi chuyển sang giai đoạn Prototype.

---

## 12. Lịch sử cập nhật

| Ngày       | Nội dung                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 21/11/2026 | Tạo bản nháp Alert Scenarios, xác định 10 tình huống cảnh báo thuộc nhóm Host, Web, Database và Monitoring.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 21/11/2026 | Chuẩn hóa cấu trúc tài liệu theo Metrics Inventory; bổ sung nguyên tắc xây dựng Alert, phân biệt Detection Time và Notification Time, làm rõ TCP/SQL, Host Down/Scrape Failure, Alert Inhibition và các điểm cần xác nhận.                                                                                                                                                                                                                                                                                                                                                                                   |
| 21/11/2026 | Bổ sung quy ước tham số cảnh báo, làm rõ thời gian xử lý notification, điều kiện Trigger/Recovery, Alert Inhibition và ánh xạ Acceptance Criteria.                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 09/12/2026 | v0.2 (SCRUM-78): thêm đặc tả Alert Rule AS-01 – AS-10 (mục 9.3), điều kiện Resolved, chênh lệch với `main` (mục 9.4). Chốt quy tắc inhibition IH-1 cho FR-24 (mục 8). AS-07 đổi nguồn chính sang TCP probe. Cập nhật giả định và mục 10.                                                                                                                                                                                                                                                                                                                                                                     |
| 09/12/2026 | v0.2 – rà soát 1 (review của 3C): thêm rule `MySQLExporterCannotConnect` và giới hạn của TCP probe cho AS-07; làm rõ AS-09 chưa giám sát Blackbox Exporter cho đến khi có job `blackbox`; ghi chênh lệch cấu hình VM1 với `main`; cập nhật mục 10 theo số đo 7 ngày.                                                                                                                                                                                                                                                                                                                                         |
| 18/12/2026 | v0.3 (SCRUM-99): mục 8.1 theo cấu hình đã merge ở PR #70 – IH-1 thêm `role!="monitoring"`, IH-2 thêm `scenario=~"AS-.+"` ở source và target; thêm quy ước nhãn cảnh báo tự giám sát (không `scenario`, `role: monitoring`, không `environment`). Mục 9.3: AS-03 thêm `/mnt/testfs` và bộ lọc `fstype` như rule trên `main`; AS-10 bỏ `environment`, thêm `site`, `rack`, `role`. Mục 9.4: cả 8 chênh lệch đã xử lý. Theo review của Đức (3C) trên PR #80: mục 9.4 kiểm nhãn theo đặc tả từng cảnh báo; mục 10 cập nhật ICMP đã xác minh, job `blackbox`, `MySQLExporterCannotConnect`, AC cho AS-06 – AS-10. |
| 20/12/2026 | v0.3 (SCRUM-99), theo review của Đức (3C) trên PR #80: mục 9.2 đồng bộ bảng AS ↔ AC với `acceptance_criteria.md` 0.4 mục 8.1 (AS-06 → AC20, AS-08 → AC21, AS-09 → AC19, AS-10 → AC22; thêm AC27 cho tình huống qua dịch vụ tương quan), sửa ghi chú dưới bảng cho khớp mục 10.                                                                                                                                                                                                                                                                                                                               |

---

**Tài liệu liên quan:**

- Jira Task: SCRUM-78 – Đặc tả cảnh báo AS-01 – AS-10 và quy tắc Host Down inhibition.
- Jira Task: SCRUM-6 – Khảo sát bài toán giám sát hệ thống.
- Jira Task: SCRUM-8 – Liệt kê và phân loại Metrics.
- Tài liệu: `problem-survey.md`.
- Tài liệu: `metrics-inventory.md`.
- Tài liệu: `baseline.md`, `requirements-traceability-matrix.md`.
- Tài liệu: `docs/design/rd2-rd3-specification.md`.
