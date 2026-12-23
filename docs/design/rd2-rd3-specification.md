# Đặc tả RD-2 (bộ heartbeat) và RD-3 (dịch vụ tương quan cảnh báo)

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-81, SCRUM-129  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 08/12/2026  
**Ngày cập nhật:** 23/12/2026  
**Người review:** Lê Minh Đức (3C), Sương (Nhóm 2)  
**Trạng thái:** Draft – phiên bản 0.9

---

Tài liệu đặc tả hai thành phần nhóm tự viết theo QĐ-07 (`scope-server-cloud-datacenter.md`): bộ heartbeat (RD-2) và dịch vụ tương quan cảnh báo (RD-3). Nhóm 2 (bộ heartbeat) và Nhóm 3 (dịch vụ tương quan) lập trình theo tài liệu này từ Tuần 7; Nhóm 4 dùng mục 4.6 và mục 5.5 để viết test case và chạy thực nghiệm RD-4.

Nguồn: `scope-server-cloud-datacenter.md` (QĐ-04, QĐ-07, QĐ-10), `baseline.md` (mục 2.5, BL-xx), `architecture-and-alert-flow.md`, `docs/mentor/phan-hoi-mentor-tuan4.md` (RD-2 – RD-4), payload thực tế ở PR #44 (SCRUM-68).

Các tham số mới ghi mã BL-22.x và để ở trạng thái Draft. Khi chốt, chuyển sang `baseline.md` (nguồn duy nhất cho BL-xx) và tài liệu này chỉ tham chiếu mã.

## 1. Phạm vi

| Trong phạm vi                                                                                                                        | Ngoài phạm vi                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| Heartbeat chạy trên VM2, kiểm tra Prometheus và Alertmanager trên VM1, gửi Telegram trực tiếp                                        | Prometheus hoặc Alertmanager dự phòng                                                   |
| Dịch vụ tương quan nhận webhook từ Alertmanager, tìm nguyên nhân gốc theo mô hình phụ thuộc tĩnh, gửi một tin tổng hợp cho mỗi sự cố | Học máy, tự phát hiện topology, tương quan theo nội dung log                            |
| Tương quan cho AS-04, AS-05, AS-07, AS-09 (các tình huống liên quan đến topology)                                                    | Tương quan cho cảnh báo tài nguyên AS-01 – AS-03, AS-06, AS-08 (gửi thẳng như hiện tại) |
| Hai bộ cấu hình Alertmanager để so sánh C0 – C3 (RD-4)                                                                               | Kênh thông báo thứ hai ngoài Telegram (QĐ-01)                                           |

## 2. Tham số mới (Draft)

| Mã       | Tham số                                            | Ký hiệu   | Giá trị Draft               | Ghi chú                                                                                                                                                                                                                                     |
| -------- | -------------------------------------------------- | --------- | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| BL-22.1  | Chu kỳ kiểm tra của heartbeat                      | `P_HB`    | 30 s                        |                                                                                                                                                                                                                                             |
| BL-22.2  | Số lần thất bại liên tiếp trước khi báo            | `N_HB`    | 3                           | Tránh báo giả khi Tailscale chập chờn một lần                                                                                                                                                                                               |
| BL-22.3  | Thời gian chờ mỗi lần gọi API                      | –         | 5 s                         | Nhỏ hơn `P_HB`                                                                                                                                                                                                                              |
| BL-22.4  | Ngưỡng cũ của Watchdog                             | `T_STALE` | 150 s                       | Tính từ `updatedAt`. Prometheus gửi lại alert đang firing mỗi 1 phút (`resend_delay` mặc định), nên `updatedAt` cũ quá 150 s nghĩa là Prometheus đã ngừng gửi. **3A kiểm chứng** khoảng cập nhật thực tế của `updatedAt` trước khi chốt     |
| BL-22.5  | Cửa sổ gom cảnh báo của dịch vụ tương quan         | `W_CORR`  | 60 s                        | Chỉ cần chứa các cảnh báo có thể đổi kết luận nguyên nhân gốc (AS-04, AS-05, AS-07; cùng `for: 1m`). Cảnh báo đến muộn như AS-09 (`for: 2m`) được gộp vào sự cố đang mở, không cần nằm trong cửa sổ (mục 4.4). Lý do chọn giá trị ở mục 4.4 |
| BL-22.6  | `group_wait` của route tới dịch vụ tương quan      | –         | 10 s                        | Nhỏ hơn BL-03 (30 s) vì dịch vụ đã tự gom                                                                                                                                                                                                   |
| BL-22.7  | `repeat_interval` của route tới dịch vụ tương quan | –         | 5 phút                      | Để dịch vụ dựng lại trạng thái sau khi khởi động lại (mục 4.7)                                                                                                                                                                              |
| BL-22.8  | Khung giờ hoạt động của VM1                        | `H_ON`    | 15:00 – 00:00 mọi ngày      | Giờ `Asia/Ho_Chi_Minh`, gồm thứ Bảy, Chủ nhật (chốt ở họp 20/12/2026, áp dụng từ 21/12/2026, GĐ-18; trước đó 16:00 – 23:00). 00:00 là cuối ngày. Bộ heartbeat đọc từ file cấu hình, không lấy theo múi giờ hệ thống                         |
| BL-22.9  | Thời gian chờ đầu khung                            | `G_START` | 15 phút                     | Thời gian cho máy chứa VM1 bật, VM1 khởi động và Watchdog đến Alertmanager. Đo ở HB-8 rồi chốt                                                                                                                                              |
| BL-22.10 | Thời gian ngừng gửi trước cuối khung               | `G_END`   | 10 phút                     | Tránh báo khi tắt VM1 sớm vài phút so với 00:00                                                                                                                                                                                             |
| BL-22.11 | Thời gian giữ cặp đã đóng                          | `T_TOMB`  | 10 phút                     | 2 × BL-22.7. Chống mở lại sự cố khi Alertmanager gửi lại firing cũ (mục 4.4)                                                                                                                                                                |
| BL-22.12 | Số lần thử gửi lại tin của dịch vụ tương quan      | –         | 3 lần, cách 5 s, 15 s, 45 s | Không tính lần gửi đầu, tức tối đa 4 lần gửi một tin. Mỗi lần lỗi ghi nhật ký; hết 4 lần vẫn lỗi thì tăng `correlator_notification_failures_total` một lần (mục 4.4, 4.8)                                                                   |
| BL-22.13 | Thời gian giao tin Telegram tối đa                 | `T_SEND`  | 15 s                        | Từ lúc gọi Bot API đến trường `date` trong phản hồi. Dùng trong giới hạn thời gian HB-1, HB-2, HB-8 (mục 3.7). Đo ở HB-1 rồi chốt                                                                                                           |

## 3. RD-2 – Bộ heartbeat

### 3.1. Bài toán

Prometheus và Alertmanager cùng nằm trên VM1. Khi VM1, Prometheus hoặc Alertmanager ngừng thì không còn thành phần nào gửi cảnh báo. Bộ heartbeat chạy ngoài VM1 để phát hiện các trường hợp này (NFR-13).

### 3.2. Vị trí và cách chạy

- Chạy trên VM2, dạng dịch vụ `systemd`, khởi động lại tự động khi lỗi.
- Gọi `GET http://100.88.182.70:9093/api/v2/alerts?filter=alertname="Watchdog"` mỗi `P_HB`.
- Gửi Telegram bằng Bot API trực tiếp, **không qua Alertmanager**. Token đọc từ file riêng trên VM2 (quyền `600`), không đưa lên repo (NFR-10).
- Ngôn ngữ đề xuất: Python 3, chỉ dùng thư viện chuẩn hoặc `requests`.

### 3.3. Logic kiểm tra

Mỗi chu kỳ trả về một trong ba kết quả:

| Kết quả       | Điều kiện                                                                                                                         | Ý nghĩa                                                                                                                          |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `OK`          | API trả HTTP 200 trong thời gian chờ (BL-22.3), có alert `Watchdog` với `status.state = "active"`, và `now − updatedAt ≤ T_STALE` | Prometheus đang đánh giá rule và Alertmanager nhận được                                                                          |
| `UNREACHABLE` | Lỗi kết nối, quá thời gian chờ, hoặc HTTP khác 200                                                                                | VM1 ngừng, Alertmanager dừng, hoặc mất Tailscale giữa VM1 và VM2                                                                 |
| `STALE`       | API trả lời được nhưng không có `Watchdog`, hoặc `now − updatedAt > T_STALE`                                                      | Alertmanager còn chạy nhưng Prometheus không còn gửi cảnh báo (Prometheus dừng, rule lỗi, mất kết nối Prometheus → Alertmanager) |

Không dùng điều kiện "có Watchdog trong API" một mình: ảnh 13 của PR #40 cho thấy `endsAt` của Watchdog muộn hơn `updatedAt` khoảng 4 phút, nên Watchdog vẫn còn trong API khoảng 4 phút sau khi Prometheus dừng.

### 3.4. Quy tắc gửi tin

- Gửi tin sự cố khi có `N_HB` kết quả khác `OK` liên tiếp. Nội dung ghi loại lỗi (`UNREACHABLE` hoặc `STALE`) và thời điểm lần `OK` cuối cùng.
- Trong khi sự cố còn, nhắc lại mỗi 30 phút.
- Gửi tin khôi phục ở lần `OK` đầu tiên sau sự cố, kèm thời gian gián đoạn.
- Chỉ gửi tin trong khoảng gửi tin của mục 3.4a. Ngoài khoảng đó vẫn kiểm tra và ghi chỉ số, không gửi.
- Mẫu tin:

```text
[FIRING][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring
Lỗi: UNREACHABLE – không kết nối được Alertmanager trên VM1 (100.88.182.70:9093)
OK lần cuối: 08/12 16:02:10 – đã thất bại 3 lần liên tiếp
Có thể do: VM1 ngừng, Alertmanager dừng, hoặc mất Tailscale giữa VM1 và VM2
Gửi từ: heartbeat trên vm-web
```

```text
[RESOLVED][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring
Đã khôi phục lúc 08/12 16:09:40 – gián đoạn 7 phút 30 giây
```

Dòng đầu theo NFR-14 và quy ước `[TRẠNG THÁI][MỨC ĐỘ] tên – host` của mẫu tin Alertmanager (PR #70). Nếu PR #70 đổi quy ước thì sửa mẫu ở mục này và mục 4.6 theo.

Mỗi lần gửi, bộ heartbeat ghi vào nhật ký thời điểm gọi Bot API và trường `date` trong phản hồi của Telegram. Nhóm 4 lấy mốc gửi tin từ nhật ký này để đo HB-1, HB-2, HB-8.

### 3.4a. Tắt VM1 theo lịch

VM1 chỉ chạy trong khung `H_ON` (BL-22.8). Nếu không xử lý, mỗi đêm bộ heartbeat sẽ báo `UNREACHABLE` lúc tắt máy, mỗi chiều báo lại lúc bật máy. Tin giả lặp hằng ngày làm người nhận quen bỏ qua tin thật.

**Không dùng silence của Alertmanager.** Bộ heartbeat gửi thẳng Telegram, không đi qua Alertmanager, nên silence không chặn được tin của nó. Khi VM1 tắt, chính Alertmanager cũng tắt.

**Cách làm: bộ heartbeat biết khung giờ.**

- Bộ heartbeat chạy liên tục trên VM2, kể cả ngoài khung. Không dừng tay mỗi tối (bỏ quy định cũ ở mục 3.6), nên `HeartbeatStale` không báo giả khi VM1 bật lại.
- Khoảng gửi tin mỗi ngày: từ `15:00 + G_START` đến `00:00 − G_END`, tức 15:15 – 23:50 với giá trị Draft. Mốc đầu tính, mốc cuối không tính: [15:15, 23:50).
- Từ 15:00 đến 15:15 không gửi tin. Từ 15:15 đếm `N_HB` như bình thường; VM1 chưa lên lúc 15:15 là sự cố và phải báo (HB-8).
- Lần kiểm tra đầu tiên từ 23:50, nếu đang có sự cố thì gửi đúng một tin rồi xóa trạng thái sự cố:
  - Kết quả khác `OK`: tin "Ngừng theo dõi, sự cố chưa khôi phục", ghi lý do hết khoảng gửi tin theo lịch.
  - Kết quả `OK`: tin khôi phục như mục 3.4, vì sự cố đã hết thật (PR #67).
  - Tin này chỉ gửi một lần; gửi lỗi thì không thử lại. Không gửi tin khôi phục vào hôm sau.
- **Đặt lại bộ đếm.** Mỗi khi chuyển từ không gửi tin sang gửi tin, bộ đếm `N_HB` về 0 và không có sự cố mở. Gồm ba trường hợp: đầu khoảng gửi tin (15:15), `pause-until` hết hiệu lực, bộ heartbeat khởi động lại. Thất bại tích lũy lúc không gửi tin không được tính, nên không có tin ngay khi vừa vào khoảng gửi tin. Chiều ngược lại: `active-until` hết hiệu lực ngoài khung xử lý như lúc 23:50, kể cả tin khôi phục khi kết quả là `OK`. `pause-until` bắt đầu khi đang có sự cố thì luôn gửi một tin "Ngừng theo dõi", ghi lý do, rồi xóa trạng thái.
- Bộ heartbeat khởi động lại giữa một sự cố thật sẽ báo lại sự cố sau `N_HB` chu kỳ. Chấp nhận được; tin ghi "heartbeat vừa khởi động lại".
- **Cấu hình cuối khung 00:00.** `heartbeat_schedule.py` yêu cầu `start_time` nhỏ hơn `end_time` trong cùng ngày nên không nhận `end_time` là `00:00`. Khi code chưa hỗ trợ khung kết thúc lúc nửa đêm, `config.json` ghi `start_time` `15:00`, `end_time` `23:59`, `start_grace_minutes` 15, `end_grace_minutes` 9; khoảng gửi tin vẫn là 15:15 – 23:50.
- Giờ khung đọc từ file cấu hình trên VM2, ghi rõ múi giờ `Asia/Ho_Chi_Minh`. Cả 3 VM đã đồng bộ giờ bằng Chrony cùng múi giờ này (PR #39), nhưng bộ heartbeat không được phụ thuộc vào múi giờ hệ thống.

**Ngoại lệ có chủ đích:** hai file trên VM2, mỗi file chứa một mốc thời gian kết thúc. Bộ heartbeat đọc lại mỗi chu kỳ và ghi nhật ký mỗi lần ngoại lệ bắt đầu hoặc hết hạn.

| File           | Dùng khi                                                                 | Hiệu lực đến mốc ghi trong file |
| -------------- | ------------------------------------------------------------------------ | ------------------------------- |
| `pause-until`  | Tắt VM1 sớm trong khung có kế hoạch (bảo trì, máy chứa VM1 phải tắt sớm) | Không gửi tin                   |
| `active-until` | Giữ VM1 chạy ngoài khung có hẹn lịch (soak test, phiên đo kéo dài)       | Gửi tin như trong khung         |

**Hai file cùng còn hiệu lực:** `pause-until` thắng (không gửi tin) và mỗi chu kỳ ghi nhật ký cảnh báo xung đột cho đến khi một file hết hiệu lực. Lý do: `pause-until` chỉ có hiệu lực trong ngày và thường được tạo sau, cho một lần tắt VM1 có kế hoạch; ưu tiên ngược lại sẽ gửi tin giả trong lần tắt đó.

Bộ heartbeat bỏ qua file không có mốc kết thúc, `pause-until` quá 00:00 cuối ngày tạo file (với cấu hình tạm ở trên là 23:59), `active-until` quá 48 giờ kể từ lúc tạo, và ghi nhật ký lỗi: quên xóa hoặc ghi sai file không được làm tắt cảnh báo vô thời hạn. Người tạo file báo trong nhóm chat trước khi tạo.

Chỉ số thêm vào textfile (mục 3.5): `heartbeat_alerting_enabled` (1 = đang trong khoảng gửi tin hoặc `active-until`, 0 = ngoài khung hoặc `pause-until`). Grafana hiển thị để Nhóm 4 biết phiên đo có nằm trong khoảng gửi tin hay không.

### 3.5. Giám sát chính bộ heartbeat

Nếu bộ heartbeat dừng trong khi VM1 vẫn chạy thì không ai biết. Cách xử lý:

- Mỗi chu kỳ, bộ heartbeat ghi hai chỉ số vào thư mục textfile của Node Exporter trên VM2: `heartbeat_last_check_timestamp_seconds` và `heartbeat_status` (1 = OK, 0 = lỗi).
- Node Exporter trên VM2 bật `--collector.textfile.directory` (Nhóm 2).
- Thêm rule `HeartbeatStale`: `time() - heartbeat_last_check_timestamp_seconds > 90` trong 1 phút, nhãn `role="monitoring"`, gửi thẳng Telegram. Giá trị 90 s = 3 × `P_HB` (BL-22.1). PromQL không đọc được tham số tài liệu, nên khi đổi BL-22.1 phải sửa số này trong rule.
- Kiểm tra kênh gửi của chính bộ heartbeat: gọi `getMe` của Bot API (không gửi tin) **khi khởi động** và sau đó mỗi 10 phút, ghi `heartbeat_telegram_up` (1 = token hợp lệ, gọi được; 0 = lỗi). Mỗi lần **gửi tin** (`sendMessage`) lỗi tăng `heartbeat_telegram_failures_total` một lần; gửi thành công hoặc `getMe` lỗi không làm chỉ số này tăng. Token nạp qua `EnvironmentFile` của dịch vụ systemd, nên đổi token phải khởi động lại dịch vụ. Lý do: bộ heartbeat chỉ gửi tin khi có sự cố, nên token sai sẽ không lộ ra cho đến đúng lúc cần báo. Hai chỉ số hiển thị trên Grafana, không có rule cảnh báo (AS-10 chỉ áp dụng cho receiver của Alertmanager).
- `heartbeat_status` không dùng để cảnh báo. Khi VM1 có sự cố, bộ heartbeat đã tự gửi Telegram (mục 3.4); cảnh báo thêm qua Alertmanager sẽ trùng, và cũng không gửi được nếu chính Alertmanager đang lỗi. Chỉ số này để hiển thị trên Grafana và đối chiếu thời điểm khi Nhóm 4 đo HB-1 – HB-3.

### 3.6. Giới hạn

- Nếu VM2 cũng ngừng hoặc mất Tailscale cùng lúc với VM1 thì không phát hiện được (`scope-server-cloud-datacenter.md` mục 1).
- `UNREACHABLE` không phân biệt được VM1 ngừng với mất Tailscale giữa VM1 và VM2. Tin nhắn ghi cả hai khả năng.
- Khi Telegram lỗi, bộ heartbeat cũng không gửi được tin. Lỗi của receiver Alertmanager hiện qua AS-10; lỗi của chính bộ heartbeat (token sai, Bot API không gọi được) hiện qua `heartbeat_telegram_up`, `heartbeat_telegram_failures_total` trên dashboard (mục 3.5), không có cảnh báo.
- VM1 chỉ chạy trong khung `H_ON` (mục 3.4a). Sự cố xảy ra ngoài khoảng 15:15 – 23:50 không được báo, kể cả khi VM1 đang chạy mà không có `active-until`.
- Hai file ngoại lệ là thao tác tay. Ghi sai mốc thời gian sẽ làm mất cảnh báo trong khoảng đó; nhật ký và chỉ số `heartbeat_alerting_enabled` là cách duy nhất để phát hiện.
- Máy chứa VM2 tắt thì không còn heartbeat. `HeartbeatStale` (mục 3.5) chỉ báo được khi VM1 còn chạy.
- `HeartbeatStale` chỉ phát hiện bộ heartbeat ngừng cập nhật trong khi Node Exporter trên VM2 vẫn được scrape. Khi VM2 ngừng hoặc Node Exporter ngừng, chỉ số biến mất khỏi kết quả truy vấn nên rule không trả về gì. Hai trường hợp này do AS-04 `vm-web` (VM2 không phản hồi) và AS-09 `vm-web` (Node Exporter ngừng) phát hiện; không thêm rule `absent()`.

### 3.7. Kịch bản thử

| Mã    | Cách tạo                                                                                                                                                                              | Kết quả mong đợi                                                                                                                                                                                                                                                                    |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| HB-1  | Tắt VM1                                                                                                                                                                               | `UNREACHABLE` sau `N_HB` chu kỳ; tin sự cố trong khoảng `N_HB × P_HB` + thời gian giao tin; tin khôi phục khi VM1 bật lại                                                                                                                                                           |
| HB-2  | Dừng Prometheus, Alertmanager vẫn chạy                                                                                                                                                | `STALE` khi `updatedAt` cũ quá `T_STALE`; tin sự cố trong khoảng `T_STALE + N_HB × P_HB`                                                                                                                                                                                            |
| HB-3  | Dừng Alertmanager, Prometheus vẫn chạy                                                                                                                                                | `UNREACHABLE`; Prometheus vẫn ghi `up{job="alertmanager"} = 0` nhưng không gửi được tin                                                                                                                                                                                             |
| HB-4  | Làm hỏng receiver Telegram trong `alertmanager.yml` (token sai)                                                                                                                       | Heartbeat báo `OK` (đúng, vì Prometheus và Alertmanager vẫn chạy); AS-10 hiện trên dashboard. Kịch bản này chứng minh giới hạn ở mục 3.6                                                                                                                                            |
| HB-5  | Dừng bộ heartbeat trên VM2                                                                                                                                                            | `HeartbeatStale` firing, tin gửi thẳng Telegram từ VM1                                                                                                                                                                                                                              |
| HB-6  | Không tạo sự cố, theo dõi ít nhất 4 khung liên tiếp (tổng ≥ 24 giờ trong khung)                                                                                                       | Không có tin sự cố nào, kể cả lúc tắt và bật VM1 theo lịch (kiểm tra báo giả)                                                                                                                                                                                                       |
| HB-7  | Tắt VM1 sau 23:50 theo lịch                                                                                                                                                           | Không có tin. Nếu đang có sự cố lúc 23:50: đúng 1 tin, "Ngừng theo dõi" khi lần kiểm tra đó khác `OK`, tin khôi phục khi là `OK` (mục 3.4a)                                                                                                                                         |
| HB-8  | Đầu khung, để VM1 tắt đến 15:20                                                                                                                                                       | Tin `UNREACHABLE` trong khoảng 15:15 + `N_HB × P_HB` + BL-22.3 + thời gian giao tin                                                                                                                                                                                                 |
| HB-9  | Tạo `pause-until` 30 phút rồi tắt VM1 trong khung                                                                                                                                     | Không có tin khi file còn hiệu lực; hết hiệu lực mà VM1 chưa bật thì báo `UNREACHABLE` sau `N_HB` chu kỳ tính từ lúc hết hiệu lực                                                                                                                                                   |
| HB-10 | Trước 23:50, tạo `active-until` đến 00:30 hôm sau; giữ VM1 chạy sau 00:00, tắt VM1 lúc 00:10                                                                                          | Tin `UNREACHABLE` như HB-1. Lúc `active-until` hết hiệu lực (00:30), sự cố còn mở thì gửi một tin "Ngừng theo dõi" (mục 3.4a), xóa trạng thái sự cố, sau đó không gửi tin nữa                                                                                                       |
| HB-11 | Tạo cả `pause-until` và `active-until` còn hiệu lực, tắt VM1 trong khung                                                                                                              | Không có tin (`pause-until` thắng); nhật ký ghi xung đột                                                                                                                                                                                                                            |
| HB-12 | Sửa token Telegram trong `EnvironmentFile` của bộ heartbeat thành token sai, `systemctl restart`; `t0` là lúc restart. Khi token còn sai, tạo sự cố như HB-1. Trả token đúng, restart | `heartbeat_telegram_up` = 0 trên Prometheus trong 1 phút từ `t0` (gọi `getMe` khi khởi động + một lần scrape). Không tạo sự cố: `heartbeat_telegram_failures_total` không đổi. Có sự cố: chỉ số tăng theo số lần gửi lỗi. Trả token đúng: `heartbeat_telegram_up` về 1 trong 1 phút |

HB-1 – HB-5, HB-11, HB-12 chạy trong khoảng gửi tin. Ghi lại thời gian phát hiện của HB-1 – HB-3 để chốt BL-22.1, BL-22.2, BL-22.4; ghi thời điểm bật máy chứa VM1 đến lần `OK` đầu tiên trong HB-6 để chốt BL-22.9.

**Giới hạn thời gian để đo nghiệm thu.** `t0` là lúc tạo sự cố (ghi giờ UTC); mốc gửi tin là trường `date` trong phản hồi Telegram (mục 3.4). Bộ heartbeat kiểm tra theo lịch cố định mỗi `P_HB`, không chờ lần trước xong; mỗi lần kiểm tra tối đa BL-22.3. Khoảng `P_HB` tính từ lúc bắt đầu chu kỳ, không cộng thời gian xử lý; nếu cộng thì HB-1, HB-3, HB-8 có thể vượt giới hạn dưới đây.

| Mã   | Giới hạn trên của (mốc gửi tin − mốc bắt đầu)      | Giá trị Draft |
| ---- | -------------------------------------------------- | ------------- |
| HB-1 | `N_HB × P_HB` + BL-22.3 + `T_SEND`, tính từ `t0`   | 110 s         |
| HB-2 | `T_STALE` + `N_HB × P_HB` + `T_SEND`, tính từ `t0` | 255 s         |
| HB-3 | Như HB-1                                           | 110 s         |
| HB-8 | `N_HB × P_HB` + BL-22.3 + `T_SEND`, tính từ 15:15  | 15:16:50      |

HB-2 không cộng BL-22.3 vì API vẫn trả lời ngay. Khi chốt BL-22.x thì tính lại cột Giá trị.

**Đo tại biên của khoảng gửi tin (AC30).** `heartbeat_alerting_enabled` trên Prometheus đổi chậm hơn 15:15 và 23:50, vì phải chờ một chu kỳ kiểm tra (tối đa `P_HB`) và một lần scrape (BL-01). Khi kiểm giá trị 0 và 1, lấy mẫu cách biên ít nhất 1 phút.

## 4. RD-3 – Dịch vụ tương quan cảnh báo

### 4.1. Bài toán

Khi một máy hoặc một rack gặp sự cố, Alertmanager gửi nhiều tin rời: Host Down, Web Down, Database Unreachable, Scrape Failure. Inhibition (FR-24) chỉ chặn bớt tin phụ, không nói nguyên nhân gốc và không nói dịch vụ nào bị ảnh hưởng gián tiếp, ví dụ Database lỗi thì Web bị ảnh hưởng dù vẫn trả HTTP 200.

### 4.2. Vị trí và giao diện

- Chạy trên VM1, dạng dịch vụ `systemd`, chỉ lắng nghe `127.0.0.1:5001`.
- Mã nguồn và cấu hình trong repo: `monitoring/correlator/` (mã), `monitoring/correlator/topology.yml` (mô hình phụ thuộc).

| Endpoint        | Mục đích                                                                                                  |
| --------------- | --------------------------------------------------------------------------------------------------------- |
| `POST /webhook` | Nhận payload Alertmanager webhook phiên bản 4 (mẫu ở PR #44, file `09-as09-prometheus-alert-firing.json`) |
| `GET /health`   | Trả 200 khi dịch vụ chạy                                                                                  |
| `GET /metrics`  | Chỉ số cho Prometheus (mục 4.8)                                                                           |

Trường dùng từ payload: `alerts[].labels` (`alertname`, `host`, `scenario`, `severity`, `site`, `rack`), `alerts[].status`, `alerts[].startsAt`, `alerts[].endsAt`, `alerts[].fingerprint`. Mỗi POST chỉ chứa một nhóm theo `group_by` (PR #44 mục 6.3), nên dịch vụ phải tự gom nhiều POST. Không dùng `groupKey` để nhận diện sự cố.

### 4.3. Mô hình phụ thuộc

`topology.yml`, giá trị theo `baseline.md` mục 2.5:

```yaml
site: site-01
racks:
  rack-01: [vm-monitoring]
  rack-02: [vm-web, vm-db]
services:
  web:
    host: vm-web
    depends_on: [db]
  db:
    host: vm-db
# Tình huống nào ứng với tầng nào
scenario_layer:
  AS-04: host # Host Down
  AS-09: exporter # Scrape Target Failure
  AS-05: service:web # Web Service Down
  AS-07: service:db # Database Unreachable
```

Thêm máy hoặc dịch vụ chỉ cần sửa file này, không sửa mã.

### 4.4. Gom cảnh báo thành sự cố

**Khử trùng**

- Khử trùng theo cặp (`fingerprint`, `startsAt`). Dịch vụ lưu trạng thái gần nhất của mỗi cặp: nhận `firing` khi trạng thái đã lưu là `firing` thì bỏ qua (Alertmanager gửi lại theo `repeat_interval`); nhận `resolved` thì cập nhật trạng thái.
- Dùng thêm `startsAt` vì `fingerprint` chỉ phụ thuộc label, giống nhau giữa các lần firing. Một lần firing mới của cùng Alert có `startsAt` mới, nên là cặp mới.
- Khi sự cố đóng, các cặp của sự cố được giữ thêm `T_TOMB` (BL-22.11) ở trạng thái "đã đóng". Nhận `firing` trùng một cặp đã đóng thì bỏ qua, không mở sự cố mới (Alertmanager có thể gửi lại firing cũ sau khi đã gửi resolved). Hết `T_TOMB` thì xóa. Khi dịch vụ khởi động lại, danh sách này mất; chấp nhận được vì trường hợp này hiếm.

**Gộp trong cửa sổ**

- Cảnh báo `firing` không thuộc sự cố nào đang mở sẽ mở **sự cố mới** và bắt đầu cửa sổ `W_CORR`.
- Trong cửa sổ, cảnh báo **liên quan** đến sự cố thì gộp vào sự cố đó. Liên quan nghĩa là: cùng máy, cùng rack, hoặc là dịch vụ phụ thuộc theo `topology.yml`. Ví dụ AS-09 `vm-web`, AS-07 `vm-db`, AS-05 `vm-web` đến trong cùng 60 s: cả ba cùng `rack-02`, vào chung một sự cố, hết cửa sổ áp R3, gửi một tin.
- Cảnh báo liên quan đến nhiều sự cố cùng lúc: nếu các sự cố đều còn trong cửa sổ thì **gộp các sự cố đó** vào sự cố mở sớm nhất; nếu có sự cố đã chốt nguyên nhân gốc thì gắn vào sự cố đã chốt mở sớm nhất, áp quy tắc ở đoạn sau.
- Hết cửa sổ, áp dụng quy tắc ở mục 4.5, **chốt nguyên nhân gốc** rồi gửi **một** tin.
- Sự cố lưu nhãn của mọi cảnh báo đã từng `firing` trong nó, kể cả cảnh báo đã `resolved`. Quy tắc ở mục 4.5 xét trên tập này, không chỉ trên cảnh báo đang `firing`. Nhờ vậy sự cố khôi phục trước khi hết cửa sổ (CR-7) vẫn xác định được nguyên nhân gốc.

**Gộp sau cửa sổ**

- Mốc chuyển sang quy tắc sau cửa sổ là lúc **hết `W_CORR` và đã chốt nguyên nhân gốc**, không phụ thuộc tin đã gửi thành công hay còn đang thử lại (BL-22.12). Kết quả gửi Telegram không được làm đổi kết quả tương quan.
- Sau mốc đó, chỉ gộp cảnh báo **được giải thích bởi nguyên nhân gốc đã chốt**, không gửi tin mới: cảnh báo trên chính máy hoặc rack là nguyên nhân gốc; cảnh báo của dịch vụ phụ thuộc vào dịch vụ là nguyên nhân gốc; AS-09 trên máy đã nằm trong phạm vi ảnh hưởng. Ví dụ AS-09 (`for: 2m`) đến sau AS-04 (`for: 1m`) khoảng 1 phút.
- Cảnh báo có thể là một nguyên nhân gốc khác thì **mở sự cố mới**, dù cùng rack. Ví dụ: đã báo R4 (Nginx lỗi), 10 phút sau MySQL lỗi (AS-07) thì mở sự cố mới và gửi tin R3; không gộp vào sự cố Nginx, vì gộp sẽ làm lỗi Database không được báo.

**Đóng sự cố và tin khôi phục**

- Sự cố **đóng** khi mọi cảnh báo của nó đã `resolved`. Khi đó gửi **một** tin khôi phục.
- Nếu đến hết cửa sổ mà sự cố đã đóng (mọi cảnh báo đã `resolved` trước khi gửi tin sự cố), gửi **một** tin gộp "đã xảy ra và tự khôi phục" (mẫu ở mục 4.6), không im lặng. Cảnh báo đã qua `for` nên đây là sự cố thật; nếu im lặng, C3 báo ít hơn C2 và RD-4 sẽ ghi nhận sai.
- Gửi tin lỗi: thử lại theo BL-22.12 (lần đầu cộng tối đa 3 lần thử lại). Mỗi lần lỗi ghi nhật ký. Hết mọi lần thử vẫn lỗi thì tăng `correlator_notification_failures_total` một lần: chỉ số đếm số **tin** bị mất, không đếm số lần thử.
- Sự cố đóng khi tin sự cố còn đang chờ thử lại (chưa gửi được): **hủy** các lần thử lại còn lại của tin sự cố, chỉ gửi tin "đã xảy ra và tự khôi phục" (kèm nguyên nhân, ảnh hưởng, thời gian gián đoạn). Không được để tin sự cố đến sau tin này. Không gửi tin khôi phục trơn cho sự cố chưa từng được báo. Kiểm tra ở CR-10.

Lý do `W_CORR` = 60 s (BL-22.5): cửa sổ chỉ cần chứa các cảnh báo quyết định nguyên nhân gốc. AS-04 của hai máy cùng rack (R1), hoặc AS-05 với AS-07 (Web phụ thuộc DB) đều có `for: 1m`, nên đến Alertmanager cách nhau tối đa khoảng một chu kỳ scrape cộng một chu kỳ đánh giá (15 s + 15 s). AS-09 (`for: 2m`) đến sau khoảng 60 – 90 s, có thể nằm ngoài cửa sổ, nhưng chỉ là triệu chứng: nó được gộp vào sự cố đang mở theo quy tắc trên. Với cùng máy, AS-09 còn bị inhibition IH-1 chặn từ Alertmanager (`alert-scenarios.md` mục 8). Tăng `W_CORR` lên 90 – 120 s không đổi kết luận nguyên nhân gốc nhưng làm tin chậm thêm, trái mục tiêu của AC29. RD-4 đo khoảng cách thực tế giữa các cảnh báo; nếu AS-04 của hai máy cùng rack cách nhau hơn 45 s thì tăng `W_CORR`.

### 4.5. Quy tắc xác định nguyên nhân gốc

Áp dụng theo thứ tự, quy tắc đầu tiên khớp thì dừng:

| Quy tắc       | Điều kiện trong sự cố                          | Nguyên nhân gốc                                                 | Ảnh hưởng                                                                        |
| ------------- | ---------------------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| R1 – Rack     | Mọi máy của một rack có ≥ 2 máy đều có AS-04   | Rack đó (ghi kèm "hoặc mất kết nối mạng tới rack", xem mục 4.9) | Mọi máy và dịch vụ trên rack, cộng dịch vụ phụ thuộc ở rack khác                 |
| R2 – Máy      | Có AS-04 trên một máy                          | Máy đó                                                          | Dịch vụ trên máy, cộng dịch vụ phụ thuộc. AS-05, AS-07, AS-09 cùng máy là hệ quả |
| R3 – Dịch vụ  | AS-07 firing, máy chạy Database không có AS-04 | Database                                                        | Web (phụ thuộc Database). Nếu có cả AS-05 thì AS-05 là hệ quả                    |
| R4 – Dịch vụ  | AS-05 firing, không khớp R1 – R3               | Web                                                             | Không có                                                                         |
| R5 – Exporter | Chỉ có AS-09, máy không có AS-04               | Exporter trên máy đó                                            | Không có (máy vẫn chạy, chỉ mất số liệu)                                         |

Cảnh báo có `scenario` không nằm trong `scenario_layer` hoặc thiếu nhãn `host` thì chuyển tiếp nguyên dạng, không tương quan.

AS-07 có hai rule (`alert-scenarios.md` mục 9.3): `MySQLUnavailable` (critical, cổng 3306 không kết nối được) và `MySQLExporterCannotConnect` (warning, cổng mở nhưng `mysqld_exporter` không đăng nhập được, Database vẫn chạy). Chỉ `MySQLUnavailable` là Database lỗi. Route C3 (mục 4.9) không đưa `MySQLExporterCannotConnect` vào dịch vụ; nếu vẫn nhận được (cấu hình route sai), dịch vụ chuyển tiếp nguyên dạng (vẫn gửi Telegram như cảnh báo thường, không bỏ), không mở sự cố, không áp dụng R3. Quy tắc "AS-07 là `service:db` chỉ khi `alertname="MySQLUnavailable"`" đặt ở phần xác định nguyên nhân gốc (resolver), để mọi nơi gọi đều tuân theo, kể cả khi dựng lại sự cố sau khởi động lại (mục 4.7); webhook lọc thêm là lớp chặn thứ hai. Nếu không loại, R3 sẽ báo "Nguyên nhân gốc: Database, ảnh hưởng Web" khi chỉ exporter lỗi.

### 4.6. Mẫu tin tổng hợp

Dòng đầu theo NFR-14 và quy ước `[TRẠNG THÁI][MỨC ĐỘ] tên – host` của PR #70; sự cố theo rack ghi rack thay cho host. Nội dung tối thiểu theo FR-22.

```text
[FIRING][CRITICAL] Sự cố rack-02 – site-01
Nguyên nhân gốc: rack-02 – cả vm-web và vm-db không phản hồi (AS-04), hoặc mất kết nối mạng tới rack-02
Ảnh hưởng: vm-web (Web), vm-db (Database)
Đã gộp 3 cảnh báo: HostDown vm-web, HostDown vm-db, ScrapeTargetFailure vm-db
Bắt đầu: 08/12 16:02:10
Dashboard: http://100.88.182.70:3000/...
```

```text
[RESOLVED][CRITICAL] Sự cố rack-02 – site-01 đã khôi phục
Thời gian gián đoạn: 6 phút 20 giây
```

Sự cố đã khôi phục trước khi gửi tin sự cố (mục 4.4):

```text
[RESOLVED][CRITICAL] Sự cố Database – vm-db đã xảy ra và tự khôi phục
Nguyên nhân gốc: Database trên vm-db không nhận kết nối (AS-07)
Ảnh hưởng: Web (phụ thuộc Database)
Bắt đầu: 08/12 16:02:10 – Khôi phục: 08/12 16:03:40 (gián đoạn 1 phút 30 giây)
```

### 4.7. Trạng thái và khởi động lại

- Trạng thái sự cố giữ trong bộ nhớ, không cần cơ sở dữ liệu.
- Khi dịch vụ khởi động lại, trạng thái mất. Route tới dịch vụ đặt `repeat_interval` = BL-22.7 để Alertmanager gửi lại các cảnh báo còn firing; dịch vụ dựng lại sự cố từ đó. Tin của sự cố dựng lại ghi rõ "dựng lại sau khi dịch vụ khởi động lại", không gửi như sự cố mới.

### 4.8. Chỉ số và nhật ký

Chỉ số tại `/metrics` (Prometheus scrape job `correlator`, nhãn `role="monitoring"`):

| Chỉ số                                   | Kiểu    | Ý nghĩa                                                                    |
| ---------------------------------------- | ------- | -------------------------------------------------------------------------- |
| `correlator_alerts_received_total`       | counter | Số cảnh báo nhận được (theo `status`)                                      |
| `correlator_incidents_total`             | counter | Số sự cố đã mở (theo quy tắc R1 – R5)                                      |
| `correlator_notifications_sent_total`    | counter | Số tin đã gửi Telegram                                                     |
| `correlator_notification_failures_total` | counter | Số tin bị mất sau mọi lần thử (BL-22.12); từng lần thử lỗi chỉ ghi nhật ký |
| `correlator_open_incidents`              | gauge   | Số sự cố đang mở                                                           |

Mỗi sự cố ghi một dòng JSON vào file nhật ký: thời điểm mở, quy tắc khớp, nguyên nhân gốc, danh sách cảnh báo (`fingerprint`, `scenario`, `startsAt`), thời điểm gửi tin, số tin đã gửi. Nhóm 4 dùng file này để tính số liệu RD-4.

Rule `CorrelatorDown`: `up{job="correlator"} == 0` trong 1 phút, `severity="critical"`, `role="monitoring"`, gửi thẳng Telegram.

### 4.9. Định tuyến trong Alertmanager

Sửa vấn đề đã biết số 1 của `architecture-and-alert-flow.md` (gửi trùng): mỗi cảnh báo chỉ đi **một** đường.

| Cấu hình | File                                          | Định tuyến                                    |
| -------- | --------------------------------------------- | --------------------------------------------- |
| C0 – C2  | `monitoring/alertmanager/alertmanager.yml`    | Như hiện tại: mọi cảnh báo gửi thẳng Telegram |
| C3       | `monitoring/alertmanager/alertmanager-c3.yml` | Bảng dưới                                     |

Route của C3, theo thứ tự khớp:

| Thứ tự | Điều kiện                                                                             | Receiver                                               | Lý do                                                                                                                |
| ------ | ------------------------------------------------------------------------------------- | ------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| 1      | `alertname="Watchdog"`                                                                | `null-receiver`                                        | Như hiện tại                                                                                                         |
| 2      | `role="monitoring"` hoặc `scenario="AS-10"`                                           | `telegram-group`                                       | Cảnh báo về chính hệ thống giám sát (gồm `CorrelatorDown`, `HeartbeatStale`) không được phụ thuộc dịch vụ tương quan |
| 3      | `scenario=~"AS-04\|AS-05\|AS-07\|AS-09"` và `alertname!="MySQLExporterCannotConnect"` | `correlator` (webhook `http://127.0.0.1:5001/webhook`) | Phần tương quan; `group_wait` BL-22.6, `repeat_interval` BL-22.7                                                     |
| 4      | Còn lại (AS-01 – AS-03, AS-06, AS-08, `MySQLExporterCannotConnect`)                   | `telegram-group`                                       | Không tương quan, gửi như hiện tại                                                                                   |

Inhibition giữ như C2 (FR-24) sau khi chuẩn hóa ở SCRUM-90 (`alert-scenarios.md` mục 8.1): IH-1 có matcher `role!="monitoring"`; IH-2 có `scenario=~"AS-.+"` ở cả source và target. Nhờ vậy cảnh báo tự giám sát (`Watchdog`, `CorrelatorDown`, `HeartbeatStale`, không gắn `scenario`) không bị chặn nhầm. `alertmanager-c3.yml` phải chép nguyên phần `inhibit_rules` của C2, không viết lại. Khi AS-04 firing, AS-05, AS-07, AS-09 cùng máy bị chặn trước khi tới dịch vụ, nên ở kịch bản Host Down dịch vụ chỉ nhận AS-04. Quy tắc R1, R2 vẫn đúng vì chỉ cần AS-04.

**Đường dự phòng và đánh đổi:** khi dịch vụ tương quan dừng, các cảnh báo ở route 3 không đến Telegram. Người vận hành biết qua `CorrelatorDown` (route 2) và xem chi tiết trên Alertmanager UI. Alertmanager không có cơ chế "gửi thẳng khi webhook lỗi" mà không gây gửi trùng lúc bình thường, nên nhóm chấp nhận đánh đổi này và ghi trong báo cáo.

### 4.10. Giới hạn

- R1 không phân biệt được rack hỏng với mất Tailscale giữa VM1 và rack đó, vì nhìn từ VM1 hai trường hợp giống nhau. Tin nhắn ghi cả hai khả năng. (Sửa vấn đề đã biết số 2 của `architecture-and-alert-flow.md`.)
- Topology chỉ có 1 site, 2 rack, 3 máy (P-27). Báo cáo chỉ kết luận cơ chế chạy đúng, không kết luận hiệu quả ở quy mô lớn.
- Cửa sổ `W_CORR` làm chậm tin của route 3 tối đa `W_CORR`. Đo trong RD-4.

### 4.11. Kịch bản mẫu

Thời gian tính từ lúc tạo sự cố (`t0`). Cấu hình C3. Mọi kịch bản chạy trong khung `H_ON` (BL-22.8); dịch vụ tương quan chạy trên VM1 nên ngoài khung không có gì để kiểm. CR-10 là unit test của 3A, không chạy trên hệ thống thật vì khó tạo đúng thời điểm Telegram lỗi.

| Mã    | Cách tạo                                                                                                                                                                                                              | Cảnh báo dịch vụ nhận được                                                                                                           | Quy tắc                | Tin mong đợi                                                                                                                                                                                                |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| CR-1  | Tắt VM3                                                                                                                                                                                                               | AS-04 `vm-db` (khoảng t0 + 1 phút). AS-07, AS-09 bị inhibition chặn                                                                  | R2                     | 1 tin: nguyên nhân gốc `vm-db`; ảnh hưởng Database, Web (phụ thuộc). 1 tin khôi phục                                                                                                                        |
| CR-2  | Dừng MySQL, VM3 vẫn chạy                                                                                                                                                                                              | AS-07 `vm-db`                                                                                                                        | R3                     | 1 tin: nguyên nhân gốc Database; ảnh hưởng Web (ghi rõ "Web vẫn trả HTTP 200 nhưng phụ thuộc Database")                                                                                                     |
| CR-3  | Tắt cùng lúc VM2 và VM3                                                                                                                                                                                               | AS-04 `vm-web`, AS-04 `vm-db` trong cùng cửa sổ                                                                                      | R1                     | 1 tin: nguyên nhân gốc `rack-02` hoặc mất mạng tới `rack-02`; ảnh hưởng 2 máy, 2 dịch vụ                                                                                                                    |
| CR-4  | Dừng Node Exporter trên VM2                                                                                                                                                                                           | AS-09 `vm-web` (khoảng t0 + 2 phút)                                                                                                  | R5                     | 1 tin: exporter trên `vm-web` lỗi; không có dịch vụ bị ảnh hưởng                                                                                                                                            |
| CR-5  | Dừng dịch vụ tương quan                                                                                                                                                                                               | –                                                                                                                                    | –                      | `CorrelatorDown` gửi thẳng Telegram sau khoảng 1 phút 45 giây (`for` 1 phút + scrape + `group_wait` 30 s)                                                                                                   |
| CR-6  | Dừng Nginx; sau khi có tin R4, chờ 5 phút rồi dừng MySQL                                                                                                                                                              | AS-05 `vm-web`, sau đó AS-07 `vm-db`                                                                                                 | R4, rồi R3             | 2 sự cố, 2 tin: tin R4 (Web); tin R3 (Database, ảnh hưởng Web) cho sự cố mới. Không được gộp AS-07 vào sự cố R4                                                                                             |
| CR-7  | Gửi thẳng vào webhook của dịch vụ (không qua Alertmanager) một firing `MySQLUnavailable` `vm-db`, 30 s sau gửi resolved của cùng cảnh báo                                                                             | AS-07 `vm-db` firing rồi resolved trước khi hết cửa sổ. Qua Alertmanager khó tạo đúng thời điểm vì resolved còn chờ `group_interval` | R3                     | 1 tin "đã xảy ra và tự khôi phục" (mục 4.6), không có tin sự cố riêng, không im lặng                                                                                                                        |
| CR-8  | Đổi mật khẩu của `mysqld_exporter` cho sai (MySQL vẫn chạy)                                                                                                                                                           | Không nhận gì. `MySQLExporterCannotConnect` đi route 4, `correlator_alerts_received_total` không tăng                                | –                      | 1 tin `MySQLExporterCannotConnect` thẳng từ Alertmanager (warning), không có tin của dịch vụ                                                                                                                |
| CR-9  | Gửi thẳng vào webhook một firing `MySQLExporterCannotConnect` `vm-db`                                                                                                                                                 | `MySQLExporterCannotConnect` (lớp chặn thứ hai, mục 4.5)                                                                             | –                      | Chuyển tiếp nguyên dạng tới Telegram; không mở sự cố, `correlator_incidents_total` không tăng, không áp R3                                                                                                  |
| CR-10 | Unit test, 2 ca. (a) Telegram giả lỗi 2 lần đầu; resolved đến trong lúc tin sự cố chờ thử lại. (b) AS-05 `vm-web` lúc t = 0 s, hết cửa sổ chốt R4, gửi lỗi; AS-07 `vm-db` đến lúc t = 70 s khi tin R4 còn chờ thử lại | (a) Firing rồi resolved của AS-07 `vm-db`. (b) AS-05 `vm-web`, sau đó AS-07 `vm-db`                                                  | (a) R3. (b) R4, rồi R3 | (a) Chỉ 1 tin "đã xảy ra và tự khôi phục"; không có tin sự cố gửi sau đó; `correlator_notification_failures_total` không tăng. (b) AS-07 mở sự cố mới, có tin R3 riêng; tin R4 khi gửi được vẫn chỉ nói Web |

## 5. Yêu cầu mới (đề xuất)

Đánh số tiếp từ FR-28 trong `requirements-fr-nfr.md`. AC đánh số tiếp từ AC24 (AC23, AC24 đã đề xuất cho bản 0.4). FR-29 – FR-36 đã chép sang `requirements-fr-nfr.md` ngày 15/12/2026 (trạng thái Đề xuất); AC chép sang `acceptance_criteria.md` ở bản 0.4. Từ khi chép, `requirements-fr-nfr.md` là bản gốc của FR; sửa FR ở đó trước rồi mới sửa bảng dưới.

### 5.1. Yêu cầu chức năng

| Mã    | Nội dung                                                                                                                                                                                                                                                      | Ưu tiên | Nguồn               |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- | ------------------- |
| FR-29 | Bộ heartbeat chạy ngoài VM1, kiểm tra Watchdog qua API Alertmanager theo logic mục 3.3, gửi Telegram trực tiếp sau `N_HB` lần thất bại liên tiếp và gửi tin khôi phục; chỉ gửi tin trong khoảng gửi tin của khung `H_ON` và theo hai file ngoại lệ (mục 3.4a) | Must    | RD-2, NFR-13, GĐ-18 |
| FR-30 | Bộ heartbeat ghi trạng thái và tình trạng kênh Telegram của chính nó qua textfile của Node Exporter (mục 3.5); có rule `HeartbeatStale` gửi thẳng Telegram                                                                                                    | Should  | RD-2                |
| FR-31 | Dịch vụ tương quan nhận webhook Alertmanager, khử trùng theo `fingerprint`, gom cảnh báo thành sự cố theo mục 4.4                                                                                                                                             | Must    | RD-3                |
| FR-32 | Dịch vụ tương quan xác định nguyên nhân gốc và phạm vi ảnh hưởng theo `topology.yml` và quy tắc R1 – R5                                                                                                                                                       | Must    | RD-3, QĐ-07         |
| FR-33 | Mỗi sự cố gửi đúng một tin tổng hợp và một tin khôi phục theo mẫu mục 4.6; sự cố khôi phục trước khi gửi được tin sự cố thì gửi đúng một tin gộp "đã xảy ra và tự khôi phục"                                                                                  | Must    | RD-3, FR-22         |
| FR-34 | Dịch vụ tương quan có `/health`, `/metrics`; Prometheus scrape được; có rule `CorrelatorDown` gửi thẳng Telegram                                                                                                                                              | Must    | RD-3                |
| FR-35 | Dịch vụ tương quan ghi nhật ký sự cố dạng JSON theo mục 4.8                                                                                                                                                                                                   | Should  | RD-4                |
| FR-36 | Có hai bộ cấu hình Alertmanager (C0 – C2 và C3) trong Git, cả hai qua `amtool check-config`                                                                                                                                                                   | Must    | RD-4, FR-26         |

### 5.2. Tiêu chí nghiệm thu

| Mã   | Yêu cầu       | Tiêu chí                                                                                                                                                                                                                                                                                                                                                                                                | Mức      |
| ---- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| AC25 | FR-29         | HB-1 và HB-2 chạy 10 lần mỗi kịch bản: 10/10 lần có tin sự cố gửi từ VM2 (không qua Alertmanager) trong giới hạn thời gian ở mục 3.7; 10/10 lần có tin khôi phục                                                                                                                                                                                                                                        | Bắt buộc |
| AC26 | FR-29         | HB-6, HB-7: ít nhất 4 khung liên tiếp (tổng ≥ 24 giờ trong khung) không có tin sự cố nào, kể cả lúc tắt và bật VM1 theo lịch                                                                                                                                                                                                                                                                            | Bắt buộc |
| AC27 | FR-31 – FR-33 | CR-1 – CR-4 chạy 10 lần mỗi kịch bản: mỗi lần đúng 1 tin sự cố và 1 tin khôi phục, nguyên nhân gốc đúng như bảng 4.11. CR-6: 2 tin cho 2 sự cố. CR-7: đúng 1 tin "đã xảy ra và tự khôi phục". CR-8, CR-9: đúng như bảng 4.11, mỗi kịch bản 1 lần. CR-10 (unit test) đạt                                                                                                                                 | Bắt buộc |
| AC28 | FR-34         | CR-5: `CorrelatorDown` đến Telegram trong vòng 2 phút                                                                                                                                                                                                                                                                                                                                                   | Bắt buộc |
| AC29 | RD-4          | Notification Time của C3 không vượt Notification Time của C2 quá `W_CORR` + 15 s, cùng kịch bản                                                                                                                                                                                                                                                                                                         | Nên có   |
| AC30 | FR-30         | HB-5: `HeartbeatStale` đến Telegram. Prometheus trên VM1 thu được đủ 5 chỉ số `heartbeat_last_check_timestamp_seconds`, `heartbeat_status`, `heartbeat_alerting_enabled`, `heartbeat_telegram_up`, `heartbeat_telegram_failures_total`; tuổi timestamp ≤ 2 × `P_HB` khi heartbeat chạy; `heartbeat_alerting_enabled` = 1 trong 15:15 – 23:50 và = 0 ngoài khoảng đó (không có file ngoại lệ). HB-12 đạt | Nên có   |
| AC31 | FR-29         | HB-8: VM1 chưa lên lúc 15:15 thì có tin `UNREACHABLE` trong giới hạn mục 3.7; HB-9: không có tin khi `pause-until` còn hiệu lực, có tin khi hết hiệu lực mà VM1 chưa bật; HB-10: có tin khi `active-until` còn hiệu lực; HB-11: `pause-until` thắng, có nhật ký xung đột                                                                                                                                | Bắt buộc |

## 6. Phân công

Theo bảng phân công lịch theo tuần và danh sách chức năng (STT 31, 32, 35).

| Việc                                                           | Nhóm                                        | Tuần   |
| -------------------------------------------------------------- | ------------------------------------------- | ------ |
| Kiểm chứng `updatedAt` của Watchdog (BL-22.4)                  | 3A                                          | 7      |
| Bật textfile collector trên VM2                                | Nhóm 2                                      | 7      |
| Lập trình bộ heartbeat (STT 31)                                | Nhóm 2                                      | 7 – 8  |
| Lập trình dịch vụ tương quan, `topology.yml` (STT 32)          | 3A, 3B                                      | 7 – 9  |
| `alertmanager-c3.yml`, nối dịch vụ tương quan vào Alertmanager | 3C                                          | 10     |
| Kiểm tra heartbeat HB-1 – HB-12                                | Nhóm 4                                      | 8 – 9  |
| Test case CR-1 – CR-9 (CR-10 là unit test của 3A)              | Nhóm 4                                      | 9 – 10 |
| Thực nghiệm RD-4 (C0 – C3, STT 35)                             | Nhóm 4 (dùng script tự động hóa của Nhóm 2) | 12     |
| Rà soát theo đặc tả, chép FR/AC sang tài liệu yêu cầu          | Nhóm 1                                      | 7 – 9  |

## 7. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ---------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 08/12/2026 | 0.1       | Tạo đặc tả RD-2, RD-3: logic heartbeat, mô hình phụ thuộc, quy tắc R1 – R5, định tuyến C3, kịch bản mẫu, FR-29 – FR-36, AC25 – AC30 (đề xuất).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 09/12/2026 | 0.2       | Theo review của 3C: `HeartbeatStale` dùng 90 s thay `3 * P_HB`; nêu vai trò của `heartbeat_status`; khử trùng theo (`fingerprint`, `startsAt`) và vòng đời khi resolved; giải thích giá trị `W_CORR`; thêm giới hạn khi tắt VM1 theo kế hoạch và khi máy chứa VM2 tắt.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 15/12/2026 | 0.3       | Theo khung VM1 16:00 – 23:00 (họp 13/12): thêm BL-22.8 – BL-22.10, mục 3.4a (heartbeat biết khung giờ, hai file ngoại lệ, không dùng silence); bộ heartbeat chạy liên tục, bỏ quy định dừng tay mỗi tối; HB-6 đổi sang 4 khung liên tiếp; thêm HB-7 – HB-9, AC31; FR-29, AC26 cập nhật theo. Mục 4.5, 4.9: route 3 loại `MySQLExporterCannotConnect` (AS-07 warning, cùng `scenario` với `MySQLUnavailable` sau PR #61) để R3 không báo nhầm Database lỗi khi chỉ exporter lỗi.                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 16/12/2026 | 0.4       | Theo câu hỏi của 3A khi tự review PR #69: mục 4.4 viết lại (giữ cặp đã đóng `T_TOMB`, BL-22.11; gộp trong cửa sổ theo máy, rack, phụ thuộc, kể cả khi khớp nhiều sự cố; sau cửa sổ chỉ gộp cảnh báo được nguyên nhân gốc đã báo giải thích, nguyên nhân khác mở sự cố mới; sự cố khôi phục trong cửa sổ gửi một tin gộp; gửi lỗi thử lại theo BL-22.12). Mục 4.5: chặn `MySQLExporterCannotConnect` ở resolver, chuyển tiếp nguyên dạng vẫn gửi Telegram. Mục 4.6 thêm mẫu tin "đã xảy ra và tự khôi phục". Mục 4.11 thêm CR-6, CR-7.                                                                                                                                                                                                                                                                                                                                                                          |
| 17/12/2026 | 0.5       | Theo review của Đức (3C, v0.3 và v0.4) và Sương (Nhóm 2, v0.4) trên PR #62. RD-2: `pause-until` thắng khi cùng hiệu lực với `active-until`; đặt lại `N_HB` khi chuyển sang gửi tin (16:15, hết `pause-until`, khởi động lại); mẫu tin heartbeat theo `[TRẠNG THÁI][MỨC ĐỘ]`; kiểm tra kênh Telegram của heartbeat bằng `getMe` (`heartbeat_telegram_up`, `heartbeat_telegram_failures_total`); mục 3.6 ghi `HeartbeatStale` không phát hiện VM2 hoặc Node Exporter ngừng (do AS-04, AS-09); thêm BL-22.13 `T_SEND`, bảng giới hạn thời gian HB-1 – HB-3, HB-8; thêm HB-10 – HB-12. RD-3: BL-22.12 tối đa 4 lần gửi, `correlator_notification_failures_total` đếm tin bị mất; hủy thử lại tin sự cố khi sự cố đã đóng; mẫu tin mục 4.6 thêm trạng thái và mức độ; mục 4.9 ghi matcher IH-1, IH-2; thêm CR-8 – CR-10. FR-30, FR-33 (thống nhất với CR-7), AC25, AC27, AC30, AC31 (thành Bắt buộc) cập nhật theo. |
| 17/12/2026 | 0.6       | Theo review lại của Đức (3C) trên PR #62 và đối chiếu PR #69. Mục 4.4: sự cố lưu nhãn mọi cảnh báo đã từng firing, mục 4.5 xét trên tập này (CR-7); mốc áp dụng quy tắc sau cửa sổ là lúc hết `W_CORR` và chốt nguyên nhân gốc, không phụ thuộc kết quả gửi Telegram. CR-10 thêm ca (b): AS-07 đến khi tin R4 còn chờ thử lại phải mở sự cố R3 riêng.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 18/12/2026 | 0.7       | Theo review lại của Sương (Nhóm 2) trên PR #62. Mục 3.5: gọi `getMe` cả khi khởi động; `heartbeat_telegram_failures_total` chỉ đếm lần gửi tin lỗi, không đếm `getMe`; token nạp qua `EnvironmentFile`, đổi token phải restart. HB-10: hết `active-until` mà sự cố còn mở thì gửi tin "Ngừng theo dõi" như mục 3.4a. HB-12: thao tác restart, mốc `t0`, giới hạn 1 phút, kiểm tra bộ đếm lỗi. AC30: đủ 5 chỉ số.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 22/12/2026 | 0.8       | SCRUM-129. Theo khung VM1 15:00 – 00:00 (họp 20/12, áp dụng từ 21/12): BL-22.8, BL-22.10, khoảng gửi tin 15:15 – 23:50, giới hạn `pause-until` 00:00, HB-7, HB-8 (15:16:50), HB-10 (`active-until` qua nửa đêm), AC30, AC31. Mục 3.4a ghi cấu hình tạm `end_time` 23:59 vì code chưa nhận 00:00; bổ sung hành vi cuối khoảng gửi tin theo PR #67: kết quả `OK` thì gửi tin khôi phục thay cho "Ngừng theo dõi", tin cuối khung không thử lại. `G_START`, `G_END` không đổi.                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 23/12/2026 | 0.9       | SCRUM-131. Theo góp ý của Sương trên PR #95, không đổi giá trị nào: ghi rõ khoảng gửi tin [15:15, 23:50); cách tính `P_HB`; mô tả HB-8 thêm BL-22.3 cho khớp bảng giới hạn; cách đo AC30 tại biên.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
