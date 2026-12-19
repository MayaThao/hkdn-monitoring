# TÀI LIỆU CẤU HÌNH, TRIỂN KHAI VÀ ROLLBACK HEARTBEAT

## 1. Thông tin nhiệm vụ

| Thông tin | Chi tiết |
|---|---|
| Dự án | N4.7 - Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu |
| Nhóm | N2 - Xây dựng hạ tầng và môi trường thử nghiệm |
| Jira | SCRUM-103 |
| Nhiệm vụ | Task 3 - Hoàn thiện tài liệu cấu hình, triển khai và rollback Heartbeat |
| Người thực hiện | Chung Tiểu Phi |
| Ngày bắt đầu | 17/12/2026 |
| Ngày cập nhật | 19/12/2026 |
| Đặc tả tham chiếu | RD-2 v0.7 |
| Máy chủ phụ trách | VM1 - Monitoring Server |
| Thành phần phối hợp | Heartbeat Runner trên VM2 |
| Trạng thái | Đang hoàn thiện tài liệu |

## 2. Mục tiêu và phạm vi

### 2.1. Mục tiêu

- Tài liệu hóa thiết kế và logic xử lý Heartbeat.
- Mô tả cơ chế kiểm tra Watchdog qua Alertmanager API.
- Hướng dẫn cấu hình và triển khai giám sát Heartbeat trên VM1.
- Hướng dẫn kiểm tra metrics và Alert Rule HeartbeatStale.
- Xây dựng quy trình sao lưu và rollback an toàn.
- Tổng hợp kết quả kiểm thử và ảnh minh chứng.
- Hỗ trợ triển khai lại, bảo trì và nghiệm thu hệ thống.

### 2.2. Phạm vi thực hiện

Phi phụ trách logic Heartbeat và tích hợp giám sát
trên VM1.

Sương phụ trách tích hợp Heartbeat Runner,
Telegram, systemd và Node Exporter Textfile
Collector trên VM2.

Tài liệu sử dụng kết quả mới nhất của SCRUM-101
và SCRUM-102 theo RD-2 v0.7, đồng thời tham chiếu
SCRUM-104 của Sương về triển khai trên VM2.

Các thành phần tích hợp được đối chiếu theo commit
88bfe55 của Task 1. Việc triển khai và vận hành
VM2 vẫn thuộc phạm vi phối hợp với Sương.

Task 3 chỉ cập nhật tài liệu, không thay thế
phạm vi công việc của các thành viên khác.

### 2.3. Ngoài phạm vi

- Thay đổi kiến trúc RD-2 khi chưa được phê duyệt.
- Thay đổi Alert Rules không liên quan.
- Thay đổi cấu hình Alertmanager ngoài phạm vi.
- Ghi đè dữ liệu vận hành File SD.
- Triển khai chính thức khi chưa được phê duyệt.

## 3. Tài liệu tham chiếu

| Tài liệu | Phiên bản hoặc nguồn |
|---|---|
| RD-2/RD-3 Specification | Draft v0.7, cập nhật 18/12/2026 |
| Main baseline | 24903db |
| Đặc tả cập nhật | PR #62, đã merge vào main |
| SCRUM-101 - Heartbeat Logic | PR #67, commit 88bfe55 |
| SCRUM-102 - Prometheus Integration | PR #74, commit 22616b4 |
| SCRUM-104 - Triển khai VM2 | PR #77, commit 0e8c148 |
| SCRUM-99 - Quy ước cảnh báo | PR #80, commit 7e0d987 |

### 3.1. Liên kết tài liệu

- [Đặc tả RD-2/RD-3](../design/rd2-rd3-specification.md)
- [PR 62 - Cập nhật đặc tả](https://github.com/MayaThao/hkdn-monitoring/pull/62)
- [PR 67 - Task 1](https://github.com/MayaThao/hkdn-monitoring/pull/67)
- [PR 74 - Task 2](https://github.com/MayaThao/hkdn-monitoring/pull/74)
- [Báo cáo Task 1](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/docs/contributions/n2-heartbeat-logic-design.md)
- [Báo cáo Task 2](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/docs/contributions/n2-heartbeat-prometheus-integration.md)

- [PR 77 - Triển khai Heartbeat trên VM2](https://github.com/MayaThao/hkdn-monitoring/pull/77)
- [PR 80 - Đối chiếu triển khai và quy ước cảnh báo](https://github.com/MayaThao/hkdn-monitoring/pull/80)

### 3.2. Trạng thái đặc tả

Tài liệu ban đầu ngày 17/12/2026 tham chiếu
RD-2 v0.2 đến Draft v0.4.

Ngày 19/12/2026, Task 3 được đồng bộ với main
tại commit 24903db. PR #62 đã được merge và
đặc tả RD-2/RD-3 hiện là Draft v0.7.

Các tham số BL-22.x vẫn mang trạng thái Draft
theo đặc tả. Không xem việc merge tài liệu là
phê duyệt toàn bộ tham số để nghiệm thu chính thức.

PR #67, #74, #75, #77 và #80 vẫn đang mở tại
thời điểm rà soát. Các kết quả từ những PR này
được tham chiếu theo commit cụ thể, không mặc định
là cấu hình đã merge hoặc đã triển khai live.

## 4. Kiến trúc hệ thống Heartbeat

### 4.1. Hạ tầng triển khai

| Máy chủ | Hostname | Tailscale IP | Vai trò |
|---|---|---|---|
| VM1 | vm1-monitoring | 100.88.182.70 | Monitoring Server |
| VM2 | vm2-webserver | 100.96.202.53 | Web Server và Heartbeat |
| VM3 | vm3-database | 100.75.248.109 | Database Server |

### 4.2. Thành phần liên quan

| Thành phần | Vị trí | Chức năng |
|---|---|---|
| Prometheus | VM1 | Thu thập metrics và đánh giá Alert Rules |
| Alertmanager | VM1 | Định tuyến và gửi cảnh báo |
| Watchdog | VM1 | Cung cấp tín hiệu hoạt động của hệ thống |
| Heartbeat Runner | VM2 | Kiểm tra Watchdog định kỳ |
| Node Exporter | VM2 | Cung cấp metrics Heartbeat |
| Textfile Collector | VM2 | Đọc file metrics Heartbeat |
| Telegram Health | VM2 | Kiểm tra getMe và theo dõi lỗi gửi tin |
| Telegram Bot API | Bên ngoài | Tiếp nhận thông báo và yêu cầu kiểm tra bot |

### 4.3. Sơ đồ kiến trúc

```mermaid
flowchart TD
    subgraph VM1["VM1 - Monitoring Server"]
        P["Prometheus"]
        A["Alertmanager"]
        W["Watchdog"]
        R["HeartbeatStale"]
        P --> W
        W --> A
        P --> R
        R --> A
    end

    subgraph VM2["VM2 - Web Server"]
        H["Heartbeat Runner"]
        M["heartbeat.prom"]
        N["Node Exporter"]
        G["Telegram Health"]
        H --> G
        G --> M
        H --> M
        M --> N
    end

    H -->|"Watchdog API"| A
    P -->|"Scrape metrics"| N
    H -->|"Telegram Bot API"| T["Telegram"]
    G -->|"getMe"| T
    A -->|"HeartbeatStale"| T
```

### 4.4. Hai cơ chế giám sát

Heartbeat trên VM2 phát hiện sự cố của hệ thống
giám sát VM1 và gửi Telegram trực tiếp.

Prometheus trên VM1 sử dụng HeartbeatStale
để phát hiện bộ Heartbeat trên VM2 ngừng
cập nhật timestamp.

Hai cơ chế bổ sung cho nhau và không sử dụng
heartbeat_status để tạo thêm cảnh báo trùng lặp.

Telegram Health bổ sung khả năng quan sát kênh
gửi tin trực tiếp của Heartbeat. Hai metrics
Telegram được thu thập qua Node Exporter và
phục vụ hiển thị trên Grafana.

Không tạo Alert Rule mới cho hai metrics này.
AS-10 chỉ giám sát receiver của Alertmanager,
không thay thế Telegram Health trên VM2.

## 5. Thiết kế và luồng xử lý Heartbeat

### 5.1. Cấu trúc mã nguồn

| File | Chức năng |
|---|---|
| heartbeat_core.py | Kiểm tra API, phân loại trạng thái và xử lý sự cố |
| heartbeat_schedule.py | Quản lý khung giờ cảnh báo |
| heartbeat_overrides.py | Xử lý pause-until và active-until |
| heartbeat_engine.py | Điều phối logic và cung cấp dữ liệu metrics |
| heartbeat_notification.py | Quản lý gửi tin, retry và hạn chế trùng lặp |
| heartbeat_runner.py | Điều phối tiến trình Heartbeat |
| metrics_writer.py | Ghi metrics cho Node Exporter Textfile Collector |
| telegram_notifier.py | Gửi thông báo qua Telegram Bot API |
| telegram_health.py | Kiểm tra getMe và theo dõi số lần gửi lỗi |
| config.json | Lưu thông số cấu hình |

Mã nguồn tham chiếu nằm tại monitoring/heartbeat/
trong commit 88bfe55 của PR #67.

Bản tích hợp gồm 10 file triển khai và cấu hình,
cùng 11 file kiểm thử. Runner, Notifier,
Metrics Writer và Telegram Health được tích hợp
phối hợp với phần triển khai VM2 của Sương.

### 5.2. Kiểm tra Alertmanager API

Heartbeat gọi API:

`GET http://100.88.182.70:9093/api/v2/alerts?filter=alertname="Watchdog"`

Chu kỳ kiểm tra là 30 giây.
Thời gian chờ API là 5 giây.

### 5.3. Phân loại trạng thái

| Trạng thái | Điều kiện |
|---|---|
| OK | HTTP 200, Watchdog active và updatedAt không cũ quá 150 giây |
| STALE | Không có Watchdog hợp lệ hoặc updatedAt cũ quá 150 giây |
| UNREACHABLE | Lỗi kết nối, timeout, lỗi giao thức HTTP hoặc HTTP khác 200 |

Không tự động đi theo HTTP redirect.

Các ngoại lệ HTTPException được xử lý để
chu kỳ kiểm tra không bị gián đoạn bởi
các lỗi giao thức HTTP.

### 5.4. Xử lý sự cố

- Sau 3 lần kiểm tra lỗi liên tiếp, mở sự cố.
- Gửi thông báo INCIDENT.
- Khi sự cố tiếp diễn, gửi REMINDER mỗi 30 phút.
- Khi khôi phục trong khoảng cảnh báo liên tục,
  gửi RECOVERY và reset trạng thái sự cố.
- Hạn chế gửi thông báo trùng lặp.
- Không tạo RECOVERY cho sự cố thuộc khoảng
  cảnh báo cũ đã kết thúc.
- Reset bộ đếm khi chuyển từ trạng thái không
  gửi tin sang cho phép gửi tin.
- Không tính các lỗi tích lũy ngoài khoảng gửi tin.
- Khi Heartbeat khởi động lại, trạng thái sự cố
  được khởi tạo lại.
- Nếu sự cố tiếp tục sau restart, thông báo
  INCIDENT có dấu hiệu Heartbeat vừa khởi động lại.
- Hủy thông báo INCIDENT đang chờ nếu sự cố
  đã khôi phục.

### 5.5. Khung giờ hoạt động

| Tham số | Giá trị hiện tại |
|---|---|
| Múi giờ | Asia/Ho_Chi_Minh |
| Khung hoạt động VM1 | 16:00 - 23:00 |
| Thời gian chờ đầu khung | 15 phút |
| Thời gian ngừng gửi cuối khung | 10 phút |
| Khoảng gửi cảnh báo | 16:15 - 22:50 |

Heartbeat tiếp tục kiểm tra API và cập nhật
metrics ngoài khoảng gửi cảnh báo.

Khi kết thúc khung giờ lúc 22:50, nếu sự cố
chưa khôi phục thì xử lý SCHEDULE_END.

Theo hành vi triển khai tại commit 88bfe55,
nếu lần kiểm tra tại thời điểm kết thúc
khung giờ trả về OK và sự cố vẫn đang mở,
gửi RECOVERY một lần trước khi reset.

Nếu sự cố vẫn tồn tại, phát sinh SCHEDULE_END.
Không tiếp tục retry thông báo thông thường
ngoài khoảng gửi tin.

Hành vi RECOVERY tại ranh giới cuối khung
được kiểm thử tại test_103 và test_114.
Đây là hành vi của mã nguồn tham chiếu,
không phải thay đổi mới đối với đặc tả RD-2.

### 5.6. Ngoại lệ lịch hoạt động

| File | Chức năng | Giới hạn |
|---|---|---|
| pause-until | Tạm ngừng gửi cảnh báo | Không vượt quá 23:00 cùng ngày tạo file |
| active-until | Cho phép gửi ngoài khung | Tối đa 48 giờ tính từ mtime của file |

Thư mục mặc định trong module xử lý:

`/var/lib/heartbeat/overrides/`

Nếu cả hai ngoại lệ cùng có hiệu lực,
pause-until được ưu tiên.

Module ghi log kích hoạt, kết thúc và lỗi đọc
ngoại lệ.

Khi cả hai file cùng có hiệu lực, pause-until
được ưu tiên và cảnh báo xung đột được ghi
mỗi chu kỳ cho đến khi xung đột kết thúc.

File không hợp lệ phải được bỏ qua và ghi log.
Người vận hành cần thông báo trong nhóm trước
khi tạo ngoại lệ lịch hoạt động.

Cơ chế ghi log xung đột được kiểm thử tại
test_121, test_122 và test_123.

### 5.7. Gửi thông báo Telegram

Thông báo Heartbeat có tiền tố [HEARTBEAT]
để phân biệt với Alertmanager.

Module Notification quản lý sự kiện đang chờ,
hạn chế gửi lại sự kiện đã thành công và
thử gửi lại sau 30 giây khi phù hợp.

Các thông báo cuối khung giờ chỉ được
thử gửi một lần.

Lỗi gửi Telegram được ghi log.

Theo RD-2 v0.7, Telegram Health gọi getMe khi
khởi động và định kỳ mỗi 10 phút, không gửi tin
trong quá trình kiểm tra này.

heartbeat_telegram_up phản ánh kết quả kiểm tra
getMe gần nhất. Chỉ số bằng 1 khi kiểm tra
thành công và bằng 0 khi kiểm tra thất bại.

heartbeat_telegram_failures_total tăng một lần
cho mỗi lần sendMessage thất bại. getMe thất bại
hoặc gửi tin thành công không làm tăng bộ đếm.

Bộ đếm có thể reset khi tiến trình khởi động lại.
Không sử dụng giá trị tuyệt đối của bộ đếm để
kết luận số lỗi mới trong một khoảng thời gian.

Token Telegram được nạp qua EnvironmentFile
của systemd. Khi đổi token cần restart dịch vụ.
Không lưu token trong repository hoặc ảnh minh chứng.

Không sử dụng AS-10 của Alertmanager để
khẳng định lỗi gửi Telegram trực tiếp
của Heartbeat đã được phát hiện.

### 5.8. Dữ liệu metrics

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| heartbeat_last_check_timestamp_seconds | Gauge | Timestamp lần kiểm tra gần nhất |
| heartbeat_status | Gauge | 1 = OK, 0 = lỗi |
| heartbeat_alerting_enabled | Gauge | 1 = cho phép gửi tin, 0 = không cho phép |
| heartbeat_telegram_up | Gauge | 1 = getMe thành công, 0 = thất bại |
| heartbeat_telegram_failures_total | Counter | Tổng số lần sendMessage thất bại |

Heartbeat Engine cung cấp ba metrics trạng thái.
Telegram Health cung cấp hai metrics Telegram.

Runner tổng hợp năm metrics và chuyển cho
Metrics Writer trên VM2 để Node Exporter
Textfile Collector cung cấp dữ liệu.

Prometheus trên VM1 thu thập metrics thông qua
Node Exporter trên VM2.

## 6. Hướng dẫn cấu hình Heartbeat

### 6.1. File cấu hình

File cấu hình trong repository:

`monitoring/heartbeat/config.json`

Phiên bản tham chiếu: SCRUM-101, commit 88bfe55, RD-2 v0.7.

Nội dung cấu hình hiện tại:

```json
{
    "alertmanager_url": "http://100.88.182.70:9093",
    "check_interval_seconds": 30,
    "api_timeout_seconds": 5,
    "failure_threshold": 3,
    "stale_threshold_seconds": 150,
    "reminder_interval_seconds": 1800,
    "schedule": {
        "timezone": "Asia/Ho_Chi_Minh",
        "start_time": "16:00",
        "end_time": "23:00",
        "start_grace_minutes": 15,
        "end_grace_minutes": 10
    }
}
```

### 6.2. Giải thích các tham số

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| alertmanager_url | http://100.88.182.70:9093 | Địa chỉ Alertmanager trên VM1 |
| check_interval_seconds | 30 | Chu kỳ kiểm tra tính bằng giây |
| api_timeout_seconds | 5 | Thời gian chờ API |
| failure_threshold | 3 | Số lần lỗi liên tiếp trước khi báo |
| stale_threshold_seconds | 150 | Ngưỡng thời gian Watchdog bị cũ |
| reminder_interval_seconds | 1800 | Chu kỳ nhắc lại sự cố |
| timezone | Asia/Ho_Chi_Minh | Múi giờ xử lý lịch |
| start_time | 16:00 | Thời gian bắt đầu hoạt động VM1 |
| end_time | 23:00 | Thời gian kết thúc hoạt động VM1 |
| start_grace_minutes | 15 | Khoảng chờ đầu khung |
| end_grace_minutes | 10 | Khoảng ngừng gửi cuối khung |

Các tham số thuộc đặc tả Draft phải được
đối chiếu với phiên bản baseline được duyệt
trước khi triển khai chính thức.

Các tham số bổ sung trong mã nguồn v0.7:

| Tham số | Giá trị | Vị trí |
|---|---|---|
| RETRY_INTERVAL | 30 giây | heartbeat_notification.py |
| CHECK_INTERVAL | 600 giây | telegram_health.py |
| getMe timeout | 5 giây | telegram_health.py |
| TELEGRAM_TIMEOUT | 10 giây | telegram_notifier.py |
| OVERRIDE_DIR | /var/lib/heartbeat/overrides | heartbeat_runner.py |

Các tham số trên được khai báo trong mã nguồn,
không phải trường bổ sung trong config.json.

Đặc tả RD-2 v0.7 ghi T_SEND = 15 giây ở trạng thái
Draft, trong khi commit 88bfe55 sử dụng timeout
sendMessage là 10 giây.

Cần thống nhất sự khác biệt này trước nghiệm thu
chính thức. SCRUM-103 chỉ ghi nhận hiện trạng,
không thay đổi mã nguồn hoặc thông số vận hành.

### 6.3. Quy tắc điều chỉnh cấu hình

- API timeout phải nhỏ hơn chu kỳ kiểm tra.
- Ngưỡng số lần thất bại phải là số nguyên dương.
- Thời gian bắt đầu phải nhỏ hơn thời gian kết thúc.
- Khoảng chờ đầu và cuối khung không được âm.
- Khoảng gửi cảnh báo sau khi tính thời gian
  chờ phải hợp lệ.
- Múi giờ phải được khai báo rõ ràng.
- Không tự ý thay đổi các tham số RD-2
  khi chưa thống nhất với nhóm.

Khi thay đổi chu kỳ kiểm tra Heartbeat,
cần rà soát lại biểu thức HeartbeatStale.

Ngưỡng hiện tại là 90 giây, tương ứng
3 lần chu kỳ kiểm tra 30 giây.

### 6.4. Cấu hình ngoại lệ lịch hoạt động

Thư mục mặc định trong module:

`/var/lib/heartbeat/overrides/`

Runner tại commit 88bfe55 truyền OVERRIDE_DIR
riêng cho Heartbeat Engine.

Thư mục overrides triển khai trên VM2 theo
PR #77 là /var/lib/heartbeat/overrides/.

Hai file ngoại lệ sử dụng trên VM2:

- /var/lib/heartbeat/overrides/pause-until
- /var/lib/heartbeat/overrides/active-until

Không nhầm thư mục mặc định của module
với đường dẫn được Runner sử dụng thực tế.

Mỗi file chứa một mốc thời gian kết thúc
theo định dạng ISO 8601 có múi giờ.

Ví dụ định dạng:

`2026-12-17T20:30:00+07:00`

Đây chỉ là ví dụ minh họa định dạng,
không phải mốc thời gian sử dụng thực tế.

Quy tắc xử lý:

- pause-until được ưu tiên hơn active-until.
- Khi hai ngoại lệ cùng có hiệu lực, ghi log
  cảnh báo xung đột trong mỗi chu kỳ kiểm tra.
- pause-until không vượt quá 23:00 cùng ngày
  theo mtime của file.
- active-until không vượt quá 48 giờ
  tính từ mtime của file.
- File sai định dạng hoặc không có múi giờ
  sẽ bị bỏ qua và ghi log lỗi.
- File hết hiệu lực không còn tác động
  đến trạng thái cho phép gửi cảnh báo.

Trước khi tạo ngoại lệ cần thông báo
cho các thành viên liên quan.

Việc thao tác file ngoại lệ thực tế trên VM2
cần phối hợp với thành viên phụ trách VM2.

### 6.5. Cấu hình bảo mật Telegram

- Không lưu Bot Token trực tiếp trong config.json.
- Không đưa Bot Token lên GitHub.
- Không hiển thị Bot Token trong ảnh minh chứng.
- File chứa thông tin bí mật cần giới hạn
  quyền truy cập phù hợp, theo RD-2 là 600.
- Sử dụng Bot và nhóm Telegram đã thống nhất
  với các thành viên liên quan.
- Thông báo trực tiếp của Heartbeat sử dụng
  tiền tố [HEARTBEAT].

Theo tài liệu SCRUM-104, PR #77, commit 0e8c148,
các đường dẫn triển khai trên VM2 gồm:

| Thành phần | Đường dẫn hoặc giá trị |
|---|---|
| Thư mục mã nguồn | /opt/hkdn-monitoring |
| File bí mật | /etc/heartbeat/heartbeat.env |
| Chủ sở hữu file bí mật | root:root |
| Quyền file bí mật | 600 |
| Quyền thư mục /etc/heartbeat | 700 |
| Thư mục metrics | /var/lib/heartbeat/metrics |
| File metrics | /var/lib/heartbeat/metrics/heartbeat.prom |
| Thư mục overrides | /var/lib/heartbeat/overrides |
| Service | heartbeat-runner.service |

File EnvironmentFile cung cấp hai biến:

- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID

Không đưa giá trị thực của các biến này vào
tài liệu, repository hoặc ảnh minh chứng.

Cấu hình systemd tham chiếu tại PR #77:

| Thuộc tính | Giá trị |
|---|---|
| Type | simple |
| User | suong |
| Group | suong |
| WorkingDirectory | /opt/hkdn-monitoring |
| EnvironmentFile | /etc/heartbeat/heartbeat.env |
| PYTHONPATH | /opt/hkdn-monitoring |
| PYTHONDONTWRITEBYTECODE | 1 |
| ExecStart | /usr/bin/python3 -B -m monitoring.heartbeat.heartbeat_runner |
| Restart | on-failure |
| RestartSec | 10 |
| NoNewPrivileges | true |
| PrivateTmp | true |
| StandardOutput | journal |
| StandardError | journal |
| WantedBy | multi-user.target |

Khi thay đổi token, cần restart heartbeat-runner
để systemd nạp lại EnvironmentFile.

Telegram Health kiểm tra getMe khi khởi động
và định kỳ 600 giây. Kiểm tra này không gửi tin.

Mọi thay đổi service, quyền truy cập và secret
trên VM2 phải phối hợp với Sương.

### 6.6. Đồng bộ cấu hình giữa VM1 và VM2

| Thành phần | Máy chủ | Phạm vi cấu hình |
|---|---|---|
| Alertmanager API | VM1 | Watchdog và kết nối API |
| Heartbeat Runner | VM2 | Chu kỳ kiểm tra và xử lý sự cố |
| Heartbeat Schedule | VM2 | Khung giờ và ngoại lệ |
| Telegram Sender | VM2 | Gửi thông báo trực tiếp |
| Telegram Health | VM2 | Kiểm tra getMe và theo dõi lỗi gửi |
| Metrics Writer | VM2 | Ghi đủ 5 metrics Heartbeat |
| Node Exporter | VM2 | Cung cấp metrics Heartbeat |
| Prometheus | VM1 | Thu thập metrics từ VM2 |
| HeartbeatStale | VM1 | Phát hiện timestamp không cập nhật |

Cấu hình trên VM1 và VM2 phải được kiểm tra
đồng bộ trước khi nghiệm thu.

Không sao chép token Telegram hoặc cấu hình
riêng của VM2 sang VM1 nếu không cần thiết.

### 6.7. Trạng thái cấu hình

Các thông số trong mục này phản ánh mã nguồn
Task 1 tại commit 88bfe55, RD-2 v0.7 và cấu hình
systemd tham chiếu từ PR #77.

Theo kết quả phối hợp với Sương, VM2 đã cập nhật
các module Heartbeat v0.7 và cung cấp đủ 5 metrics.

SCRUM-102 đã xác nhận VM1 thu thập được cả
5 metrics từ Node Exporter trên VM2.

Đây là kết quả triển khai thử nghiệm và kiểm tra
tích hợp, không đồng nghĩa các PR đã merge hoặc
hệ thống đã hoàn thành nghiệm thu chính thức.

Việc triển khai chính thức vẫn cần căn cứ vào
phiên bản đã được review, merge và thống nhất.

## 7. Điều kiện trước khi triển khai

### 7.1. Điều kiện về mã nguồn

- Pull Request liên quan đã được review và merge.
- Xác định commit chính thức cần triển khai.
- Đối chiếu phiên bản RD-2 được phê duyệt.
- Kiểm tra kết quả Unit Test và Integration Test.
- Kiểm tra bộ kiểm thử Alert Rule HeartbeatStale.
- Kiểm tra hồi quy nhãn AS-10.
- Đối chiếu Watchdog và HeartbeatStale với
  quy ước tự giám sát tại PR #80.
- Xác nhận phiên bản tích hợp Runner, Notifier,
  Metrics Writer và Telegram Health.
- Rà soát các tham số Draft chưa thống nhất.
- Thống nhất thời gian triển khai với nhóm.
- Chuẩn bị phương án sao lưu và rollback.

Không sử dụng nhánh chưa được phê duyệt
để triển khai chính thức.

### 7.2. Điều kiện về hạ tầng

| Thành phần | Điều kiện |
|---|---|
| VM1 | Đang hoạt động và có thể truy cập SSH |
| VM2 | Đang hoạt động và kết nối được VM1 |
| Tailscale | Kết nối ổn định |
| Prometheus | Service active |
| Alertmanager | Service active |
| Node Exporter VM2 | Cung cấp metrics qua cổng 9100 |
| Heartbeat Runner | Hoạt động và cập nhật đủ 5 metrics |
| Telegram Health | Có metrics trạng thái getMe và bộ đếm lỗi |
| Textfile Collector | Không có lỗi đọc file metrics |
| Watchdog | Active trên Alertmanager |
| Đồng hồ hệ thống | Đồng bộ thời gian |
| Ổ đĩa VM1 | Đủ dung lượng lưu trữ và sao lưu |

### 7.3. Kiểm tra trên VM1

Kết nối SSH từ Windows:

```powershell
ssh vboxuser@100.88.182.70
```

Kiểm tra thông tin máy chủ:

```bash
hostname
date -Is
timedatectl status
df -h
free -h
tailscale status
```

Kiểm tra các dịch vụ:

```bash
systemctl is-active prometheus
systemctl is-active prometheus-alertmanager
systemctl is-active prometheus-node-exporter
```

Kiểm tra cấu hình hiện tại:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml

sudo promtool check rules /etc/prometheus/alert_rules.yml
```

Kiểm tra kết nối tới Node Exporter trên VM2:

```bash
nc -zv 100.96.202.53 9100

curl -fsS --max-time 5   http://100.96.202.53:9100/metrics   | grep '^heartbeat_'
```

Kết quả mong đợi:

- Các dịch vụ giám sát ở trạng thái active.
- Cấu hình Prometheus và Alert Rules hợp lệ.
- VM1 kết nối được Node Exporter trên VM2.
- Có đủ năm metrics Heartbeat.
- heartbeat_telegram_up bằng 1 khi getMe thành công.
- heartbeat_telegram_failures_total được đánh giá
  theo mức tăng trong khoảng thời gian kiểm tra,
  có xem xét khả năng reset bộ đếm.
- node_textfile_scrape_error bằng 0.
- Timestamp Heartbeat được cập nhật định kỳ.
- Metrics nguồn của VM2 vẫn giữ environment=Server.

### 7.4. Kiểm tra Watchdog

Trên VM1:

```bash
curl -fsS --max-time 5   'http://localhost:9093/api/v2/alerts?filter=alertname="Watchdog"'   | python3 -m json.tool
```

Cần kiểm tra:

- Có alert Watchdog.
- status.state là active.
- updatedAt được cập nhật định kỳ.
- Tuổi của updatedAt phù hợp với ngưỡng RD-2.

Trạng thái Watchdog là tín hiệu để Heartbeat
đánh giá hoạt động của hệ thống giám sát VM1.

### 7.5. Ghi nhận trạng thái trước triển khai

Trước khi thay đổi cấu hình, cần ghi nhận:

- Commit nguồn được phê duyệt.
- Số lượng scrape targets đang UP và DOWN.
- Số lượng Alert Rules được nạp.
- Trạng thái healthy của Alert Rules.
- Trạng thái Watchdog.
- Trạng thái các dịch vụ.
- SHA256 của file cấu hình cần cập nhật.
- SHA256 của prometheus.yml và targets.yml
  để kiểm tra các file ngoài phạm vi.
- Trạng thái và độ mới của 5 metrics Heartbeat.
- Trạng thái Telegram Health trước triển khai.
- Phiên bản mã nguồn live và candidate.
- Thời gian bắt đầu triển khai.

Sử dụng trạng thái thực tế tại thời điểm
triển khai làm baseline đối chiếu.

Không mặc định số lượng targets và rules
luôn giống với lần thử nghiệm SCRUM-102.

Tại đợt kiểm tra ngày 19/12/2026:

- Cấu hình Alert Rules live có 16 rules.
- Cấu hình candidate có 17 rules.
- Candidate tham chiếu commit 22616b4 của PR #74.
- HeartbeatStale unit tests: 9/9 PASS.
- AS-10 regression tests: 2/2 PASS.
- Kiểm tra API alert cô lập: 5/5 PASS.

Các số liệu này là kết quả kiểm thử tham chiếu,
không phải số lượng bắt buộc của hệ thống
tại mọi thời điểm triển khai.

Candidate chưa được áp dụng vào Prometheus live
trong đợt kiểm tra v0.7 này.

## 8. Hướng dẫn triển khai giám sát Heartbeat trên VM1

### 8.1. Nguyên tắc triển khai

Phần giám sát Heartbeat trên VM1 sử dụng
Prometheus đang vận hành.

Không cần cài đặt một Prometheus mới
hoặc tạo thêm scrape job cho Heartbeat
nếu job Node Exporter hiện tại đã thu thập
được metrics từ VM2.

Phạm vi thay đổi theo PR #74, commit 22616b4:

- Chuẩn hóa labels của Watchdog.
- Bổ sung Alert Rule HeartbeatStale.
- Loại bỏ environment khỏi HeartbeatStale
  ngay trong biểu thức PromQL.
- Giữ nguyên environment trên metrics nguồn.

Không thay đổi các Alert Rules không liên quan,
scrape configuration, relabeling hoặc routing.

Watchdog giữ nguyên vector(1), severity none
và cơ chế định tuyến null-receiver hiện có.

### 8.2. Các file liên quan

| Đường dẫn | Vai trò |
|---|---|
| monitoring/prometheus/alert_rules.yml | Alert Rules trong repository |
| tests/prometheus/heartbeat_stale_test.yml | Bộ kiểm thử HeartbeatStale |
| monitoring/prometheus/tests/as10_labels_test.yml | Bộ kiểm thử hồi quy AS-10 |
| /etc/prometheus/alert_rules.yml | Alert Rules đang vận hành |
| /etc/prometheus/prometheus.yml | Cấu hình Prometheus đang vận hành |
| /etc/prometheus/file_sd/targets.yml | Dữ liệu vận hành File SD |

File targets.yml trên VM1 được quản lý
bởi cơ chế quản lý target động.

Không ghi đè hoặc xóa file targets.yml
trong quy trình triển khai Heartbeat.

### 8.3. Đồng bộ mã nguồn

Sử dụng một bản checkout sạch trên VM1.

Trong thư mục repository đã được xác định:

```bash
git status -sb

git fetch origin

git log -1 --oneline origin/main
```

Sau khi xác nhận không có thay đổi
cục bộ cần giữ lại:

```bash
git switch main

git pull --ff-only origin main

git rev-parse HEAD
```

Kiểm tra commit hiện tại có chứa
phiên bản HeartbeatStale đã được phê duyệt.

Nếu chưa có hoặc repository đang có
thay đổi cục bộ thì dừng triển khai.

Không sử dụng git reset --hard
để xóa thay đổi đang thực hiện.

Commit 22616b4 của PR #74 là baseline candidate
đã được kiểm thử trong SCRUM-102.

Không mặc định commit này đã có trong main.
Nếu PR chưa merge, chỉ sử dụng candidate trong
môi trường kiểm thử được phép và tách biệt
với cấu hình đang vận hành.

### 8.4. Kiểm tra mã nguồn Alert Rule

Từ thư mục gốc repository:

```bash
grep -n -A 10 'alert: HeartbeatStale'   monitoring/prometheus/alert_rules.yml

promtool check rules   monitoring/prometheus/alert_rules.yml

promtool test rules   tests/prometheus/heartbeat_stale_test.yml

promtool test rules   monitoring/prometheus/tests/as10_labels_test.yml

grep -n -A 12 'alert: Watchdog' monitoring/prometheus/alert_rules.yml
```

Kết quả mong đợi:

- Alert Rule HeartbeatStale tồn tại.
- Không có lỗi cú pháp.
- Bộ kiểm thử Alert Rule thành công.
- HeartbeatStale: 9/9 test case PASS theo candidate.
- AS-10: 2/2 test case hồi quy PASS theo candidate.
- Watchdog giữ nguyên biểu thức vector(1).
- Watchdog và HeartbeatStale có role: monitoring.
- Không gắn environment hoặc scenario cho hai rule.

Cần kiểm tra cả nội dung biểu thức,
thời gian duy trì, labels và annotations
theo phiên bản đã được phê duyệt.

Biểu thức candidate của HeartbeatStale:

```promql
time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90
```

Thời gian duy trì: 1m.

Biểu thức này loại bỏ environment khỏi kết quả
đánh giá rule mà không thay đổi metrics nguồn.

Không sửa scrape config hoặc relabeling để
loại bỏ nhãn environment của Node Exporter.

Labels tự giám sát theo PR #80:

| Label | Watchdog | HeartbeatStale |
|---|---|---|
| host | vm-monitoring | vm-web |
| site | site-01 | site-01 |
| rack | rack-01 | rack-02 |
| role | monitoring | monitoring |
| severity | none | warning |
| environment | Không gắn | Không gắn |
| scenario | Không gắn | Không gắn |

### 8.5. Đối chiếu cấu hình repository và VM1

Thực hiện từ thư mục gốc repository:

```bash
sudo diff -u   /etc/prometheus/alert_rules.yml   monitoring/prometheus/alert_rules.yml
```

Lệnh diff trả mã 1 khi có khác biệt.
Điều này không đồng nghĩa file bị lỗi.

Cần kiểm tra toàn bộ khác biệt trước khi áp dụng.

Nếu phát hiện khác biệt ngoài phạm vi
Watchdog và HeartbeatStale, dừng triển khai
và phối hợp với thành viên phụ trách Alert Rules.

Candidate tại commit 22616b4 đã được đối chiếu
với main tại commit 24903db. Khác biệt Alert Rules
chỉ thuộc Watchdog và HeartbeatStale.

Kết quả đối chiếu repository không thay thế
việc kiểm tra trực tiếp file live trên VM1.

Không tự động ghi đè toàn bộ file Alert Rules
chỉ để bổ sung một rule mới.

### 8.6. Bảo vệ cấu hình đang vận hành

Không ghi đè prometheus.yml khi chỉ
triển khai Alert Rule HeartbeatStale.

Giữ nguyên các file rules bổ sung đang được
tham chiếu trong cấu hình thực tế.

Không thay đổi Alertmanager nếu tuyến gửi
HeartbeatStale hiện tại đã phù hợp.

Không thay đổi targets.yml vận hành.

File SD là dữ liệu vận hành cần được bảo toàn.
Không ghi đè hoặc xóa targets.yml khi triển khai
và rollback riêng Alert Rules.

Script setup-monitoring.sh có cơ chế
kiểm tra đồng nhất Alert Rules trước khi deploy.

Do đó, khi Alert Rules trên VM1 khác repository,
không bỏ qua hoặc vô hiệu hóa bước kiểm tra
chỉ để triển khai HeartbeatStale.

Việc cập nhật Alert Rules cần được thực hiện
theo quy trình có kiểm soát và được
trưởng nhóm thống nhất.

### 8.7. Trình tự triển khai chính thức

1. Kiểm tra đầy đủ các điều kiện triển khai.
2. Xác nhận mã nguồn và commit được phê duyệt.
3. Ghi nhận trạng thái hệ thống trước triển khai.
4. Sao lưu Alert Rules và ghi nhận SHA256.
5. Chuẩn bị file Alert Rules ứng viên.
6. Kiểm tra file ứng viên bằng promtool.
7. Đối chiếu các thay đổi và bảo vệ rules hiện có.
8. Áp dụng file đã được kiểm tra.
9. Kiểm tra toàn bộ cấu hình Prometheus.
10. Reload Prometheus.
11. Kiểm tra kết quả reload.
12. Kiểm tra Alert Rule HeartbeatStale.
13. Kiểm tra metrics Heartbeat và hồi quy.
14. Ghi nhận kết quả triển khai.

Quy trình sao lưu, kiểm tra ứng viên,
áp dụng cấu hình và rollback chi tiết
được trình bày tại mục 11 và mục 12.

### 8.8. Kiểm tra sau khi áp dụng cấu hình

Sau khi file Alert Rules đã được cập nhật
theo quy trình sao lưu và kiểm tra:

```bash
sudo promtool check rules   /etc/prometheus/alert_rules.yml

sudo promtool check config   /etc/prometheus/prometheus.yml
```

Chỉ reload khi các bước kiểm tra thành công:

```bash
sudo systemctl reload prometheus

systemctl is-active prometheus

sudo journalctl -u prometheus   --since "5 minutes ago" --no-pager
```

Kiểm tra kết quả reload trên Prometheus:

```promql
prometheus_config_last_reload_successful
```

Kết quả mong đợi là 1.

Cần đối chiếu thêm thời điểm reload
để xác nhận đây là kết quả của lần
cập nhật cấu hình vừa thực hiện.

```promql
prometheus_config_last_reload_success_timestamp_seconds
```

Nếu kiểm tra cấu hình, reload hoặc
kiểm tra hồi quy thất bại, thực hiện
rollback theo mục 12.

### 8.9. Trạng thái triển khai

SCRUM-102 đã thực hiện triển khai thử nghiệm
HeartbeatStale trên VM1 và rollback thành công.

Kết quả sau rollback:

- Prometheus active.
- 21/21 Alert Rules healthy.
- 11/11 scrape targets UP.
- SHA256 của Alert Rules khớp bản sao lưu.

Đây là số liệu tại thời điểm thử nghiệm,
không phải tiêu chí số lượng cố định
cho những lần triển khai tiếp theo.

Kết quả trên là thử nghiệm lịch sử của SCRUM-102.

Kết quả bổ sung ngày 19/12/2026 theo RD-2 v0.7:

| Hạng mục | Kết quả |
|---|---|
| Alert Rules live | 16 rules |
| Alert Rules candidate | 17 rules |
| HeartbeatStale unit tests | 9/9 PASS |
| AS-10 regression tests | 2/2 PASS |
| Kiểm tra API alert cô lập | 5/5 PASS |
| Metrics Heartbeat live | 5/5 |
| Scrape targets cuối đợt kiểm tra | 11/11 UP |
| Blackbox probe cuối đợt kiểm tra | 4/4 thành công |
| SHA256 Alert Rules live | Không thay đổi |

Candidate được kiểm tra trên Prometheus cô lập,
không áp dụng vào Prometheus live trên VM1.

HeartbeatStale firing trong môi trường cô lập
không có nhãn environment hoặc scenario.

Trong quá trình kiểm tra live có thời điểm
hai scrape targets VM3 bị DOWN. Lần kiểm tra
sau xác nhận cả 11 targets đã UP trở lại.
Chưa xác định nguyên nhân gốc của gián đoạn.

Task 3 tài liệu hóa quy trình triển khai,
không tự động áp dụng cấu hình mới lên VM1.

Việc triển khai chính thức chỉ được thực hiện
sau khi các điều kiện phê duyệt được đáp ứng.

## 9. Hướng dẫn kiểm tra metrics Heartbeat

### 9.1. Danh sách metrics

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| heartbeat_last_check_timestamp_seconds | Gauge | Thời điểm kiểm tra gần nhất theo Unix timestamp |
| heartbeat_status | Gauge | 1 = OK, 0 = lỗi |
| heartbeat_alerting_enabled | Gauge | 1 = cho phép gửi cảnh báo, 0 = không cho phép |
| heartbeat_telegram_up | Gauge | 1 = getMe thành công, 0 = thất bại |
| heartbeat_telegram_failures_total | Counter | Tổng số lần gửi Telegram thất bại |

Runner tại commit 88bfe55 tổng hợp đủ năm
metrics và ghi file thông qua Metrics Writer.

Ba metrics trạng thái được cập nhật theo
chu kỳ kiểm tra Heartbeat.

Hai metrics Telegram được xuất cùng chu kỳ,
nhưng getMe chỉ được kiểm tra khi khởi động
và định kỳ 600 giây.

Bộ đếm lỗi chỉ tăng khi thao tác gửi Telegram
trả về thất bại, không tăng do getMe thất bại.

Chu kỳ cấu hình hiện tại là 30 giây.

### 9.2. Kiểm tra metrics tại VM2

Phối hợp với thành viên phụ trách VM2
để kiểm tra Heartbeat Runner và Node Exporter.

Thực hiện trên VM2:

```bash
systemctl is-active heartbeat-runner

systemctl is-active prometheus-node-exporter

sudo cat /var/lib/heartbeat/metrics/heartbeat.prom
```

Tên service và đường dẫn trên đã được đối chiếu
với SCRUM-104, PR #77, commit 0e8c148.

VM2 sử dụng heartbeat-runner.service và file
/var/lib/heartbeat/metrics/heartbeat.prom.

Mọi thao tác thay đổi service trên VM2
phải phối hợp với thành viên phụ trách.

Kiểm tra metrics thông qua Node Exporter:

```bash
curl -fsS --max-time 5   http://localhost:9100/metrics   | grep '^heartbeat_'
```

Kết quả cần có đủ năm metrics.

Kiểm tra thêm node_textfile_scrape_error
thông qua Node Exporter. Giá trị mong đợi là 0.

heartbeat_telegram_up bằng 1 xác nhận lần
kiểm tra getMe gần nhất thành công, không
khẳng định mọi lần gửi Telegram đều thành công.

Không hiển thị thông tin Bot Token
hoặc các dữ liệu bí mật trong minh chứng.

### 9.3. Kiểm tra kết nối từ VM1

Thực hiện trên VM1:

```bash
nc -zv 100.96.202.53 9100

curl -fsS --max-time 5   http://100.96.202.53:9100/metrics   | grep '^heartbeat_'
```

Nếu Node Exporter cung cấp đủ năm metrics
thì tiếp tục kiểm tra trên Prometheus.

Kiểm tra lỗi Textfile Collector từ VM1:

```bash
curl -fsS --max-time 5 http://100.96.202.53:9100/metrics | grep '^node_textfile_scrape_error '
```

Giá trị mong đợi là 0.

Nếu không có metrics, kiểm tra kết nối,
Heartbeat Runner, file textfile và
cấu hình Node Exporter trên VM2.

### 9.4. Kiểm tra trên Prometheus

Truy cập giao diện Prometheus:

`http://100.88.182.70:9090`

Thực hiện các truy vấn PromQL sau.

Kiểm tra trạng thái Node Exporter VM2:

```promql
up{job="node",host="vm-web"}
```

Kết quả mong đợi khi VM2 hoạt động là 1.

Kiểm tra timestamp:

```promql
heartbeat_last_check_timestamp_seconds{host="vm-web"}
```

Kiểm tra trạng thái Heartbeat:

```promql
heartbeat_status{host="vm-web"}
```

Kiểm tra trạng thái cho phép cảnh báo:

```promql
heartbeat_alerting_enabled{host="vm-web"}
```

Kiểm tra tuổi của timestamp:

```promql
time() - heartbeat_last_check_timestamp_seconds{host="vm-web"}
```

Giá trị tuổi timestamp cần phù hợp
với chu kỳ kiểm tra, thời gian xử lý
và chu kỳ scrape của Prometheus.

### 9.4.1. Kiểm tra Telegram Health

Kiểm tra kết quả getMe gần nhất:

```promql
heartbeat_telegram_up{host="vm-web"}
```

Kiểm tra bộ đếm lỗi gửi Telegram:

```promql
heartbeat_telegram_failures_total{host="vm-web"}
```

Kiểm tra mức tăng trong 5 phút:

```promql
increase(heartbeat_telegram_failures_total{host="vm-web"}[5m])
```

Kiểm tra reset bộ đếm trong một giờ:

```promql
resets(heartbeat_telegram_failures_total{host="vm-web"}[1h])
```

Kiểm tra Textfile Collector:

```promql
node_textfile_scrape_error{host="vm-web"}
```

Nguyên tắc đánh giá:

- telegram_up bằng 1: getMe gần nhất thành công.
- telegram_up bằng 0: getMe thất bại hoặc
  chưa có lần kiểm tra thành công.
- failures_total là bộ đếm tích lũy trong
  vòng đời tiến trình.
- increase bằng 0: không quan sát thấy mức
  tăng bộ đếm trong khoảng dữ liệu kiểm tra.
- resets giúp nhận diện sự giảm của counter
  trong khoảng thời gian truy vấn.

Không xem failures_total lớn hơn 0 là bằng
chứng Telegram đang lỗi tại thời điểm hiện tại.

Không xem getMe thành công là bằng chứng
sendMessage chắc chắn thành công.

Không tạo Alert Rule mới cho hai metrics
Telegram. AS-10 chỉ giám sát receiver của
Alertmanager, không thay thế Telegram Health.

### 9.5. Kiểm tra timestamp cập nhật định kỳ

Trên VM1, đọc metrics tại hai thời điểm
cách nhau 35 giây:

```bash
for i in 1 2; do
    date -Is

    curl -fsS --max-time 5       http://100.96.202.53:9100/metrics       | grep '^heartbeat_'

    if [ "$i" -eq 1 ]; then
        sleep 35
    fi
done
```

Kết quả mong đợi:

- Có đủ năm metrics tại cả hai thời điểm.
- Timestamp lần sau lớn hơn timestamp lần trước.
- heartbeat_status có giá trị 0 hoặc 1.
- heartbeat_alerting_enabled có giá trị 0 hoặc 1.
- heartbeat_telegram_up có giá trị 0 hoặc 1.
- heartbeat_telegram_failures_total không âm.
- Bộ đếm có thể reset khi tiến trình khởi động lại.

Nếu timestamp không tăng, kiểm tra
Heartbeat Runner và thực hiện thêm
các lần đo để xác định nguyên nhân.

Không chỉ dựa vào trạng thái service active
để kết luận chương trình hoạt động đúng.

Khoảng lấy mẫu 35 giây là phép kiểm tra
tham chiếu, không phải giới hạn tuyệt đối
của thời gian cập nhật timestamp.

Cần xét thời gian gọi API, getMe, gửi tin,
xử lý chương trình và chu kỳ scrape.

### 9.6. Kiểm tra theo khung giờ

| Điều kiện | heartbeat_alerting_enabled |
|---|---|
| Trong khung 16:15 - 22:50, không có ngoại lệ | 1 |
| Ngoài khung gửi cảnh báo | 0 |
| pause-until hợp lệ | 0 |
| active-until hợp lệ, không có pause-until | 1 |
| Cả pause-until và active-until cùng có hiệu lực | 0 |

Khoảng gửi cảnh báo thông thường bắt đầu
lúc 16:15 và kết thúc khi đến 22:50.

Ngoài khung gửi cảnh báo, Heartbeat vẫn
tiếp tục kiểm tra API và cập nhật metrics.

Telegram Health tiếp tục hoạt động độc lập
với trạng thái cho phép gửi cảnh báo.

Khi hai ngoại lệ cùng có hiệu lực, pause-until
được ưu tiên và Runner ghi nhận cảnh báo
xung đột theo từng chu kỳ.

heartbeat_status bằng 0 ngoài khung
không đồng nghĩa hệ thống phải gửi
thông báo INCIDENT.

### 9.7. Kiểm tra labels

Metrics được thu thập từ Node Exporter VM2
cần có các labels phù hợp với cấu hình
Prometheus được phê duyệt.

| Label | Giá trị tham chiếu |
|---|---|
| job | node |
| instance | 100.96.202.53:9100 (quan sát thực tế ngày 19/12/2026) |
| host | vm-web |
| site | site-01 |
| rack | rack-02 |
| environment | Server |
| role | webserver |

Giá trị instance phụ thuộc cấu hình Prometheus
đang vận hành. vm2-webserver là tên tham chiếu
trong quy ước nhận diện target trước đó.

Kết quả SCRUM-102 ngày 19/12/2026 xác nhận
cả năm metrics nguồn có environment=Server,
role=webserver và host=vm-web.

Theo candidate tại commit 22616b4,
HeartbeatStale đặt role thành monitoring
và loại bỏ environment bằng biểu thức
max without (environment).

Không gắn scenario vào HeartbeatStale.
Các labels nhận diện target còn lại được
giữ theo kết quả biểu thức và labels của rule.

Không thay đổi scrape config hoặc relabeling
để loại bỏ environment trên metrics nguồn.

Candidate đã được kiểm tra API cô lập,
chưa được áp dụng vào Prometheus live
trong đợt kiểm tra v0.7.

Không gắn scenario vào scrape target
chỉ để nhận diện Heartbeat.

### 9.8. Xử lý khi không có metrics

Có thể sử dụng truy vấn sau để kiểm tra
sự vắng mặt của metric timestamp:

```promql
absent(heartbeat_last_check_timestamp_seconds{host="vm-web"})
```

Nếu metric không tồn tại, biểu thức absent
trả về một mẫu có giá trị 1.

Đây là truy vấn chẩn đoán thủ công,
không phải Alert Rule mới được triển khai.

Cần phân biệt:

- Node Exporter không truy cập được.
- Node Exporter hoạt động nhưng thiếu metric.
- Metric tồn tại nhưng timestamp không tăng.

Ba trường hợp này không hoàn toàn tương đương.

Cần phân biệt thêm trường hợp Heartbeat vẫn
cập nhật timestamp nhưng Telegram Health lỗi.

HeartbeatStale chỉ đánh giá timestamp của
metric còn tồn tại. Khi metric biến mất,
không mặc định HeartbeatStale sẽ firing.

Các sự cố mất kết nối hoặc mất scrape target
VM2 thuộc phạm vi giám sát AS-04 và AS-09
theo điều kiện tương ứng của từng rule.

Không bổ sung absent Alert Rule mới
trong phạm vi SCRUM-103.

### 9.9. Kết quả kiểm tra RD-2 v0.7

Kết quả tham chiếu SCRUM-102 ngày 19/12/2026:

| Hạng mục | Kết quả |
|---|---|
| Metrics từ Node Exporter VM2 | 5/5 |
| Metrics thu thập trên Prometheus | 5/5 |
| heartbeat_status | 1 tại thời điểm kiểm tra |
| heartbeat_alerting_enabled | 1 tại thời điểm kiểm tra |
| heartbeat_telegram_up | 1 tại thời điểm kiểm tra |
| node_textfile_scrape_error | 0 |
| Tuổi timestamp lúc 20:07:13 ngày 19/12/2026 | 13.60 giây |
| Scrape targets cuối đợt | 11/11 UP |
| Blackbox probes cuối đợt | 4/4 thành công |

Trong quá trình kiểm tra, bộ đếm lỗi Telegram
đã được quan sát ở giá trị 10 và sau đó là 7.

Các truy vấn increase trong 5 phút tại những
thời điểm kiểm tra không ghi nhận mức tăng.

Truy vấn resets trong một giờ tại lần kiểm tra
cuối trả về 0. Kết quả này không giải thích
được sự giảm trước đó từ 10 xuống 7.

Chưa đủ căn cứ xác định nguyên nhân thay đổi
bộ đếm hoặc nguyên nhân gốc của lỗi gửi tin.

Không kết luận Telegram luôn hoạt động ổn định
chỉ dựa vào kết quả getMe thành công.

Các kết quả trên là số liệu quan sát tại
những thời điểm kiểm tra, không phải kết quả
kiểm thử liên tục hoặc nghiệm thu HB-12.

## 10. Hướng dẫn kiểm tra cảnh báo HeartbeatStale

### 10.1. Nội dung Alert Rule

Phiên bản candidate tham chiếu: SCRUM-102,
commit 22616b4, PR #74.

Phiên bản d870426 là baseline lịch sử
trước khi cập nhật RD-2 v0.7.

Candidate được chuẩn hóa theo xác nhận
của trưởng nhóm My ngày 19/12/2026
và quy ước tự giám sát tại PR #80.

```yaml
- name: heartbeat-alerts
  rules:
    - alert: HeartbeatStale
      expr: time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90
      for: 1m
      labels:
        severity: warning
        host: vm-web
        site: site-01
        rack: rack-02
        role: monitoring
      annotations:
        summary: "Heartbeat stale on {{ $labels.host }}"
        description: "Heartbeat on {{ $labels.host }} has not updated its timestamp for more than 90 seconds."
```

Rule phát hiện Heartbeat ngừng cập nhật
timestamp trong khi Prometheus vẫn
thu thập được metric.

max without (environment) loại bỏ nhãn
environment khỏi kết quả biểu thức.

Nếu nhiều chuỗi chỉ khác nhau về environment,
biểu thức sử dụng timestamp lớn nhất.

Metrics nguồn vẫn giữ environment=Server.
Không thay đổi scrape config hoặc relabeling.

Không gắn environment hoặc scenario
cho Alert Rule HeartbeatStale.

### 10.2. Điều kiện cảnh báo

| Thành phần | Giá trị |
|---|---|
| Ngưỡng timestamp | Lớn hơn 90 giây |
| Thời gian duy trì | 1 phút |
| Severity | warning |
| Role | monitoring |
| Host | vm-web |
| Site | site-01 |
| Rack | rack-02 |
| Environment | Không gắn |
| Scenario | Không gắn |
| Chu kỳ đánh giá tham chiếu | 15 giây |

Khi tuổi timestamp lớn hơn 90 giây,
rule có thể chuyển sang Pending
tại lần đánh giá phù hợp tiếp theo.

Nếu điều kiện tiếp tục đúng trong 1 phút,
rule chuyển sang Firing.

Thời gian phát hiện thực tế còn phụ thuộc
vào chu kỳ scrape, chu kỳ đánh giá,
thời điểm dừng Heartbeat và độ trễ hệ thống.

Không khẳng định Telegram luôn nhận tin
chính xác sau 150 giây.

### 10.3. Kiểm thử tự động bằng promtool

Thực hiện từ thư mục gốc repository
có chứa candidate Task 2 tại commit 22616b4:

```bash
promtool check rules   monitoring/prometheus/alert_rules.yml

promtool test rules   tests/prometheus/heartbeat_stale_test.yml

promtool test rules   monitoring/prometheus/tests/as10_labels_test.yml
```

| Mã | Nội dung kiểm thử |
|---|---|
| TC01 | Timestamp cập nhật bình thường |
| TC02 | Chưa vượt ngưỡng 90 giây |
| TC03 | Điều kiện lỗi đang Pending |
| TC04 | Đủ điều kiện Firing |
| TC05 | Heartbeat khôi phục |
| TC06 | Metric không tồn tại |
| TC07 | Loại bỏ environment, chuẩn hóa role và giữ labels target |
| TC08 | Hai chuỗi stale chỉ khác environment tạo một alert |
| TC09 | Timestamp mới nhất được ưu tiên và metrics nguồn giữ environment |

Bộ kiểm thử Task 2 sử dụng chu kỳ
đánh giá 15 giây.

Với chuỗi dữ liệu giả lập timestamp
giữ nguyên tại 0:

- Tại 90 giây: chưa thỏa điều kiện lớn hơn 90.
- Tại 105 giây: kiểm tra trạng thái Pending.
- Tại 150 giây: chưa đủ thời gian duy trì.
- Tại 165 giây: xác nhận Firing.

Đây là các mốc của dữ liệu kiểm thử,
không phải thời gian cố định cho
mọi tình huống triển khai thực tế.

Kết quả lịch sử trong SCRUM-102:
7/7 trường hợp kiểm thử PASS.

Kết quả candidate tại commit 22616b4,
kiểm thử ngày 19/12/2026:

| Bộ kiểm thử | Kết quả |
|---|---|
| promtool check rules | 17 rules hợp lệ |
| HeartbeatStale TC01-TC09 | 9/9 PASS |
| AS-10 regression tests | 2/2 PASS |

TC07 xác nhận role được đổi thành monitoring,
environment bị loại bỏ, đồng thời giữ job,
instance, host, site và rack.

TC08 xác nhận hai chuỗi stale chỉ khác
environment tạo một cảnh báo.

TC09 xác nhận timestamp mới nhất được chọn,
không phát cảnh báo khi timestamp đó còn mới
và metric nguồn vẫn giữ environment.

AS-10 giữ scenario: AS-10, role: monitoring
và không gắn environment.

Không thay đổi logic hoặc labels AS-10
ngoài phạm vi candidate đã được đối chiếu.

### 10.4. Kiểm tra rule trên Prometheus

Truy cập:

`http://100.88.182.70:9090/alerts`

Tìm Alert Rule HeartbeatStale.

Có thể sử dụng truy vấn:

```promql
ALERTS{alertname="HeartbeatStale"}
```

Hoặc kiểm tra riêng trạng thái Pending:

```promql
ALERTS{alertname="HeartbeatStale",alertstate="pending"}
```

Kiểm tra trạng thái Firing:

```promql
ALERTS{alertname="HeartbeatStale",alertstate="firing"}
```

Khi hệ thống bình thường, các truy vấn
ALERTS có thể không trả về dữ liệu.

Cần kiểm tra trang Alerts hoặc Rules
để xác nhận rule đã được nạp.

Không nhầm việc không có dữ liệu
ALERTS với việc rule chưa được triển khai.

### 10.4.1. Kiểm tra API trên môi trường cô lập

Trong đợt kiểm tra ngày 19/12/2026,
candidate 17 rules được nạp vào một tiến trình
Prometheus riêng tại 127.0.0.1:19090.

Mock exporter tại 127.0.0.1:19100 cung cấp
timestamp cũ và labels mô phỏng VM2.

Prometheus cô lập sử dụng chu kỳ scrape
và evaluation 5 giây, không cấu hình gửi
cảnh báo qua Alertmanager.

Lệnh kiểm tra trong phiên thử nghiệm:

```bash
curl -fsS http://127.0.0.1:19090/api/v1/alerts | python3 -m json.tool
```

Kết quả đã ghi nhận:

- HeartbeatStale firing trong môi trường cô lập.
- Chỉ có một HeartbeatStale firing.
- Labels nhận diện target đúng kỳ vọng.
- Role là monitoring, severity là warning.
- Không có environment hoặc scenario.

Bộ kiểm tra API tự động đạt 5/5 PASS.

Sau kiểm thử, hai tiến trình thử nghiệm
đã được dừng và hai cổng thử nghiệm được
xác nhận không còn bị chiếm dụng.

Prometheus live trên VM1 vẫn hoạt động.
Không gửi Telegram từ môi trường cô lập.

Các cổng trên chỉ tồn tại trong phiên thử nghiệm,
không phải endpoint vận hành thường trực.

### 10.5. Kiểm thử thực tế HB-5

Chỉ thực hiện khi được trưởng nhóm
cho phép và có sự phối hợp của
thành viên phụ trách VM2.

Đây là quy trình kiểm thử thực tế HB-5,
không phải yêu cầu thực hiện lại trong Task 3.

Kết quả HB-5 lịch sử không được sử dụng
để khẳng định candidate v0.7 đã được
triển khai hoặc kiểm thử Telegram live.

Điều kiện trước khi kiểm thử:

- Prometheus và Alertmanager hoạt động.
- HeartbeatStale đã được nạp.
- Heartbeat Runner hoạt động.
- Node Exporter VM2 hoạt động.
- Timestamp cập nhật bình thường.
- Đã thống nhất thời gian dừng tối đa.
- Có người chịu trách nhiệm khởi động lại Runner.

Trình tự thực hiện:

1. Ghi nhận trạng thái ban đầu.
2. Dừng Heartbeat Runner trên VM2.
3. Giữ Node Exporter VM2 hoạt động.
4. Xác nhận file metrics vẫn còn.
5. Theo dõi tuổi của timestamp.
6. Ghi nhận trạng thái Pending.
7. Ghi nhận trạng thái Firing.
8. Kiểm tra thông báo Telegram.
9. Khởi động lại Heartbeat Runner.
10. Xác nhận timestamp tiếp tục tăng.
11. Kiểm tra rule trở về Inactive.
12. Kiểm tra thông báo Resolved.
13. Kiểm tra hồi quy hệ thống.

Các lệnh trên VM2 chỉ được sử dụng
trong phiên kiểm thử đã được cho phép.

Dừng Runner:

```bash
sudo systemctl stop heartbeat-runner
```

Khôi phục Runner:

```bash
sudo systemctl start heartbeat-runner

systemctl is-active heartbeat-runner
```

Nếu không xuất hiện cảnh báo trong
thời gian đã thống nhất, cần khôi phục
Runner và phân tích nguyên nhân.

Không kéo dài thời gian dừng service
chỉ để chờ chụp ảnh minh chứng.

### 10.6. Phân biệt thông báo Telegram

| Đặc điểm | Heartbeat trực tiếp | HeartbeatStale |
|---|---|---|
| Nguồn phát hiện | Heartbeat trên VM2 | Prometheus trên VM1 |
| Đối tượng giám sát | Hệ thống monitoring VM1 | Heartbeat Runner VM2 |
| Đường gửi | Telegram Bot API trực tiếp | Qua Alertmanager |
| Nhận diện | Tiền tố HEARTBEAT | Alertname HeartbeatStale |
| Trạng thái | INCIDENT, REMINDER, RECOVERY, SCHEDULE_END | Firing, Resolved |

Cần đối chiếu định tuyến Alertmanager
để bảo đảm HeartbeatStale không bị
chặn nhầm bởi inhibition hoặc route
không phù hợp.

Không thay đổi cấu hình định tuyến
khi chưa thống nhất với thành viên
phụ trách Alertmanager.

Theo trao đổi với thành viên phụ trách
Alert Rules và quy ước PR #80,
HeartbeatStale sử dụng role: monitoring
và không gắn scenario.

Cấu hình này phù hợp phạm vi loại trừ
cảnh báo tự giám sát khỏi inhibition
IH-1 và IH-2 theo quy ước tham chiếu.

Không xem đối chiếu labels là kết quả
kiểm thử định tuyến Telegram thực tế.

Không thay đổi Alertmanager routing
hoặc inhibition trong SCRUM-103.

### 10.7. Giới hạn của HeartbeatStale

Biểu thức candidate chỉ đánh giá
các chuỗi metric timestamp tồn tại.

max without (environment) chỉ gộp
các chuỗi có cùng tập labels còn lại.

Nếu các chuỗi khác nhau về instance
hoặc labels khác, chúng vẫn có thể
tạo các kết quả đánh giá riêng.

Nếu Node Exporter hoặc VM2 ngừng hoạt động,
metric có thể không còn được truy vấn.

Trong trường hợp metric biến mất hoàn toàn,
HeartbeatStale không tự tạo cảnh báo mới.

Cần kết hợp kiểm tra trạng thái up,
AS-04 và AS-09 theo phạm vi của
các Alert Rules được phê duyệt.

Không khẳng định HeartbeatStale thay thế
toàn bộ cơ chế phát hiện VM2 mất kết nối.

Việc bổ sung rule phát hiện metric biến mất
là nội dung cần thống nhất với nhóm,
không tự ý thực hiện trong Task 3.

### 10.8. Kết quả tham chiếu SCRUM-102

Kiểm thử thử nghiệm trên VM1 đã ghi nhận:

- HeartbeatStale Pending: PASS.
- HeartbeatStale Firing: PASS, xác nhận
  qua lịch sử Prometheus và Telegram.
- Telegram Firing: PASS.
- Heartbeat Runner khôi phục: PASS.
- HeartbeatStale trở về Inactive: PASS.
- Telegram Resolved: PASS.
- Kiểm tra hồi quy: PASS.
- Rollback cấu hình: PASS.

Không có ảnh chụp trực tiếp trạng thái
Firing tại thời điểm xảy ra.

Lần dừng Runner thứ hai kéo dài
9 phút 02 giây, vượt thời gian
dự kiến ban đầu.

Runner đã được khởi động lại và
xác nhận hoạt động bình thường.

Các giới hạn này cần được giữ nguyên
khi tổng hợp kết quả kiểm thử.

Task 3 không chạy lại HB-5 hoặc dừng
Heartbeat Runner trong bước viết tài liệu.

### 10.8.1. Kết quả bổ sung RD-2 v0.7

Ngày kiểm tra: 19/12/2026.

| Hạng mục | Kết quả |
|---|---|
| Alert Rules live | 16 rules |
| Alert Rules candidate | 17 rules |
| HeartbeatStale unit tests | 9/9 PASS |
| AS-10 regression tests | 2/2 PASS |
| Kiểm tra API cô lập | 5/5 PASS |
| Metrics nguồn giữ environment=Server | PASS |
| HeartbeatStale không có environment | PASS |
| HeartbeatStale không có scenario | PASS |
| SHA256 Alert Rules live trước và sau | Không thay đổi |
| Scrape targets cuối đợt kiểm tra | 11/11 UP |
| Blackbox probes cuối đợt kiểm tra | 4/4 thành công |

SHA256 candidate:

F9BE0A8170147B70771E25EDEE8E2D2F5CE2BFECDED83EFFFC427E0DAD8D8043

SHA256 Alert Rules live trước và sau kiểm thử:

E944922B9174772842D69C9F0508F5A464C223A7210D659F1E12F6322EF207E4

Minh chứng tham chiếu tại PR #74, commit 22616b4:

- 30-heartbeat-v07-watchdog-label-validation.png
- 39-heartbeat-v07-as10-regression-validation.png
- 40-heartbeat-v07-environment-removal-unit-test.png
- 41-heartbeat-v07-api-alert-label-validation.png
- 42-heartbeat-v07-post-test-live-regression.png

Thư mục minh chứng: infra/evidence/17-12-2026/.

Không triển khai candidate vào Prometheus live.
Không chạy lại HB-5 live hoặc kiểm thử
Telegram Firing/Resolved cho candidate v0.7.

Kết quả kiểm thử lịch sử được giữ nguyên
và không thay thế bằng kết quả cô lập.

### 10.9. Chuẩn hóa Alert Rule Watchdog

Phiên bản tham chiếu: PR #74, commit 22616b4.

```yaml
- name: watchdog-alerts
  rules:
    - alert: Watchdog
      expr: vector(1)
      labels:
        severity: none
        host: vm-monitoring
        site: site-01
        rack: rack-01
        role: monitoring
      annotations:
        summary: "Prometheus watchdog"
        description: "Prometheus is running and evaluating alert rules."
```

Watchdog giữ nguyên biểu thức vector(1)
và severity: none.

Bổ sung site, rack và role theo quy ước
tự giám sát tại PR #80.

Không gắn environment hoặc scenario.

Giữ cơ chế định tuyến null-receiver
đã được thiết kế cho Watchdog.

Không thay đổi chu kỳ đánh giá, API
Alertmanager hoặc logic Heartbeat Runner.

Đối chiếu với main tại commit 24903db
xác nhận khác biệt Alert Rules chỉ gồm
Watchdog và phần bổ sung HeartbeatStale.

Không thay đổi AS-10 hoặc các Alert Rules
không liên quan.

## 11. Quy trình sao lưu và áp dụng cấu hình

### 11.1. Mục đích

Sao lưu cấu hình trước khi triển khai
để có thể khôi phục hệ thống nếu xảy ra
lỗi cú pháp, lỗi reload hoặc lỗi hồi quy.

Quy trình phải bảo vệ các Alert Rules,
cấu hình Prometheus và dữ liệu vận hành
không thuộc phạm vi Heartbeat.

Quy trình trong mục 11 là hướng dẫn triển khai
riêng Alert Rules khi được nhóm phê duyệt.

Candidate RD-2 v0.7 tham chiếu PR #74,
commit 22616b4, bao gồm chuẩn hóa Watchdog
và bổ sung HeartbeatStale.

Không mặc định candidate đã được merge
hoặc được phép triển khai lên VM1.

SCRUM-103 chỉ cập nhật tài liệu,
không thực hiện triển khai live.

### 11.2. Phạm vi sao lưu

| File | Sao lưu | Phạm vi khôi phục |
|---|---|---|
| /etc/prometheus/alert_rules.yml | Bắt buộc | Khôi phục khi triển khai rule thất bại |
| /etc/prometheus/prometheus.yml | Bản tham chiếu | Không tự động ghi đè |
| /etc/prometheus/file_sd/targets.yml | Bản tham chiếu nếu tồn tại | Không tự động ghi đè hoặc xóa |
| Các file rules bổ sung | Kiểm kê và đối chiếu | Không thay đổi trong Task 3 |
| Cấu hình Alertmanager | Không thay đổi | Ngoài phạm vi triển khai này |

File targets.yml là dữ liệu vận hành,
được cập nhật bởi cơ chế quản lý target động.

Bản sao lưu targets.yml chỉ dùng để
đối chiếu và hỗ trợ xử lý sự cố theo
quy trình riêng đã được nhóm thống nhất.

Không sử dụng bản sao lưu cũ để ghi đè
các target động mới phát sinh.

Cấu hình prometheus.yml và targets.yml
được sao lưu để đối chiếu, không phải
đối tượng thay đổi của quy trình này.

Không sửa scrape config hoặc relabeling
để loại bỏ environment khỏi metrics nguồn.

Không sao lưu hoặc công khai Bot Token
trong tài liệu và ảnh minh chứng.

### 11.3. Chuẩn bị trước khi sao lưu

Các lệnh trong mục này thực hiện trên VM1,
trong phiên triển khai được phê duyệt.

Đăng nhập SSH và kiểm tra:

```bash
hostname
date -Is
df -h /var/backups

systemctl is-active prometheus

sudo promtool check config   /etc/prometheus/prometheus.yml
```

Nếu cấu hình hiện tại không hợp lệ,
dừng triển khai và xử lý nguyên nhân.

Cần bảo đảm không có thành viên khác
đang đồng thời cập nhật Alert Rules
trong phiên triển khai.

Trước khi triển khai, cần xác nhận:

- Phiên bản repository và commit được duyệt.
- Phạm vi thay đổi với người phụ trách Alert Rules.
- Không có phiên triển khai cấu hình đồng thời.
- Trạng thái Prometheus và Alertmanager.
- Tình trạng các targets và probes hiện tại.
- Người chịu trách nhiệm rollback.

Việc đối chiếu file bằng cmp không thay thế
cơ chế phối hợp hoặc khóa triển khai.

Nếu không bảo đảm được quyền cập nhật
độc quyền trong phiên triển khai, phải dừng.

### 11.4. Tạo thư mục sao lưu

Tạo thư mục riêng cho mỗi lần triển khai
để không ghi đè bản sao lưu trước đó:

```bash
BACKUP_DIR="/var/backups/scrum-103/$(date +%Y%m%d-%H%M%S)"

sudo install -d -m 0700 "$BACKUP_DIR"

printf '%s\n' "$BACKUP_DIR"
```

Ghi lại đường dẫn BACKUP_DIR trong
biên bản triển khai.

Sử dụng cùng đường dẫn này trong
các bước sao lưu và rollback.

### 11.5. Sao lưu các file cấu hình

```bash
sudo cp -a   /etc/prometheus/alert_rules.yml   "$BACKUP_DIR/alert_rules.yml.before"

sudo cp -a   /etc/prometheus/prometheus.yml   "$BACKUP_DIR/prometheus.yml.before"

if sudo test -f /etc/prometheus/file_sd/targets.yml; then
    sudo cp -a       /etc/prometheus/file_sd/targets.yml       "$BACKUP_DIR/targets.yml.reference"
fi
```

Kiểm tra danh sách file:

```bash
sudo ls -lah "$BACKUP_DIR"
```

Không tiếp tục nếu bản sao lưu Alert Rules
không được tạo thành công.

### 11.6. Kiểm tra SHA256

Tạo bản ghi SHA256 của file sao lưu:

```bash
sudo sha256sum   "$BACKUP_DIR/alert_rules.yml.before"   | sudo tee "$BACKUP_DIR/alert_rules.sha256"
```

Xác minh bản sao lưu:

```bash
sudo sha256sum -c   "$BACKUP_DIR/alert_rules.sha256"
```

Đối chiếu nội dung file sao lưu và file live:

```bash
sudo cmp   /etc/prometheus/alert_rules.yml   "$BACKUP_DIR/alert_rules.yml.before"
```

Lệnh cmp không in nội dung khi hai file giống nhau
và trả mã thoát 0.

Kiểm tra tính hợp lệ của file sao lưu:

```bash
sudo promtool check rules   "$BACKUP_DIR/alert_rules.yml.before"
```

Chỉ tiếp tục khi tất cả kiểm tra thành công.

Ghi nhận thêm SHA256 của các file tham chiếu:

```bash
sudo sha256sum /etc/prometheus/prometheus.yml \
    | sudo tee "$BACKUP_DIR/prometheus-live.sha256"

if sudo test -f /etc/prometheus/file_sd/targets.yml; then
    sudo sha256sum /etc/prometheus/file_sd/targets.yml \
        | sudo tee "$BACKUP_DIR/targets-live.sha256"
fi
```

SHA256 của targets.yml là ảnh chụp trạng thái
tại thời điểm ghi nhận.

Nếu SHA256 thay đổi do hoạt động quản lý
target động hợp lệ, cần ghi nhận nguyên nhân,
không tự động khôi phục bản sao lưu cũ.

Không sử dụng hash lịch sử để thay thế
việc tạo bản sao lưu mới trước triển khai.

### 11.7. Ghi nhận trạng thái hệ thống

Lưu trạng thái targets và rules trước triển khai:

```bash
set -o pipefail

curl -fsS --max-time 10   http://localhost:9090/api/v1/targets   | sudo tee "$BACKUP_DIR/targets-before.json" >/dev/null

curl -fsS --max-time 10   http://localhost:9090/api/v1/rules   | sudo tee "$BACKUP_DIR/rules-before.json" >/dev/null
```

Các kết quả này dùng để đối chiếu hồi quy
sau khi áp dụng cấu hình.

Cần ghi nhận số lượng targets UP và DOWN,
số lượng rules và trạng thái healthy.

Không coi các file JSON này là file cấu hình
có thể sao chép ngược vào Prometheus.

Kiểm tra trạng thái sẵn sàng của Prometheus:

```bash
curl -fsS --max-time 5 http://localhost:9090/-/ready
```

Baseline tham chiếu ngày 19/12/2026:

| Hạng mục | Kết quả tham chiếu |
|---|---|
| Alert Rules live | 16 rules |
| Alert Rules candidate | 17 rules |
| Scrape targets cuối đợt | 11/11 UP |
| Blackbox probes cuối đợt | 4/4 thành công |
| Metrics Heartbeat | 5/5 |

Các số liệu trên thuộc đợt kiểm tra SCRUM-102,
không phải trạng thái cố định của hệ thống.

Cần lấy lại baseline tại thời điểm triển khai
thực tế và giải thích các khác biệt.

### 11.8. Chuẩn bị file Alert Rules ứng viên

Thực hiện từ thư mục gốc repository
đã đồng bộ với phiên bản được phê duyệt.

Kiểm tra khác biệt:

```bash
sudo diff -u   /etc/prometheus/alert_rules.yml   monitoring/prometheus/alert_rules.yml
```

Chỉ sử dụng toàn bộ file từ repository
khi đã xác nhận không làm mất các rule
đang vận hành hoặc thay đổi ngoài phạm vi.

Nếu cấu hình live chứa các nội dung cần
giữ lại, phải chuẩn bị bản ứng viên phù hợp
và được thành viên phụ trách Alert Rules
xác nhận trước khi tiếp tục.

Trong trường hợp file repository đã được
xác nhận phù hợp, tạo bản ứng viên:

```bash
CANDIDATE="$BACKUP_DIR/alert_rules.yml.candidate"

sudo cp   monitoring/prometheus/alert_rules.yml   "$CANDIDATE"

sudo promtool check rules "$CANDIDATE"
```

Kiểm tra nội dung HeartbeatStale:

```bash
sudo grep -n -A 10   'alert: HeartbeatStale' "$CANDIDATE"

sudo diff -u   "$BACKUP_DIR/alert_rules.yml.before"   "$CANDIDATE"
```

Không tiếp tục nếu có thay đổi ngoài
phạm vi đã được phê duyệt.

Đối với candidate RD-2 v0.7, cần kiểm tra
cả Watchdog và HeartbeatStale:

```bash
sudo grep -n -A 12 'alert: Watchdog' "$CANDIDATE"

sudo grep -n -A 12 'alert: HeartbeatStale' "$CANDIDATE"

sudo sha256sum "$CANDIDATE"

promtool test rules tests/prometheus/heartbeat_stale_test.yml

promtool test rules monitoring/prometheus/tests/as10_labels_test.yml
```

Các bộ kiểm thử phải tương ứng chính xác
với nội dung candidate cần triển khai.

Nếu candidate khác file rules trong repository,
phải kiểm thử lại trên chính candidate đó.

Kết quả tham chiếu commit 22616b4:

- promtool check rules: 17 rules hợp lệ.
- HeartbeatStale: 9/9 PASS.
- AS-10 regression: 2/2 PASS.
- Kiểm tra API cô lập: 5/5 PASS.

SHA256 candidate đã kiểm thử ngày 19/12/2026:

F9BE0A8170147B70771E25EDEE8E2D2F5CE2BFECDED83EFFFC427E0DAD8D8043

Candidate sử dụng biểu thức:

```promql
time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90
```

Watchdog giữ vector(1) và severity: none.

Watchdog và HeartbeatStale không gắn
environment hoặc scenario.

AS-10 và các Alert Rules không liên quan
phải được bảo toàn.

Nếu sử dụng candidate có SHA256 khác,
cần đối chiếu và kiểm thử lại trước triển khai.

Lệnh diff trả mã 1 khi có khác biệt.
Đây không mặc định là lỗi thực thi.
Mã lớn hơn 1 cần được xử lý trước khi tiếp tục.

### 11.9. Áp dụng cấu hình có kiểm soát

Trước khi áp dụng, xác nhận file live
chưa thay đổi kể từ lúc sao lưu:

```bash
sudo cmp   /etc/prometheus/alert_rules.yml   "$BACKUP_DIR/alert_rules.yml.before"
```

Nếu cmp trả mã khác 0, dừng triển khai.

Cần đối chiếu thay đổi mới và tạo
bản sao lưu phù hợp trước khi tiếp tục.

Sử dụng file tạm cùng thư mục với
Alert Rules đang vận hành.

```bash
LIVE_RULES="/etc/prometheus/alert_rules.yml"

STAGED_RULES=$(sudo mktemp   /etc/prometheus/.alert_rules.yml.XXXXXX)
```

Chuẩn bị nội dung và giữ quyền truy cập:

```bash
sudo cp "$CANDIDATE" "$STAGED_RULES"

sudo chown --reference="$LIVE_RULES"   "$STAGED_RULES"

sudo chmod --reference="$LIVE_RULES"   "$STAGED_RULES"

sudo promtool check rules "$STAGED_RULES"
```

Sau khi tất cả lệnh trên thành công,
đối chiếu file live lần cuối và áp dụng:

```bash
sudo cmp   "$LIVE_RULES"   "$BACKUP_DIR/alert_rules.yml.before"   && sudo mv -T "$STAGED_RULES" "$LIVE_RULES"
```

Nếu có lỗi, không reload Prometheus.

Kiểm tra toàn bộ cấu hình sau khi áp dụng:

```bash
sudo promtool check rules "$LIVE_RULES"

sudo promtool check config   /etc/prometheus/prometheus.yml
```

Nếu bất kỳ bước kiểm tra nào thất bại,
thực hiện rollback theo mục 12.

Chỉ reload khi tất cả kiểm tra thành công:

```bash
sudo systemctl reload prometheus

systemctl is-active prometheus
```

Kiểm tra log và kết quả reload:

```bash
sudo journalctl -u prometheus   --since "5 minutes ago" --no-pager
```

Trên Prometheus, kiểm tra:

```promql
prometheus_config_last_reload_successful
```

```promql
prometheus_config_last_reload_success_timestamp_seconds
```

Xác nhận reload thành công và thời điểm
reload tương ứng với lần triển khai này.

Trước khi thay thế file live, cần xác minh
SHA256 của file staging khớp candidate đã
kiểm thử. Dừng triển khai nếu không khớp.

File staging phải nằm cùng thư mục đích
để sử dụng thao tác đổi tên file tại chỗ.

Không sử dụng staging như một cơ chế
khóa chống mọi thay đổi đồng thời.

Ngay trước khi áp dụng, cần xác nhận lại
nội dung file live và quyền triển khai.

Sau khi áp dụng thành công, lưu hash
candidate đã cài đặt:

```bash
sudo sha256sum "$LIVE_RULES" \
    | sudo tee "$BACKUP_DIR/alert_rules.installed.sha256"
```

Hash này hỗ trợ nhận diện phiên bản
đã triển khai trước khi rollback.

Nếu reload thất bại, không kết luận
cấu hình đã được áp dụng thành công
chỉ vì service vẫn active.

Cần kiểm tra log, metric reload và
trạng thái rules thực tế.

Quy trình này sử dụng reload Prometheus,
không mặc định restart toàn bộ service.

Các bước staging tăng cường là hướng dẫn
an toàn, chưa được kiểm thử lại toàn bộ
trên VM1 trong phạm vi SCRUM-103.

### 11.10. Điều kiện xác nhận triển khai thành công

- Prometheus hoạt động bình thường.
- Reload cấu hình thành công.
- HeartbeatStale được nạp và healthy.
- Watchdog tiếp tục hoạt động.
- Các Alert Rules hiện có không bị mất.
- Các targets đang hoạt động không bị
  ảnh hưởng bởi lần triển khai.
- Prometheus thu thập đủ năm metrics Heartbeat.
- Timestamp Heartbeat tiếp tục cập nhật.
- Metrics nguồn vẫn giữ environment=Server.
- heartbeat_telegram_up được kiểm tra.
- heartbeat_telegram_failures_total được đối chiếu.
- node_textfile_scrape_error bằng 0.
- Kiểm tra probe_success bên cạnh scrape targets.
- Labels HeartbeatStale đúng candidate được duyệt.
- AS-10 và các Alert Rules khác không bị thay đổi ngoài phạm vi.
- Không phát sinh lỗi cấu hình hoặc lỗi hồi quy.
- Không ghi đè dữ liệu vận hành targets.yml.

Lưu kết quả triển khai và đường dẫn
bản sao lưu để phục vụ bảo trì.

### 11.11. Bảo vệ File SD

Quy trình triển khai riêng Alert Rules không
thay đổi prometheus.yml hoặc targets.yml.

Bản sao lưu File SD chỉ dùng để đối chiếu.

Không ghi đè hoặc xóa target động đang vận hành.
Nếu phát hiện thay đổi đồng thời, cần phối hợp
với người phụ trách trước khi tiếp tục.

Quy trình này sử dụng reload Prometheus
và không yêu cầu chạy setup-monitoring.sh.
## 12. Quy trình rollback

### 12.1. Điều kiện thực hiện rollback

Thực hiện rollback khi xảy ra một trong
các trường hợp sau:

| Tình huống | Hành động |
|---|---|
| Alert Rules mới không hợp lệ | Khôi phục file Alert Rules trước triển khai |
| Toàn bộ cấu hình không hợp lệ | Không reload và khôi phục file đã thay đổi |
| Reload thất bại | Kiểm tra log và rollback |
| HeartbeatStale không được nạp đúng | Kiểm tra nguyên nhân và rollback nếu cần |
| Các Alert Rules hiện có bị ảnh hưởng | Rollback |
| Phát sinh lỗi hồi quy do triển khai | Rollback |
| Kết thúc phiên thử nghiệm có yêu cầu khôi phục | Rollback về baseline trước thử nghiệm |

Nếu chưa thay đổi file live thì không cần
chép lại bản sao lưu một cách không cần thiết.

Rollback chỉ áp dụng đối với các thay đổi
đã thực hiện trong phiên triển khai.

Nếu candidate chưa được áp dụng vào live,
không cần khôi phục Alert Rules live.

Việc dừng tiến trình Prometheus cô lập
không được xem là rollback cấu hình live.

Không sử dụng rollback để xử lý các lỗi
không liên quan đến lần triển khai.

### 12.2. Xác định bản sao lưu cần khôi phục

Sử dụng đường dẫn BACKUP_DIR đã ghi nhận
trong biên bản triển khai.

Nếu đang ở phiên SSH mới, cần gán lại
BACKUP_DIR theo đúng thư mục của lần
triển khai cần rollback.

Không chọn bản sao lưu chỉ vì đó là
thư mục mới nhất.

Kiểm tra file sao lưu:

```bash
sudo ls -lah "$BACKUP_DIR"

sudo sha256sum -c   "$BACKUP_DIR/alert_rules.sha256"

sudo promtool check rules   "$BACKUP_DIR/alert_rules.yml.before"
```

Không sử dụng bản sao lưu bị hỏng
hoặc không thuộc đúng phiên triển khai.

Cần đối chiếu bản sao lưu với biên bản
triển khai, commit được duyệt và SHA256
đã ghi nhận trước khi áp dụng candidate.

Không sử dụng bản sao lưu lịch sử của
SCRUM-102 làm baseline mặc định cho
các phiên triển khai sau này.

Bản sao lưu phải thuộc đúng phiên
đang cần rollback.

### 12.3. Kiểm tra thay đổi đồng thời

Kiểm tra file live trước khi rollback:

```bash
sudo diff -u   "$BACKUP_DIR/alert_rules.yml.before"   /etc/prometheus/alert_rules.yml
```

Cần xác định các thay đổi phát sinh từ
lần triển khai đang rollback.

Nếu thành viên khác đã cập nhật thêm
Alert Rules sau thời điểm sao lưu,
không tự động ghi đè toàn bộ file.

Phối hợp với người phụ trách cấu hình
để bảo vệ các thay đổi hợp lệ.

Nếu lần triển khai đã ghi nhận hash
alert_rules.installed.sha256 tại mục 11.9,
kiểm tra file live bằng lệnh:

```bash
sudo sha256sum -c "$BACKUP_DIR/alert_rules.installed.sha256"
```

Nếu SHA256 không khớp, phải dừng
quy trình rollback tự động và đối chiếu
các thay đổi phát sinh.

Nếu chưa có hash installed do triển khai
thất bại giữa chừng, cần đối chiếu thủ công
với candidate và nhật ký triển khai.

Không bỏ qua bước xác minh này.

Cần bảo đảm không có phiên cập nhật
Alert Rules đồng thời trong suốt quá trình
kiểm tra, staging, khôi phục và reload.

Kiểm tra hash không phải cơ chế khóa
chống mọi thay đổi đồng thời.

Lệnh diff trả mã 1 khi có khác biệt.
Mã lớn hơn 1 là lỗi thực thi cần xử lý.

### 12.4. Khôi phục Alert Rules

Sau khi xác nhận đúng bản sao lưu
và không có thay đổi đồng thời cần giữ:

```bash
LIVE_RULES="/etc/prometheus/alert_rules.yml"

RESTORE_FILE=$(sudo mktemp   /etc/prometheus/.alert_rules.restore.XXXXXX)

sudo cp -a   "$BACKUP_DIR/alert_rules.yml.before"   "$RESTORE_FILE"

sudo promtool check rules "$RESTORE_FILE"
```

Chỉ khi các lệnh trên thành công,
bản sao lưu đã được xác minh và không
có thay đổi đồng thời cần bảo vệ:

```bash
sudo mv -T "$RESTORE_FILE" "$LIVE_RULES"
```

Kiểm tra cấu hình sau khôi phục:

```bash
sudo promtool check rules "$LIVE_RULES"

sudo promtool check config   /etc/prometheus/prometheus.yml
```

Nếu cấu hình hợp lệ, reload Prometheus:

```bash
sudo systemctl reload prometheus

systemctl is-active prometheus
```

Nếu cấu hình khôi phục vẫn không hợp lệ
hoặc reload thất bại, ghi nhận lỗi
và thông báo người phụ trách.

Không tiếp tục ghi đè các file khác
hoặc restart service nhiều lần một cách
không kiểm soát.

Sau khi reload, cần kiểm tra thêm:

```bash
curl -fsS --max-time 5 http://localhost:9090/-/ready

sudo journalctl -u prometheus -n 50 --no-pager
```

Kiểm tra các metrics:

```promql
prometheus_config_last_reload_successful

prometheus_config_last_reload_success_timestamp_seconds
```

Giá trị reload_successful phải bằng 1
và timestamp phải tương ứng với lần
reload vừa thực hiện.

Cần đối chiếu thêm nội dung rules
đang được nạp qua Prometheus API.

Service active không đủ để kết luận
rollback đã hoàn thành thành công.

Nếu kiểm tra thất bại, dừng quy trình
và phối hợp với người phụ trách.

### 12.5. Xác minh tính toàn vẹn

Đối chiếu SHA256:

```bash
sudo sha256sum   /etc/prometheus/alert_rules.yml   "$BACKUP_DIR/alert_rules.yml.before"
```

Hai giá trị SHA256 phải giống nhau.

Kiểm tra trực tiếp:

```bash
sudo cmp   /etc/prometheus/alert_rules.yml   "$BACKUP_DIR/alert_rules.yml.before"
```

Kết quả cmp phải có mã thoát 0.

Kiểm tra service:

```bash
systemctl is-active prometheus

sudo journalctl -u prometheus   --since "5 minutes ago" --no-pager
```

Kiểm tra metric reload:

```promql
prometheus_config_last_reload_successful
```

### 12.6. Kiểm tra hồi quy sau rollback

Thu thập trạng thái hệ thống:

```bash
curl -fsS --max-time 10   http://localhost:9090/api/v1/targets   | sudo tee "$BACKUP_DIR/targets-after-rollback.json" >/dev/null

curl -fsS --max-time 10   http://localhost:9090/api/v1/rules   | sudo tee "$BACKUP_DIR/rules-after-rollback.json" >/dev/null
```

Đối chiếu với trạng thái trước triển khai.

Các nội dung kiểm tra:

- Prometheus và Alertmanager hoạt động.
- Các rules được nạp phù hợp baseline.
- Các rules có trạng thái healthy.
- Watchdog tiếp tục hoạt động.
- Các targets hoạt động như trước hoặc
  có khác biệt được giải thích rõ.
- Heartbeat Runner và Node Exporter
  trên VM2 hoạt động bình thường.
- Không phát sinh lỗi do lần triển khai.

Nếu HeartbeatStale chưa tồn tại
trước triển khai thì sau rollback
rule này không còn được nạp.

Nếu rule đã tồn tại trong baseline,
phải khôi phục đúng phiên bản trước đó.

Đối với RD-2 v0.7, kiểm tra đầy đủ
năm metrics Heartbeat:

```promql
heartbeat_last_check_timestamp_seconds

heartbeat_status

heartbeat_alerting_enabled

heartbeat_telegram_up

heartbeat_telegram_failures_total
```

Kiểm tra bổ sung:

```promql
time() - heartbeat_last_check_timestamp_seconds{host="vm-web"}

increase(heartbeat_telegram_failures_total{host="vm-web"}[5m])

resets(heartbeat_telegram_failures_total{host="vm-web"}[1h])

node_textfile_scrape_error{host="vm-web"}

probe_success
```

Cần xác nhận timestamp tiếp tục cập nhật
và node_textfile_scrape_error bằng 0.

Metrics nguồn tiếp tục giữ
environment=Server và role=webserver.

Đối chiếu heartbeat_telegram_up với
trạng thái Telegram Health trước rollback.

Giá trị telegram_up bằng 1 chỉ xác nhận
lần kiểm tra getMe gần nhất thành công,
không chứng minh sendMessage thành công.

Bộ đếm lỗi Telegram có thể khác baseline
do hoạt động gửi tin hoặc restart Runner.

Không yêu cầu bộ đếm lỗi phải bằng 0
nếu đã có lỗi lịch sử được ghi nhận.

Kiểm tra increase và resets trong
khoảng thời gian quan sát phù hợp.

Không sử dụng riêng trạng thái UP
của scrape target để kết luận mọi
Blackbox probe đều thành công.

Nếu baseline chưa có HeartbeatStale,
sau rollback không yêu cầu rule này tồn tại.

Watchdog và AS-10 phải khớp phiên bản
baseline thực tế trước triển khai.

### 12.7. Bảo vệ dữ liệu khi rollback

Không khôi phục toàn bộ thư mục
/etc/prometheus bằng một lệnh sao chép
hoặc đồng bộ ghi đè.

Chỉ khôi phục file đã thay đổi
trong phiên triển khai cần rollback.

Không ghi đè prometheus.yml nếu file này
không bị thay đổi trong phiên triển khai.

Không ghi đè hoặc xóa
/etc/prometheus/file_sd/targets.yml.

Các target Cloud Simulation được thêm
hoặc xóa trong thời gian thử nghiệm
phải được bảo vệ.

Không tự động khôi phục targets.yml
chỉ vì SHA256 khác bản sao lưu.

Các thay đổi target động hợp lệ phải
được ghi nhận và bảo toàn.

Rollback riêng Alert Rules sử dụng reload
Prometheus sau khi kiểm tra cấu hình hợp lệ.
### 12.8. Kết quả rollback đã thực hiện

Trong SCRUM-102, quá trình rollback
sử dụng bản sao lưu:

`/var/backups/scrum-102/alert_rules.yml.before-test`

SHA256 trước và sau thử nghiệm:

```text
2746c0c8986a10c34ae72457b885eea1bf6f87736ec3415c753bda46691975c5
```

| Hạng mục | Kết quả ghi nhận |
|---|---|
| SHA256 trước và sau | Trùng khớp |
| Prometheus | active |
| Reload | Thành công |
| Rules trong alert_rules.yml | 16 |
| Tổng rules healthy | 21/21 |
| Scrape targets UP | 11/11 |
| HeartbeatStale | Không còn được nạp sau rollback |
| Watchdog | Hoạt động bình thường |

Nguồn kết quả: báo cáo SCRUM-102,
commit d870426, PR #74.

Đây là kết quả kiểm thử đã thực hiện,
không phải kết quả chạy mới của Task 3.

### 12.8.1. Đối chiếu kiểm thử RD-2 v0.7

Ngày kiểm tra: 19/12/2026.
Nguồn tham chiếu: PR #74, commit 22616b4.

| Hạng mục | Kết quả |
|---|---|
| Alert Rules live | 16 rules |
| Alert Rules candidate | 17 rules |
| HeartbeatStale unit tests | 9/9 PASS |
| AS-10 regression tests | 2/2 PASS |
| Kiểm tra API cô lập | 5/5 PASS |
| Prometheus live | active và ready |
| Scrape targets cuối đợt | 11/11 UP |
| Blackbox probes cuối đợt | 4/4 thành công |
| SHA256 Alert Rules live | Không thay đổi |
| Triển khai candidate vào live | Không thực hiện |
| Rollback candidate trên live | Không thực hiện |

SHA256 Alert Rules live trước và sau
đợt kiểm tra ngày 19/12/2026:

E944922B9174772842D69C9F0508F5A464C223A7210D659F1E12F6322EF207E4

SHA256 candidate đã kiểm thử:

F9BE0A8170147B70771E25EDEE8E2D2F5CE2BFECDED83EFFFC427E0DAD8D8043

Hai SHA256 trên thuộc đợt kiểm thử v0.7,
không thay thế SHA256 rollback lịch sử
được ghi nhận tại mục 12.8.

Candidate được kiểm thử trong tiến trình
Prometheus riêng, không thay đổi live.

Sau kiểm thử, tiến trình Prometheus
cô lập và mock exporter đã được dừng.

Không cần rollback Alert Rules live
vì candidate chưa được áp dụng.

Trong đợt kiểm tra có thời điểm hai
scrape targets VM3 không hoạt động.

Kết quả kiểm tra cuối đợt xác nhận
11/11 targets UP và 4/4 probes thành công.

Không xác định nguyên nhân gốc của
sự cố VM3 từ kết quả hiện có.

Không ghi nhận đây là một lần rollback
candidate v0.7 trên môi trường live.

Minh chứng tham chiếu:

- 40-heartbeat-v07-environment-removal-unit-test.png
- 41-heartbeat-v07-api-alert-label-validation.png
- 42-heartbeat-v07-post-test-live-regression.png

Thư mục: infra/evidence/17-12-2026/
tại PR #74, commit 22616b4.

### 12.9. Checklist rollback

- [ ] Xác định đúng phiên triển khai.
- [ ] Xác định đúng bản sao lưu.
- [ ] Kiểm tra SHA256 bản sao lưu.
- [ ] Xác nhận không mất thay đổi hợp lệ khác.
- [ ] Đối chiếu hash candidate đã cài đặt nếu có.
- [ ] Xác nhận quyền cập nhật độc quyền trong phiên rollback.
- [ ] Khôi phục Alert Rules.
- [ ] Kiểm tra cú pháp rules.
- [ ] Kiểm tra toàn bộ cấu hình.
- [ ] Reload Prometheus thành công.
- [ ] Kiểm tra reload_successful và thời điểm reload.
- [ ] Xác nhận Prometheus ready.
- [ ] Xác minh SHA256 sau rollback.
- [ ] Kiểm tra rules và scrape targets.
- [ ] Kiểm tra Watchdog và AS-10 theo baseline.
- [ ] Kiểm tra đủ năm metrics Heartbeat.
- [ ] Kiểm tra timestamp và Textfile Collector.
- [ ] Đối chiếu Telegram Health và bộ đếm lỗi.
- [ ] Kiểm tra probe_success.
- [ ] Xác nhận metrics nguồn giữ environment.
- [ ] Bảo vệ dữ liệu vận hành File SD.
- [ ] Lưu kết quả và thông báo cho nhóm.

### 12.10. Trạng thái xác minh quy trình

Quy trình sao lưu và rollback cơ bản
đã được kiểm thử trong SCRUM-102.

Các bước bổ sung trong tài liệu này,
bao gồm thư mục backup theo từng phiên,
staging file ứng viên và kiểm tra thay đổi
đồng thời, là hướng dẫn tăng cường an toàn.

Các bước bổ sung chưa được thực thi lại
toàn bộ trên VM1 trong phạm vi Task 3.

Cần xác minh khi thực hiện phiên triển khai
được phê duyệt.

Không ghi nhận PASS cho những bước
chưa được kiểm thử thực tế.

Phân biệt các phạm vi xác minh:

| Phạm vi | Trạng thái |
|---|---|
| Rollback SCRUM-102 phiên bản lịch sử | Đã kiểm thử |
| Kiểm thử candidate RD-2 v0.7 | Đã kiểm thử cô lập |
| Rollback candidate v0.7 trên VM1 live | Chưa thực hiện |
| Quy trình staging và kiểm soát đồng thời tăng cường | Chưa kiểm thử toàn bộ |
| Triển khai hoặc rollback trong SCRUM-103 | Không thực hiện |

Các bước tăng cường trong mục 11 và 12
cần được xác minh khi nhóm phê duyệt
phiên triển khai thực tế.

Không sử dụng kết quả unit test,
API cô lập hoặc systemctl mô phỏng
để khẳng định rollback live thành công.
## 13. Tổng hợp kết quả kiểm thử

### 13.1. Nguồn kết quả

Kết quả trong mục này được tổng hợp từ:

- SCRUM-101, PR #67, commit 99d066d: kết quả lịch sử.
- SCRUM-101, PR #67, commit 88bfe55: RD-2 v0.7.
- SCRUM-102, PR #74, commit d870426: kết quả lịch sử.
- SCRUM-102, PR #74, commit 22616b4: kiểm thử v0.7.
- SCRUM-104, PR #77, commit 0e8c148: triển khai VM2.
- SCRUM-99, PR #80, commit 7e0d987: quy ước tự giám sát.
- Đặc tả RD-2/RD-3 Draft v0.7 tại baseline 24903db.

Các commit trên là phiên bản tham chiếu
được sử dụng để tổng hợp tài liệu.

Không mặc định tất cả Pull Request
đã được merge hoặc nghiệm thu chính thức.

Task 3 sử dụng lại các kết quả kiểm thử
đã được ghi nhận trong các nhiệm vụ trước.

Không tính các kết quả này là những lần
kiểm thử mới được thực hiện trong Task 3.

### 13.2. Kiểm thử logic Heartbeat

#### 13.2.1. Kết quả lịch sử

| Thành phần | Số test | Kết quả |
|---|---:|---|
| Heartbeat Core | 33 | PASS |
| Heartbeat Schedule | 13 | PASS |
| Heartbeat Overrides | 15 | PASS |
| Heartbeat Engine | 30 | PASS |
| Heartbeat Notification | 20 | PASS |
| Heartbeat Integration | 9 | PASS |
| Tổng cộng | 120 | PASS |

Kết quả bổ sung:

| Hạng mục | Kết quả |
|---|---|
| Heartbeat unittest | 120/120 PASS |
| Kiểm tra ResourceWarning | 120/120 PASS |
| Heartbeat trong pytest | 120/120 PASS |
| Correlator trong pytest | 56/56 PASS |
| Pytest toàn repository | 176/176 PASS |

Các bộ kiểm thử có phạm vi chồng lặp.

Không cộng 120 test unittest với 176 test
pytest để tính tổng số trường hợp độc lập.

Nguồn: SCRUM-101, commit 99d066d.

#### 13.2.2. Kết quả cập nhật RD-2 v0.7

Nguồn: SCRUM-101, PR #67, commit 88bfe55.

| Hạng mục | Phiên bản lịch sử | RD-2 v0.7 |
|---|---:|---:|
| Heartbeat unit tests | 120/120 PASS | 167/167 PASS |
| Pytest toàn repository | 176/176 PASS | 223/223 PASS |

Bản cập nhật v0.7 bổ sung kiểm thử cho:

- Telegram Health và getMe.
- Bộ đếm lỗi sendMessage.
- Telegram Notifier.
- Metrics Writer.
- Heartbeat Runner.
- Tích hợp các module.
- Logic retry và xử lý trạng thái.
- Xử lý lịch và file ngoại lệ.
- Ghi nhật ký thời điểm gửi Telegram.

Không tự phân bổ 167 test theo từng module
khi chưa có bảng thống kê tương ứng.

Kết quả 120/120 kiểm tra ResourceWarning
ở mục 13.2.1 là kết quả lịch sử đã ghi nhận.

Không suy diễn kết quả kiểm tra ResourceWarning
trên VM2 từ kết quả kiểm thử trên Windows.

Các bộ unittest và pytest có phạm vi
chồng lặp, không cộng 167 với 223
để tính tổng số test độc lập.

Kết quả kiểm thử logic không đồng nghĩa
đã nghiệm thu toàn bộ HB-1 đến HB-12.

Các ảnh minh chứng bổ sung được tham chiếu
từ PR #67, commit 88bfe55.

### 13.3. Kiểm thử tích hợp Prometheus

#### 13.3.1. Kết quả lịch sử

| Hạng mục | Kết quả ghi nhận |
|---|---|
| Kiểm tra cú pháp Alert Rules | PASS |
| Kiểm thử promtool HeartbeatStale | 7/7 PASS |
| Kết nối VM1 đến VM2 | PASS |
| Thu thập ba metrics Heartbeat | PASS |
| Kiểm tra timestamp cập nhật định kỳ | PASS |
| Chuẩn hóa labels | PASS |
| Kiểm tra định tuyến Alertmanager | PASS |
| Reload cấu hình thử nghiệm | PASS |
| HeartbeatStale Pending | PASS |
| HeartbeatStale Firing | PASS qua lịch sử và Telegram |
| Telegram Firing | PASS |
| Heartbeat Runner khôi phục | PASS |
| HeartbeatStale Inactive | PASS |
| Telegram Resolved | PASS |
| Kiểm tra hồi quy | PASS |
| Rollback cấu hình | PASS |
| SHA256 trước và sau rollback | Trùng khớp |

Nguồn: SCRUM-102, commit d870426.

#### 13.3.2. Kết quả candidate RD-2 v0.7

Nguồn: SCRUM-102, PR #74, commit 22616b4.

| Hạng mục | Kết quả |
|---|---|
| Promtool check rules | SUCCESS - 17 rules |
| HeartbeatStale unit tests | 9/9 PASS |
| AS-10 regression tests | 2/2 PASS |
| API Alert Validation | 5/5 PASS |
| SHA256 ba file Windows và VM1 | 3/3 PASS |
| Watchdog labels | PASS |
| HeartbeatStale labels | PASS |
| Metrics nguồn giữ environment=Server | PASS |
| HeartbeatStale không có environment | PASS trong API cô lập |
| HeartbeatStale không có scenario | PASS trong API cô lập |
| SHA256 Alert Rules live | Không thay đổi |
| Dọn dẹp môi trường kiểm thử | PASS |

Candidate sử dụng biểu thức:

    time() - max without (environment) (heartbeat_last_check_timestamp_seconds) > 90

Giữ thời gian for: 1m và severity: warning.

Watchdog giữ vector(1), severity: none
và không gắn environment hoặc scenario.

Hai test bổ sung của HeartbeatStale
kiểm tra các series chỉ khác environment:

- TC08: Hai series stale tạo một cảnh báo.
- TC09: Một series fresh và một series stale
  không tạo cảnh báo.

AS-10 được kiểm thử bằng bộ test nguyên bản
từ baseline 24903db.

Kết quả API 5/5 là năm điều kiện xác minh
trong môi trường Prometheus cô lập,
không phải năm lần gửi Telegram.

File alert_rules.yml live có 16 rules;
candidate có 17 rules.

Số lượng này khác với tổng số rules
được nạp từ nhiều file trong thử nghiệm lịch sử.

Không triển khai candidate v0.7 vào live.
Không thực hiện rollback live cho candidate này.
Không kiểm thử lại Telegram Firing và Resolved
trên live bằng candidate v0.7.

Kết quả HB-5 lịch sử tại mục 13.3.1
được giữ nguyên, không tính là kết quả
nghiệm thu HB-5 mới của v0.7.

### 13.4. Kiểm thử phối hợp VM2

#### 13.4.1. Kết quả lịch sử

| Hạng mục | Kết quả |
|---|---|
| Kiểm thử tích hợp ban đầu | 11/11 PASS |
| Kiểm thử HTTP API độc lập | 5/5 PASS |
| Kịch bản STALE và UNREACHABLE độc lập | 2/2 PASS |
| Chu kỳ Incident và Recovery | 12/12 PASS |
| Regression test bản tích hợp trên Ubuntu | 149/149 PASS |

Kết quả 149/149 trên Windows được thành viên
phụ trách VM2 báo cáo.

Kết quả trên Ubuntu được đối chiếu qua
nhật ký kiểm thử trong SCRUM-102.

Bản tích hợp được kiểm thử độc lập,
không đồng nghĩa đã thay thế phiên bản
Runner đang vận hành chính thức trên VM2.

#### 13.4.2. Kết quả phối hợp RD-2 v0.7

Thành viên phụ trách VM2 đã báo cáo
cập nhật các module Heartbeat v0.7
theo baseline commit 88bfe55.

Nguồn tham chiếu triển khai VM2:
SCRUM-104, PR #77, commit 0e8c148.

| Hạng mục | Kết quả ghi nhận |
|---|---|
| Heartbeat Runner | Hoạt động |
| Node Exporter Textfile Collector | Hoạt động |
| Metrics Heartbeat tại Node Exporter | 5/5 |
| Metrics Heartbeat tại Prometheus | 5/5 |
| heartbeat_telegram_up | 1 tại lần kiểm tra |
| node_textfile_scrape_error | 0 tại lần kiểm tra |
| Labels metrics nguồn | Giữ environment=Server |
| Timestamp Heartbeat | Tiếp tục cập nhật |

Các kết quả trên là quan sát tại thời điểm
kiểm tra và báo cáo phối hợp giữa VM1, VM2.

Không sử dụng kết quả getMe thành công
để khẳng định mọi sendMessage thành công.

Kết quả 149/149 của bản tích hợp lịch sử
không được thay thế bằng 167/167 hoặc 223/223
khi chưa chạy lại cùng phạm vi trên Ubuntu.

Chưa xác nhận nghiệm thu đầy đủ HB-12
bằng thao tác đổi token và restart trên VM2.

Không thực hiện triển khai hoặc rollback
VM2 trong phạm vi SCRUM-103.

### 13.5. Đối chiếu kịch bản RD-2

| Kịch bản | Nội dung | Trạng thái xác minh |
|---|---|---|
| HB-1 | VM1 ngừng hoạt động | Logic UNREACHABLE đã kiểm thử độc lập; chưa nghiệm thu đủ 10 lần |
| HB-2 | Prometheus dừng | Logic STALE đã kiểm thử độc lập; chưa nghiệm thu đủ 10 lần |
| HB-3 | Alertmanager dừng | Logic UNREACHABLE đã kiểm thử độc lập; chưa xác nhận giới hạn thời gian thực tế |
| HB-4 | Lỗi receiver Telegram của Alertmanager | AS-10 regression 2/2 PASS; chưa nghiệm thu kịch bản live |
| HB-5 | Heartbeat Runner ngừng cập nhật | Đã thử nghiệm lịch sử; candidate v0.7 kiểm thử cô lập, chưa thử lại live |
| HB-6 | Theo dõi dài hạn, kiểm tra báo giả | Chưa nghiệm thu đủ 4 khung liên tiếp và tối thiểu 24 giờ trong khung |
| HB-7 | Kết thúc khung giờ | Logic đã kiểm thử; chưa nghiệm thu đầy đủ trên live |
| HB-8 | VM1 chưa hoạt động đầu khung | Logic đã kiểm thử; chưa đo nghiệm thu mốc 16:16:50 |
| HB-9 | Ngoại lệ pause-until | Logic đã kiểm thử; chưa nghiệm thu đầy đủ trên live |
| HB-10 | Ngoại lệ active-until đến 23:30 | Logic ngoại lệ và kết thúc theo dõi đã kiểm thử; chưa nghiệm thu live |
| HB-11 | Hai file ngoại lệ cùng hiệu lực | Logic pause-until ưu tiên và ghi log xung đột; chưa nghiệm thu live |
| HB-12 | Token Telegram của Heartbeat không hợp lệ | Telegram Health đã kiểm thử logic; chưa nghiệm thu đầy đủ đổi token, restart và giới hạn 1 phút |

Các kiểm thử logic và môi trường giả lập
không thay thế nghiệm thu toàn hệ thống.

Cần phối hợp với nhóm N4 để thực hiện
các kịch bản nghiệm thu còn lại theo
đặc tả và tiêu chí đã được phê duyệt.

#### 13.5.1. Giới hạn thời gian theo Draft v0.7

| Kịch bản | Giới hạn tham chiếu |
|---|---|
| HB-1 | 110 giây |
| HB-2 | 255 giây |
| HB-3 | 110 giây |
| HB-8 | Đến 16:16:50 |
| HB-12 | Telegram Health cập nhật trong 1 phút sau restart |

Các giới hạn trên là tiêu chí của đặc tả,
không phải thời gian đo được trong Task 3.

T_SEND = 15 giây vẫn là giá trị Draft
cần xác minh khi nghiệm thu.

HB-12 yêu cầu kiểm tra thêm:

- Token sai và restart Runner.
- heartbeat_telegram_up về 0 trong 1 phút.
- Không tạo sự cố: bộ đếm lỗi gửi không tăng.
- Có sự cố: bộ đếm tăng theo số lần gửi lỗi.
- Khôi phục token đúng và restart Runner.
- heartbeat_telegram_up về 1 trong 1 phút.

Không ghi nhận hoặc công khai token
trong nhật ký, báo cáo và ảnh minh chứng.

#### 13.5.2. Đối chiếu tiêu chí nghiệm thu

| Tiêu chí | Trạng thái |
|---|---|
| AC25 | Có kiểm thử logic; chưa nghiệm thu 10/10 lần HB-1 và HB-2 |
| AC26 | Chưa hoàn thành theo dõi dài hạn HB-6 và HB-7 |
| AC30 | Có kết quả HB-5 lịch sử và 5 metrics v0.7; chưa nghiệm thu đầy đủ HB-12 và các điều kiện còn lại |
| AC31 | Có kiểm thử logic lịch và ngoại lệ; chưa nghiệm thu đầy đủ HB-8 đến HB-11 |

Việc nghiệm thu các tiêu chí cần phối hợp
với Nhóm 4 theo phân công trong đặc tả.

### 13.6. Trạng thái sau rollback Task 2

Kết quả lịch sử theo commit d870426.
Không phải rollback candidate RD-2 v0.7.

| Hạng mục | Kết quả |
|---|---|
| Prometheus | active |
| Alert Rules healthy | 21/21 |
| Scrape targets UP | 11/11 |
| SHA256 Alert Rules | Khớp bản sao lưu |
| Watchdog | Hoạt động bình thường |
| Heartbeat Runner | Đã khôi phục |
| HeartbeatStale | Không còn được nạp sau rollback |

Số liệu phản ánh trạng thái tại thời điểm
kết thúc phiên thử nghiệm SCRUM-102.

### 13.7. Kết quả kiểm tra hồi quy ngày 19/12/2026

Nguồn: SCRUM-102, PR #74, commit 22616b4.
Thời gian ghi nhận theo UTC+7.

#### 13.7.1. Kiểm tra lúc 20:07:13

| Hạng mục | Kết quả |
|---|---|
| Metrics Heartbeat | 5/5 |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 1 |
| heartbeat_telegram_up | 1 |
| Tuổi timestamp | 13.60 giây |
| heartbeat_telegram_failures_total | 7 |
| Labels metrics nguồn | environment=Server |
| Scrape targets | 9/11 UP |

Hai scrape targets VM3 tạm thời DOWN:

- Node Exporter, cổng 9100.
- MySQL Exporter, cổng 9104.

#### 13.7.2. Kiểm tra kết nối VM3 lúc 20:09

- Ping VM3 thành công 3/3.
- Không mất gói.
- Kết nối cổng 9100, 9104 và 3306 thành công.
- Hai exporter trở lại UP.

Không thực hiện thay đổi cấu hình hoặc
restart dịch vụ để khôi phục trong đợt kiểm tra.

Chưa xác định nguyên nhân gốc của sự cố VM3.

#### 13.7.3. Kiểm tra cuối đợt lúc 20:10:42

| Hạng mục | Kết quả |
|---|---|
| Scrape targets | 11/11 UP |
| Blackbox probes | 4/4 thành công |
| Prometheus live | active |
| SHA256 Alert Rules live | Không thay đổi |
| resets(heartbeat_telegram_failures_total[1h]) | 0 |

SHA256 Alert Rules live:

E944922B9174772842D69C9F0508F5A464C223A7210D659F1E12F6322EF207E4

SHA256 candidate đã kiểm thử:

F9BE0A8170147B70771E25EDEE8E2D2F5CE2BFECDED83EFFFC427E0DAD8D8043

Bộ đếm lỗi Telegram từng được ghi nhận
là 10, sau đó ghi nhận giá trị 7.

Truy vấn resets trong một giờ cuối
không ghi nhận lần giảm counter.

Chưa đủ bằng chứng xác định nguyên nhân
chênh lệch giữa hai lần ghi nhận.

Kết quả cuối đợt phản ánh trạng thái
tại thời điểm kiểm tra, không chứng minh
hệ thống không có gián đoạn trong cả đợt.

### 13.8. Tổng hợp phạm vi kiểm thử mới nhất

| Nguồn | Hạng mục | Kết quả |
|---|---|---|
| SCRUM-101 | Heartbeat unit tests | 167/167 PASS |
| SCRUM-101 | Pytest toàn repository | 223/223 PASS |
| SCRUM-102 | Promtool check rules | 17 rules hợp lệ |
| SCRUM-102 | HeartbeatStale unit tests | 9/9 PASS |
| SCRUM-102 | AS-10 regression tests | 2/2 PASS |
| SCRUM-102 | API Alert Validation | 5/5 PASS |
| SCRUM-102 | Metrics Heartbeat | 5/5 |
| SCRUM-102 | Scrape targets cuối đợt | 11/11 UP |
| SCRUM-102 | Blackbox probes cuối đợt | 4/4 thành công |

Không cộng các kết quả trên thành
một tổng số test case độc lập.

Không tính số metrics, số rules,
số targets hoặc số probes là unit tests.

SCRUM-103 tổng hợp và chuẩn hóa tài liệu,
không thực hiện thêm các kiểm thử live,
deployment hoặc rollback mới.

Kết quả nghiệm thu toàn hệ thống
vẫn cần được xác nhận theo đặc tả
RD-2 và phân công của dự án.
## 14. Danh sách ảnh minh chứng

### 14.1. Nguyên tắc sử dụng minh chứng

Tài liệu tham chiếu ảnh của SCRUM-101
và SCRUM-102 theo commit cố định.

Không sao chép ảnh sang nhánh SCRUM-103.

### 14.2. Minh chứng Task 1

Nguồn: PR #67, commit 88bfe55.

| STT | Ảnh minh chứng |
|---:|---|
| 1 | [01-heartbeat-api-classification-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/01-heartbeat-api-classification-unit-tests.png) |
| 2 | [02-heartbeat-incident-recovery-check.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/02-heartbeat-incident-recovery-check.png) |
| 3 | [03-heartbeat-core-all-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/03-heartbeat-core-all-unit-tests.png) |
| 4 | [04-heartbeat-schedule-time-window-check.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/04-heartbeat-schedule-time-window-check.png) |
| 5 | [05-heartbeat-core-schedule-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/05-heartbeat-core-schedule-unit-tests.png) |
| 6 | [06-heartbeat-overrides-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/06-heartbeat-overrides-unit-tests.png) |
| 7 | [07-heartbeat-telegram-message-format.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/07-heartbeat-telegram-message-format.png) |
| 8 | [08-heartbeat-engine-integration-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/08-heartbeat-engine-integration-unit-tests.png) |
| 9 | [09-heartbeat-notification-retry-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/09-heartbeat-notification-retry-unit-tests.png) |
| 10 | [10-heartbeat-integration-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/10-heartbeat-integration-unit-tests.png) |
| 11 | [11-heartbeat-review-regression-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/11-heartbeat-review-regression-tests.png) |
| 12 | [12-heartbeat-review-all-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/12-heartbeat-review-all-unit-tests.png) |
| 13 | [13a-heartbeat-review-regression-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/13a-heartbeat-review-regression-tests.png) |
| 14 | [13b-heartbeat-review-regression-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/13b-heartbeat-review-regression-tests.png) |
| 15 | [13c-heartbeat-review-regression-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/13c-heartbeat-review-regression-tests.png) |
| 16 | [14-heartbeat-resource-warning-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/14-heartbeat-resource-warning-validation.png) |
| 17 | [15-heartbeat-full-repository-pytest.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/15-heartbeat-full-repository-pytest.png) |
| 18 | [16-heartbeat-v05-override-conflict-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/16-heartbeat-v05-override-conflict-tests.png) |
| 19 | [17-heartbeat-v05-counter-reset-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/17-heartbeat-v05-counter-reset-tests.png) |
| 20 | [18-heartbeat-v05-restart-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/18-heartbeat-v05-restart-tests.png) |
| 21 | [19-heartbeat-v05-schedule-end-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/19-heartbeat-v05-schedule-end-tests.png) |
| 22 | [20-heartbeat-v07-telegram-health-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/20-heartbeat-v07-telegram-health-tests.png) |
| 23 | [21-heartbeat-v07-unit-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/21-heartbeat-v07-unit-tests.png) |
| 24 | [22-heartbeat-v07-full-regression-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/88bfe55/infra/evidence/16-12-2026/22-heartbeat-v07-full-regression-tests.png) |


### 14.3. Minh chứng Task 2

Nguồn: PR #74, commit 22616b4.

| STT | Ảnh minh chứng |
|---:|---|
| 1 | [01-vm1-heartbeat-baseline-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/01-vm1-heartbeat-baseline-validation.png) |
| 2 | [02-heartbeat-alert-rule-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/02-heartbeat-alert-rule-validation.png) |
| 3 | [03-heartbeat-stale-unit-test-success.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/03-heartbeat-stale-unit-test-success.png) |
| 4 | [04-vm1-pre-deployment-config-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/04-vm1-pre-deployment-config-validation.png) |
| 5 | [05-heartbeat-label-validation-success.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/05-heartbeat-label-validation-success.png) |
| 6 | [06-alertmanager-routing-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/06-alertmanager-routing-validation.png) |
| 7 | [07-vm1-to-vm2-connectivity.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/07-vm1-to-vm2-connectivity.png) |
| 8 | [08-vm2-heartbeat-metrics.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/08-vm2-heartbeat-metrics.png) |
| 9 | [09-prometheus-heartbeat-metrics.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/09-prometheus-heartbeat-metrics.png) |
| 10 | [10-heartbeat-timestamp-periodic-update.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/10-heartbeat-timestamp-periodic-update.png) |
| 11 | [11-alert-rules-sha256-before-test.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/11-alert-rules-sha256-before-test.png) |
| 12 | [12-heartbeat-stale-deployment-config-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/12-heartbeat-stale-deployment-config-validation.png) |
| 13 | [13-prometheus-reload-success.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/13-prometheus-reload-success.png) |
| 14 | [14-heartbeat-stale-rule-loaded.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/14-heartbeat-stale-rule-loaded.png) |
| 15 | [15-post-deployment-regression-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/15-post-deployment-regression-validation.png) |
| 16 | [16-vm2-heartbeat-runner-and-metrics-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/16-vm2-heartbeat-runner-and-metrics-validation.png) |
| 17 | [17-heartbeat-ok-state-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/17-heartbeat-ok-state-validation.png) |
| 18 | [18-heartbeat-runner-stopped-metrics-retained.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/18-heartbeat-runner-stopped-metrics-retained.png) |
| 19 | [19-heartbeat-stale-pending.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/19-heartbeat-stale-pending.png) |
| 20 | [20-heartbeat-stale-firing-history.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/20-heartbeat-stale-firing-history.png) |
| 21 | [21-heartbeat-stale-telegram-firing.jpg](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/21-heartbeat-stale-telegram-firing.jpg) |
| 22 | [22-heartbeat-runner-restart-success.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/22-heartbeat-runner-restart-success.png) |
| 23 | [23-heartbeat-stale-recovery-inactive.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/23-heartbeat-stale-recovery-inactive.png) |
| 24 | [24-heartbeat-stale-telegram-resolved.jpg](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/24-heartbeat-stale-telegram-resolved.jpg) |
| 25 | [25-post-heartbeat-test-regression-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/25-post-heartbeat-test-regression-validation.png) |
| 26 | [26-alert-rules-sha256-after-rollback.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/26-alert-rules-sha256-after-rollback.png) |
| 27 | [27-heartbeat-vm2-integration-runner-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/27-heartbeat-vm2-integration-runner-tests.png) |
| 28 | [28-heartbeat-isolated-http-api-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/28-heartbeat-isolated-http-api-tests.png) |
| 29 | [29-heartbeat-isolated-incident-recovery-tests.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/29-heartbeat-isolated-incident-recovery-tests.png) |
| 30 | [30-heartbeat-v07-watchdog-label-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/30-heartbeat-v07-watchdog-label-validation.png) |
| 31 | [31-heartbeat-v07-stale-label-promtool-test.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/31-heartbeat-v07-stale-label-promtool-test.png) |
| 32 | [32-heartbeat-v07-live-metric-labels.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/32-heartbeat-v07-live-metric-labels.png) |
| 33 | [33-heartbeat-v07-timestamp-freshness.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/33-heartbeat-v07-timestamp-freshness.png) |
| 34 | [34-heartbeat-v07-target-regression.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/34-heartbeat-v07-target-regression.png) |
| 35 | [35-heartbeat-v07-node-exporter-metrics.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/35-heartbeat-v07-node-exporter-metrics.png) |
| 36 | [36-heartbeat-v07-prometheus-metrics.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/36-heartbeat-v07-prometheus-metrics.png) |
| 37 | [37-heartbeat-v07-telegram-health-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/37-heartbeat-v07-telegram-health-validation.png) |
| 38 | [38-heartbeat-v07-vm2-connectivity-correlation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/38-heartbeat-v07-vm2-connectivity-correlation.png) |
| 39 | [39-heartbeat-v07-as10-regression-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/39-heartbeat-v07-as10-regression-validation.png) |
| 40 | [40-heartbeat-v07-environment-removal-unit-test.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/40-heartbeat-v07-environment-removal-unit-test.png) |
| 41 | [41-heartbeat-v07-api-alert-label-validation.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/41-heartbeat-v07-api-alert-label-validation.png) |
| 42 | [42-heartbeat-v07-post-test-live-regression.png](https://github.com/MayaThao/hkdn-monitoring/blob/22616b4/infra/evidence/17-12-2026/42-heartbeat-v07-post-test-live-regression.png) |


### 14.4. Tổng hợp minh chứng

| Nguồn | Số ảnh |
|---|---:|
| SCRUM-101 | 24 |
| SCRUM-102 | 42 |
| Tổng cộng | 66 |

Các ảnh thuộc kết quả kiểm thử đã thực hiện
trong Task 1 và Task 2.

Không tính đây là 66 ảnh mới của SCRUM-103.

Việc kiểm kê xác nhận file tồn tại tại commit
tham chiếu, không thay thế kiểm tra trực quan.

## 15. Xử lý các lỗi thường gặp

### 15.1. Không truy cập được Alertmanager API

Kiểm tra:

- Trạng thái VM1 và Alertmanager.
- Kết nối Tailscale giữa VM1 và VM2.
- Địa chỉ và cổng API trong config.json.
- Chính sách firewall.
- Nhật ký Heartbeat Runner.

Không tự ý mở cổng Alertmanager
ra Internet để khắc phục kết nối.

### 15.2. Watchdog không tồn tại hoặc bị cũ

Kiểm tra:

- Prometheus đang hoạt động.
- Rule Watchdog đã được nạp.
- Rule Watchdog có trạng thái healthy.
- Prometheus kết nối được Alertmanager.
- updatedAt trên Alertmanager API.
- Đồng bộ thời gian giữa các VM.

Cần phân biệt trường hợp STALE
với trường hợp UNREACHABLE.

### 15.3. Không có metrics Heartbeat

Kiểm tra theo thứ tự:

1. Heartbeat Runner.
2. Metrics Writer.
3. File heartbeat.prom.
4. Quyền đọc file và thư mục metrics.
5. Cấu hình Textfile Collector.
6. Node Exporter.
7. Kết nối VM1 đến VM2.
8. Scrape target của Prometheus.

Nếu Node Exporter vẫn UP nhưng
không có metrics Heartbeat, cần kiểm tra
đường dẫn textfile và nội dung file.

### 15.4. Timestamp không cập nhật

Kiểm tra:

- Runner có thực sự thực hiện các chu kỳ.
- Nhật ký lỗi của Runner.
- Quyền ghi file metrics.
- Dung lượng ổ đĩa.
- Đồng hồ hệ thống.
- Thời gian xử lý API và notification.

Không chỉ kiểm tra trạng thái active
của systemd để kết luận Runner bình thường.

### 15.5. HeartbeatStale không Firing

Kiểm tra:

- Rule đã được nạp hay chưa.
- Metric timestamp có tồn tại hay không.
- Tuổi timestamp đã vượt 90 giây hay chưa.
- Điều kiện đã duy trì đủ 1 phút hay chưa.
- Trạng thái Pending và Firing.
- Tính hợp lệ của Alert Rule.

Nếu metric biến mất hoàn toàn,
biểu thức HeartbeatStale hiện tại
không tạo ra cảnh báo mới.

### 15.6. Không nhận được Telegram

Cần xác định nguồn thông báo:

- Heartbeat gửi trực tiếp từ VM2.
- Alertmanager gửi cảnh báo từ VM1.

Đối với Heartbeat, kiểm tra cấu hình
Telegram Sender, kết nối, nhật ký lỗi,
khung giờ và ngoại lệ đang áp dụng.

Kiểm tra heartbeat_telegram_up,
heartbeat_telegram_failures_total và
node_textfile_scrape_error.

getMe thành công không bảo đảm sendMessage
thành công. Kiểm tra nhật ký và mức tăng
bộ đếm lỗi gửi để xác định tình trạng thực tế.

AS-10 giám sát receiver của Alertmanager,
không thay thế Telegram Health của Heartbeat.

Đối với Alertmanager, kiểm tra route,
receiver, inhibition và các chỉ số
liên quan đến notification.

Không ghi hoặc chia sẻ Bot Token
trong nhật ký kiểm tra và ảnh minh chứng.

### 15.7. Reload Prometheus thất bại

Kiểm tra:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml

sudo journalctl -u prometheus --since "5 minutes ago" --no-pager
```

Nếu lỗi xuất phát từ cấu hình mới,
thực hiện rollback theo mục 12.

Không ghi đè toàn bộ thư mục cấu hình
hoặc tự ý xóa file targets.yml.

### 15.8. Cảnh báo ngoài khung giờ

Kiểm tra:

- Múi giờ trong config.json.
- Thời điểm kiểm tra thực tế.
- File pause-until.
- File active-until.
- Giá trị heartbeat_alerting_enabled.
- Nhật ký chuyển trạng thái ngoại lệ.

Cần phân biệt thông báo kết thúc khung
được phép gửi một lần với thông báo
sự cố thông thường ngoài khung.

## 16. Giới hạn và các nội dung chờ duyệt

### 16.1. Giới hạn kiến trúc

- Heartbeat phụ thuộc vào hoạt động của VM2.
- Không phát hiện đầy đủ khi VM1 và VM2
  đồng thời ngừng hoạt động.
- UNREACHABLE không xác định chính xác
  VM1 bị tắt hay mất kết nối mạng.
- Telegram là kênh thông báo phụ thuộc
  vào kết nối và dịch vụ bên ngoài.
- Không có cảnh báo sự cố thông thường
  ngoài khung nếu không có ngoại lệ phù hợp.

### 16.2. Giới hạn Alert Rule

HeartbeatStale hiện phát hiện timestamp
không được cập nhật khi metric vẫn tồn tại.

Không phát hiện trực tiếp trường hợp
metric biến mất hoàn toàn.

Cần kết hợp AS-04, AS-09 và trạng thái
scrape target theo cấu hình được duyệt.

Không tự ý bổ sung Alert Rule mới
ngoài phạm vi SCRUM-103.

### 16.3. Giới hạn kiểm thử

- Các kịch bản STALE và UNREACHABLE
  đã kiểm thử với API giả lập.
- Kiểm thử logic không thay thế nghiệm thu
  khi dừng VM1 hoặc Alertmanager thực tế.
- Không có ảnh chụp trực tiếp trạng thái
  HeartbeatStale Firing trong Task 2.
- Firing được xác nhận qua lịch sử
  Prometheus và thông báo Telegram.
- Lần dừng Runner thứ hai kéo dài
  9 phút 02 giây, vượt thời gian dự kiến.
- Quy trình staging và rollback tăng cường
  trong tài liệu này chưa được chạy lại
  toàn bộ trên VM1.

### 16.4. Nội dung review RD-2

Các nội dung cần tiếp tục đối chiếu
với PR #62 và đặc tả được phê duyệt:

| Nội dung | Trạng thái |
|---|---|
| Thứ tự ưu tiên file ngoại lệ | Code hiện ưu tiên pause-until |
| Log khi hai ngoại lệ cùng hiệu lực | Đã bổ sung logic; chưa nghiệm thu HB-11 trên live |
| Reset trạng thái khi chuyển khung | Đã có logic, cần đối chiếu đặc tả cuối |
| Phát hiện metric biến mất | Giới hạn đã được ghi nhận |
| Lỗi Telegram trực tiếp của Heartbeat | Đã bổ sung Telegram Health; chưa nghiệm thu HB-12 |
| Tiêu chí nghiệm thu năm metrics | Đã đối chiếu v0.7; chưa nghiệm thu đầy đủ AC30 |
| Công thức thời gian phát hiện và gửi tin | Cần thống nhất phương pháp đo |
| AC31 và kiểm thử active-until | Đã đối chiếu v0.7; chưa nghiệm thu đầy đủ |
| Soak test | Chưa nghiệm thu đủ 4 khung liên tiếp và tối thiểu 24 giờ trong khung |

Không khẳng định tất cả đề xuất review
đã được phê duyệt hoặc triển khai.

### 16.5. Phương pháp đo thời gian

Khi nghiệm thu cần ghi nhận các mốc:

| Mốc | Ý nghĩa |
|---|---|
| t0 | Thời điểm tạo sự cố |
| t1 | Lần kiểm tra thất bại đầu tiên |
| t2 | Heartbeat xác nhận đủ số lần lỗi |
| t3 | Thời điểm Telegram nhận thông báo |
| t4 | Thời điểm khôi phục hệ thống |
| t5 | Thời điểm Heartbeat nhận kết quả OK |
| t6 | Thời điểm Telegram nhận tin khôi phục |

Các khoảng thời gian cần đo:

- Thời gian phát hiện: t2 - t0.
- Thời gian gửi thông báo: t3 - t2.
- Tổng thời gian thông báo: t3 - t0.
- Thời gian nhận biết khôi phục: t5 - t4.
- Thời gian gửi tin khôi phục: t6 - t5.

Cần xét đến API timeout, chu kỳ kiểm tra,
thời gian xử lý, độ trễ mạng và Telegram.

Đây là phương pháp ghi nhận đề xuất,
không phải ngưỡng nghiệm thu mới.

### 16.6. Trạng thái triển khai chính thức

Tại thời điểm lập tài liệu:

- PR #62 đã merge vào main; đặc tả hiện là Draft v0.7.
- PR #67 đang review.
- PR #74 đang review.
- HeartbeatStale đã được kiểm thử thử nghiệm
  và rollback khỏi cấu hình live VM1.
- Thành viên phụ trách VM2 đã báo cáo triển khai
  Heartbeat v0.7 theo baseline 88bfe55.
- VM1 đã xác nhận đủ năm metrics Heartbeat.
- Candidate Alert Rules 22616b4 đã kiểm thử
  cô lập, chưa triển khai vào VM1 live.
- PR #77 và PR #80 là nguồn tham chiếu phối hợp,
  không mặc định đã được merge hoặc nghiệm thu.

Các trạng thái trên cần cập nhật lại
theo GitHub và tình trạng hệ thống
trước khi chốt báo cáo.

## 17. Checklist triển khai và nghiệm thu

### 17.1. Checklist hoàn thiện tài liệu

- [x] Mô tả kiến trúc Heartbeat.
- [x] Mô tả logic kiểm tra Alertmanager API.
- [x] Mô tả các trạng thái Heartbeat.
- [x] Mô tả lịch hoạt động và ngoại lệ.
- [x] Hướng dẫn cấu hình.
- [x] Hướng dẫn triển khai VM1.
- [x] Hướng dẫn kiểm tra metrics.
- [x] Hướng dẫn kiểm tra HeartbeatStale.
- [x] Quy trình sao lưu và rollback.
- [x] Tổng hợp kết quả kiểm thử.
- [x] Tổng hợp minh chứng.
- [x] Ghi nhận giới hạn và nội dung chờ duyệt.
- [ ] Rà soát toàn bộ tài liệu.
- [ ] Kiểm tra liên kết và mã nguồn tham chiếu.
- [ ] Commit và push cập nhật PR #76.
- [ ] Review và merge.

### 17.2. Checklist trước triển khai chính thức

- [ ] Đặc tả RD-2 được xác nhận.
- [ ] Các PR phụ thuộc được phê duyệt.
- [ ] Xác nhận commit triển khai.
- [ ] Phối hợp thành viên phụ trách VM2.
- [ ] Kiểm tra Heartbeat Runner.
- [ ] Kiểm tra Node Exporter.
- [ ] Kiểm tra đủ năm metrics Heartbeat.
- [ ] Kiểm tra Watchdog.
- [ ] Kiểm tra Telegram Health và timestamp.
- [ ] Kiểm tra định tuyến Alertmanager.
- [ ] Ghi nhận baseline hệ thống.
- [ ] Sao lưu cấu hình.
- [ ] Kiểm tra file ứng viên.
- [ ] Thống nhất thời gian triển khai.

### 17.3. Checklist sau triển khai

- [ ] Prometheus active.
- [ ] Reload cấu hình thành công.
- [ ] HeartbeatStale được nạp.
- [ ] Alert Rules healthy.
- [ ] Scrape targets hoạt động phù hợp baseline.
- [ ] Timestamp Heartbeat cập nhật định kỳ.
- [ ] Heartbeat status có giá trị hợp lệ.
- [ ] Heartbeat alerting enabled phù hợp lịch.
- [ ] Telegram Health hoạt động và kiểm tra lỗi gửi.
- [ ] Metrics nguồn giữ environment=Server.
- [ ] HeartbeatStale không có environment hoặc scenario.
- [ ] Watchdog hoạt động bình thường.
- [ ] Không ghi đè targets.yml vận hành.
- [ ] Không làm mất các Alert Rules hiện có.
- [ ] Kiểm tra hồi quy thành công.
- [ ] Lưu kết quả và minh chứng triển khai.

### 17.4. Checklist nghiệm thu

- [ ] Thống nhất các test case với nhóm N4.
- [ ] Thống nhất ngưỡng và cách đo thời gian.
- [ ] Kiểm thử HB-1 đến HB-12 theo đặc tả được duyệt.
- [ ] Kiểm thử ngoại lệ active-until.
- [ ] Kiểm tra báo giả theo lịch.
- [ ] Kiểm tra Telegram Health và nghiệm thu HB-12.
- [ ] Kiểm tra các trường hợp metric không tồn tại.
- [ ] Ghi nhận giới hạn kiến trúc.
- [ ] Xác nhận phương án soak test.
- [ ] Tổng hợp kết quả nghiệm thu thực tế.

Các checklist triển khai và nghiệm thu
được giữ ở trạng thái chưa thực hiện,
không đánh dấu hoàn thành dựa trên
việc viết tài liệu.

## 18. Kết luận

SCRUM-103 tổng hợp thiết kế, cấu hình,
hướng dẫn triển khai, kiểm thử, sao lưu
và rollback cho thành phần Heartbeat
trong hệ thống giám sát N4.7.

Tài liệu kế thừa kết quả của SCRUM-101
và SCRUM-102 theo RD-2 Draft v0.7.

Kết quả cập nhật gồm 167/167 Heartbeat tests,
223/223 pytest toàn repository, 9/9 HeartbeatStale,
2/2 AS-10 regression và 5/5 API checks cô lập.

Tài liệu tham chiếu 66 ảnh minh chứng.

Không thực hiện triển khai hoặc rollback
live mới trong SCRUM-103.

Quá trình triển khai thử nghiệm trên VM1
đã xác nhận khả năng thu thập metrics,
phát hiện HeartbeatStale, gửi thông báo
Telegram và rollback Alert Rules.

Tài liệu phân biệt rõ các kết quả đã
kiểm thử, các bước hướng dẫn đề xuất
và các nội dung chưa được nghiệm thu.

Việc triển khai chính thức cần tuân thủ
quy trình review, merge, sao lưu và
kiểm tra hồi quy của nhóm.

Tài liệu được chuẩn bị để rà soát,
bàn giao, hỗ trợ bảo trì và triển khai
lại hệ thống trong các giai đoạn tiếp theo.
