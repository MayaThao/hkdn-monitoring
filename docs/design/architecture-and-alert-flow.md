# Kiến trúc hệ thống và luồng cảnh báo

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-65  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 04/12/2026  
**Ngày cập nhật:** 08/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – phiên bản 0.2

---

Tài liệu gồm ba sơ đồ: thành phần triển khai trên 3 VM, luồng một cảnh báo từ lúc có sự cố đến khi Telegram nhận tin, và cách hệ thống tự phát hiện khi VM Monitoring ngừng. Sau đó là quy ước lưu trữ, bảo mật và các điểm nghẽn.

Sơ đồ vẽ bằng draw.io, file trong `diagrams/` là ảnh PNG có kèm dữ liệu sơ đồ nên mở lại bằng draw.io để sửa được.

Nguồn: `scope-server-cloud-datacenter.md`, `baseline.md`, `alert-scenarios.md`. Mọi tham số lấy từ `baseline.md`; khi baseline đổi thì sửa tài liệu này theo.

Trong sơ đồ, đường liền là phần đang chạy ở Tuần 5; đường nét đứt là phần sẽ thêm sau, tuần cụ thể theo bảng phân công.

## 1. Thành phần triển khai

![Thành phần triển khai](diagrams/1-thanh-phan-trien-khai.drawio.png)

Ba VM nối với nhau qua Tailscale. Mọi kết nối giám sát đi từ VM1 tới VM2 và VM3, trừ bộ kiểm tra heartbeat đi theo chiều ngược lại.

Mỗi cảnh báo chỉ đi một đường tới Telegram: AS-04, AS-05, AS-07, AS-09 đi qua dịch vụ tương quan và được gộp thành một tin cho mỗi sự cố; các cảnh báo còn lại Alertmanager gửi thẳng. Bảng định tuyến ở `rd2-rd3-specification.md` mục 4.9.

### Cổng và hướng kết nối

| Cổng | Dịch vụ         | Nằm trên | Ai truy cập                  | Ghi chú                                          |
| ---- | --------------- | -------- | ---------------------------- | ------------------------------------------------ |
| 9090 | Prometheus      | VM1      | Grafana, người vận hành      |                                                  |
| 9093 | Alertmanager    | VM1      | Prometheus, bộ heartbeat VM2 | Bộ heartbeat chỉ đọc `/api/v2/alerts`            |
| 3000 | Grafana         | VM1      | Người vận hành               |                                                  |
| 9100 | Node Exporter   | VM1–VM3  | Prometheus                   | Job `node`                                       |
| 9104 | mysqld_exporter | VM3      | Prometheus                   | Job `mysql`                                      |
| 9115 | Blackbox        | VM1      | Prometheus                   | Tuần 6. Job `blackbox-icmp/http/tcp`             |
| 80   | Nginx           | VM2      | Blackbox, người dùng thử     |                                                  |
| 3306 | MySQL           | VM3      | Blackbox, mysqld_exporter    | `bind 0.0.0.0`, ufw chỉ cho IP Tailscale của VM1 |

Tên job và nhãn (`host`, `environment`, `scenario`, `role`) theo `baseline.md` mục 2.5.

## 2. Luồng một cảnh báo

Ví dụ AS-01 CPU cao trên VM2. Các tình huống và VM khác đi theo cùng luồng, chỉ khác nguồn số liệu ở bước đầu (Node Exporter, mysqld_exporter, hoặc Blackbox từ Tuần 6). Các mốc thời gian lấy từ `baseline.md` (BL-01, BL-02, BL-03, BL-17).

![Luồng một cảnh báo](diagrams/2-luong-canh-bao.drawio.png)

Hai khoảng thời gian dùng để nghiệm thu:

- **Detection Time** = `t_detect − t0`, phụ thuộc scrape, evaluation và `for`.
- **Notification Time** = `t_notify − t0`, cộng thêm `group_wait` và thời gian Telegram giao tin.

Giới hạn tối đa cho từng tình huống ở `baseline.md` mục 5.

## 3. Phát hiện khi VM Monitoring ngừng

Prometheus và Alertmanager cùng nằm trên VM1. Nếu VM1 ngừng thì không còn ai gửi cảnh báo, nên cần một bên ngoài VM1 kiểm tra (NFR-13).

![Phát hiện khi VM Monitoring ngừng](diagrams/3-phat-hien-vm1-ngung.drawio.png)

Watchdog trên VM1 chỉ chứng minh Prometheus → Alertmanager còn chạy. Việc phát hiện VM1 ngừng là của bộ kiểm tra trên VM2, gửi thẳng tới Telegram, không đi qua Alertmanager.

Bộ kiểm tra không chỉ xem có Watchdog hay không: Watchdog còn trong API khoảng 4 phút sau khi Prometheus dừng (ảnh 13 của PR #40). Logic kiểm tra theo `updatedAt` và số lần thất bại liên tiếp ở `rd2-rd3-specification.md` mục 3.3, 3.4.

## 4. Lưu trữ và bảo mật tối thiểu

Hai phần này chưa có tiêu chí nghiệm thu riêng (AC 0.3 mục 8.3), nên ghi ở đây để các nhóm cấu hình giống nhau. Các dòng có ghi "đề xuất" chờ Nhóm 2, Nhóm 3 xác nhận khi cài.

| Nội dung                         | Cách làm                                                                                                       | Yêu cầu        | Phụ trách |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------- | --------- |
| Dữ liệu Prometheus               | Lưu trên ổ VM1, giữ 15 ngày (BL-14). Ghi lại đường dẫn thư mục dữ liệu thực tế khi cài                         | NFR-06, NFR-16 | 3A        |
| Dữ liệu Grafana, Alertmanager    | Lưu trên ổ VM1 theo đường dẫn mặc định của gói cài; restart service không mất dashboard, silence               | NFR-16         | 3B, 3C    |
| File cấu hình                    | Toàn bộ cấu hình, rule, provisioning để trong Git và kiểm tra bằng `promtool`, `amtool`                        | AC13           | Nhóm 3    |
| Cổng exporter (9100, 9104)       | ufw chỉ cho IP Tailscale của VM1 truy cập                                                                      | NFR-10         | Nhóm 2    |
| Cổng trên VM1 (9090, 9093, 3000) | Chỉ mở qua Tailscale, không mở ra mạng ngoài (đề xuất)                                                         | NFR-10         | Nhóm 3    |
| Tài khoản mysqld_exporter        | Tài khoản MySQL riêng, chỉ quyền đọc trạng thái (`PROCESS`, `REPLICATION CLIENT`, `SELECT`), không dùng `root` | NFR-10         | Nhóm 2    |
| Telegram token                   | Không đưa lên repo. Để trong file riêng trên VM1, `alertmanager.yml` trỏ tới bằng `bot_token_file`             | NFR-10         | 3C        |
| Mật khẩu Grafana                 | Đổi mật khẩu `admin` mặc định ngay khi cài                                                                     | NFR-10         | 3B        |

## 5. Điểm nghẽn và giới hạn

| Điểm                     | Ảnh hưởng                                                                                | Cách xử lý trong phạm vi đồ án                                                                                                                                                                                                     |
| ------------------------ | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| VM1 là điểm lỗi duy nhất | VM1 ngừng thì mất cả thu thập, cảnh báo và dashboard                                     | Bộ heartbeat trên VM2 (mục 3). Không làm Prometheus dự phòng.                                                                                                                                                                      |
| Phụ thuộc Tailscale      | Tailscale lỗi thì mọi target VM2, VM3 cùng DOWN, dễ nhầm với sự cố thật                  | Dịch vụ tương quan gộp thành một tin (quy tắc R1), nhưng không phân biệt được rack hỏng với mất mạng tới rack nên tin ghi cả hai khả năng (`rd2-rd3-specification.md` mục 4.10). Inhibition hiện tại không gộp được trường hợp này |
| Chỉ có một kênh Telegram | Telegram lỗi thì không nhận được tin, kể cả tin của bộ heartbeat và chính cảnh báo AS-10 | AS-10 theo dõi `alertmanager_notifications_failed_total` nhưng chỉ thấy trên dashboard; không thêm kênh thứ hai                                                                                                                    |
| Blackbox nằm trên VM1    | Probe đo từ VM1, không phải từ phía người dùng                                           | Ghi rõ trong báo cáo: kết quả là góc nhìn từ VM Monitoring                                                                                                                                                                         |

## 6. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                                                                                                                                                                            |
| ---------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 05/12/2026 | 0.1       | Tạo tài liệu: sơ đồ triển khai, luồng cảnh báo, heartbeat, lưu trữ và bảo mật tối thiểu, điểm nghẽn.                                                                                                                                                                                                                                                                |
| 08/12/2026 | 0.2       | Sửa 4 vấn đề đã biết ghi ở PR #36: định tuyến tránh gửi trùng, giới hạn khi Tailscale lỗi, logic heartbeat theo `updatedAt`, giới hạn của AS-10. Chi tiết ở `rd2-rd3-specification.md`. Vẽ lại sơ đồ 1 (định tuyến, sửa nhãn "scrape qua Tailscale", thêm heartbeat ghi textfile) và sơ đồ 3 (hai trường hợp STALE, UNREACHABLE; báo sau 3 lần lỗi; tin khôi phục). |
