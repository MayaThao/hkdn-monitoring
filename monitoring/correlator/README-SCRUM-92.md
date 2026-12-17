# SCRUM-92 — Vòng đời sự cố tương quan

Correlator nhận Alertmanager webhook v4 tại `POST /webhook`. Topology phân loại cảnh báo trước khi đưa kết quả `located` vào runtime; cảnh báo bị bỏ qua hoặc sai dữ liệu vẫn có kết quả riêng trong HTTP response.

- Trạng thái trong bộ nhớ dùng khóa `(fingerprint, startsAt)`. Trong 300 giây sau khi sự cố đóng, firing gửi lại cùng khóa được bỏ qua. Cùng fingerprint với `startsAt` mới vẫn là lần phát sinh khác.
- Firing đầu tiên bắt đầu cửa sổ gom 60 giây. Các cảnh báo liên quan được nhóm theo máy, rack hoặc quan hệ phụ thuộc dịch vụ. Khi hết cửa sổ, runtime dùng topology và resolver R1–R5 để xác định nguyên nhân và ảnh hưởng.
- Cảnh báo liên quan đến muộn được bổ sung vào incident đang mở. Sau lần resolved cuối, workflow đóng incident và ghi một dòng JSONL. Tin khôi phục chỉ được gửi nếu tin sự cố đã gửi thành công. Đây là chính sách đang chờ My xác nhận.
- Khi một alert khớp nhiều incident còn trong cửa sổ, Correlator gộp chúng và giữ ID cùng deadline của incident mở sớm nhất. Nếu đã có incident phát thông báo, các incident khớp còn trong cửa sổ được nhập vào incident đó. Những incident đã phát thông báo riêng giữ lịch sử riêng.
- Trong 300 giây đầu sau khi khởi động, firing có `startsAt` trước lúc khởi động được xem là dấu hiệu replay. Nếu incident chứa alert replay trước lúc phát thông báo, nội dung ghi rõ sự cố được dựng lại. Webhook v4 không có cờ replay. Cửa sổ chống gửi lặp sau khi đóng được tính riêng, trong cùng tiến trình.
- `GET /metrics` công bố `correlator_alerts_received_total`, `correlator_incidents_total`, `correlator_notifications_sent_total`, `correlator_notification_failures_total` và `correlator_open_incidents`.

## Chạy và kiểm tra

Chạy từ thư mục gốc repo trong môi trường đã cài dependency của cả receiver SCRUM-91 và resolver SCRUM-95.

```sh
python -m pip install -r monitoring/correlator/requirements-dev.txt
python -m pytest monitoring/correlator/tests -q
python -m monitoring.correlator.app
```

Service kiểm tra deadline mỗi giây, kể cả khi không có webhook mới. Cấu hình `CORRELATOR_INCIDENT_LOG` để chọn đường dẫn JSONL. Mặc định là `monitoring/correlator/incidents.jsonl`, cạnh `app.py`. Khi chạy thử, thông báo và số lần chuyển thành công tương ứng với đầu ra console. Kết nối Telegram và route C3 thuộc phần tích hợp của N3-3C.

Test `tests/test_correlation_app_startup.py` chạy qua Flask app mặc định, dùng resolver thật cho CR1 và tiến đồng hồ đến mốc 60 giây. Test kiểm tra qua HTTP response, metrics, thông báo console và JSONL. Bộ test hồi quy bổ sung kiểm tra ba POST Web/Database, firing lặp sau khi đóng và hai trường hợp không có tin sự cố gửi thành công.

Xem [tài liệu bàn giao SCRUM-92](../../docs/contributions/n3-3a-scrum-92-incident-correlation.md) để đối chiếu bộ minh chứng gốc `e265922`, kết quả 213 test Windows của bản sửa `81e0008` và phần AS-07 còn phụ thuộc PR #65.
