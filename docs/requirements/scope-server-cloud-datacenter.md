# Phạm vi giám sát Server, Cloud Simulation và Data Center Simulation

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-24  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 02/12/2026  
**Ngày cập nhật:** 08/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – phiên bản 0.2

---

Phạm vi của đề tài do nhóm tự xác định. File này ghi lại phần nhóm triển khai, phần mô phỏng và phần chỉ trình bày lý thuyết.

## 1. Phạm vi

| Lớp                          | Triển khai trên 3 VM                                                            | Mô phỏng trên 3 VM                                                                        | Chỉ trình bày lý thuyết                                        |
| ---------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Server                       | CPU, RAM, ổ đĩa, mạng, uptime, trạng thái kết nối của cả 3 VM                   | –                                                                                         | Máy chủ vật lý, hệ điều hành khác Linux                        |
| Cloud                        | –                                                                               | Target được thêm/bớt qua `file_sd`, Prometheus tự nhận và tự gỡ                           | Nền tảng Cloud thật, API nhà cung cấp, autoscaling, chi phí (thử AWS là hướng mở rộng, xem QĐ-09) |
| Data Center                  | Web (Nginx), Database (MySQL)                                                   | Nhãn `site`, `rack` và file mô hình phụ thuộc; tắt cùng lúc VM2, VM3 để giả lập hỏng rack | Điện, UPS, làm mát, nhiệt độ, phần cứng máy chủ, thiết bị mạng |
| Giám sát hệ thống Monitoring | Lỗi scrape, lỗi gửi thông báo, VM1 ngừng hoạt động (bộ heartbeat chạy trên VM2) | –                                                                                         | Trường hợp VM2 cũng ngừng hoặc mất kết nối Tailscale cùng lúc  |
| Phần nhóm tự viết            | Bộ heartbeat, dịch vụ tương quan cảnh báo, thực nghiệm so sánh số cảnh báo      | Topology cho dịch vụ tương quan là dữ liệu giả lập                                        | Tương quan bằng học máy, tự phát hiện topology                 |

Môi trường: VM1 (giám sát), VM2 (Web) và VM3 (Database); các VM kết nối với nhau qua Tailscale. `hkdn-server` chỉ là môi trường tạm của Nhóm 3 trong Tuần 3–4, từ Tuần 5 dùng VM1 chính thức.

Với Cloud và Data Center, nhóm chỉ mô phỏng hai đặc điểm là target thay đổi liên tục và phân tầng theo rack. Lý do là hai đặc điểm này làm được trên 3 VM, đo được bằng kịch bản, và dùng làm đầu vào cho dịch vụ tương quan. Các đặc điểm khác cần nền tảng hoặc thiết bị thật nên để ở phần lý thuyết (xem bảng so sánh RD-1).

## 2. Quyết định

Mentor không trả lời riêng từng câu hỏi phạm vi nên nhóm tự chốt. QĐ-03 – QĐ-08 thay cho các giả định GĐ-01, GĐ-02, GĐ-03, GĐ-06, GĐ-07. QĐ-07 sửa và QĐ-09, QĐ-10 bổ sung ngày 08/12/2026.

| Mã    | Nội dung                                                                                                                                       |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| QĐ-01 | Gửi thông báo qua Telegram, một kênh                                                                                                           |
| QĐ-02 | Dùng MySQL                                                                                                                                     |
| QĐ-03 | Không dùng nền tảng Cloud thật, chỉ mô phỏng như mục 1                                                                                         |
| QĐ-04 | Data Center chỉ mô phỏng phân tầng rack và phụ thuộc dịch vụ                                                                                   |
| QĐ-05 | Nghiệm thu với 3 máy chủ, target động không tính vào số máy                                                                                    |
| QĐ-06 | Truy vấn thử Database để mở rộng, làm nếu còn thời gian                                                                                        |
| QĐ-07 | Phần tự viết gồm bộ heartbeat và dịch vụ tương quan. Dịch vụ tương quan dùng quy tắc tĩnh theo mô hình phụ thuộc rack → máy → dịch vụ, kèm quan hệ Web phụ thuộc Database. Sửa 08/12/2026: thêm mức rack để kịch bản hỏng rack (mục 1, QĐ-04) chứng minh được việc xác định nguyên nhân gốc |
| QĐ-08 | Vẫn dùng nhãn `environment` để phân loại, nhưng Cloud và Data Center phải có phần mô phỏng như mục 1 chứ không chỉ gắn nhãn. Cách gán nhãn: QĐ-10 |
| QĐ-09 | Cloud thật (thử máy AWS) là hướng mở rộng, xem xét sau đánh giá chéo giữa kỳ. Quyết định làm hay không ở Tuần 10 (03–09/01/2027); nếu làm, mốc dừng 23/01/2027 (trước Chốt tính năng). Không tính vào nghiệm thu (QĐ-05). QĐ-03 giữ nguyên đến khi có quyết định ở Tuần 10 |
| QĐ-10 | Nhãn `environment` gán theo đối tượng được mô phỏng, không theo job: máy chủ (Node Exporter, probe ICMP) là `Server`; Web và Database (probe HTTP, TCP `3306`, MySQL Exporter) là `Data Center Simulation`; chỉ target động `file_sd` là `Cloud Simulation`. Chi tiết ở `baseline.md` mục 2.5 |

## 3. Lưu ý khi viết báo cáo và demo

| Nên viết                                                                    | Tránh viết                                   |
| --------------------------------------------------------------------------- | -------------------------------------------- |
| Mô phỏng việc máy Cloud được thêm/bớt liên tục                              | Hệ thống giám sát được Cloud                 |
| Mô phỏng phân tầng site/rack để thử tương quan cảnh báo                     | Giám sát Data Center, giám sát điện, làm mát |
| Phát hiện được khi máy giám sát ngừng, trừ khi VM2 cũng ngừng hoặc mất mạng | Hệ thống tự giám sát hoàn toàn               |
| Dịch vụ tương quan xác định đúng nguyên nhân gốc trên topology giả lập      | Giảm X% cảnh báo ở Data Center thực tế       |
| 3 máy chủ và các target động chạy trên 3 máy đó                             | Tính target động là máy chủ                  |
| Cloud thật là hướng mở rộng, xem xét sau giữa kỳ (QĐ-09)                    | Đã giám sát được Cloud thật (khi chưa làm)   |

## 4. Việc cần kiểm tra

| Mã    | Nội dung                                                                                                                                                                                                                         | Người kiểm tra                                                                           | Hạn              |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | ---------------- |
| GĐ-16 | Mỗi target động là một Node Exporter chạy thêm trên VM2 hoặc VM3 ở cổng khác (9101, 9102...). Vì chạy chung máy nên số liệu giống nhau, chỉ dùng để thử việc tự nhận và tự gỡ target                                             | Nhóm 2                                                                                   | Tuần 6           |
| GĐ-17 | VM2 gọi được API Alertmanager trên VM1. Nếu không được thì bộ heartbeat phải làm theo cách khác                                                                                                                                  | 3A                                                                                       | Đã đóng 07/12: VM2 gọi được API (#40 ảnh 13)       |
| P-26  | Khi gỡ target khỏi `file_sd`, cảnh báo đang mở sẽ chuyển sang resolved và Telegram báo đã khôi phục, trong khi thực tế máy đã bị gỡ. Cần cách phân biệt gỡ chủ động với máy bị chết                                              | Nhóm 1                                                                                   | Tuần 6           |
| P-27  | Topology chỉ có 1 site, 2 rack, 3 máy nên kết quả tương quan có thể bị đánh giá là đơn giản. Báo cáo chỉ nên kết luận là cơ chế chạy đúng, không kết luận về hiệu quả ở quy mô lớn                                               | Nhóm 1                                                                                   | Khi viết báo cáo |
| P-28  | Các VM chạy trên máy tính cá nhân của thành viên. Máy nào tắt hoặc mất Tailscale thì mất VM trên máy đó; soak test 24–48 giờ và buổi demo cần các máy bật liên tục. Thời gian đi qua Tailscale cũng cộng vào thời gian thông báo | Leader thống nhất lịch bật máy với chủ máy; Nhóm 4 đo độ trễ Tailscale khi chốt baseline | Tuần 6           |
| P-29  | Đồng hồ trên máy giám sát từng bị lệch lại sau khi khởi động lại (ghi nhận ở PR #22). Lệch giờ làm sai số đo thời gian cảnh báo                                                                                                  | Nhóm 2 kiểm tra đồng bộ giờ trên cả 3 VM sau khi chuyển sang VM1                         | Đã đóng: chrony đồng bộ cả 3 VM, lệch < 1 ms (#39)           |

## 5. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                              |
| ---------- | --------- | ------------------------------------------------------------------------------------- |
| 03/12/2026 | 0.1       | Tạo tài liệu: phạm vi theo từng lớp; ghi nhận môi trường thực tế (kết nối Tailscale). |
| 08/12/2026 | 0.2       | Sửa QĐ-07 (tương quan theo rack → máy → dịch vụ); thêm QĐ-09 (Cloud thật là hướng mở rộng sau giữa kỳ) và QĐ-10 (quy ước nhãn `environment` theo đối tượng mô phỏng); đóng GĐ-17, P-29. |