# SCRUM-104 – Bổ sung kết quả sau review PR #77

Mai Trần Thu Sương · Nhóm 2 · VM2 – Web Server · 21/12/2026

Tài liệu bổ sung cho [hướng dẫn triển khai Heartbeat trên VM2](n2-vm2-heartbeat-telegram-deployment.md) theo nhận xét của nhóm trưởng. Các kết quả dưới đây áp dụng cho bản RD-2 v0.7 chạy tại /opt/hkdn-monitoring.

## 1. Đồng bộ mã nguồn với PR #67

Sau khi merge origin/main, đã chọn phiên bản từ nhánh chính cho bốn file xung đột add/add gồm heartbeat_runner.py, metrics_writer.py, telegram_notifier.py và test_metrics_writer.py. Mã Python dùng chung thuộc PR #67. Phạm vi PR #77 gồm heartbeat-runner.service, heartbeat.env.example, .gitignore, tài liệu và minh chứng.

## 2. Chuyển service sang tài khoản hệ thống

Trên VM2, heartbeat-runner.service chạy với User=heartbeat và Group=heartbeat. Tài khoản sử dụng shell /usr/sbin/nologin. Bản sao unit trước khi chuyển tài khoản được lưu tại /etc/systemd/system/heartbeat-runner.service.bak.20261221_120516.

Cả 5 kiểm tra quyền đều đạt. Tài khoản heartbeat đọc được file môi trường /etc/heartbeat/heartbeat.env, không ghi được file này, đọc được mã nguồn và tạo được file trong /var/lib/heartbeat/metrics. Tài khoản prometheus đọc được heartbeat.prom.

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

Số thứ tự trong bảng chỉ áp dụng cho đợt review này. Tên file giữ nguyên theo ảnh đã chụp trên máy VM2 và Windows.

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
