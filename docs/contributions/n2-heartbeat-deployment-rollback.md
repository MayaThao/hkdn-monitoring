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

Tài liệu sử dụng kết quả đã thực hiện trong
SCRUM-101 và SCRUM-102, không thay thế phạm vi
công việc của các thành viên khác.

### 2.3. Ngoài phạm vi

- Thay đổi kiến trúc RD-2 khi chưa được phê duyệt.
- Thay đổi Alert Rules không liên quan.
- Thay đổi cấu hình Alertmanager ngoài phạm vi.
- Ghi đè dữ liệu vận hành File SD.
- Triển khai chính thức khi chưa được phê duyệt.

## 3. Tài liệu tham chiếu

| Tài liệu | Phiên bản hoặc nguồn |
|---|---|
| RD-2/RD-3 Specification | v0.2 trên main |
| Đặc tả cập nhật | Draft v0.4 tại PR #62 |
| SCRUM-101 - Heartbeat Logic | PR #67, commit 99d066d |
| SCRUM-102 - Prometheus Integration | PR #74, commit d870426 |
| SCRUM-82 - Bảo vệ File SD | PR #75, commit 25b226a |

### 3.1. Liên kết tài liệu

- [Đặc tả RD-2/RD-3](../design/rd2-rd3-specification.md)
- [PR 62 - Cập nhật đặc tả](https://github.com/MayaThao/hkdn-monitoring/pull/62)
- [PR 67 - Task 1](https://github.com/MayaThao/hkdn-monitoring/pull/67)
- [PR 74 - Task 2](https://github.com/MayaThao/hkdn-monitoring/pull/74)
- [PR 75 - Bảo vệ dữ liệu File SD](https://github.com/MayaThao/hkdn-monitoring/pull/75)
- [Báo cáo Task 1](https://github.com/MayaThao/hkdn-monitoring/blob/99d066d/docs/contributions/n2-heartbeat-logic-design.md)
- [Báo cáo Task 2](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/docs/contributions/n2-heartbeat-prometheus-integration.md)

### 3.2. Trạng thái đặc tả

Task 1 được xây dựng dựa trên nội dung RD-2
và các cập nhật của phiên bản v0.3.

Tại thời điểm lập tài liệu ngày 17/12/2026,
PR #62 đã có Draft v0.4 nhưng chưa được merge.

Các nội dung đang review cần được đối chiếu
với đặc tả được phê duyệt trước khi triển khai
chính thức.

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
| Telegram Bot API | Bên ngoài | Tiếp nhận thông báo |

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
        H --> M
        M --> N
    end

    H -->|"Watchdog API"| A
    P -->|"Scrape metrics"| N
    H -->|"Telegram Bot API"| T["Telegram"]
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

## 5. Thiết kế và luồng xử lý Heartbeat

### 5.1. Cấu trúc mã nguồn

| File | Chức năng |
|---|---|
| heartbeat_core.py | Kiểm tra API, phân loại trạng thái và xử lý sự cố |
| heartbeat_schedule.py | Quản lý khung giờ cảnh báo |
| heartbeat_overrides.py | Xử lý pause-until và active-until |
| heartbeat_engine.py | Điều phối logic và cung cấp dữ liệu metrics |
| heartbeat_notification.py | Quản lý gửi tin, retry và hạn chế trùng lặp |
| config.json | Lưu thông số cấu hình |

Mã nguồn Task 1 cung cấp các module xử lý logic.
Heartbeat Runner và Metrics Writer được tích hợp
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

Nếu lần kiểm tra tại thời điểm kết thúc
khung giờ trả về OK và sự cố vẫn đang mở,
gửi RECOVERY một lần trước khi reset.

### 5.6. Ngoại lệ lịch hoạt động

| File | Chức năng | Giới hạn |
|---|---|---|
| pause-until | Tạm ngừng gửi cảnh báo | Không vượt quá 23:00 cùng ngày tạo file |
| active-until | Cho phép gửi ngoài khung | Tối đa 48 giờ tính từ mtime của file |

Thư mục mặc định trong module xử lý:

`/etc/heartbeat/`

Nếu cả hai ngoại lệ cùng có hiệu lực,
pause-until được ưu tiên.

Module hiện ghi log kích hoạt, kết thúc và
lỗi đọc ngoại lệ. Log cảnh báo xung đột riêng
vẫn là nội dung cần đối chiếu review PR #62.

### 5.7. Gửi thông báo Telegram

Thông báo Heartbeat có tiền tố [HEARTBEAT]
để phân biệt với Alertmanager.

Module Notification quản lý sự kiện đang chờ,
hạn chế gửi lại sự kiện đã thành công và
thử gửi lại sau 30 giây khi phù hợp.

Các thông báo cuối khung giờ chỉ được
thử gửi một lần.

Lỗi gửi Telegram được ghi log.
Không sử dụng AS-10 của Alertmanager để
khẳng định lỗi gửi Telegram trực tiếp
của Heartbeat đã được phát hiện.

### 5.8. Dữ liệu metrics

| Metric | Ý nghĩa |
|---|---|
| heartbeat_last_check_timestamp_seconds | Timestamp lần kiểm tra gần nhất |
| heartbeat_status | 1 = OK, 0 = lỗi |
| heartbeat_alerting_enabled | 1 = cho phép gửi tin, 0 = không cho phép |

Heartbeat Engine cung cấp dữ liệu metrics
cho thành phần Runner và Metrics Writer
trên VM2.

Prometheus trên VM1 thu thập metrics thông qua
Node Exporter trên VM2.

## 6. Hướng dẫn cấu hình Heartbeat

### 6.1. File cấu hình

File cấu hình trong repository:

`monitoring/heartbeat/config.json`

Phiên bản tham chiếu: SCRUM-101, commit 99d066d.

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

`/etc/heartbeat/`

Hai file ngoại lệ:

- `/etc/heartbeat/pause-until`
- `/etc/heartbeat/active-until`

Mỗi file chứa một mốc thời gian kết thúc
theo định dạng ISO 8601 có múi giờ.

Ví dụ định dạng:

`2026-12-17T20:30:00+07:00`

Đây chỉ là ví dụ minh họa định dạng,
không phải mốc thời gian sử dụng thực tế.

Quy tắc xử lý:

- pause-until được ưu tiên hơn active-until.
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

Đường dẫn file bí mật và cấu hình service
chính thức trên VM2 phải được đối chiếu
với tài liệu triển khai của Sương.

### 6.6. Đồng bộ cấu hình giữa VM1 và VM2

| Thành phần | Máy chủ | Phạm vi cấu hình |
|---|---|---|
| Alertmanager API | VM1 | Watchdog và kết nối API |
| Heartbeat Runner | VM2 | Chu kỳ kiểm tra và xử lý sự cố |
| Heartbeat Schedule | VM2 | Khung giờ và ngoại lệ |
| Telegram Sender | VM2 | Gửi thông báo trực tiếp |
| Node Exporter | VM2 | Cung cấp metrics Heartbeat |
| Prometheus | VM1 | Thu thập metrics từ VM2 |
| HeartbeatStale | VM1 | Phát hiện timestamp không cập nhật |

Cấu hình trên VM1 và VM2 phải được kiểm tra
đồng bộ trước khi nghiệm thu.

Không sao chép token Telegram hoặc cấu hình
riêng của VM2 sang VM1 nếu không cần thiết.

### 6.7. Trạng thái cấu hình

Các thông số trong mục này phản ánh mã nguồn
Task 1 tại commit 99d066d và đặc tả RD-2
đang được rà soát.

Tài liệu không khẳng định phiên bản này
đã được triển khai chính thức lên VM2.

Việc triển khai cần căn cứ vào phiên bản
đã được review, merge và thống nhất
giữa các thành viên phụ trách.

## 7. Điều kiện trước khi triển khai

### 7.1. Điều kiện về mã nguồn

- Pull Request liên quan đã được review và merge.
- Xác định commit chính thức cần triển khai.
- Đối chiếu phiên bản RD-2 được phê duyệt.
- Kiểm tra kết quả Unit Test và Integration Test.
- Kiểm tra bộ kiểm thử Alert Rule HeartbeatStale.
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
| Heartbeat Runner | Hoạt động và cập nhật metrics |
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
- Có đủ ba metrics Heartbeat.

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
- Thời gian bắt đầu triển khai.

Sử dụng trạng thái thực tế tại thời điểm
triển khai làm baseline đối chiếu.

Không mặc định số lượng targets và rules
luôn giống với lần thử nghiệm SCRUM-102.

## 8. Hướng dẫn triển khai giám sát Heartbeat trên VM1

### 8.1. Nguyên tắc triển khai

Phần giám sát Heartbeat trên VM1 sử dụng
Prometheus đang vận hành.

Không cần cài đặt một Prometheus mới
hoặc tạo thêm scrape job cho Heartbeat
nếu job Node Exporter hiện tại đã thu thập
được metrics từ VM2.

Phạm vi thay đổi chính là bổ sung
Alert Rule HeartbeatStale.

Không thay đổi các Alert Rules không liên quan.

### 8.2. Các file liên quan

| Đường dẫn | Vai trò |
|---|---|
| monitoring/prometheus/alert_rules.yml | Alert Rules trong repository |
| tests/prometheus/heartbeat_stale_test.yml | Bộ kiểm thử promtool |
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

### 8.4. Kiểm tra mã nguồn Alert Rule

Từ thư mục gốc repository:

```bash
grep -n -A 10 'alert: HeartbeatStale'   monitoring/prometheus/alert_rules.yml

promtool check rules   monitoring/prometheus/alert_rules.yml

promtool test rules   tests/prometheus/heartbeat_stale_test.yml
```

Kết quả mong đợi:

- Alert Rule HeartbeatStale tồn tại.
- Không có lỗi cú pháp.
- Bộ kiểm thử Alert Rule thành công.

Cần kiểm tra cả nội dung biểu thức,
thời gian duy trì, labels và annotations
theo phiên bản đã được phê duyệt.

### 8.5. Đối chiếu cấu hình repository và VM1

Thực hiện từ thư mục gốc repository:

```bash
sudo diff -u   /etc/prometheus/alert_rules.yml   monitoring/prometheus/alert_rules.yml
```

Lệnh diff trả mã 1 khi có khác biệt.
Điều này không đồng nghĩa file bị lỗi.

Cần kiểm tra toàn bộ khác biệt trước khi áp dụng.

Nếu phát hiện khác biệt ngoài phạm vi
HeartbeatStale, dừng triển khai và phối hợp
với thành viên phụ trách Alert Rules.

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

Cả ba metrics cần được cập nhật theo
chu kỳ kiểm tra Heartbeat.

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

Đây là tên service và đường dẫn đã sử dụng
trong quá trình kiểm thử SCRUM-102.

Cần đối chiếu lại với tài liệu triển khai
VM2 chính thức trước khi sử dụng.

Kiểm tra metrics thông qua Node Exporter:

```bash
curl -fsS --max-time 5   http://localhost:9100/metrics   | grep '^heartbeat_'
```

Kết quả cần có đủ ba metrics.

Không hiển thị thông tin Bot Token
hoặc các dữ liệu bí mật trong minh chứng.

### 9.3. Kiểm tra kết nối từ VM1

Thực hiện trên VM1:

```bash
nc -zv 100.96.202.53 9100

curl -fsS --max-time 5   http://100.96.202.53:9100/metrics   | grep '^heartbeat_'
```

Nếu Node Exporter cung cấp đủ metrics
thì tiếp tục kiểm tra trên Prometheus.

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

- Có đủ ba metrics tại cả hai thời điểm.
- Timestamp lần sau lớn hơn timestamp lần trước.
- heartbeat_status có giá trị 0 hoặc 1.
- heartbeat_alerting_enabled có giá trị 0 hoặc 1.

Nếu timestamp không tăng, kiểm tra
Heartbeat Runner và thực hiện thêm
các lần đo để xác định nguyên nhân.

Không chỉ dựa vào trạng thái service active
để kết luận chương trình hoạt động đúng.

### 9.6. Kiểm tra theo khung giờ

| Điều kiện | heartbeat_alerting_enabled |
|---|---|
| Trong khung 16:15 - 22:50, không có ngoại lệ | 1 |
| Ngoài khung gửi cảnh báo | 0 |
| pause-until hợp lệ | 0 |
| active-until hợp lệ, không có pause-until | 1 |

Khoảng gửi cảnh báo thông thường bắt đầu
lúc 16:15 và kết thúc khi đến 22:50.

Ngoài khung gửi cảnh báo, Heartbeat vẫn
tiếp tục kiểm tra API và cập nhật metrics.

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
| instance | vm2-webserver |
| host | vm-web |
| site | site-01 |
| rack | rack-02 |
| environment | Server |
| role | webserver |

Khi Alert Rule HeartbeatStale được kích hoạt,
label role được đặt thành monitoring.

Các labels nhận diện target còn lại
được giữ nguyên theo kết quả của biểu thức.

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

## 10. Hướng dẫn kiểm tra cảnh báo HeartbeatStale

### 10.1. Nội dung Alert Rule

Phiên bản tham chiếu: SCRUM-102,
commit d870426, PR #74.

```yaml
- name: heartbeat-alerts
  rules:
    - alert: HeartbeatStale
      expr: time() - heartbeat_last_check_timestamp_seconds > 90
      for: 1m
      labels:
        severity: warning
        role: monitoring
      annotations:
        summary: "Heartbeat stale on {{ $labels.host }}"
        description: "Heartbeat on {{ $labels.host }} has not updated its timestamp for more than 90 seconds."
```

Rule phát hiện Heartbeat ngừng cập nhật
timestamp trong khi Prometheus vẫn
thu thập được metric.

### 10.2. Điều kiện cảnh báo

| Thành phần | Giá trị |
|---|---|
| Ngưỡng timestamp | Lớn hơn 90 giây |
| Thời gian duy trì | 1 phút |
| Severity | warning |
| Role | monitoring |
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
có chứa phiên bản Task 2 đã được phê duyệt:

```bash
promtool check rules   monitoring/prometheus/alert_rules.yml

promtool test rules   tests/prometheus/heartbeat_stale_test.yml
```

| Mã | Nội dung kiểm thử |
|---|---|
| TC01 | Timestamp cập nhật bình thường |
| TC02 | Chưa vượt ngưỡng 90 giây |
| TC03 | Điều kiện lỗi đang Pending |
| TC04 | Đủ điều kiện Firing |
| TC05 | Heartbeat khôi phục |
| TC06 | Metric không tồn tại |
| TC07 | Chuẩn hóa role và giữ labels target |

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

Kết quả đã ghi nhận trong SCRUM-102:
7/7 trường hợp kiểm thử PASS.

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

### 10.5. Kiểm thử thực tế HB-5

Chỉ thực hiện khi được trưởng nhóm
cho phép và có sự phối hợp của
thành viên phụ trách VM2.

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

### 10.7. Giới hạn của HeartbeatStale

Biểu thức hiện tại chỉ đánh giá
các chuỗi metric timestamp tồn tại.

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

## 11. Quy trình sao lưu và áp dụng cấu hình

### 11.1. Mục đích

Sao lưu cấu hình trước khi triển khai
để có thể khôi phục hệ thống nếu xảy ra
lỗi cú pháp, lỗi reload hoặc lỗi hồi quy.

Quy trình phải bảo vệ các Alert Rules,
cấu hình Prometheus và dữ liệu vận hành
không thuộc phạm vi Heartbeat.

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

### 11.10. Điều kiện xác nhận triển khai thành công

- Prometheus hoạt động bình thường.
- Reload cấu hình thành công.
- HeartbeatStale được nạp và healthy.
- Watchdog tiếp tục hoạt động.
- Các Alert Rules hiện có không bị mất.
- Các targets đang hoạt động không bị
  ảnh hưởng bởi lần triển khai.
- Prometheus thu thập được metrics Heartbeat.
- Không phát sinh lỗi cấu hình hoặc lỗi hồi quy.
- Không ghi đè dữ liệu vận hành targets.yml.

Lưu kết quả triển khai và đường dẫn
bản sao lưu để phục vụ bảo trì.

### 11.11. Bảo vệ File SD

Theo bản cập nhật SCRUM-82 tại PR #75,
script setup-monitoring.sh chỉ được
khởi tạo targets.yml khi chưa tồn tại.

Không ghi đè targets.yml đang vận hành
khi nội dung khác repository.

Không xóa targets.yml trong rollback.

Tại thời điểm lập tài liệu, PR #75
chưa được merge.

Vì vậy, cần đối chiếu phiên bản script
được phê duyệt trước khi sử dụng.

Quy trình triển khai HeartbeatStale
trong tài liệu này không phụ thuộc vào
việc chạy setup-monitoring.sh và không
thay đổi dữ liệu File SD.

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

### 12.4. Khôi phục Alert Rules

Sau khi xác nhận đúng bản sao lưu
và không có thay đổi đồng thời cần giữ:

```bash
LIVE_RULES="/etc/prometheus/alert_rules.yml"

RESTORE_FILE=$(sudo mktemp   /etc/prometheus/.alert_rules.restore.XXXXXX)

sudo cp -a   "$BACKUP_DIR/alert_rules.yml.before"   "$RESTORE_FILE"

sudo promtool check rules "$RESTORE_FILE"
```

Chỉ khi các lệnh trên thành công:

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

### 12.9. Checklist rollback

- [ ] Xác định đúng phiên triển khai.
- [ ] Xác định đúng bản sao lưu.
- [ ] Kiểm tra SHA256 bản sao lưu.
- [ ] Xác nhận không mất thay đổi hợp lệ khác.
- [ ] Khôi phục Alert Rules.
- [ ] Kiểm tra cú pháp rules.
- [ ] Kiểm tra toàn bộ cấu hình.
- [ ] Reload Prometheus thành công.
- [ ] Xác minh SHA256 sau rollback.
- [ ] Kiểm tra rules và scrape targets.
- [ ] Kiểm tra Watchdog và metrics Heartbeat.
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

## 13. Tổng hợp kết quả kiểm thử

### 13.1. Nguồn kết quả

Kết quả trong mục này được tổng hợp từ:

- SCRUM-101, PR #67, commit 99d066d.
- SCRUM-102, PR #74, commit d870426.
- SCRUM-82, PR #75, commit 25b226a.

Task 3 sử dụng lại các kết quả kiểm thử
đã được ghi nhận trong các nhiệm vụ trước.

Không tính các kết quả này là những lần
kiểm thử mới được thực hiện trong Task 3.

### 13.2. Kiểm thử logic Heartbeat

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

### 13.3. Kiểm thử tích hợp Prometheus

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

### 13.4. Kiểm thử phối hợp VM2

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

### 13.5. Kiểm thử bảo vệ File SD

Các kết quả sau thuộc SCRUM-82,
PR #75, không phải kiểm thử riêng của RD-2.

| Mã | Nội dung | Kết quả |
|---|---|---|
| TC01 | Khởi tạo targets.yml khi chưa tồn tại | PASS |
| TC02 | Bảo vệ target động đang tồn tại | PASS |
| TC03 | Deploy cấu hình và giữ nguyên targets | PASS |
| TC04 | Rollback và bảo vệ target mới phát sinh | PASS |
| TC05 | Từ chối targets.yml không hợp lệ | PASS |
| TC06 | Từ chối Alert Rules khác repository | PASS |
| TC07 | Deploy lặp lại ba lần | PASS |

Tổng cộng 7/7 trường hợp kiểm thử PASS.

Kiểm thử được thực hiện trong môi trường
cô lập trên VM1, sử dụng promtool thực tế
và systemctl giả lập.

Trường hợp file targets.yml xuất hiện đồng thời
trong quá trình deploy chưa được kiểm thử riêng.

### 13.6. Đối chiếu kịch bản RD-2

| Kịch bản | Nội dung | Trạng thái xác minh |
|---|---|---|
| HB-1 | VM1 ngừng hoạt động | Logic UNREACHABLE đã kiểm thử độc lập |
| HB-2 | Prometheus dừng | Logic STALE đã kiểm thử độc lập |
| HB-3 | Alertmanager dừng | Logic UNREACHABLE đã kiểm thử độc lập |
| HB-4 | Lỗi receiver Telegram của Alertmanager | Chưa xác nhận nghiệm thu thực tế tại Task 2 |
| HB-5 | Heartbeat Runner ngừng cập nhật | Đã kiểm thử thử nghiệm trên VM1 và VM2 |
| HB-6 | Theo dõi dài hạn, kiểm tra báo giả | Chờ kiểm thử nghiệm thu |
| HB-7 | Kết thúc khung giờ | Logic đã được kiểm thử |
| HB-8 | VM1 chưa hoạt động đầu khung | Logic đã được kiểm thử |
| HB-9 | Ngoại lệ pause-until | Logic đã được kiểm thử |

Các kiểm thử logic và môi trường giả lập
không thay thế nghiệm thu toàn hệ thống.

Cần phối hợp với nhóm N4 để thực hiện
các kịch bản nghiệm thu còn lại theo
đặc tả và tiêu chí đã được phê duyệt.

### 13.7. Trạng thái sau rollback Task 2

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

## 14. Danh sách ảnh minh chứng

### 14.1. Nguyên tắc sử dụng minh chứng

Tài liệu sử dụng liên kết đến các ảnh
đã được đưa lên GitHub trong Task 1,
Task 2 và SCRUM-82.

Sử dụng liên kết theo commit cụ thể
để bảo đảm truy xuất đúng phiên bản,
kể cả khi các nhánh chưa được merge.

Không sao chép hoặc tạo thêm các ảnh
trùng lặp trong nhánh Task 3.

### 14.2. Minh chứng Task 1

Thư mục nguồn:

[17 ảnh minh chứng Task 1](https://github.com/MayaThao/hkdn-monitoring/tree/99d066d/infra/evidence/16-12-2026)

| Ảnh | Nội dung |
|---|---|
| 01 | Kiểm thử phân loại trạng thái API |
| 02 | Kiểm thử Incident và Recovery |
| 03 | Kiểm thử Heartbeat Core |
| 04 | Kiểm tra khung giờ |
| 05 | Kiểm thử Core và Schedule |
| 06 | Kiểm thử Overrides |
| 07 | Kiểm tra định dạng Telegram |
| 08 | Kiểm thử Heartbeat Engine |
| 09 | Kiểm thử Notification Retry |
| 10 | Kiểm thử tích hợp |
| 11 | Regression test sau review |
| 12 | Kiểm thử tổng thể sau review |
| 13a | Regression test bổ sung |
| 13b | Regression test bổ sung |
| 13c | Regression test 120 |
| 14 | Kiểm tra ResourceWarning |
| 15 | Pytest toàn repository |

Minh chứng chính:

- [120/120 test và ResourceWarning](https://github.com/MayaThao/hkdn-monitoring/blob/99d066d/infra/evidence/16-12-2026/14-heartbeat-resource-warning-validation.png)
- [176/176 pytest toàn repository](https://github.com/MayaThao/hkdn-monitoring/blob/99d066d/infra/evidence/16-12-2026/15-heartbeat-full-repository-pytest.png)

### 14.3. Minh chứng Task 2

Thư mục nguồn:

[29 ảnh minh chứng Task 2](https://github.com/MayaThao/hkdn-monitoring/tree/d870426/infra/evidence/17-12-2026)

| Ảnh | Nội dung |
|---|---|
| 01 | Kiểm tra baseline VM1 |
| 02 | Kiểm tra Alert Rule |
| 03 | Kiểm thử promtool |
| 04 | Kiểm tra trước triển khai |
| 05 | Kiểm tra labels |
| 06 | Kiểm tra định tuyến Alertmanager |
| 07 | Kết nối VM1 đến VM2 |
| 08 | Metrics Heartbeat tại VM2 |
| 09 | Metrics trên Prometheus |
| 10 | Timestamp cập nhật định kỳ |
| 11 | SHA256 trước thử nghiệm |
| 12 | Kiểm tra cấu hình thử nghiệm |
| 13 | Reload Prometheus |
| 14 | HeartbeatStale được nạp |
| 15 | Kiểm tra hồi quy |
| 16 | Runner và metrics trên VM2 |
| 17 | Trạng thái Heartbeat OK |
| 18 | Runner dừng, metrics được giữ lại |
| 19 | HeartbeatStale Pending |
| 20 | Lịch sử HeartbeatStale Firing |
| 21 | Telegram Firing |
| 22 | Khởi động lại Runner |
| 23 | HeartbeatStale Inactive |
| 24 | Telegram Resolved |
| 25 | Kiểm tra hồi quy sau thử nghiệm |
| 26 | SHA256 sau rollback |
| 27 | Kiểm thử tích hợp Runner |
| 28 | Kiểm thử HTTP API độc lập |
| 29 | Kiểm thử Incident và Recovery độc lập |

Minh chứng chính:

- [Kiểm thử HeartbeatStale](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/03-heartbeat-stale-unit-test-success.png)
- [Metrics trên Prometheus](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/09-prometheus-heartbeat-metrics.png)
- [Timestamp cập nhật định kỳ](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/10-heartbeat-timestamp-periodic-update.png)
- [Lịch sử Firing](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/20-heartbeat-stale-firing-history.png)
- [Telegram Firing](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/21-heartbeat-stale-telegram-firing.jpg)
- [Telegram Resolved](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/24-heartbeat-stale-telegram-resolved.jpg)
- [SHA256 sau rollback](https://github.com/MayaThao/hkdn-monitoring/blob/d870426/infra/evidence/17-12-2026/26-alert-rules-sha256-after-rollback.png)

### 14.4. Minh chứng bảo vệ File SD

Nguồn tham chiếu:

[PR #75 - SCRUM-82](https://github.com/MayaThao/hkdn-monitoring/pull/75)

| Ảnh | Nội dung |
|---|---|
| 01 | Khởi tạo targets.yml |
| 02 | Bảo vệ target động |
| 03 | Deploy cấu hình và bảo vệ targets |
| 04 | Rollback và bảo vệ target động |
| 05 | Từ chối targets không hợp lệ |
| 06 | Từ chối Alert Rules không đồng nhất |
| 07 | Deploy lặp lại |

Các ảnh này minh họa nguyên tắc an toàn
khi triển khai và rollback cấu hình.

Không sử dụng chúng để khẳng định
đã nghiệm thu Heartbeat.

### 14.5. Tổng hợp minh chứng tham chiếu

| Nguồn | Số ảnh |
|---|---:|
| SCRUM-101 | 17 |
| SCRUM-102 | 29 |
| SCRUM-82 | 7 |
| Tổng cộng | 53 |

Đây là các ảnh được tham chiếu từ
những nhiệm vụ đã thực hiện trước đó,
không phải 53 ảnh mới của Task 3.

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
| Log riêng khi hai ngoại lệ cùng hiệu lực | Cần rà soát |
| Reset trạng thái khi chuyển khung | Đã có logic, cần đối chiếu đặc tả cuối |
| Phát hiện metric biến mất | Giới hạn đã được ghi nhận |
| Lỗi Telegram trực tiếp của Heartbeat | Có log, cần thống nhất cơ chế giám sát |
| Tiêu chí nghiệm thu ba metrics | Cần thống nhất với nhóm |
| Công thức thời gian phát hiện và gửi tin | Cần thống nhất phương pháp đo |
| AC31 và kiểm thử active-until | Chờ đối chiếu yêu cầu cuối |
| Soak test 24-48 giờ | Chờ quyết định với Mentor |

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

- PR #62 đang review.
- PR #67 đang review.
- PR #74 đang review.
- PR #75 đang review.
- HeartbeatStale đã được kiểm thử thử nghiệm
  và rollback khỏi cấu hình live VM1.
- Bản tích hợp mới trên VM2 đã được
  kiểm thử nhưng chưa xác nhận triển khai
  chính thức trong phạm vi tài liệu này.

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
- [ ] Commit, push và tạo Pull Request.
- [ ] Review và merge.

### 17.2. Checklist trước triển khai chính thức

- [ ] Đặc tả RD-2 được xác nhận.
- [ ] Các PR phụ thuộc được phê duyệt.
- [ ] Xác nhận commit triển khai.
- [ ] Phối hợp thành viên phụ trách VM2.
- [ ] Kiểm tra Heartbeat Runner.
- [ ] Kiểm tra Node Exporter.
- [ ] Kiểm tra ba metrics Heartbeat.
- [ ] Kiểm tra Watchdog.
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
- [ ] Watchdog hoạt động bình thường.
- [ ] Không ghi đè targets.yml vận hành.
- [ ] Không làm mất các Alert Rules hiện có.
- [ ] Kiểm tra hồi quy thành công.
- [ ] Lưu kết quả và minh chứng triển khai.

### 17.4. Checklist nghiệm thu

- [ ] Thống nhất các test case với nhóm N4.
- [ ] Thống nhất ngưỡng và cách đo thời gian.
- [ ] Kiểm thử HB-1 đến HB-9 theo đặc tả duyệt.
- [ ] Kiểm thử ngoại lệ active-until.
- [ ] Kiểm tra báo giả theo lịch.
- [ ] Kiểm tra lỗi gửi Telegram.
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

Tài liệu kế thừa kết quả của SCRUM-101,
SCRUM-102 và nguyên tắc bảo vệ dữ liệu
vận hành File SD từ SCRUM-82.

Kết quả tham chiếu bao gồm 120 test
Heartbeat thành công, 176 test toàn
repository thành công và kiểm thử
HeartbeatStale 7/7 trường hợp thành công.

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
