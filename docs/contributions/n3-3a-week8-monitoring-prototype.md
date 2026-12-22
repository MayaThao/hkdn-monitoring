# Kiểm chứng prototype Monitoring — Tuần 8

## SCRUM-114 — Xác minh dữ liệu Prometheus và chuẩn bị Correlator trên VM1

- **Người thực hiện:** Thanh Tuyền (N3-3A)
- **Ngày kiểm chứng:** 21/12/2026
- **Môi trường:** `vm1-monitoring`, Correlator chạy từ `main` tại commit `fdfb03d`
- **Địa chỉ thử:** `http://127.0.0.1:5501`, bộ gửi thông báo dùng console

### Kết quả kiểm tra

| Hạng mục | Kết quả | Minh chứng |
| --- | --- | --- |
| Trạng thái `vm-db` trước sự cố và kiểm tra bổ sung | Trước sự cố, bốn job `node`, `mysql`, `blackbox-icmp` và `blackbox-tcp` đều có `up = 1`. Truy vấn riêng lúc **09:51:51 UTC (16:51:51 giờ Việt Nam)** xác nhận kết nối TCP tới MySQL tại `100.75.248.109:3306` có `probe_success = 1`. | [Ảnh 01 — Trạng thái thu thập dữ liệu của vm-db](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/01-vm-db-baseline.png), [Ảnh 04 — Truy vấn riêng TCP probe tới MySQL](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/04-vm-db-tcp-probe-success.png) |
| Correlator trên VM1 | `/health` và `/metrics` đều trả HTTP `200`. Gauge sự cố mở và bộ đếm tin đã gửi đều bằng `0`. | [Ảnh 02 — Health và metrics](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/02-correlator-health-metrics.png) |
| Tiếp nhận webhook | `/webhook` trả HTTP `200` và xử lý `1/1` alert AS-09 ở trạng thái `resolved`. Kết quả `located` xác định `vm-web`, `rack-02`, `site-01`. | [Ảnh 03 — Webhook resolved](../../monitoring/evidence/2026-12-21/scrum-114-week8-correlator/03-webhook-resolved.png) |

### Dữ liệu bàn giao cho lượt CR-1

- `up{host="vm-db"}` dùng để đối chiếu trạng thái thu thập dữ liệu trước và trong sự cố.
- `probe_success{host="vm-db",job="blackbox-tcp"}` dùng để đối chiếu khả năng kết nối TCP tới MySQL trước khi tắt VM Database và sau khi khôi phục.


## SCRUM-115 — Kiểm chứng kịch bản CR-1 trên VM1

- **Ngày kiểm thử:** 21/12/2026.
- **Máy giám sát:** VM1 (`vm1-monitoring`), chạy Prometheus và Alertmanager.
- **Máy dùng để tạo sự cố:** VM3 (`vm-db`), máy chủ cơ sở dữ liệu thuộc `site-01`, `rack-02`.
- **Múi giờ:** Các mốc trong bảng đều thuộc ngày 21/12/2026. Giờ Việt Nam bằng UTC + 7.

### 1. Mục tiêu và kết quả

CR-1 kiểm tra tình huống máy chủ ngừng phản hồi và sau đó hoạt động trở lại. Lượt mô phỏng kiểm tra cách Correlator xử lý sự cố khi nhận webhook. Lượt tắt VM3 thật kiểm tra cách hệ thống phát hiện sự cố và gửi thông báo theo cấu hình đang chạy trên VM1.

| Phạm vi kiểm thử | Trạng thái | Kết quả |
| --- | --- | --- |
| Gửi webhook mô phỏng trực tiếp vào Correlator trên VM1 | **PASS** | Correlator mở một sự cố, áp dụng quy tắc R2, xác định nguyên nhân gốc là `vm-db`, ghi hai thông báo qua console và lưu một bản ghi JSONL khi đóng sự cố. |
| Tắt và bật lại VM3, theo tuyến Prometheus → Alertmanager → Telegram | **PASS** | Prometheus phát hiện AS-04 `HostDown`. Alertmanager áp dụng IH-1 để chặn thông báo phụ. Telegram nhận được cả tin `FIRING` và `RESOLVED`. Grafana ghi nhận VM3 mất kết nối rồi phục hồi. |
| CR-1 đầu cuối theo tuyến Prometheus → Alertmanager → C3 → Correlator → Telegram | **Blocked — chờ tích hợp C3** | Cấu hình Alertmanager trong lượt thử thật chuyển AS-04 đến receiver `telegram-group`. Cần chạy lại sau khi tuyến webhook C3 đến Correlator sẵn sàng. |

### 2. Lượt mô phỏng qua Correlator trên VM1 — PASS

Correlator chạy từ commit `fdfb03d` tại `127.0.0.1:5501`, dùng bộ gửi console. Tuyền gửi webhook AS-04 `firing` cho `vm-db`, chờ Correlator xác định nguyên nhân, rồi gửi `resolved` với cùng `fingerprint` và `startsAt` để cập nhật đúng sự cố đã mở. Fingerprint của lượt thử là `cr1-vm-db-20261221T040910Z`.

| Giờ UTC | Giờ Việt Nam | Kết quả |
| --- | --- | --- |
| 04:09:10 | 11:09:10 | `/webhook` trả HTTP `200`, định vị AS-04 vào `vm-db` và mở một sự cố. JSONL ghi `opened_at` là `04:09:10.115141` UTC. |
| 04:10:10 | 11:10:10 | Sau khoảng **60,1 giây**, Correlator ghi thông báo sự cố qua console. Quy tắc **R2** xác định `vm-db` không phản hồi. Tin ghi hai dịch vụ bị ảnh hưởng là Web (`web`) và Database (`db`). JSONL ghi thời điểm thông báo là `04:10:10.223956` UTC. |
| 04:11:25 | 11:11:25 | Webhook `resolved` trả HTTP `200`. Số sự cố mở về `0`. Bộ đếm thông báo tăng lên `2`, gồm một tin sự cố và một tin khôi phục. JSONL ghi thời điểm thông báo khôi phục là `04:11:25.566732` UTC. |

Console hiển thị thời gian gián đoạn mô phỏng là **2 phút 15 giây**, tính từ lúc Correlator nhận `firing` mở sự cố đến lúc nhận `resolved` đóng sự cố. Đối chiếu theo fingerprint cho thấy đúng một bản ghi JSONL, với `rule: R2`, `root_cause: vm-db`, cảnh báo ở trạng thái `resolved` và `notifications_sent: 2`.

- [Ảnh 01 — Tin sự cố và tin khôi phục trên console](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/01-cr1-firing-resolved-console.png)
- [Ảnh 02 — Bản ghi JSONL của lượt CR-1 mô phỏng](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/02-cr1-incident-jsonl.png)

Đối chiếu với [RD-3, mục 4.11, kịch bản CR-1](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/design/rd2-rd3-specification.md#L349), kết quả mô phỏng khớp quy tắc R2: `vm-db` là nguyên nhân gốc, Database bị ảnh hưởng trực tiếp và Web bị ảnh hưởng do phụ thuộc Database.

- [JSONL gốc — Một bản ghi sự cố đã đóng, quy tắc R2, nguyên nhân vm-db](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/03-cr1-simulated-incident.jsonl)
- [Trích đoạn console — Hai thông báo FIRING và RESOLVED](../../monitoring/evidence/2026-12-21/cr-1-correlator-vm1/04-cr1-simulated-console.txt)

### 3. Lượt tắt và bật VM3 thật — PASS tuyến Telegram trực tiếp

Mình thực hiện thao tác tắt và bật VM3 sau khi (Nhóm 4) xác nhận. Đức kiểm tra tuyến gửi cảnh báo và quy tắc chặn IH-1. Nguyệt ghi nhận dữ liệu Prometheus và trạng thái Grafana trước, trong và sau sự cố.

| Giờ UTC | Giờ Việt Nam | Diễn biến và minh chứng |
| --- | --- | --- |
| 08:09:30 | 15:09:30 | Trước khi tắt VM3, Prometheus và Alertmanager đều trả HTTP `200`. Kiểm tra ICMP và TCP 3306 của `vm-db` đều có `probe_success=1`. Chưa có AS-04 của `vm-db`. [Ảnh 01 — Trạng thái trước sự cố](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/01-before-vm3-stop.png) |
| 08:13:00 | 15:13:00 | Đức ghi mã SHA-256 của cấu hình Alertmanager để đối chiếu phiên bản cấu hình và xác nhận AS-04 của `vm-db` đi qua receiver `telegram-group`. |
| 08:17:54 | 15:17:54 | Tuyền ghi mốc ngay trước khi chạy `sudo shutdown -h now` trên VM3. Phiên SSH ngắt sau lệnh. [Ảnh 02 — Lệnh tắt VM3](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/02-vm3-shutdown-command.png) |
| 08:18:26 | 15:18:26 | Lần kiểm tra Prometheus sau lệnh tắt chưa thấy AS-04 của `vm-db`. |
| 08:19:24 | 15:19:24 | Prometheus hiển thị `HostDown` ở trạng thái `pending`, tức điều kiện lỗi đã được ghi nhận và đang chờ đủ thời gian theo cấu hình rule. [Ảnh 03 — AS-04 pending và firing](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/03-prometheus-as04-pending-firing.png) |
| 08:19:28 | 15:19:28 | Mốc `StartsAt` trong tin Telegram `FIRING` của `HostDown – vm-db`. Telegram hiển thị giờ tin nhắn là **15:19**, với độ chính xác đến phút. [Ảnh 05 — Telegram FIRING](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/05-telegram-as04-firing.png) |
| 08:19:47 | 15:19:47 | Lần kiểm tra tiếp theo trên VM1 xác nhận Prometheus đã hiển thị `HostDown` ở trạng thái `firing`. [Ảnh 03 — AS-04 pending và firing](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/03-prometheus-as04-pending-firing.png) |
| 08:20:15 | 15:20:15 | Alertmanager hiển thị AS-04 `HostDown` ở trạng thái `active` và AS-07 `MySQLUnavailable` ở trạng thái `suppressed`. Trường `inhibitedBy` của AS-07 cho thấy cảnh báo đang bị chặn. [Ảnh 04 — Alertmanager và IH-1](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/04-alertmanager-as04-ih1.png) |
| 08:23:17 | 15:23:17 | Tuyền ghi mốc bấm **Start** cho VM3 trong VirtualBox. [Ảnh 06 — Bật VM3 và kiểm tra probe](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/06-vm3-start-and-probe-recovery.png) |
| 08:23:28 | 15:23:28 | Mốc `EndsAt` trong tin Telegram `RESOLVED` của cùng cảnh báo. Tin giữ nguyên `StartsAt` của tin `FIRING`. Telegram hiển thị giờ tin nhắn là **15:23**, với độ chính xác đến phút. [Ảnh 08 — Telegram RESOLVED](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/08-telegram-as04-resolved.png) |
| 08:23:35 | 15:23:35 | Hai phép kiểm tra ICMP và TCP 3306 của `vm-db` đều trở về `probe_success=1`. [Ảnh 06 — Bật VM3 và kiểm tra probe](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/06-vm3-start-and-probe-recovery.png) |
| 08:24:28 và 08:24:33 | 15:24:28 và 15:24:33 | Lúc 08:24:28, Prometheus không còn AS-04 của `vm-db`. Lúc 08:24:33, truy vấn Alertmanager không còn trả về cảnh báo khớp với lượt kiểm tra. [Ảnh 07 — Trạng thái sau phục hồi](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/07-prometheus-alertmanager-recovered.png) |
| 08:24:56 | 15:24:56 | Đức ghi nhận cả ba chỉ số trong lượt đối chiếu của phần 3C đã trở về `1`. |

**Cách đọc thời gian.** Khoảng từ `StartsAt` **08:19:28 UTC** đến `EndsAt` **08:23:28 UTC** là **4 phút**, tính theo vòng đời cảnh báo AS-04. Mốc **08:17:54 UTC** là lúc ghi thời gian trước lệnh tắt, còn **08:23:17 UTC** là lúc ghi thao tác bấm Start. Hai mốc thao tác được dùng để đối chiếu diễn biến. Giờ gửi trên giao diện Telegram chỉ hiển thị đến phút, nên số liệu này chưa đủ để tính độ trễ gửi theo giây.

**Kết quả kiểm tra IH-1.** Khi AS-04 của `vm-db` đang hoạt động, Đức xác nhận Alertmanager chặn gửi AS-07 `MySQLUnavailable` và hai cảnh báo AS-09 `ScrapeTargetFailure` của job `node` và `mysql` trên cùng máy. Ảnh terminal số 04 ghi trực tiếp AS-04 `active` và AS-07 `suppressed`. Ảnh Grafana số 06 ghi nhận cả bốn cảnh báo ở trạng thái `firing` theo dữ liệu Prometheus. Grafana phản ánh trạng thái cảnh báo tại Prometheus, còn IH-1 quyết định việc chặn thông báo tại Alertmanager.

![Alertmanager lúc 08:20:55 UTC — AS-04 HostDown chặn AS-07 và hai AS-09 trên vm-db](https://github.com/MayaThao/hkdn-monitoring/blob/767b96c6dd080cfc895be9cfd64ba0b2835bcbc7/monitoring/evidence/21-12-2026/Scrum-113/02-cr1-alertmanager-during-vm3-outage.png?raw=true)

*Minh chứng SCRUM-113 do Đức ghi lúc 08:20:55 UTC (15:20:55 giờ Việt Nam). Alertmanager ghi AS-07 và hai AS-09 (`node`, `mysql`) ở trạng thái `suppressed`, với `Inhibited by` cùng trỏ đến AS-04 `HostDown` của `vm-db`.*
### 4. Đối chiếu với 10 ảnh Grafana của Nguyệt

| Giai đoạn | Kết quả quan sát | Minh chứng |
| --- | --- | --- |
| Trước sự cố | Bốn job của `vm-db` có `up=1`. ICMP và TCP 3306 đều có `probe_success=1`. Dashboard hiển thị `vm-db` online, với tổng số VM hoạt động là `3/3` ở chế độ tổng quan và `2/2` khi lọc `rack-02`. | [01 — `up` của vm-db](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/01-truoc-up-vm-db.png), [02 — Probe của vm-db](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/02-truoc-probe-vm-db.png), [03 — Dashboard tổng quan](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/03-truoc-dashboard-all.png), [04 — Dashboard rack-02](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/04-truoc-dashboard-rack-02.png) |
| Trong sự cố | Grafana Explore ghi nhận diễn biến `pending` và `firing`. Bảng cảnh báo Prometheus có AS-04, AS-07 và hai AS-09. Dashboard hiển thị `vm-db` offline, MySQL, TCP 3306 và ICMP down. Tổng số VM online giảm còn `2/3` ở chế độ tổng quan và `1/2` khi lọc `rack-02`. | [05 — Pending và firing](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/05-trong-pending-firing.png), [06 — Danh sách cảnh báo firing](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/06-trong-alerts-firing.png), [07 — Dashboard tổng quan](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/07-trong-dashboard-all.png), [08 — Dashboard rack-02](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/08-trong-dashboard-rack-02.png) |
| Sau phục hồi | `vm-db` online trở lại. MySQL, TCP 3306 và ICMP đều hiển thị UP. Số VM online trở về `3/3` ở chế độ tổng quan và `2/2` khi lọc `rack-02`. Bảng cảnh báo đang bật trống trong phạm vi hiển thị. | [09 — Dashboard tổng quan sau phục hồi](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/09-sau-dashboard-all.png), [10 — Dashboard rack-02 sau phục hồi](../../monitoring/evidence/2026-12-21/cr-1-telegram-direct/grafana-nguyet/10-sau-dashboard-rack-02.png) |

Ở các job `blackbox-icmp` và `blackbox-tcp`, `up=1` nghĩa là Prometheus vẫn thu được dữ liệu từ Blackbox Exporter. Khi VM3 tắt, Exporter vẫn có thể trả kết quả đo với `probe_success=0`. Vì vậy bảng job có thể hiển thị `UP` trong khi các ô kiểm tra ICMP và TCP của `vm-db` hiển thị `DOWN`.

### 5. Phần còn lại để nghiệm thu CR-1 đầu cuối

Khi tuyến C3 sẵn sàng, nhóm sẽ chạy lại ca tắt và bật VM3 với luồng Prometheus → Alertmanager → webhook C3 → Correlator → Telegram. Trong cùng lượt thử, cần lưu được webhook `firing` và `resolved` mà Correlator nhận, kết quả áp dụng R2 với nguyên nhân gốc `vm-db`, hai tin Telegram do Correlator gửi, metrics về số sự cố mở và một bản ghi JSONL sau khi sự cố đóng.