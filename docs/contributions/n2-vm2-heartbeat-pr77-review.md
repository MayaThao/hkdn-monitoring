# SCRUM-104 – Bổ sung kết quả sau review PR #77

Mai Trần Thu Sương · Nhóm 2 · VM2 – Web Server · Cập nhật 23/12/2026

Tài liệu bổ sung cho [hướng dẫn triển khai Heartbeat trên VM2](n2-vm2-heartbeat-telegram-deployment.md) theo nhận xét của nhóm trưởng. Các kết quả dưới đây áp dụng cho bản RD-2 v0.7 chạy tại /opt/hkdn-monitoring.

## 1. Đồng bộ mã nguồn với PR #67

Sau khi merge origin/main, đã chọn phiên bản từ nhánh chính cho bốn file xung đột add/add gồm heartbeat_runner.py, metrics_writer.py, telegram_notifier.py và test_metrics_writer.py. Mã Python dùng chung thuộc PR #67. Phạm vi PR #77 gồm heartbeat-runner.service, heartbeat.env.example, .gitignore, tài liệu và minh chứng.

## 2. Chuyển service sang tài khoản hệ thống

Trên VM2, `heartbeat-runner.service` chạy với `User=heartbeat` và `Group=heartbeat`. Tài khoản sử dụng shell `/usr/sbin/nologin`. Bản sao unit trước khi chuyển tài khoản được lưu tại `/etc/systemd/system/heartbeat-runner.service.bak.20261221_120516`.

### 2.1. Phân quyền tài khoản hệ thống

Tài khoản `heartbeat` được sử dụng để vận hành Heartbeat Runner với các quyền phục vụ hoạt động của service.

| Nội dung kiểm tra | Kết quả |
|---|---|
| Tài khoản heartbeat đọc được mã nguồn | PASS |
| Tài khoản heartbeat có quyền ghi thư mục metrics | PASS |
| Tài khoản prometheus đọc được heartbeat.prom | PASS |
| Tài khoản heartbeat truy cập được thư mục overrides | PASS |

Thư mục `/var/lib/heartbeat/overrides` đã được chuyển sang chủ sở hữu `heartbeat:heartbeat`, quyền `0750`. Tài khoản `heartbeat` có thể truy cập và liệt kê nội dung thư mục.

### 2.2. Bảo vệ file cấu hình Telegram

Ngày 23/12/2026, đã thu hồi ACL cấp quyền đọc trực tiếp file môi trường và quyền đi qua thư mục cấu hình của tài khoản `heartbeat`.

| Đường dẫn | Owner | Group | Permission |
|---|---|---|---|
| `/etc/heartbeat` | root | root | 0700 |
| `/etc/heartbeat/heartbeat.env` | root | root | 0600 |

Systemd nạp biến môi trường thông qua `EnvironmentFile=/etc/heartbeat/heartbeat.env` với quyền root và truyền các biến môi trường cho tiến trình Heartbeat Runner.

Minh chứng Hình 48 ghi nhận cấu hình phân quyền trước khi điều chỉnh. Kết quả sau khi thu hồi quyền được ghi nhận tại Hình 60–62.

| Nội dung kiểm tra | Kết quả |
|---|---|
| File heartbeat.env thuộc root:root, quyền 0600 | PASS |
| Tài khoản heartbeat không đọc trực tiếp được file môi trường | PASS |
| Tài khoản heartbeat không ghi trực tiếp được file môi trường | PASS |
| Heartbeat Runner khởi động lại thành công | PASS |
| Service chạy với User=heartbeat và Group=heartbeat | PASS |
| Kiểm tra kết nối Telegram bằng getMe | PASS |
| Node Exporter thu thập metrics không phát sinh lỗi textfile | PASS |

Sau khi restart lúc 15:08:57 ngày 23/12/2026 (UTC+7), service hoạt động với PID 4748, `ActiveState=active`, `SubState=running`, `NRestarts=0` và trạng thái `enabled`.

Hai lần đọc metrics lúc 15:09:50 và 15:10:30 ghi nhận:

| Metric | Lần 1 | Lần 2 |
|---|---|---|
| heartbeat_last_check_timestamp_seconds | 1798013378.935985 | 1798013413.957083 |
| heartbeat_status | 0 | 0 |
| heartbeat_alerting_enabled | 0 | 0 |
| heartbeat_telegram_up | 1 | 1 |
| heartbeat_telegram_failures_total | 0 | 0 |

Timestamp tăng khoảng 35,02 giây. Node Exporter trả về `node_textfile_scrape_error 0`.

Trong thời gian kiểm tra, Tailscale ghi nhận VM1 offline và truy vấn Alertmanager timeout. Heartbeat Runner ghi nhận `UNREACHABLE`, tương ứng với `heartbeat_status 0`. Không ghi nhận lỗi `Permission denied` trong các chu kỳ đã kiểm tra sau restart.

Kết quả xác nhận Heartbeat Runner tiếp tục hoạt động và cập nhật metrics sau khi thu hồi quyền đọc trực tiếp file môi trường. Phiên kiểm tra này chưa xác nhận gửi thông báo Incident/Recovery đầu cuối.

### 2.3. Chuẩn hóa quyền thư mục metrics

Ngày 23/12/2026, đã chuyển chủ sở hữu thư mục metrics từ tài khoản `suong` sang tài khoản hệ thống `heartbeat` và loại bỏ ACL riêng dư thừa của tài khoản này trên thư mục metrics.

| Đường dẫn | Owner | Group | Permission |
|---|---|---|---|
| `/var/lib/heartbeat/metrics` | heartbeat | prometheus | 0750 |
| `/var/lib/heartbeat/metrics/heartbeat.prom` | heartbeat | heartbeat | 0644 |

| Nội dung kiểm tra | Kết quả |
|---|---|
| Tài khoản heartbeat có quyền ghi thư mục metrics | PASS |
| Tài khoản prometheus đọc được heartbeat.prom | PASS |
| Tài khoản prometheus không có quyền ghi thư mục metrics | PASS |
| Heartbeat Runner duy trì trạng thái active | PASS |

Sau khi chuẩn hóa quyền thư mục metrics, hai lần truy vấn Node Exporter lúc 15:18:42 và 15:19:23 ngày 23/12/2026 (UTC+7) ghi nhận `heartbeat_last_check_timestamp_seconds` tăng khoảng 35,72 giây. Node Exporter tiếp tục cung cấp đầy đủ 5 metric Heartbeat, `node_textfile_scrape_error=0` và Heartbeat Runner duy trì trạng thái `active`.

**Minh chứng:** Hình 63–64.

## 3. Phiên bản và kết quả kiểm thử hiện hành

Mốc áp dụng cho mục V của PR #77 là 88bfe55 – 167/167 PASS. Mốc 99d066d và 149/149 thuộc đợt kiểm thử trước, được giữ trong minh chứng lịch sử.

Từ thư mục gốc repository trên Windows, chạy python -m pytest monitoring/heartbeat/ -q sau merge. Kết quả là 167 passed, 13 subtests passed in 1.62s. Lệnh git merge-base --is-ancestor 88bfe55 HEAD trả về mã 0.

## 4. Kiểm thử tự phục hồi trên VM2


| Kịch bản | Kết quả ghi nhận | Thời gian phục hồi |
|---|---|---|
| SIGKILL tiến trình chính | PID 3347 → 3883, NRestarts 0 → 1 | 10,408 giây |
| Reboot VM2 | Boot ID thay đổi, PID 1029, NRestarts 0 | 16,224 giây |

Thời gian phục hồi sau SIGKILL được đo đến lần phát hiện PID mới và service active. Thời gian sau reboot được tính từ lúc boot theo ActiveEnterTimestampMonotonic=16224410 µs.

Sau cả hai phép thử, timestamp tiếp tục tăng, Node Exporter xuất đủ 5 metrics Heartbeat và node_textfile_scrape_error=0. Tại thời điểm đo, heartbeat_alerting_enabled=0. Hai phép thử này chưa xác nhận gửi cảnh báo Incident/Recovery thực tế.

## 5. Định dạng file môi trường mẫu

Đã bổ sung ký tự xuống dòng cuối file monitoring/heartbeat/heartbeat.env.example sau TELEGRAM_CHAT_ID=. Hai biến Telegram trong file mẫu vẫn để trống.

## Minh chứng bổ sung

Số thứ tự trong bảng chỉ áp dụng cho đợt review này. Hình 57–59 sử dụng lại minh chứng kiểm thử ngày 23/12/2026 của PR #92, được đánh số theo tài liệu này.

| STT | Minh chứng | Nội dung |
|---|---|---|
| 01 | [46-heartbeat-post-merge-regression-167-passed.png](../../infra/evidence/week7-vm2-heartbeat-telegram/46-heartbeat-post-merge-regression-167-passed.png) | Hồi quy sau merge |
| 02 | [47-vm2-heartbeat-system-user-creation.png](../../infra/evidence/week7-vm2-heartbeat-telegram/47-vm2-heartbeat-system-user-creation.png) | Tạo tài khoản hệ thống |
| 03 | [48-vm2-heartbeat-system-user-permissions.png](../../infra/evidence/week7-vm2-heartbeat-telegram/48-vm2-heartbeat-system-user-permissions.png) | Kiểm tra quyền |
| 04 | [49-vm2-heartbeat-system-user-service-verification.png](../../infra/evidence/week7-vm2-heartbeat-telegram/49-vm2-heartbeat-system-user-service-verification.png) | Xác minh tài khoản chạy service |
| 05 | [50-vm2-heartbeat-metrics-after-user-migration.png](../../infra/evidence/week7-vm2-heartbeat-telegram/50-vm2-heartbeat-metrics-after-user-migration.png) | Metrics sau chuyển tài khoản |
| 06 | [51-vm2-heartbeat-kill-auto-restart-recovery-time.png](../../infra/evidence/week7-vm2-heartbeat-telegram/51-vm2-heartbeat-kill-auto-restart-recovery-time.png) | Thời gian phục hồi sau SIGKILL |
| 07 | [52-vm2-heartbeat-metrics-after-kill-recovery.png](../../infra/evidence/week7-vm2-heartbeat-telegram/52-vm2-heartbeat-metrics-after-kill-recovery.png) | Metrics sau SIGKILL |
| 08 | [53-vm2-heartbeat-before-reboot-verification.png](../../infra/evidence/week7-vm2-heartbeat-telegram/53-vm2-heartbeat-before-reboot-verification.png) | Trạng thái trước reboot |
| 09 | [54-vm2-heartbeat-reboot-auto-start-time.png](../../infra/evidence/week7-vm2-heartbeat-telegram/54-vm2-heartbeat-reboot-auto-start-time.png) | Thời gian tự khởi động |
| 10 | [55-vm2-heartbeat-metrics-after-reboot.png](../../infra/evidence/week7-vm2-heartbeat-telegram/55-vm2-heartbeat-metrics-after-reboot.png) | Metrics sau reboot |
| 11 | [56-vm2-heartbeat-overrides-permission-verification.png](../../infra/evidence/week7-vm2-heartbeat-telegram/56-vm2-heartbeat-overrides-permission-verification.png) | Xác minh chủ sở hữu và quyền truy cập thư mục overrides của tài khoản heartbeat |
| 12 | [57-vm2-heartbeat-pause-until-creation.png](../../infra/evidence/week7-vm2-heartbeat-telegram/57-vm2-heartbeat-pause-until-creation.png) | Tạo file pause-until với quyền root:root 0644 và xác nhận quyền đọc |
| 13 | [58-vm2-heartbeat-override-activated-journal.png](../../infra/evidence/week7-vm2-heartbeat-telegram/58-vm2-heartbeat-override-activated-journal.png) | Xác nhận journal ghi nhận Override activated |
| 14 | [59-vm2-heartbeat-pause-until-removal.png](../../infra/evidence/week7-vm2-heartbeat-telegram/59-vm2-heartbeat-pause-until-removal.png) | Xóa file thử nghiệm và xác nhận Heartbeat Runner vẫn hoạt động |
| 15 | [60-vm2-heartbeat-environment-permission-revocation.png](../../infra/evidence/week7-vm2-heartbeat-telegram/60-vm2-heartbeat-environment-permission-revocation.png) | Thu hồi quyền đọc trực tiếp file môi trường và xác nhận quyền 0600 |
| 16 | [61-vm2-heartbeat-service-after-env-permission-revocation.png](../../infra/evidence/week7-vm2-heartbeat-telegram/61-vm2-heartbeat-service-after-env-permission-revocation.png) | Xác nhận Heartbeat Runner hoạt động sau restart |
| 17 | [62-vm2-heartbeat-metrics-after-env-permission-revocation.png](../../infra/evidence/week7-vm2-heartbeat-telegram/62-vm2-heartbeat-metrics-after-env-permission-revocation.png) | Kiểm tra cập nhật metrics và trạng thái Telegram sau restart |
| 18 | [63-vm2-heartbeat-metrics-ownership-verification.png](../../infra/evidence/week7-vm2-heartbeat-telegram/63-vm2-heartbeat-metrics-ownership-verification.png) | Xác nhận chủ sở hữu và quyền truy cập thư mục metrics |
| 19 | [64-vm2-heartbeat-metrics-update-after-ownership-change.png](../../infra/evidence/week7-vm2-heartbeat-telegram/64-vm2-heartbeat-metrics-update-after-ownership-change.png) | Xác nhận metrics tiếp tục cập nhật sau khi chuẩn hóa quyền thư mục metrics |
