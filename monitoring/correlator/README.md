# Correlator — Alertmanager webhook v4

Correlator nhận cảnh báo qua Flask, chuẩn hóa payload và dùng topology để gom các lần phát sinh liên quan thành incident. SCRUM-91 cung cấp receiver, SCRUM-92 quản lý vòng đời incident và SCRUM-95 cung cấp resolver R1–R5.

## HTTP API

| Phương thức | Đường dẫn | Chức năng |
| --- | --- | --- |
| POST | `/webhook` | Nhận JSON Alertmanager có `version: "4"` và mảng `alerts`. Trả kết quả theo từng alert. |
| GET | `/health` | Kiểm tra Flask app đang phản hồi. |
| GET | `/metrics` | Metrics Prometheus cho receiver, incident và kết quả gửi thông báo. |

Webhook chuẩn hóa từng alert theo cấu trúc 13 trường dùng chung. Khi chạy app mặc định, topology được tải từ `topology.yml`. Runtime chỉ nhận các kết quả `located`. Kết quả `skipped` giữ payload gốc và lý do bỏ qua. Ví dụ `MySQLExporterCannotConnect` trả `excluded_alert` và không mở incident. `MySQLUnavailable` vẫn được tương quan theo quy tắc R3 khi đủ điều kiện.

## Vòng đời theo RD-3 v0.4

- Khóa `(fingerprint, startsAt)` phân biệt từng lần phát sinh. Sau khi incident đóng, khóa được giữ thêm **600 giây** trong bộ nhớ để chặn firing gửi lại.
- Cửa sổ gom là **60 giây** từ firing đầu tiên. Trong cửa sổ, các alert liên quan theo host, site/rack hoặc phụ thuộc dịch vụ có thể gom chung. Sau khi đã gửi tin, alert đến muộn chỉ nhập vào incident nếu nguyên nhân đã báo giải thích được alert đó.
- Poller kiểm tra deadline mỗi giây khi chạy bằng `python -m monitoring.correlator.app`. Resolver R1–R5 xác định nguyên nhân tại deadline.
- Sau resolved cuối, incident đóng. Nếu tin sự cố đã gửi thành công, workflow gửi tin khôi phục. Nếu sự cố đã tự khôi phục trước deadline, workflow gửi một tin gộp tại deadline. Nếu tin sự cố vẫn chưa gửi được khi incident đóng, workflow chuyển sang tin gộp.
- Mỗi thông báo được thử lại tối đa **3 lần** sau lần lỗi đầu, cách lần lỗi trước **5, 15 và 45 giây**. Retry được lên lịch trong poller. Một incident đóng có một bản ghi JSONL với kết quả gửi.
- Cửa sổ nhận diện firing replay là **300 giây sau khi khởi động**. Nó được tính riêng với 600 giây giữ khóa sau khi incident đóng.

## Chạy từ thư mục gốc repo

```bash
python -m pip install -r monitoring/correlator/requirements.txt
python -m monitoring.correlator.app
```

Địa chỉ mặc định là `http://127.0.0.1:5001`. Có thể đặt `CORRELATOR_INCIDENT_LOG` để chọn nơi ghi log. Mặc định log nằm ở `monitoring/correlator/incidents.jsonl`. Bản chạy phát triển dùng console làm đầu ra thông báo.

## Kiểm thử và bàn giao

```bash
python -m pip install -r monitoring/correlator/requirements-dev.txt
python -m pytest monitoring/correlator/tests -q -p no:cacheprovider
```

Bản tích hợp PR #65 và bộ lọc AS-07 đạt **223 test pass** trong lượt chụp minh chứng Windows. Các nhóm bao phủ CR-6, CR-7, retry, khóa đã đóng và AS-07 qua webhook/resolver. Smoke HTTP CR-1 trên bản RD-3 v0.4 ghi nhận R2 sau **60,5 giây** và mã thoát 0.

- [Tài liệu triển khai SCRUM-92, checklist và minh chứng](../../docs/contributions/n3-3a-scrum-92-incident-correlation.md)
- [README topology](README-topology.md)
- [README resolver R1–R5](README-rules.md)
- [Chi tiết vận hành SCRUM-92](README-SCRUM-92.md)

Topology và resolver do N3-3B phụ trách. Route Alertmanager C3 thuộc N3-3C tuần 10. Kiểm thử phân loại AS-07 qua HTTP xác nhận kết quả `skipped` và việc không mở incident. Chuyển tiếp Telegram thật cần được kiểm chứng khi tích hợp đường gửi.
