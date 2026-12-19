# SCRUM-92 — Vòng đời sự cố tương quan

- Khóa `(fingerprint, startsAt)` phân biệt từng lần phát sinh. Sau khi sự cố đóng, giữ khóa trong **600 giây** để bỏ qua firing gửi lại. Cửa sổ nhận diện firing replay sau khi khởi động là **300 giây**.
- Trong cửa sổ **60 giây**, Correlator gom alert liên quan theo host, rack hoặc quan hệ phụ thuộc. Nếu nhiều incident trong cửa sổ cùng khớp thì gộp chúng và giữ deadline sớm nhất.
- Resolver xét mọi alert từng firing. Sau khi hết cửa sổ và chốt nguyên nhân, chỉ ghép alert được nguyên nhân đã chốt giải thích. Cơ chế này áp dụng cả khi tin cũ còn chờ thử lại hoặc đã gửi thất bại hết lượt.
- Incident đóng khi alert cuối cùng resolved. Nếu tin sự cố đã gửi thành công thì phát tin khôi phục. Nếu chưa gửi được, hủy retry tin cũ và phát tin gộp, tại deadline nếu sự cố đóng trước khi hết cửa sổ.
- Mỗi tin thử lần đầu và tối đa ba retry sau **5, 15 và 45 giây**. Sau bốn lần lỗi, `correlator_notification_failures_total` tăng một lần. Kết quả gửi thành công và các lần resolved được ghi trong JSONL của từng incident.
- Alert AS-07 warning bị loại khỏi tương quan. Nếu lọt vào webhook, payload gốc được chuyển tiếp qua bộ gửi đã cấu hình và không tạo incident. Khi thử trên console vẫn có thể xác nhận luồng. Kiểm chứng Telegram thật thuộc phiên tích hợp C3.

Chạy từ thư mục gốc repo.

```sh
python -m pip install -r monitoring/correlator/requirements-dev.txt
python -m pytest monitoring/correlator/tests -q
python -m monitoring.correlator.app
```

Xem [cấu hình Correlator](README.md) và [báo cáo SCRUM-92 kèm minh chứng](../../docs/contributions/n3-3a-scrum-92-incident-correlation.md).
