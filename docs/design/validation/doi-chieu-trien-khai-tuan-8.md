# Đối chiếu triển khai Tuần 8 với thiết kế

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-131  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 23/12/2026  
**Người review:** Lê Minh Đức (3C), Chung Tiểu Phi (Nhóm 2)  
**Trạng thái:** Draft – phiên bản 0.2

---

## 1. Mục đích và phạm vi

File này so prototype Tuần 8 (20/12 – 26/12/2026) với tài liệu thiết kế của Nhóm 1, tiếp theo `doi-chieu-trien-khai-tuan-7.md`. Mỗi mục ghi một trong bốn kết quả:

- **Khớp:** đúng thiết kế và có minh chứng.
- **Lệch:** khác thiết kế; ghi bên nào phải sửa.
- **Chưa kiểm:** chưa có minh chứng để kết luận.
- **Chưa triển khai:** chưa có trên `main` hoặc chưa đưa lên máy đang chạy.

Tài liệu đối chiếu: `baseline.md` mục 2.5, `alert-scenarios.md` v0.3, `requirements-fr-nfr.md`, `acceptance_criteria.md` 0.4, `rd2-rd3-specification.md` v0.9.

"Khớp" không có nghĩa là đạt nghiệm thu. Đến 23/12/2026 chưa tiêu chí nào có đủ phiên đo theo `acceptance_criteria.md` mục 2.2 và 2.4.

## 2. Cấu hình tham chiếu

`main` tại commit `70289a0` (23/12/2026).

| File | `sha256sum` trên `main` | Trên VM1 |
| --- | --- | --- |
| `monitoring/prometheus/prometheus.yml` | `076017606721ddbef8246d8c5eefa037d7f8f5e3965e1ac01fd767a9914a9853` | **Khớp** – 21/12, SCRUM-111 |
| `monitoring/prometheus/alert_rules.yml` | `f9be0a8170147b70771e25edee8e2d2f5ce2bfecded83efffc427e0dad8d8043` | **Khớp** – 21/12, SCRUM-111; 17/17 rule `health=ok` |
| `monitoring/alertmanager/alertmanager.yml` | `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e` | **Khớp** – 21/12, SCRUM-111 |

Ba file trên `main` không đổi từ 21/12 đến 23/12. Ngày 23/12 Nhóm 4 ghi lại mã của ba file trên VM1 trước lượt AS-08, AS-09, trùng với bảng trên (PR #97, chưa merge).

Kiểm tra tĩnh trên `main` (Nhóm 1 chạy ngày 23/12):

| Lệnh | Kết quả |
| --- | --- |
| `promtool check rules alert_rules.yml` | SUCCESS, 17 rule |
| `promtool test rules tests/as10_labels_test.yml` | SUCCESS |
| `promtool check config prometheus.yml` (đổi đường dẫn tương đối) | SUCCESS |
| `amtool check-config alertmanager.yml` | SUCCESS, 2 inhibit rule, 2 receiver |
| `pytest monitoring` | 400 đạt (233 dịch vụ tương quan, 167 heartbeat) |
| Tìm địa chỉ IP trong `alert_rules.yml` (NFR-08) | Không có |
| Tìm token Telegram, token GitHub, khóa riêng trong lịch sử Git | Không thấy |

## 3. Đối chiếu

### 3.1. Thu thập, rule và thông báo

| Hạng mục | Kết quả | Căn cứ |
| --- | --- | --- |
| 11 target cố định và nhãn theo `baseline.md` mục 2.5 | Khớp | 11/11 UP (SCRUM-119); `prometheus.yml` không đổi so với Tuần 7 |
| 17 rule trên VM1 | Khớp | SCRUM-111: Prometheus Rules API |
| Nhãn của `Watchdog` | Khớp | Đã có `site`, `rack`, `role: monitoring`, không còn `environment`; lệch của Tuần 7 đã sửa |
| `HeartbeatStale` (RD-2 mục 3.5) | Khớp cấu hình; chưa thử firing | Rule trên VM1 ở trạng thái `inactive`; HB-5 chưa chạy |
| IH-1 khi tắt thật một VM | Khớp | Ngày 21/12, SCRUM-113. VM3 lúc 15:20:55. VM2: ảnh `07a-ih1-vm2-as05-suppression.png` (AS-05, ảnh không có giờ) và `07b-ih1-vm2-as09-suppression.png` (AS-09, lúc 15:39:33). Cảnh báo phụ `suppressed`, chỉ một tin Host Down |
| IH-2 khi có cả warning và critical | Khớp cấu hình; chưa kết luận tin gửi | 22/12: AS-08 có cả hai mức Firing, ảnh Telegram chỉ thấy tin critical. 23/12: Telegram có tin warning đã hết của AS-08 (StartsAt 22:38:01) dù tỷ lệ là 95 %. Cần đủ ảnh Telegram và trạng thái Alertmanager của lượt 23/12 (PR #97) |
| Tin sự cố và tin phục hồi, dòng đầu theo NFR-14 | Khớp | Tin thật của AS-04 (VM2, VM3) và AS-09 ngày 21/12 |
| Đường dẫn Dashboard trong tin (FR-22, nên có) | Chưa triển khai | Mẫu tin trong `alertmanager.yml` chưa có |

### 3.2. Dashboard

| Hạng mục | Kết quả | Căn cứ |
| --- | --- | --- |
| Trạng thái máy, dịch vụ, cảnh báo khi có sự cố | Khớp | 10 ảnh trước, trong và sau khi tắt VM3 ngày 21/12 (SCRUM-117) |
| Bộ lọc Môi trường, Site, Rack, Máy chủ (FR-13) | Khớp | Lọc `rack-02` đúng phạm vi trong cả ba giai đoạn (SCRUM-117) |
| Thời gian phản hồi Web, số kết nối Database (FR-12, AC02) | **Lệch** | `linux-server-monitoring.json` không có panel nào dùng hai chỉ số này. Nhóm 3 (3B) bổ sung |
| Số lần gửi thông báo thất bại; cảnh báo Pending (FR-14) | **Lệch** | Chưa có panel số lần gửi thất bại. Bảng cảnh báo lọc `alertstate="firing"` nên chưa hiện Pending. Nhóm 3 (3B) bổ sung |
| Năm chỉ số heartbeat (RD-2 mục 3.4a, 3.5) | **Lệch** | Prometheus đã thu, Dashboard chưa hiển thị. Nhóm 3 (3B) bổ sung |
| Dashboard nạp bằng provisioning (FR-15, AC13) | **Lệch** | Trong Git chỉ có file provisioning cho datasource, chưa có file khai báo nguồn dashboard (`provisioning/dashboards/`). Grafana trên VM1 nhập dashboard bằng tay. Nhóm 3 (3B) thêm file, người phụ trách VM1 triển khai |

Bảng "Máy chủ và dịch vụ theo bộ lọc" hiển thị `up`, nên hai dòng `blackbox-icmp`, `blackbox-tcp` của `vm-db` vẫn ghi UP khi VM3 tắt. Kết quả dò nằm ở ô trạng thái dịch vụ. Đây không phải lỗi, nhưng cần nói rõ khi trình bày.

### 3.3. Bộ heartbeat (RD-2)

| Hạng mục | Kết quả | Căn cứ |
| --- | --- | --- |
| Chạy trên VM2 bằng tài khoản hệ thống riêng, tự chạy lại | Khớp | Chạy lại sau 10,4 giây khi bị dừng đột ngột, 16,2 giây sau khi khởi động lại VM2 (SCRUM-104) |
| Đủ năm chỉ số trên Prometheus (AC30) | Khớp | SCRUM-111, SCRUM-126 |
| File `pause-until` | Khớp | 23/12 lúc 14:44:01, nhật ký ghi `Override activated` (SCRUM-104) |
| Báo khi Prometheus dừng (HB-2) | Đã quan sát; chờ rà soát | 22/12: dừng lúc 23:12:36, tin sự cố 23:15:21, tức 165 giây (giới hạn 255 giây); tin phục hồi 23:17:53. PR #97 chưa merge |
| Khung gửi tin 15:15 – 23:50 | **Lệch** | `config.json` trên `main` còn 16:00 – 23:00. Trên VM2, lúc 15:18 ngày 23/12 `heartbeat_alerting_enabled` = 0. Sự cố trong 15:15 – 16:15 và 22:50 – 23:50 không được báo. Nhóm 2 sửa |
| Kiểm tra theo lịch cố định mỗi 30 giây (mục 3.7) | **Lệch** | `heartbeat_runner.py` chờ 30 giây sau khi xong mỗi chu kỳ. Khi VM1 không trả lời, chu kỳ đo được là 35 giây, nên HB-1 có thể vượt giới hạn 110 giây. Nhóm 2 sửa code, giữ nguyên đặc tả |
| HB-1, HB-3 – HB-12 trên hệ thống thật | Chưa kiểm | Nhóm 4 chạy sau khi đổi khung giờ |

Khi đổi `config.json` sang khung mới, 22 test đang ghi cứng khung cũ sẽ lỗi (Nhóm 1 chạy thử ngày 23/12). PR đổi cấu hình phải sửa cả các test này.

Chiều 23/12, từ 15:09 đến 15:19, heartbeat ghi VM1 không kết nối được. Nếu VM2 đã dùng khung mới thì đây là một tin sự cố thật lúc đầu khung. Người giữ máy chứa VM1 cần bảo đảm VM1 chạy và có Tailscale trước 15:15, nếu không AC26 sẽ không đạt.

### 3.4. Dịch vụ tương quan (RD-3)

| Hạng mục | Kết quả | Căn cứ |
| --- | --- | --- |
| Nhận webhook, gom cảnh báo, quy tắc R1 – R5, nhật ký JSON | Khớp trong kiểm thử | 233 test; CR-1 mô phỏng trên VM1 ngày 21/12: một sự cố, R2, nguyên nhân `vm-db`, ảnh hưởng Web và Database, hai thông báo (SCRUM-115) |
| `/health`, `/metrics` | Khớp | Trả HTTP 200 trên VM1 (SCRUM-114) |
| `alertmanager-c3.yml`, job `correlator`, rule `CorrelatorDown` (FR-34, FR-36) | Chưa triển khai | Chưa có trên `main`; kế hoạch Tuần 10 |
| Gửi Telegram qua dịch vụ, CR-1 – CR-9 đầu cuối | Chưa kiểm | Chờ cấu hình C3 |

### 3.5. Hạ tầng và bảo mật (AC24)

| Hạng mục | Kết quả | Căn cứ |
| --- | --- | --- |
| Ổ đĩa VM1 (P-30) | Khớp | 33 GB, dùng 32 % ngày 21/12; đủ chỗ cho lưu 15 ngày |
| `/mnt/testfs` trên VM2 cho AS-03 | Khớp | Tự mount sau khi khởi động lại (SCRUM-125) |
| Token, khóa trong lịch sử Git | Khớp | Mục 2. Lần quét dùng mẫu có sẵn, chưa thay cho TC40 của Nhóm 4 |
| Cổng 9100, 9104 của VM3 và 9100 của VM2 | **Lệch** | Máy ngoài VM1 vẫn kết nối được ngày 21/12 (SCRUM-120) |
| Cổng 3306 của VM3 | **Lệch** | Máy ngoài VM1 kết nối được lúc 17:06 ngày 21/12 (SCRUM-121) |
| Luật chặn mới cho VM3 | Chưa triển khai | Script và hướng dẫn đã có ở `monitoring/firewall/`. Nhóm 1 thử trên mạng mô phỏng IPv4: chặn đúng cả khi Tailscale tạo lại luật. Chưa áp dụng trên VM3, chưa thử lưu lượng IPv6 |
| Luật chặn cho VM2 | Chưa triển khai | Chưa có PR |
| Mật khẩu mặc định Grafana đã đổi | Chưa kiểm | Chưa có minh chứng đăng nhập lại trên VM1 |

## 4. Tổng hợp

| Kết quả | Số mục | Nội dung |
| --- | --- | --- |
| Khớp | 17 | 3.1 (5), 3.2 (2), 3.3 (3), 3.4 (2), 3.5 (3), mục 2 (ba file trên VM1 tính 1, kiểm tra tĩnh tính 1) |
| Khớp cấu hình, chưa kiểm hoạt động | 2 | `HeartbeatStale`; IH-2 |
| Đã quan sát, chờ rà soát | 1 | HB-2 |
| Lệch | 8 | Dashboard (4); khung giờ và chu kỳ heartbeat (2); cổng exporter và cổng MySQL (2) |
| Chưa triển khai | 4 | Đường dẫn Dashboard trong tin; cấu hình C3; luật chặn VM3; luật chặn VM2 |
| Chưa kiểm | 3 | HB-1, HB-3 – HB-12; CR đầu cuối; mật khẩu Grafana |

Luồng thu thập – cảnh báo – Telegram đã chạy đúng thiết kế với sự cố thật. Ba việc phải xong trước khi đo nghiệm thu là giới hạn cổng truy cập, đổi khung giờ heartbeat và nạp Dashboard bằng provisioning.

Hai mục Lệch của Tuần 7: nhãn `Watchdog` đã sửa; provisioning Grafana chưa sửa.

## 5. Các lượt chạy thử Tuần 8 và quyết định với baseline

Thời gian phát hiện tính từ lúc tạo sự cố đến lúc cảnh báo chuyển Firing.

| Kịch bản | Ngày | Phát hiện | Giới hạn đến Telegram | Dùng để chốt `X_*`? |
| --- | --- | --- | --- | --- |
| AS-04, VM3 | 21/12 | 94 giây | 3 phút (BL-13.1) | Không – tắt bằng `shutdown`, AC03 yêu cầu ngắt đột ngột |
| AS-09, `mysqld_exporter` | 21/12 | 143 giây | 4 phút (BL-13.7) | Không – giờ Telegram chỉ có đến phút |
| AS-05 | 22/12 | 74 giây | 3 phút (BL-13.5) | Không – PR #97 chưa merge |
| AS-06 | 22/12 | 328 giây | 7 phút (BL-13.8) | Không – PR #97 chưa merge |
| AS-07 | 22/12 | 91 giây | 3 phút (BL-13.6) | Không – PR #97 chưa merge |
| AS-08 | 22/12 | 304 giây | 7 phút (BL-13.9) | Không – PR #97 chưa merge; chưa có nhật ký giá trị `max_connections` lúc thử |
| AS-09, Node Exporter VM2 | 22/12 | Không kết luận | 4 phút (BL-13.7) | Không – mốc bắt đầu ghi muộn hơn lúc cảnh báo Pending 45 giây |
| AS-09, Node Exporter VM2 (chạy lại) | 23/12 | 130 giây | 4 phút (BL-13.7) | Không – PR #97 chưa merge |

Số liệu ngày 22/12 và 23/12 do Nhóm 1 tính từ ảnh trong PR #97: `Active Since` cộng `for`, trừ `INCIDENT_START_UTC`, làm tròn đến giây.

**Quyết định: giữ nguyên `X_*` và `W`.** Các lượt có số liệu đều phát hiện sớm hơn giới hạn, nhưng mỗi tình huống mới có 1 – 2 lượt và chưa có mốc gửi tin chính xác đến giây.

**Điểm cần theo dõi khi đo AC11.** Ở lượt tắt VM3, AS-07 chuyển Firing trước AS-04 13 giây, theo mốc Firing trên Prometheus. Nếu AS-04 đến Alertmanager sau khi hết `group_wait` của nhóm AS-07 thì có nguy cơ gửi tin phụ. Khi đo AC11, Nhóm 4 ghi thêm mốc Alertmanager nhận AS-07, AS-04 và đối chiếu với tin thực tế trên Telegram. Nếu có tin phụ thì xem lại `for` hoặc `group_wait`.

## 6. Việc cần làm trước khi đo nghiệm thu

| Việc | Người làm | Liên quan |
| --- | --- | --- |
| Áp dụng luật chặn trên VM3, kiểm lại cả ba cổng từ máy ngoài VM1 (IPv4, IPv6) và 11/11 target UP; làm tương tự cho VM2 | Phi, Sương | Mục 3.5; AC24 |
| Đổi `config.json` sang khung mới, sửa chu kỳ kiểm tra và test; cập nhật VM2 | Phi, Sương | Mục 3.3; AC25, AC26, AC31 |
| Thêm file provisioning cho dashboard, nạp trên VM1 | Nguyệt, Phi | Mục 3.2; FR-15, AC13 |
| Bổ sung panel còn thiếu | Nguyệt | Mục 3.2; FR-12, FR-14, AC02 |
| Sửa PR #97; làm rõ tin warning của AS-08 ngày 23/12 (IH-2) | Du | Mục 3.1, 5 |
| Tắt VM2 hoặc VM3 đột ngột trong khung đo để kiểm AC03, AC11 | Nhóm 4 | Mục 5 |
| Kiểm mật khẩu Grafana trên VM1 | Phi | Mục 3.5; AC24 |
| Cấu hình C3, job `correlator`, rule `CorrelatorDown` (Tuần 10) | Nhóm 3 | Mục 3.4; AC27, AC28 |

## 7. Lịch sử cập nhật

| Ngày | Phiên bản | Nội dung |
| --- | --- | --- |
| 23/12/2026 | 0.1 | Tạo bản đối chiếu Tuần 8 (SCRUM-131) theo `main` `70289a0` và minh chứng 21 – 23/12. |
| 24/12/2026 | 0.2 | Theo góp ý của Đức trên PR #98: sửa đoạn AC11 ở mục 5, dẫn đủ ảnh IH-1 của VM2, thêm phần thiếu Pending của FR-14. Cập nhật IH-2, mã cấu hình VM1 và AS-09 theo PR #97. |
