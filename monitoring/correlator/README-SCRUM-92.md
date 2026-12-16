# SCRUM-92 — Vòng đời sự cố tương quan

Correlator nhận Alertmanager webhook v4 tại `POST /webhook`. Topology phân loại cảnh báo trước khi đưa kết quả `located` vào runtime; cảnh báo bị bỏ qua hoặc sai dữ liệu vẫn có kết quả riêng trong HTTP response.

- Trạng thái trong bộ nhớ dùng khóa `(fingerprint, startsAt)`. Firing lặp không thêm cảnh báo; cùng fingerprint với `startsAt` mới được xem là lần phát sinh mới.
- Firing đầu tiên bắt đầu cửa sổ gom 60 giây. Các cảnh báo liên quan được nhóm theo máy, rack hoặc quan hệ phụ thuộc dịch vụ. Khi hết cửa sổ, runtime dùng topology và resolver R1–R5 để xác định nguyên nhân và ảnh hưởng.
- Cảnh báo liên quan đến muộn được bổ sung vào incident đang mở. Incident đóng sau lần resolved cuối. Nếu đã phát thông báo sự cố thành công, workflow phát một thông báo khôi phục và ghi một dòng JSONL khi đóng.
- Trong 300 giây đầu sau khi khởi động, firing có `startsAt` trước lúc khởi động được xem là dấu hiệu replay. Khi firing này mở incident, nội dung thông báo ghi rõ sự cố được dựng lại. Webhook v4 không có cờ replay.
- `GET /metrics` công bố `correlator_alerts_received_total`, `correlator_incidents_total`, `correlator_notifications_sent_total`, `correlator_notification_failures_total` và `correlator_open_incidents`.

## Chạy và kiểm tra

Chạy từ thư mục gốc repo trong môi trường đã cài dependency của cả receiver SCRUM-91 và resolver SCRUM-95.

```sh
python -m pip install -r monitoring/correlator/requirements-dev.txt
python -m pytest monitoring/correlator/tests -q
python -m monitoring.correlator.app
```

Service kiểm tra deadline mỗi giây, kể cả khi không có webhook mới. Cấu hình `CORRELATOR_INCIDENT_LOG` để chọn đường dẫn JSONL. Mặc định là `monitoring/correlator/incidents.jsonl`, cạnh `app.py`. Khi chạy thử, thông báo và số lần chuyển thành công tương ứng với đầu ra console. Kết nối Telegram và route C3 thuộc phần tích hợp của N3-3C.

Test `tests/test_correlation_app_startup.py` chạy qua Flask app mặc định, dùng resolver thật cho CR1 và tiến đồng hồ đến mốc 60 giây. Test kiểm tra qua HTTP response, metrics, thông báo console và JSONL.
