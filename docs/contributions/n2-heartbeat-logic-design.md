
# N2 – Thiết kế và xây dựng logic Heartbeat theo đặc tả RD-2

> **Cập nhật ngày 24/12/2026 – Lịch Heartbeat và chu kỳ kiểm tra**
>
> - Lịch vận hành VM1: 15:00–00:00, UTC+7.
> - Cấu hình Heartbeat: start_time = 15:00, end_time = 23:59.
> - Start grace: 15 phút; end grace: 9 phút.
> - Khung gửi cảnh báo: từ 15:15 đến trước 23:50.
> - pause-until không vượt quá 23:59 cùng ngày tạo file.
> - Runner tính chu kỳ 30 giây từ thời điểm bắt đầu xử lý,
>   sử dụng time.monotonic() để loại trừ thời gian xử lý khỏi thời gian chờ.
> - Nếu xử lý vượt 30 giây, chu kỳ tiếp theo bắt đầu ngay,
>   không thực thi chồng lặp.
> - Kiểm thử Heartbeat: 170 passed, 13 subtests passed.
> - Kiểm thử toàn repository: 403 passed, 13 subtests passed.
> - Chưa triển khai thay đổi lên VM2. Sương sẽ cập nhật sau khi PR được merge.
>
> Các kết quả kiểm thử lịch sử tiếp tục phản ánh cấu hình
> và phiên bản mã nguồn tại thời điểm thực hiện.


## Thông tin nhiệm vụ

- Dự án: N4.7 – Giám sát hệ thống Server, Cloud và Data Center.
- Nhóm thực hiện: Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm.
- Người thực hiện: Chung Tiểu Phi.
- Thời gian thực hiện: Tuần 7.
- Nhiệm vụ: Thiết kế và xây dựng logic Heartbeat theo đặc tả RD-2.

## 1. Mục tiêu

Xây dựng thành phần xử lý logic Heartbeat nhằm phát hiện
tình trạng gián đoạn của hệ thống giám sát trên VM1
thông qua việc kiểm tra tín hiệu Watchdog từ Alertmanager.

Thành phần Heartbeat được thiết kế để triển khai trên
VM2, hoạt động độc lập với hệ thống giám sát trên VM1.

Các mục tiêu chính:

- Kiểm tra Alertmanager API theo chu kỳ.
- Phân loại trạng thái OK, STALE và UNREACHABLE.
- Theo dõi số lần kiểm tra thất bại liên tiếp.
- Phát sinh sự kiện Incident, Reminder và Recovery.
- Hạn chế gửi thông báo trùng lặp.
- Kiểm soát thông báo theo khung giờ hoạt động.
- Hỗ trợ ngoại lệ tạm thời đối với lịch hoạt động.
- Cung cấp dữ liệu metrics phục vụ tự giám sát Heartbeat.
- Xây dựng giao diện tích hợp với thành phần gửi Telegram.
- Kiểm thử logic bằng Unit Test và Integration Test.

## 2. Căn cứ thiết kế

Logic Heartbeat được xây dựng dựa trên các tài liệu:

- `docs/design/rd2-rd3-specification.md`
- `docs/design/architecture-and-alert-flow.md`
- `docs/requirements/baseline.md`
- `docs/requirements/requirements-fr-nfr.md`

Các Pull Request tham chiếu:

- [PR #48 – Đặc tả RD-2 và RD-3](https://github.com/MayaThao/hkdn-monitoring/pull/48)
- [PR #62 – Cập nhật khung giờ hoạt động VM1](https://github.com/MayaThao/hkdn-monitoring/pull/62)

Thiết kế tham chiếu đặc tả RD-2 đã được đưa vào
repository và các nội dung cập nhật trong bản v0.3
tại PR #62.

Tại thời điểm rà soát, PR #62 chưa được merge.
Các nội dung liên quan đến khung giờ và ngoại lệ
được triển khai theo bản đề xuất, có thể điều chỉnh
sau khi nhóm thống nhất đặc tả chính thức.

## 3. Phạm vi thực hiện

### 3.1. Phạm vi cá nhân

- Phân tích yêu cầu RD-2.
- Thiết kế luồng xử lý Heartbeat.
- Xây dựng logic kiểm tra Alertmanager API.
- Phân loại trạng thái Heartbeat.
- Xử lý bộ đếm lỗi liên tiếp.
- Quản lý sự kiện Incident, Reminder và Recovery.
- Xử lý khung giờ hoạt động và ngoại lệ.
- Định dạng nội dung thông báo Telegram.
- Xây dựng cơ chế retry và hạn chế gửi trùng.
- Cung cấp giao diện dữ liệu metrics.
- Kiểm thử các module và khả năng phối hợp giữa chúng.

### 3.2. Phạm vi phối hợp

Các nội dung triển khai trên VM2 được phối hợp
với thành viên phụ trách VM2:

- Gửi thông báo trực tiếp đến Telegram.
- Quản lý BOT_TOKEN và CHAT_ID.
- Ghi metrics vào Node Exporter textfile collector.
- Xây dựng file chạy chính.
- Cấu hình systemd service.
- Kiểm thử tích hợp trên môi trường thực tế.

Các nội dung trên chưa được xem là kết quả nghiệm thu
trong phạm vi kiểm thử logic cục bộ của nhiệm vụ này.

## 4. Kiến trúc và cấu trúc mã nguồn

### 4.1. Kiến trúc tổng thể

Heartbeat được thiết kế để chạy trên VM2 và kiểm tra
Watchdog thông qua Alertmanager API trên VM1.

Kết quả kiểm tra được sử dụng để xác định trạng thái
của hệ thống giám sát, cập nhật bộ đếm lỗi, phát sinh
sự kiện và cung cấp dữ liệu metrics.

Thông báo Heartbeat được thiết kế để gửi trực tiếp
đến Telegram, không phụ thuộc vào luồng gửi cảnh báo
của Alertmanager trên VM1.

### 4.2. Cấu trúc thư mục

```text
monitoring/heartbeat/
├── config.json
├── heartbeat_core.py
├── heartbeat_schedule.py
├── heartbeat_overrides.py
├── heartbeat_engine.py
├── heartbeat_notification.py
├── test_heartbeat_core.py
├── test_heartbeat_schedule.py
├── test_heartbeat_overrides.py
├── test_heartbeat_engine.py
├── test_heartbeat_notification.py
└── test_heartbeat_integration.py
```

### 4.3. Chức năng từng module

| File | Chức năng |
|---|---|
| `config.json` | Lưu các tham số cấu hình Heartbeat |
| `heartbeat_core.py` | Kiểm tra API, phân loại trạng thái, quản lý bộ đếm và sự kiện |
| `heartbeat_schedule.py` | Xác định khung giờ cho phép gửi cảnh báo |
| `heartbeat_overrides.py` | Xử lý ngoại lệ tạm thời đối với lịch hoạt động |
| `heartbeat_engine.py` | Điều phối một chu kỳ xử lý Heartbeat |
| `heartbeat_notification.py` | Quản lý gửi thông báo, retry và hạn chế gửi trùng |
| `test_heartbeat_core.py` | Kiểm thử logic cốt lõi |
| `test_heartbeat_schedule.py` | Kiểm thử khung giờ |
| `test_heartbeat_overrides.py` | Kiểm thử ngoại lệ |
| `test_heartbeat_engine.py` | Kiểm thử luồng điều phối |
| `test_heartbeat_notification.py` | Kiểm thử gửi thông báo và retry |
| `test_heartbeat_integration.py` | Kiểm thử phối hợp giữa Engine và Notification |

Việc phân chia thành các module độc lập giúp giảm
sự phụ thuộc giữa logic nghiệp vụ và môi trường
triển khai, đồng thời thuận tiện cho kiểm thử,
bảo trì và tích hợp.

## 5. Tham số cấu hình

Các tham số chính được lưu trong `config.json`.

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| Alertmanager URL | `http://100.88.182.70:9093` | Địa chỉ Alertmanager trên VM1 |
| Check interval | 30 giây | Chu kỳ kiểm tra dự kiến |
| API timeout | 5 giây | Thời gian chờ API |
| Failure threshold | 3 | Số lần lỗi liên tiếp để tạo Incident |
| Stale threshold | 150 giây | Ngưỡng xác định Watchdog quá hạn |
| Reminder interval | 1800 giây | Chu kỳ phát sinh Reminder |
| Timezone | `Asia/Ho_Chi_Minh` | Múi giờ xử lý lịch |
| Start time | 15:00 | Thời điểm VM1 bắt đầu hoạt động |
| End time | 23:59 | Mốc kết thúc trong cấu hình Heartbeat |
| Start grace | 15 phút | Khoảng chờ sau khi VM1 khởi động |
| End grace | 9 phút | Khoảng đệm trước khi VM1 tắt |

Retry interval hiện được cấu hình tại module
Notification với giá trị mặc định 30 giây.

Các tham số liên quan đến bản đặc tả đề xuất
và ngưỡng Watchdog cần được xác nhận trong
quá trình tích hợp thực tế.

## 6. Thiết kế luồng xử lý

### 6.1. Sơ đồ luồng tổng thể

```mermaid
flowchart TD
    A[Bắt đầu chu kỳ Heartbeat] --> B[Kiểm tra Alertmanager API]
    B --> C[Phân loại OK, STALE hoặc UNREACHABLE]
    C --> D[Kiểm tra Schedule và Overrides]
    D --> Q[Kiểm tra tính liên tục của khoảng cảnh báo]
    Q --> E{Cho phép cảnh báo?}

    E -->|Không| F[Xử lý kết thúc lịch nếu cần: RECOVERY hoặc SCHEDULE_END]
    F --> G[Reset trạng thái Incident]

    E -->|Có| H{Trạng thái OK?}
    H -->|Có| I[Xử lý Recovery và reset bộ đếm]
    H -->|Không| J[Tăng bộ đếm lỗi liên tiếp]
    J --> K[Xác định Incident hoặc Reminder]

    G --> L[Tạo kết quả và metrics]
    I --> L
    K --> L

    L --> M[Cung cấp metrics cho thành phần ghi file]
    L --> N[Notification xử lý event và retry]
    N --> O[Hàm gửi Telegram]
    M --> P[Chờ chu kỳ tiếp theo]
    O --> P
    P --> A
```

Sơ đồ mô tả luồng triển khai dự kiến sau khi
tích hợp với file chạy chính trên VM2.

Engine hiện cung cấp chức năng xử lý một chu kỳ.
Vòng lặp liên tục và cơ chế chờ giữa các chu kỳ
thuộc phần tích hợp file chạy chính.

### 6.2. Trình tự xử lý

1. Gửi yêu cầu đến Alertmanager API.
2. Kiểm tra phản hồi và dữ liệu Watchdog.
3. Phân loại trạng thái Heartbeat.
4. Xác định khung giờ, ngoại lệ đang áp dụng
   và tính liên tục của khoảng cảnh báo.
5. Cập nhật bộ đếm lỗi và trạng thái Incident.
6. Xác định sự kiện cần thông báo.
7. Định dạng nội dung thông báo.
8. Trả về kết quả xử lý và dữ liệu metrics.
9. Xử lý thông báo thông qua Notification.
10. Tiếp tục chu kỳ kiểm tra tiếp theo.

## 7. Kiểm tra API và phân loại trạng thái

### 7.1. Alertmanager API

Heartbeat sử dụng endpoint:

```text
GET /api/v2/alerts?filter=alertname="Watchdog"
```

Địa chỉ Alertmanager trên VM1:

```text
http://100.88.182.70:9093
```

Module Core thực hiện yêu cầu HTTP với thời gian
chờ được xác định trong cấu hình.

Dữ liệu phản hồi được kiểm tra dựa trên:

- Tên cảnh báo Watchdog.
- Trạng thái active.
- Trường thời gian `updatedAt`.
- Độ tuổi của dữ liệu Watchdog.

### 7.2. Phân loại trạng thái

| Trạng thái | Điều kiện |
|---|---|
| OK | API phản hồi HTTP 200 và có Watchdog active còn hiệu lực |
| STALE | Không có Watchdog hợp lệ hoặc Watchdog đã quá hạn |
| UNREACHABLE | Không thể kết nối API, timeout, HTTP khác 200 hoặc ngoại lệ HTTPException |

Trong triển khai hiện tại, phản hồi JSON không hợp lệ
được phân loại là STALE.

Watchdog được đánh giá dựa trên `updatedAt`,
không sử dụng `endsAt` để xác định độ mới.

Ngưỡng STALE hiện sử dụng giá trị 150 giây.
Mã nguồn cho phép sai lệch thời gian tương lai
tối đa 1 giây; đây là lựa chọn triển khai cần
được rà soát khi kiểm thử đồng bộ thời gian.

### 7.3. Xử lý ngoại lệ HTTP và Redirect

Theo feedback tại PR #67 và đặc tả RD-2 mục 3.3,
Heartbeat áp dụng các nguyên tắc xử lý sau:

- HTTP khác 200 được phân loại thành UNREACHABLE,
  bao gồm các phản hồi HTTP 3xx, 4xx và 5xx.
- Không tự động chuyển hướng HTTP Redirect.
- Bắt HTTPException, bao gồm IncompleteRead,
  BadStatusLine và LineTooLong.
- Đóng tài nguyên HTTPError trước khi trả về
  trạng thái UNREACHABLE.
- Tiếp tục xử lý bộ đếm lỗi và cung cấp metrics
  khi gặp các ngoại lệ HTTP đã được xử lý.

Mã nguồn sử dụng NoRedirectHandler để vô hiệu hóa
cơ chế tự động chuyển hướng của urllib.

Các thay đổi không làm thay đổi giao diện trả về
của check_heartbeat() và Heartbeat Engine.

Kết quả kiểm thử được trình bày tại mục 12.

## 8. Bộ đếm lỗi và quản lý sự cố

### 8.1. Bộ đếm lỗi liên tiếp

Bộ đếm được tăng khi kết quả kiểm tra là STALE
hoặc UNREACHABLE trong thời gian cho phép cảnh báo.

Khi trạng thái trở về OK, bộ đếm được reset.

Incident được phát sinh khi số lần thất bại
liên tiếp đạt ngưỡng cấu hình.

### 8.2. Ví dụ xử lý

| Chu kỳ | Trạng thái | Bộ đếm | Sự kiện |
|---|---|---:|---|
| 1 | OK | 0 | Không |
| 2 | UNREACHABLE | 1 | Không |
| 3 | UNREACHABLE | 2 | Không |
| 4 | UNREACHABLE | 3 | INCIDENT |
| 5 | UNREACHABLE | 4 | Không tạo lại Incident |
| 6 | OK | 0 | RECOVERY |
| 7 | OK | 0 | Không |

### 8.3. Các loại sự kiện

| Sự kiện | Điều kiện |
|---|---|
| INCIDENT | Đạt ngưỡng lỗi liên tiếp |
| REMINDER | Sự cố tiếp tục tồn tại và đến chu kỳ nhắc |
| RECOVERY | Trạng thái trở về OK khi Incident còn hiệu lực, kể cả chu kỳ kết thúc lịch |
| SCHEDULE_END | Kết thúc khung cảnh báo khi Incident chưa khôi phục |

### 8.4. Hạn chế gửi trùng

Logic quản lý trạng thái Incident giúp tránh phát sinh
Incident mới trong mỗi chu kỳ kiểm tra khi cùng một
sự cố vẫn đang tồn tại.

Reminder được phát sinh theo chu kỳ 30 phút.

Recovery được phát sinh một lần khi trạng thái
trở về OK và Incident vẫn còn hiệu lực.

Không phát sinh Recovery cho Incident cũ nếu
khoảng cảnh báo đã bị gián đoạn.

Tại chu kỳ kết thúc lịch, nếu Incident còn hiệu lực
và kết quả là OK, phát sinh RECOVERY một lần
trước khi reset trạng thái.

Thời gian gián đoạn được tính từ lần kiểm tra
thất bại đầu tiên được ghi nhận, không phải
thời điểm sự cố vật lý bắt đầu chính xác.

## 9. Khung giờ hoạt động và ngoại lệ

### 9.1. Khung giờ hoạt động

Theo nội dung đề xuất tại PR #62:

- VM1 hoạt động theo lịch 15:00–00:00; cấu hình Heartbeat sử dụng 15:00–23:59.
- Heartbeat tiếp tục kiểm tra theo chu kỳ trên VM2.
- Khung cho phép cảnh báo là từ 15:15 đến trước 23:50.
- Múi giờ sử dụng là `Asia/Ho_Chi_Minh`.
- Lịch được áp dụng hằng ngày, bao gồm cuối tuần.

| Khung giờ | Kiểm tra API | Gửi cảnh báo thông thường |
|---|---|---|
| 00:00 – trước 15:00 | Có | Không |
| 15:00 – trước 15:15 | Có | Không |
| 15:15 – trước 23:50 | Có | Có |
| 23:50 – trước 23:59 | Có | Không |
| 23:59 – hết ngày | Có | Không |

Tại chu kỳ đầu tiên ở thời điểm kết thúc khung cảnh báo (23:50) hoặc sau đó,
Engine sử dụng kết quả kiểm tra của chu kỳ hiện tại
để quyết định phát sinh sự kiện RECOVERY
hoặc SCHEDULE_END.

- Nếu Incident đang hoạt động và kết quả là STALE
  hoặc UNREACHABLE, phát sinh SCHEDULE_END một lần.
- Nếu Incident đang hoạt động và kết quả là OK
  tại chu kỳ kết thúc lịch, phát sinh RECOVERY một lần trước khi
  reset trạng thái Incident.
- Nếu không có Incident đang hoạt động, không
  phát sinh thông báo khôi phục.
- Cập nhật thời điểm kiểm tra thành công gần nhất
  khi kết quả là OK.
- Reset trạng thái Incident và bộ đếm lỗi sau khi
  kết thúc khung cảnh báo.

Điều này giúp hạn chế cảnh báo không cần thiết khi
VM1 được tắt theo lịch và tránh phát sinh Recovery
cho Incident của khung hoạt động trước.

### 9.2. Temporary Overrides

Thư mục mặc định của module heartbeat_overrides.py
được khai báo bằng DEFAULT_OVERRIDE_DIR:

`/etc/heartbeat`

Trong triển khai trên VM2, heartbeat_runner.py
truyền OVERRIDE_DIR vào Heartbeat Engine:

`/var/lib/heartbeat/overrides`

Do đó, hai file ngoại lệ thực tế phải đặt
trong thư mục được Runner sử dụng.

Hai file ngoại lệ được sử dụng:

```text
/var/lib/heartbeat/overrides/pause-until
/var/lib/heartbeat/overrides/active-until
```

| File | Chức năng |
|---|---|
| `pause-until` | Tạm ngừng gửi cảnh báo đến thời điểm xác định |
| `active-until` | Cho phép gửi cảnh báo ngoài khung giờ |

Thời điểm hết hạn được biểu diễn bằng ISO 8601
và phải có thông tin múi giờ.

Ví dụ định dạng:

```text
2026-12-16T20:00:00+07:00
```

Các điều kiện kiểm tra:

- Bỏ qua file không tồn tại.
- Bỏ qua file có nội dung rỗng hoặc sai định dạng.
- Bỏ qua thời điểm hết hạn không có múi giờ.
- Không áp dụng ngoại lệ đã hết hạn.
- Không cho phép pause-until vượt thời điểm
  kết thúc hoạt động VM1 trong ngày.
- Không cho phép active-until vượt giới hạn 48 giờ.
- Ghi log khi ngoại lệ được kích hoạt hoặc kết thúc.

Trong triển khai hiện tại, thời gian sửa đổi file
được sử dụng làm mốc tham chiếu để kiểm tra giới hạn
thời gian của ngoại lệ.

Engine kiểm tra tính liên tục của khoảng cảnh báo
khi active-until hết hạn hoặc được gia hạn:

- Reset Incident cũ nếu phát hiện khoảng gián đoạn
  cảnh báo giữa các lần kiểm tra.
- Không phát RECOVERY cho Incident thuộc khoảng
  cảnh báo đã kết thúc.
- Giữ Incident nếu active-until được gia hạn liên tục.
- Giữ Incident nếu khoảng chuyển tiếp được lịch
  cảnh báo thông thường bao phủ.

Thời điểm sửa đổi file (mtime) được sử dụng để
nhận biết thời điểm tạo hoặc gia hạn ngoại lệ.

Khi cả hai ngoại lệ cùng có hiệu lực, pause-until
được ưu tiên. Đây là lựa chọn triển khai cần
thống nhất với nhóm trước khi nghiệm thu.

## 10. Định dạng thông báo và cơ chế retry

### 10.1. Định dạng thông báo

Thông báo Heartbeat sử dụng tiền tố chung:

```text
[HEARTBEAT]
```

Các loại thông báo:

```text
[HEARTBEAT] INCIDENT
[HEARTBEAT] REMINDER
[HEARTBEAT] RECOVERY
[HEARTBEAT] SCHEDULE_END
```

Nội dung được xây dựng tùy theo loại sự kiện,
bao gồm các thông tin phù hợp:

- Loại lỗi.
- Trạng thái Heartbeat.
- Thời điểm kiểm tra thành công gần nhất.
- Số lần thất bại liên tiếp.
- Thời gian gián đoạn.
- Nguyên nhân có thể xảy ra.
- Thời điểm phát sinh sự kiện.
- Nguồn gửi thông báo.

Các nguyên nhân trong thông báo mang tính gợi ý,
không phải kết luận xác định nguyên nhân gốc.

### 10.2. Giao diện gửi Telegram

Module Notification sử dụng hàm gửi thông báo
được cung cấp từ thành phần tích hợp Telegram:

```python
send_telegram(message: str) -> bool
```

Quy ước giao diện đề xuất:

- True: Gửi thông báo thành công.
- False: Gửi thông báo thất bại.
- Exception: Được Notification xử lý như gửi thất bại.

Hàm gửi thực hiện một lần gửi cho mỗi lần gọi.
Cơ chế retry được quản lý tại Notification.

### 10.3. Cơ chế retry

Khi gửi thông báo thất bại:

1. Lưu sự kiện vào trạng thái chờ.
2. Xác định thời điểm retry tiếp theo.
3. Không retry trước khoảng thời gian quy định.
4. Thử gửi lại khi đến thời điểm retry.
5. Xóa trạng thái chờ khi gửi thành công.

Khoảng thời gian retry mặc định là 30 giây.

Các nguyên tắc xử lý bổ sung:

- Không gửi lại sự kiện vừa được xác nhận thành công.
- Không thay thế Incident đang chờ bằng Reminder.
- Hủy Incident hoặc Reminder đang chờ khi sự cố khôi phục.
- Không tiếp tục retry cảnh báo thông thường ngoài lịch.
- Không gửi cảnh báo thông thường khi pause-until có hiệu lực.
- SCHEDULE_END chỉ được thử gửi một lần.
- RECOVERY tại thời điểm kết thúc lịch cũng chỉ
  được thử gửi một lần.
- Không retry RECOVERY cuối lịch khi cảnh báo
  đã bị vô hiệu hóa.

Các nguyên tắc retry trên là phương án triển khai
hiện tại, cần được thống nhất với thành viên phụ trách
Telegram trước khi tích hợp chính thức.

## 11. Giao diện tích hợp và dữ liệu metrics

### 11.1. Heartbeat Engine

Khởi tạo Engine:

```python
from monitoring.heartbeat.heartbeat_engine import HeartbeatEngine

engine = HeartbeatEngine()
```

Thực hiện một chu kỳ kiểm tra:

```python
result = engine.run_cycle()
```

Kết quả trả về bao gồm:

| Trường | Ý nghĩa |
|---|---|
| `status` | Trạng thái Heartbeat |
| `checked_at` | Thời điểm ghi nhận kết quả kiểm tra |
| `alerting_enabled` | Trạng thái cho phép cảnh báo |
| `alerting_reason` | Lý do cho phép hoặc ngừng cảnh báo |
| `failure_count` | Số lần thất bại liên tiếp |
| `incident_active` | Trạng thái Incident |
| `event` | Sự kiện cần xử lý, nếu có |
| `metrics` | Dữ liệu metrics |

### 11.2. Giao diện Notification

```python
from monitoring.heartbeat.heartbeat_notification import (
    HeartbeatNotification,
)

notification = HeartbeatNotification(
    send_telegram=send_telegram,
    retry_interval=30,
)

notification.process_result(result)
```

Trong ví dụ trên, `send_telegram` là hàm do
thành phần tích hợp Telegram cung cấp.

Đối tượng Engine và Notification cần được khởi tạo
một lần và duy trì xuyên suốt các chu kỳ hoạt động.

Không khởi tạo lại các đối tượng trong mỗi chu kỳ,
vì sẽ làm mất bộ đếm lỗi và trạng thái retry.

### 11.3. Dữ liệu metrics

Engine cung cấp ba giá trị metrics:

| Metric | Ý nghĩa |
|---|---|
| `heartbeat_last_check_timestamp_seconds` | Unix timestamp của lần kiểm tra gần nhất |
| `heartbeat_status` | 1 nếu OK, 0 nếu STALE hoặc UNREACHABLE |
| `heartbeat_alerting_enabled` | 1 nếu cho phép cảnh báo, 0 nếu không |

Cách lấy dữ liệu:

```python
result = engine.run_cycle()
metrics = result["metrics"]

last_check = metrics[
    "heartbeat_last_check_timestamp_seconds"
]

status = metrics["heartbeat_status"]

alerting_enabled = metrics[
    "heartbeat_alerting_enabled"
]
```

Các giá trị trên được cung cấp cho thành phần
ghi file metrics của Node Exporter textfile collector.

Engine không trực tiếp ghi file `.prom`.

Việc ghi metrics thực tế, quyền truy cập thư mục
và cấu hình textfile collector thuộc phần phối hợp
triển khai trên VM2.

### 11.4. Cấu trúc triển khai dự kiến

| Đường dẫn | Mục đích |
|---|---|
| `/opt/heartbeat/` | Lưu mã nguồn Heartbeat |
| `/etc/heartbeat/heartbeat.env` | Lưu BOT_TOKEN và CHAT_ID |
| `/etc/systemd/system/heartbeat.service` | Cấu hình systemd service |
| `/var/lib/prometheus/node-exporter/` | Thư mục lưu file metrics |
| `/var/lib/heartbeat/overrides/pause-until` | Ngoại lệ tạm ngừng cảnh báo |
| `/var/lib/heartbeat/overrides/active-until` | Ngoại lệ cho phép cảnh báo |

Các đường dẫn được sử dụng làm cơ sở phối hợp
triển khai giữa các thành viên Nhóm 2.

Cấu trúc package Python, file chạy chính, ExecStart,
WorkingDirectory, User và quyền ghi metrics cần
được xác nhận trong quá trình tích hợp.

Thông tin Bot Token không được đưa vào mã nguồn
hoặc commit lên repository.

## 12. Kiểm thử

### 12.1. Môi trường kiểm thử

- Hệ điều hành: Windows.
- Ngôn ngữ: Python 3.11.9.
- Công cụ phát triển: Visual Studio Code.
- Framework kiểm thử: unittest và pytest 9.2.0.
- Mô phỏng phụ thuộc: unittest.mock.
- Repository: MayaThao/hkdn-monitoring.

Các bài kiểm thử được thực hiện trên môi trường
phát triển cục bộ.

### 12.2. Kiểm tra cú pháp

```powershell
python -m compileall -q .\monitoring\heartbeat
```

Kết quả: Không xuất hiện thông báo lỗi cú pháp.

### 12.3. Kiểm thử riêng từng module

```powershell
python -m unittest monitoring.heartbeat.test_heartbeat_core -v

python -m unittest monitoring.heartbeat.test_heartbeat_schedule -v

python -m unittest monitoring.heartbeat.test_heartbeat_overrides -v

python -m unittest monitoring.heartbeat.test_heartbeat_engine -v

python -m unittest monitoring.heartbeat.test_heartbeat_notification -v

python -m unittest monitoring.heartbeat.test_heartbeat_integration -v
```

### 12.4. Kiểm thử toàn bộ

```powershell
python -m unittest discover -s .\monitoring\heartbeat -p "test_*.py" -v
```


Kiểm tra ResourceWarning:

```powershell
python -B -W error::ResourceWarning -m unittest discover -s monitoring/heartbeat -p "test_*.py"
```

Kiểm thử toàn bộ repository bằng pytest:

```powershell
python -m pytest
```

Lệnh pytest phải được thực hiện từ thư mục gốc
của repository hkdn-monitoring.


### 12.5. Tổng hợp kết quả

| Module | Mã test | Số test | Kết quả |
|---|---|---:|---|
| Heartbeat Core | 01–28, 101, 105–108 | 33 | PASS |
| Heartbeat Schedule | 29–41 | 13 | PASS |
| Heartbeat Overrides | 42–56 | 15 | PASS |
| Heartbeat Engine | 57–74, 102–104, 109–111, 115–120 | 30 | PASS |
| Heartbeat Notification | 75–92, 112–113 | 20 | PASS |
| Heartbeat Integration | 93–100, 114 | 9 | PASS |
| **Tổng cộng** | **01–120** | **120** | **PASS** |

Kết quả kiểm thử toàn bộ sau khi xử lý feedback:

```text
Ran 120 tests in 0.503s

OK
```
Tỷ lệ kiểm thử thành công: 100% (120/120).

Toàn bộ bài kiểm thử đã thực hiện thành công trên
môi trường phát triển cục bộ, không ghi nhận bài
kiểm thử thất bại trong lần chạy cuối.

Kết quả xác nhận khả năng xử lý logic và phối hợp
giữa các module Heartbeat trong phạm vi kiểm thử
đã xây dựng.

Các chức năng gửi Telegram, ghi metrics và vận hành
systemd trên VM2 vẫn cần được kiểm thử thực tế
trong giai đoạn tích hợp tiếp theo.


Kết quả kiểm tra ResourceWarning:

```text
Ran 120 tests in 0.445s

OK
```

Không ghi nhận ResourceWarning trong log kiểm thử
trên Windows với Python 3.11.9.

Kết quả pytest toàn repository:

```text
collected 176 items

176 passed in 2.06s
```

| Phạm vi kiểm thử | Kết quả | Tỷ lệ thành công |
|---|---:|---:|
| Heartbeat unittest | 120/120 | 100% |
| Heartbeat trong pytest | 120/120 | 100% |
| Correlator trong pytest | 56/56 | 100% |
| Toàn repository pytest | 176/176 | 100% |

Bộ kiểm thử Heartbeat gồm 100 test ban đầu,
4 regression test trong lần review trước và
16 test bổ sung trong lần xử lý feedback mới.

Không ghi nhận lỗi hồi quy trong phạm vi
bộ kiểm thử hiện có của repository.

Bản sửa mới cần được kiểm thử lại trên Ubuntu
của VM2 trước khi xác nhận kết quả tích hợp.


### 12.6. Nội dung kiểm thử tích hợp

Các bài kiểm thử tích hợp tập trung vào:

- Trạng thái OK không phát sinh thông báo.
- Ba lần UNREACHABLE tạo Incident.
- Ba lần STALE tạo Incident.
- Retry sau khi gửi thất bại.
- Không phát sinh Incident trùng lặp.
- Gửi Recovery khi trạng thái khôi phục.
- Xử lý Schedule End khi sự cố chưa khôi phục.
- Gửi RECOVERY một lần khi khôi phục lúc 22:50.
- Không phát sinh RECOVERY trùng lặp sau khi
  kết thúc khung cảnh báo.
- Kiểm tra giao diện cung cấp ba giá trị metrics.

Hàm gửi Telegram được mô phỏng bằng Mock.
Các trạng thái Heartbeat được cung cấp trực tiếp
cho Engine trong kiểm thử tích hợp.

Kết quả kiểm thử không đại diện cho kết quả gửi
Telegram hoặc thu thập metrics thực tế trên VM2.

### 12.7. Xử lý feedback sau review Pull Request

#### Lần review thứ nhất

Bộ kiểm thử được nâng từ 100 lên 104 test.

Các thay đổi tập trung vào xử lý IncompleteRead
và điều kiện phát sinh SCHEDULE_END tại 22:50.

#### Lần review tiếp theo

Theo feedback mới nhất tại PR #67:

1. Bắt HTTPException và trả về UNREACHABLE.
2. Vô hiệu hóa HTTP Redirect tự động.
3. Xử lý tính liên tục của active-until.
4. Phát sinh RECOVERY một lần khi Incident
   khôi phục lúc 22:50 trước khi reset.
5. Cập nhật tài liệu và kiểm thử toàn repository.

Ngoài ra, theo phản hồi từ thành viên tích hợp
trên VM2, bổ sung đóng tài nguyên HTTPError
để hạn chế ResourceWarning.

#### Kết quả regression test

| Mã test | Nội dung | Kết quả |
|---|---|---|
| 101-102 | IncompleteRead, bộ đếm lỗi và metrics | PASS |
| 103 | RECOVERY một lần khi kết quả OK lúc 22:50 | PASS |
| 104 | SCHEDULE_END một lần khi vẫn còn lỗi | PASS |
| 105 | Đóng tài nguyên HTTPError | PASS |
| 106 | Xử lý BadStatusLine | PASS |
| 107 | Xử lý LineTooLong | PASS |
| 108 | HTTP 302 không tự động chuyển hướng | PASS |
| 109-111 | Tính liên tục của active-until qua ngày | PASS |
| 112-113 | RECOVERY cuối lịch khi gửi thành công hoặc thất bại | PASS |
| 114 | Tích hợp RECOVERY cuối lịch và metrics | PASS |
| 115-117 | Thời điểm hết hạn active-until trong ngày | PASS |
| 118-119 | Gia hạn active-until có hoặc không có gián đoạn | PASS |
| 120 | Khoảng chuyển tiếp qua ngày được lịch cảnh báo bao phủ | PASS |

Các lệnh kiểm thử regression:

```powershell
python -B -m unittest discover -s monitoring/heartbeat -p "test_*.py" -k "test_10" -v
python -B -m unittest discover -s monitoring/heartbeat -p "test_*.py" -k "test_11" -v
python -B -m unittest discover -s monitoring/heartbeat -p "test_*.py" -k "test_120" -v
```

Kết quả lần lượt là 11/11, 11/11 và 1/1 test PASS.

Ba bộ lọc bao gồm các test 100-120 và hai test
10, 11 do cách unittest lọc tên test.

Tổng cộng 23 lượt kiểm thử thành công, không phải
23 test mới được bổ sung.

So với bộ 104 test trước đó, bổ sung 16 test
và cập nhật nội dung test 103.

Các thay đổi không làm thay đổi giao diện
tích hợp Telegram và dữ liệu metrics.


## 13. Minh chứng thực hiện

| STT | Tên ảnh | Nội dung |
|---:|---|---|
| 01 | `01-heartbeat-api-classification-unit-tests.png` | Kiểm thử API và phân loại trạng thái |
| 02 | `02-heartbeat-incident-recovery-check.png` | Kiểm tra Incident và Recovery |
| 03 | `03-heartbeat-core-all-unit-tests.png` | Kiểm thử Heartbeat Core |
| 04 | `04-heartbeat-schedule-time-window-check.png` | Kiểm tra khung giờ hoạt động |
| 05 | `05-heartbeat-core-schedule-unit-tests.png` | Kiểm thử Core và Schedule |
| 06 | `06-heartbeat-overrides-unit-tests.png` | Kiểm thử Temporary Overrides |
| 07 | `07-heartbeat-telegram-message-format.png` | Kiểm tra định dạng thông báo |
| 08 | `08-heartbeat-engine-integration-unit-tests.png` | Kiểm thử Heartbeat Engine |
| 09 | `09-heartbeat-notification-retry-unit-tests.png` | Kiểm thử Notification và retry |
| 10 | `10-heartbeat-integration-unit-tests.png` | Kiểm thử tích hợp các module |
| 11 | `11-heartbeat-review-regression-tests.png` | Kiểm thử 4 regression test sau review |
| 12 | `12-heartbeat-review-all-unit-tests.png` | Kiểm thử toàn bộ 104 test sau khi sửa lỗi |
| 13a | `13a-heartbeat-review-regression-tests.png` | Regression test nhóm test_10: 11/11 PASS |
| 13b | `13b-heartbeat-review-regression-tests.png` | Regression test nhóm test_11: 11/11 PASS |
| 13c | `13c-heartbeat-review-regression-tests.png` | Regression test 120: 1/1 PASS |
| 14 | `14-heartbeat-resource-warning-validation.png` | Kiểm tra ResourceWarning: 120/120 PASS |
| 15 | `15-heartbeat-full-repository-pytest.png` | Kiểm thử toàn repository: 176/176 PASS |

Các ảnh minh chứng giai đoạn bổ sung được lưu tại thư mục
infra/evidence/16-12-2026/ của repository.


### 13.1. Kiểm thử API và phân loại trạng thái

![Ảnh 01](../../infra/evidence/16-12-2026/01-heartbeat-api-classification-unit-tests.png)

### 13.2. Kiểm tra Incident và Recovery

![Ảnh 02](../../infra/evidence/16-12-2026/02-heartbeat-incident-recovery-check.png)

### 13.3. Kiểm thử Heartbeat Core

![Ảnh 03](../../infra/evidence/16-12-2026/03-heartbeat-core-all-unit-tests.png)

### 13.4. Kiểm tra khung giờ hoạt động

![Ảnh 04](../../infra/evidence/16-12-2026/04-heartbeat-schedule-time-window-check.png)

### 13.5. Kiểm thử Core và Schedule

![Ảnh 05](../../infra/evidence/16-12-2026/05-heartbeat-core-schedule-unit-tests.png)

### 13.6. Kiểm thử Temporary Overrides

![Ảnh 06](../../infra/evidence/16-12-2026/06-heartbeat-overrides-unit-tests.png)

### 13.7. Kiểm tra định dạng thông báo Telegram

![Ảnh 07](../../infra/evidence/16-12-2026/07-heartbeat-telegram-message-format.png)

### 13.8. Kiểm thử Heartbeat Engine

![Ảnh 08](../../infra/evidence/16-12-2026/08-heartbeat-engine-integration-unit-tests.png)

### 13.9. Kiểm thử Notification và Retry

![Ảnh 09](../../infra/evidence/16-12-2026/09-heartbeat-notification-retry-unit-tests.png)

### 13.10. Kiểm thử tích hợp các module

![Ảnh 10](../../infra/evidence/16-12-2026/10-heartbeat-integration-unit-tests.png)

### 13.11. Kiểm thử bổ sung sau review

![Ảnh 11](../../infra/evidence/16-12-2026/11-heartbeat-review-regression-tests.png)

### 13.12. Kiểm thử toàn bộ sau khi sửa lỗi

![Ảnh 12](../../infra/evidence/16-12-2026/12-heartbeat-review-all-unit-tests.png)

### 13.13. Regression test nhóm test_10: 11/11 PASS

![Ảnh 13a](../../infra/evidence/16-12-2026/13a-heartbeat-review-regression-tests.png)

### 13.14. Regression test nhóm test_11: 11/11 PASS

![Ảnh 13b](../../infra/evidence/16-12-2026/13b-heartbeat-review-regression-tests.png)

### 13.15. Regression test 120: 1/1 PASS

![Ảnh 13c](../../infra/evidence/16-12-2026/13c-heartbeat-review-regression-tests.png)

### 13.16. Kiểm tra ResourceWarning: 120/120 PASS

![Ảnh 14](../../infra/evidence/16-12-2026/14-heartbeat-resource-warning-validation.png)

### 13.17. Kiểm thử toàn repository: 176/176 PASS

![Ảnh 15](../../infra/evidence/16-12-2026/15-heartbeat-full-repository-pytest.png)

Các hình ảnh trên minh chứng cho kết quả kiểm thử
logic Heartbeat trên môi trường phát triển cục bộ.
Việc kiểm thử Telegram và metrics thực tế trên VM2
sẽ được thực hiện trong giai đoạn tích hợp tiếp theo.


## 14. Giới hạn và nội dung cần tiếp tục

### 14.1. Giới hạn hiện tại

- Bản sửa mới nhất trong phạm vi SCRUM-101
  chưa được kiểm thử lại trên Ubuntu của VM2.
- Chưa xác nhận gửi Telegram, ghi metrics và
  vận hành systemd thực tế với bản sửa mới nhất.
- Chưa thực hiện đầy đủ các kịch bản HB-1 đến HB-9
  trên môi trường máy ảo.
- Chưa thực hiện soak test dài hạn.
- Trạng thái Incident và retry hiện được lưu trong
  bộ nhớ, chưa được duy trì khi tiến trình khởi động lại.
- Không đảm bảo loại bỏ tuyệt đối thông báo trùng
  nếu Telegram đã nhận tin nhưng phản hồi bị mất.
- Không thể phân biệt chính xác VM1 ngừng hoạt động
  với mất kết nối Tailscale chỉ dựa trên UNREACHABLE.
- Ngưỡng STALE cần được kiểm chứng bằng chu kỳ
  cập nhật Watchdog thực tế.
- Thời điểm gửi Reminder hiện dựa trên thời điểm
  phát sinh sự kiện, không phải thời điểm Telegram
  xác nhận gửi thành công.
- Việc xác định tính liên tục của active-until
  sử dụng thời điểm sửa đổi cuối cùng của file (mtime).
  Cơ chế này không thể tái dựng đầy đủ lịch sử
  nếu file được thay đổi nhiều lần giữa hai lần kiểm tra.
- RECOVERY tại thời điểm kết thúc lịch chỉ được
  thử gửi một lần. Nếu gửi thất bại, hệ thống
  không tiếp tục retry ngoài khung cảnh báo.
  Chính sách này cần được xác nhận khi tích hợp.
- Kết quả kiểm tra ResourceWarning hiện được
  xác nhận trên Windows với Python 3.11.9,
  chưa được xác nhận lại trên Ubuntu với Python 3.14.4.

### 14.2. Nội dung cần phối hợp

- Đồng bộ bản sửa mới nhất với thành viên phụ trách VM2.
- Duy trì interface gửi Telegram và dữ liệu metrics
  đã sử dụng trong quá trình phối hợp tích hợp.
- Xác nhận chính sách retry, RECOVERY cuối lịch
  và SCHEDULE_END.
- Kiểm thử lại các module trên Ubuntu của VM2.
- Kiểm tra ResourceWarning trên môi trường VM2.
- Xác minh file chạy chính và vòng lặp kiểm tra.
- Xác minh cấu hình systemd service.
- Xác minh Node Exporter textfile collector.
- Kiểm tra quyền truy cập file cấu hình và metrics.
- Phối hợp tích hợp Alert Rule HeartbeatStale trên VM1
  trong phạm vi nhiệm vụ SCRUM-102.
- Kiểm thử thực tế và ghi nhận minh chứng.
- Hoàn thiện hướng dẫn triển khai và rollback.

Các nội dung tích hợp trên VM1 và VM2 thuộc
phạm vi các nhiệm vụ tiếp theo của Tuần 7,
không được xem là kết quả hoàn thành của SCRUM-101.

## 15. Kết luận

Nhiệm vụ SCRUM-101 đã xây dựng được các thành phần
logic Heartbeat phục vụ phát hiện gián đoạn của
hệ thống giám sát theo định hướng đặc tả RD-2.

Mã nguồn được tổ chức thành các module độc lập,
bao gồm kiểm tra API, phân loại trạng thái, quản lý
sự cố, xử lý lịch hoạt động, ngoại lệ, điều phối
sự kiện và cơ chế retry thông báo.

Các nội dung đã được xử lý sau review PR #67 gồm:

- Bắt HTTPException và phân loại UNREACHABLE.
- Vô hiệu hóa HTTP Redirect tự động.
- Đóng tài nguyên HTTPError để hạn chế ResourceWarning.
- Xử lý tính liên tục của active-until trong ngày
  và qua các ngày khác nhau.
- Phát sinh RECOVERY một lần khi Incident khôi phục
  tại thời điểm kết thúc lịch 22:50.
- Duy trì SCHEDULE_END khi sự cố chưa khôi phục.
- Bổ sung regression test và cập nhật tài liệu.

Giao diện cung cấp dữ liệu metrics và gửi thông báo
được giữ nguyên nhằm hỗ trợ quá trình phối hợp
tích hợp Heartbeat trên VM2.

Bộ kiểm thử Heartbeat hiện gồm 120 bài Unit Test
và Integration Test, bao gồm 100 test ban đầu,
4 regression test trong lần review trước và
16 test bổ sung trong lần xử lý feedback mới.

Kết quả kiểm thử trên môi trường Windows:

- Heartbeat unittest: 120/120 PASS.
- Kiểm tra ResourceWarning: 120/120 PASS,
  không ghi nhận ResourceWarning trong log.
- Pytest toàn repository: 176/176 PASS,
  bao gồm 120 test Heartbeat và 56 test Correlator.
- Không ghi nhận lỗi hồi quy trong phạm vi
  bộ kiểm thử hiện có của repository.
- Tổng cộng 17 ảnh minh chứng kiểm thử giai đoạn ban đầu.
- Bổ sung 7 ảnh minh chứng cho RD-2 v0.7.

Kết quả hiện tại là cơ sở để tiếp tục tích hợp
Heartbeat trên môi trường máy ảo, kiểm thử Telegram,
tự giám sát bằng Prometheus và hoàn thiện tài liệu
triển khai trong các nhiệm vụ tiếp theo.

Bản sửa mới cần được kiểm thử lại trên Ubuntu
của VM2 trước khi xác nhận kết quả tích hợp thực tế.


## 16. Xác nhận

Nội dung thiết kế, mã nguồn và tài liệu có sử dụng
AI hỗ trợ. Người thực hiện chịu trách nhiệm rà soát,
kiểm thử, xác nhận kết quả và hiểu rõ nội dung
trước khi bàn giao.

## Cập nhật theo RD-2 v0.7

- Mẫu tin sử dụng `[FIRING][CRITICAL]` và `[RESOLVED][CRITICAL]` theo NFR-14.
- Xử lý `pause-until`, xung đột `pause-until` và `active-until`, cùng dấu hiệu Heartbeat khởi động lại.
- Bổ sung log thời điểm gọi Telegram và trường `date` từ phản hồi API.
- Bổ sung `getMe` khi khởi động và mỗi 10 phút.
- Bổ sung `heartbeat_telegram_up` và `heartbeat_telegram_failures_total`.
- Bộ kiểm thử Heartbeat đạt 167/167 PASS.
- Pytest toàn repository đạt 223/223 PASS.
- Các file tích hợp Telegram, Runner, Metrics Writer và Telegram Health đã được tích hợp để kiểm thử v0.7.

### Minh chứng bổ sung ngày 19/12/2026

- Ảnh 20: kiểm thử Telegram Health và tích hợp v0.7.
- Ảnh 21: toàn bộ unit test Heartbeat.
- Ảnh 22: kiểm thử pytest toàn repository.
