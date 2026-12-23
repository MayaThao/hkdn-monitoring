# Week 8 – Incident test results
**Người thực hiện:** Phan Khánh Du, Nhóm 4
- Ngày kiểm thử: 22–23/12/2026.
- Múi giờ: UTC (giờ Việt Nam = UTC+7).
- Trạng thái: bản tổng hợp evidence cập nhật; các giới hạn xác minh được ghi rõ.
## 1. Configuration baseline (VM1)

| File | SHA256 trước lần chạy |
|---|---|
| `/etc/prometheus/prometheus.yml` | TBD |
| `/etc/prometheus/alert_rules.yml` | TBD |
| `/etc/alertmanager/alertmanager.yml` | TBD |

```bash
cd ~/hkdn-monitoring-week8
git rev-parse HEAD
git rev-parse origin/main
sudo sha256sum /etc/prometheus/prometheus.yml /etc/prometheus/alert_rules.yml /etc/alertmanager/alertmanager.yml
```

Bổ sung baseline theo từng kịch bản. Hash lấy sau kiểm thử không chứng minh baseline lịch sử.


### Baseline ghi nhận ngày 23/12 (trước lượt AS-08/AS-09 mới)

HEAD và origin/main cùng `4e448fb358c86b718692223c55d1c4948fc4dc29` (PR #85). Người kiểm thử đã cung cấp output SHA256 trong phiên SSH trước 14:50:07 UTC:

| File | SHA256 ghi nhận 23/12 |
|---|---|
| `/etc/prometheus/prometheus.yml` | `076017606721ddbef8246d8c5eefa037d7f8f5e3965e1ac01fd767a9914a9853` |
| `/etc/prometheus/alert_rules.yml` | `f9be0a8170147b70771e25edee8e2d2f5ce2bfecded83efffc427e0dad8d8043` |
| `/etc/alertmanager/alertmanager.yml` | `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e` |

NTP synchronized=yes. Đây là baseline trước các lượt mới trong ngày 23/12, không chứng minh cấu hình không đổi đến từng lượt; không áp dụng hồi tố cho 22/12.

## 2. Timeline và kết quả

Các dòng mặc định thuộc ngày 22/12/2026, riêng AS-09 rerun thuộc ngày 23/12/2026. Thời gian đến FIRING tính toán (Active Since + for, làm tròn xuống giây): AS-05 73s; AS-06 328s; AS-07 90s; AS-08 303s; AS-09 129s.

FIRING ước tính = Active Since + for (có thể lệch theo chu kỳ evaluation). FIRING quan sát là thời điểm ghi tay, không phải thời điểm chuyển trạng thái chính xác. Ảnh Telegram AS-05–08 xác nhận nội dung và giờ đến mức phút; mốc ghi tay là thời điểm người kiểm thử ghi nhận, không phải API date. AS-09 đã có ảnh Telegram; HB-2 dùng API date. Thời gian phát hiện trong bảng được tách thành thời gian đến FIRING quan sát và đến Telegram.

| Scenario | INCIDENT_START / mốc thay thế | Active Since | for | FIRING ước tính | FIRING quan sát | Telegram | RECOVERY (script hoặc dịch vụ) | Đến FIRING quan sát | Đến Telegram | Kết luận tạm thời |
|---|---|---|---|---|---|---|---|---|---|---|
| AS-05 | 14:01:01 | 14:01:14.869 | 1m | 14:02:14.869 | 14:03:03 | 14:03:09 | 14:03:36 | 122s | 128s | Có FIRING/Recovery và ảnh Telegram; chờ AC |
| AS-06 | 14:18:40 (delay applied) | 14:19:08.518 | 5m | 14:24:08.518 | 14:25:12 | 14:25:19 | 14:26:36 | 392s | 399s | Đạt chức năng; sai thứ tự cửa sổ script |
| AS-07 | 14:29:30 | 14:30:00.763 | 1m | 14:31:00.763 | 14:31:45 | 14:31:50 | 14:32:33 | 135s | 140s | Có FIRING/Recovery và ảnh Telegram; chờ AC |
| AS-08 | 15:06:13 | 15:06:16.967 | 5m | 15:11:16.967 | Chưa có | 15:12:30 | 15:14:16 (đóng session) | TBD | 377s | Warning/Critical FIRING; Recovery phù hợp với restore giới hạn |
| AS-09 (23/12) | 15:42:17 | 15:42:26.676 | 2m | 15:44:26.676 | 15:44:51 | 15:45:03 | 15:45:49 | 154s | 166s | Rerun đạt chức năng; có ảnh Telegram; baseline cần xác minh |
| AS-10 | TBD | 15:41:40.967 | Không có for hiển thị | 15:41:40.967 (theo rule hiển thị) | TBD | 22:42 ICT (tin test recovery) | 15:42:56 (notification success) | TBD | TBD | Có bằng chứng lỗi và phục hồi gửi tin; chờ AC |
| HB-2 | 16:12:36 (stop completed) | N/A | N/A | N/A | N/A | 16:15:21 (API date) | 16:16:23 (restart) | N/A | 165s | Đạt ngưỡng 255s; chờ xác minh ngoại lệ giờ gửi |

## 3. Chi tiết và evidence

### AS-05 – Web service down
- Nginx stop completed: 14:01:04; connection refused cùng thời điểm.
- Nginx recovery start: 14:03:34; HTTP 200 xác nhận từ VM1 lúc 14:03:36.
- Telegram RESOLVED ghi tay: 14:03:56.
- Telegram StartsAt 14:02:14, EndsAt 14:03:44; giờ hiển thị 21:02 và 21:03 ICT. Evidence: ảnh 01–04.

### AS-06 – Web latency
- HTTP 200, delay 2.052s từ VM1; Prometheus value 2.793541227s.
- VM2 ghi Recovery 14:25:43; script hoàn thành cửa sổ chờ 420s lúc 14:26:32, xác nhận HTTP 200 / 0.042s lúc 14:26:36.
- Delay applied 14:18:40 đến Recovery VM2 14:25:43 = 423s, đạt 420s tính từ lúc áp dụng; tuy nhiên gỡ trước khi script báo hoàn tất 49s. Không khẳng định tuân thủ toàn bộ quy trình script. Telegram StartsAt 14:24:08, EndsAt 14:26:08; giờ hiển thị 21:24 và 21:26 ICT.
- Evidence: ảnh 05–08.

### AS-07 – MySQL down
- TCP down: 14:29:37; stop completed: 14:29:40.
- MySQL restart: 14:32:32; TCP reachable: 14:32:33.
- Telegram RESOLVED ghi tay: 14:33:35.
- Telegram StartsAt 14:31:00, EndsAt 14:33:00; giờ hiển thị 21:31 và 21:33 ICT. IP Last login đã che trong ảnh 09 mới. Evidence: ảnh 09–12.

### AS-08 – MySQL connections critical (22/12)
- 17 session thực, hold 480s; Warning (>80%) và Critical (>90%) cùng FIRING ở 95%, for 5m.
- Giới hạn thử: 20 (giá trị xác nhận ở lần chuẩn bị 23/12; cần log xác nhận cho lần 22/12, không gộp hai lần chạy).
- Giới hạn được trả về 151 chậm nhất 15:12:59 UTC; chưa có timestamp chính xác của lệnh SET GLOBAL.
- 15:12:59: max_connections=151, Threads_connected=18, MySQL active; tỷ lệ 11.92%.
- Telegram Critical StartsAt 15:11:16, EndsAt 15:13:16; hiển thị 22:11 và 22:13 ICT.
- 15:14:16: script đóng session. Cảnh báo đã hết trước khi đóng session, phù hợp với nguyên nhân khôi phục giới hạn 151, không phải do ngắt session cuối kỳ. Chưa có log SET GLOBAL để xác nhận tuyệt đối.
- Kết luận: xác nhận cả hai rule FIRING và Critical Telegram FIRING/RESOLVED; Recovery do restore giới hạn theo timeline. Chưa xác nhận Telegram Warning riêng (có thể bị inhibition, cần kiểm tra cấu hình).
- Lần 23/12: INCIDENT_START 15:32:56, max_connections=20, Threads_connected=18 lúc 15:33:04. Ảnh 19 có phần cuối tin Warning của AS-08: giá trị 95%, StartsAt 15:38:01, EndsAt 15:40:46, giờ hiển thị 22:41 ICT. Chưa có đủ ảnh Critical và recovery cấu hình của lượt này; giữ lượt 22/12 làm kết quả chính, không trộn timeline.
- Evidence: ảnh 13–16.

### AS-09 – Scrape target failure (rerun 23/12)
- Lần 22/12: Active Since 15:25:11.676 sớm hơn mốc ghi start 15:25:56; không kết luận, thay bằng rerun.
- Rerun ghi INCIDENT_START trước stop; stop completed 15:42:17, exporter inactive, nginx active, up=0.
- Active Since 15:42:26.676 sau start khoảng 9.676s; for 2m; FIRING tính toán 15:44:26.676; quan sát 15:44:51.
- Telegram ghi tay 15:45:03 (166s từ start). Recovery 15:45:49, exporter active, up=1, alert inactive; Telegram RESOLVED ghi tay 15:46:08 (19s từ recovery).
- Kết luận: lỗi timestamp đã sửa, chức năng phát hiện và phục hồi xác nhận; ảnh Telegram xác nhận FIRING và RESOLVED ngày 23/12. StartsAt 15:44:26, EndsAt 15:45:56; giờ hiển thị 22:45 và 22:46 ICT.
- Evidence: ảnh 17–20.

### AS-10 – Telegram notification failure
- Failure observed: 15:41:40, failed_total=1 (baseline=0).
- Restore action: 15:41:40; recovery baseline: 15:42:11, successful_notifications=0.
- Recovery: 15:42:56, successful_notifications=1; 76s từ failure observed (không phải từ incident start).
- Alert inactive trong ảnh 22 lúc 15:46:44 UTC. Telegram cảnh báo chính có StartsAt 15:41:40, EndsAt 15:46:25; tin test recovery có StartsAt 15:42:16, EndsAt 15:44:16, hiển thị 22:42 và 22:44 ICT. Không có INCIDENT_START thực tế hoặc giờ nhận chính xác đến giây, nên không tính detection SLA từ start.
- Evidence: ảnh 21–24.

### HB-2 – Prometheus down (TC43)
- Prometheus inactive, Alertmanager active.
- Telegram API response date: 1797956121 = 16:15:21 UTC (23:15:21 ICT).
- T0: 16:12:36 UTC; detection = 165s <= 255s (đạt tiêu chí thời gian).
- Giờ ghi tay: 16:15:57, không dùng thay API date.
- Restart: 16:16:23; Telegram Recovery API date: 1797956273 = 16:17:53; recovery notification latency từ restart = 90s.
- Heartbeat trở về OK; Telegram FIRING/RESOLVED có trong ảnh.
- Chạy ngoài giờ mặc định 16:15–22:50 ICT. Phương pháp đã được hướng dẫn: tạo `/var/lib/heartbeat/overrides/active-until` trên VM2 với giá trị `2026-12-22T23:45:00+07:00` bằng `sudo -u heartbeat tee`. Chưa xác minh lệnh thành công, file được heartbeat sử dụng hay đã cleanup; không có bằng chứng sửa config.json. Kiểm tra history/log VM2 trước khi chốt. Không tạo lại ngoại lệ quá hạn để làm bằng chứng lịch sử.
- Evidence: ảnh 25–26 (tên upload có đuôi .webp.webp; nên đổi thành .webp). Log VM2 xác nhận Alerting enabled: True ngoài giờ, nhưng không xác định được cơ chế bật ngoại lệ chỉ từ log này.

## 4. Danh mục ảnh evidence

Đặt file Markdown cùng thư mục ảnh hoặc điều chỉnh đường dẫn tương đối theo cấu trúc repository.

- 01: [01_AS-05-web-down-firing.webp](../../tests/evidence/W8/01_AS-05-web-down-firing.png)
- 02: [02_AS-05-web-down-resolved.webp](../../tests/evidence/W8/02_AS-05-web-down-resolved.png)
- 03: [03_AS-05-telegram-firing.webp](../../tests/evidence/W8/03_AS-05-telegram-firing.png)
- 04: [04_AS-05-telegram-resolved.webp](../../tests/evidence/W8/04_AS-05-telegram-resolved.png)
- 05: [05_AS-06-web-latency-firing.webp](../../tests/evidence/W8/05_AS-06-web-latency-firing.png)
- 06: [06_AS-06-web-latency-resolved.webp](../../tests/evidence/W8/06_AS-06-web-latency-resolved.png)
- 07: [07_AS-06-telegram-firing.webp](../../tests/evidence/W8/07_AS-06-telegram-firing.png)
- 08: [08_AS-06-telegram-resolved.webp](../../tests/evidence/W8/08_AS-06-telegram-resolved.png)
- 09: [09_AS-07-db-down-firing.webp](../../tests/evidence/W8/09_AS-07-db-down-firing.png)
- 10: [10_AS-07-db-down-resolved.webp](../../tests/evidence/W8/10_AS-07-db-down-resolved.png)
- 11: [11_AS-07-telegram-firing.webp](../../tests/evidence/W8/11_AS-07-telegram-firing.png)
- 12: [12_AS-07-telegram-resolved.webp](../../tests/evidence/W8/12_AS-07-telegram-resolved.png)
- 13: [13_AS-08-db-connections-firing.webp](../../tests/evidence/W8/13_AS-08-db-connections-firing.png)
- 14: [14_AS-08-db-connections-resolved.webp](../../tests/evidence/W8/14_AS-08-db-connections-resolved.png)
- 15: [15_AS-08-telegram-firing.webp](../../tests/evidence/W8/15_AS-08-telegram-firing.png)
- 16: [16_AS-08-telegram-resolved.webp](../../tests/evidence/W8/16_AS-08-telegram-resolved.png)
- 17: [17_AS-09-scrape-target-firing.webp](../../tests/evidence/W8/17_AS-09-scrape-target-firing.png)
- 18: [18_AS-09-scrape-target-resolved.webp](../../tests/evidence/W8/18_AS-09-scrape-target-resolved.png)
- 19: [19_AS-09-telegram-firing.webp](../../tests/evidence/W8/19_AS-09-telegram-firing.png)
- 20: [20_AS-09-telegram-resolved.webp](../../tests/evidence/W8/20_AS-09-telegram-resolved.png)
- 21: [21_AS-10-alertmanager-telegram-firing.webp](../../tests/evidence/W8/21_AS-10-alertmanager-telegram-firing.png)
- 22: [22_AS-10-alertmanager-telegram-resolved.webp](../../tests/evidence/W8/22_AS-10-alertmanager-telegram-resolved.png)
- 23: [23_AS-10-telegram-firing.webp](../../tests/evidence/W8/23_AS-10-telegram-firing.png)
- 24: [24_AS-10-telegram-resolved.webp](../../tests/evidence/W8/24_AS-10-telegram-resolved.png)
- 25: [25_HB-2-prometheus-down-firing.webp.webp](../../tests/evidence/W8/25_HB-2-prometheus-down-firing.webp.png)
- 26: [26_HB-2-prometheus-down-resolved.webp.webp](../../tests/evidence/W8/26_HB-2-prometheus-down-resolved.webp.png)
