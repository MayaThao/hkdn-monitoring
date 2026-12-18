# Kết quả kiểm thử thủ công AS-04, AS-05 và AS-07

**Người thực hiện AS-04:** Nguyễn Ngọc Cẩm Ngò – Nhóm 4
**Nguồn AS-05, AS-07:** Phan Khánh Du, [PR #68 – SCRUM-108](https://github.com/MayaThao/hkdn-monitoring/pull/68) (bản head `0b1de0d76edf8513c9561f50b27702917d926be4`).  
**Mục đích:** Ghi kết quả từng lượt (9 lượt dự kiến), số liệu đo, minh chứng và lỗi để Nhóm 1 đối chiếu Baseline.

## 1. Đối chiếu Baseline và alert rule

Nguồn: [Baseline](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/baseline.md), [alert_rules.yml](https://github.com/MayaThao/hkdn-monitoring/blob/main/monitoring/prometheus/alert_rules.yml), [alertmanager.yml](https://github.com/MayaThao/hkdn-monitoring/blob/main/monitoring/alertmanager/alertmanager.yml).

| AS    | Alert            | Điều kiện                                 | Thời gian duy trì F | X (sự cố đến thông báo)  | W (khắc phục đến thông báo Resolved) |
| ----- | ---------------- | ----------------------------------------- | ------------------- | ------------------------ | ------------------------------------ |
| AS-04 | HostDown         | `probe_success{job="blackbox-icmp"} == 0` | 60 s                | X_HOST = 180 s (BL-13.1) | 240 s (BL-13.10)                     |
| AS-05 | WebServiceDown   | `probe_success{job="blackbox-http"} == 0` | 60 s                | X_WEB = 180 s (BL-13.5)  | 240 s                                |
| AS-07 | MySQLUnavailable | `probe_success{job="blackbox-tcp"} == 0`  | 60 s                | X_DB = 180 s (BL-13.6)   | 240 s                                |

**IH-1:** Trên main hiện có source scenario AS-04, target AS-05/AS-07/AS-09, loại role monitoring và equal host. Đây là thay đổi so với nhận xét lịch sử trong PR #68. Runtime VM1 đã được xác nhận có IH-1; ba lượt chọn đều quan sát AS-05/AS-09 cùng host bị suppressed. Khi VM2 down, HostDown của vm-web cần gửi Telegram; AS-05/AS-09 cùng host có thể vẫn FIRING ở Prometheus, nhưng phải bị inhibition ở Alertmanager trong khi HostDown đang hoạt động. AS-07 của vm-db khác host không được bị chặn bởi AS-04 của VM2.

## 3. Bảng kết quả đã được tổng hợp:

| AS    | Lượt      | INCIDENT_START_UTC | t0 (stop hoàn tất) | Active Since        | Detection (giây) | Notify success (firing) / Notification | RECOVERY_UTC / Inactive                      | Notify success (resolved) / W | Kết quả                                        |
| ----- | --------- | ------------------ | ------------------ | ------------------- | ---------------- | -------------------------------------- | -------------------------------------------- | ----------------------------- | ---------------------------------------------- |
| AS-04 | R3        | 13:16:28Z          | N/A                | 13:16:43.52863839Z  | 77 (proxy)       | N/A; Telegram FIRING có nội dung       | BOOT 13:21:22Z; Inactive thấy lúc 13:22:34Z  | N/A; EndsAt 13:22:13Z         | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2 |
| AS-04 | R1-Retest | 13:31:32Z          | N/A                | 13:31:43.52863839Z  | 72 (proxy)       | N/A; Telegram FIRING có nội dung       | BOOT 13:34:13Z; Inactive thấy lúc 13:35:11Z  | N/A; EndsAt 13:34:43Z         | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2 |
| AS-04 | R2-Retest | 13:40:22Z          | N/A                | 13:40:43.52863839Z  | 82 (proxy)       | N/A; Telegram FIRING có nội dung       | BOOT 13:44:13Z; Inactive thấy lúc 13:44:51Z  | N/A; EndsAt 13:44:43Z         | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2 |
| AS-05 | R1        | 17:16:34Z          | 17:16:51Z          | 17:16:59.869Z       | ≈68.869–83.869   | Không có log; N/A                      | 17:18:58Z, HTTP 200; chưa xác nhận Inactive  | N/A                           | Tham khảo; FIRING có bằng chứng                |
| AS-05 | R2        | 17:22:55Z          | 17:23:10Z          | 17:23:14.869Z       | ≈64.869–79.869   | Không có log; N/A                      | 17:25:27Z, HTTP 200; Inactive trong ảnh      | N/A                           | Tham khảo                                      |
| AS-05 | R3        | 17:25:57Z          | 17:26:03Z          | 17:26:14.869Z       | ≈71.869–86.869   | Không có log; N/A                      | 17:27:58Z, HTTP 200; Inactive trong ảnh      | N/A                           | Tham khảo                                      |
| AS-07 | R1        | 18:03:04Z          | 18:03:44Z          | 18:04:00.763878089Z | ≈76.764–91.764   | Không có log; N/A                      | 18:06:26Z, TCP reachable; Inactive trong ảnh | N/A                           | Tham khảo; bổ sung từ ảnh 08/09                |
| AS-07 | R2        | 18:08:06Z          | 18:08:19Z          | 18:08:30.763Z       | ≈71.763–86.763   | Không có log; N/A                      | Không có recovery; TCP timeout               | N/A                           | FAIL phục hồi script; tham khảo                |
| AS-07 | R3        | 18:24:01Z          | 18:24:09Z          | 18:24:30.763Z       | ≈81.763–96.763   | Không có log; N/A                      | 18:26:56Z, TCP reachable; Inactive trong ảnh | N/A                           | Tham khảo                                      |

Detection của 6 lượt Du là khoảng **ước tính lý thuyết** từ Active Since + for 60s đến +75s (theo giả định evaluation interval 15s trong báo cáo Du), trừ t0; không phải timestamp chuyển FIRING được đo thật. Với AS-07 R1, script ghi TCP down 18:03:42Z (trước mốc stop completed 2 s); VM3 báo MySQL active lúc 18:06:25Z; script bắt được TCP reachable 18:06:26Z. Không đồng nhất các mốc khác nhau.

### 3.1. Mốc giờ ứng viên của PR #68 (không phải số đo xác nhận)

| AS    | Lượt | Mốc UTC không gắn nhãn | Nếu đúng là Telegram firing, chênh từ t0 | Trạng thái    |
| ----- | ---- | ---------------------- | ---------------------------------------- | ------------- |
| AS-05 | R1   | 17:18:14Z              | 83 s                                     | Chưa xác minh |
| AS-05 | R2   | 17:24:37Z              | 87 s                                     | Chưa xác minh |
| AS-05 | R3   | 17:27:55Z              | 112 s                                    | Chưa xác minh |
| AS-07 | R1   | 18:05:50Z              | 126 s                                    | Chưa xác minh |
| AS-07 | R2   | 18:10:00Z              | 101 s                                    | Chưa xác minh |
| AS-07 | R3   | 18:26:14Z              | 125 s                                    | Chưa xác minh |

| AS    | Firing quan sát | Phục hồi quan sát                    | Detection                                  | Notification đối chiếu X | W   | Kết luận                                  |
| ----- | --------------- | ------------------------------------ | ------------------------------------------ | ------------------------ | --- | ----------------------------------------- |
| AS-04 | 3/3             | Inactive và Telegram Resolved 3/3    | Proxy min/median/max: 72/77/82 s           | N/A                      | N/A | Đạt chức năng quan sát; chưa kết luận X/W |
| AS-05 | 3/3             | HTTP 3/3; Inactive 2/3 được ghi nhận | Ước tính, min–max cận tổng ≈64.869–86.869s | N/A                      | N/A | Tham khảo                                 |
| AS-07 | 3/3             | TCP 2/3; Inactive 2/3; R2 timeout    | Ước tính, min–max cận tổng ≈71.763–96.763s | N/A                      | N/A | Tham khảo; R2 lỗi                         |

## 4. Bug log và các vấn đề cần kiểm tra sớm

| ID               | Nguồn / bước tái hiện                                       | Mong đợi                                       | Thực tế / ảnh hưởng                                                                               | Trạng thái                                                                               |
| ---------------- | ----------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| ISSUE-W7-01 (Du) | So rule IH-1 với Alertmanager config/runtime                | AS-04 inhibit AS-05/AS-07/AS-09 cùng host      | PR #68 ghi nhận IH-1 còn thiếu; main hiện đã có IH-1; runtime VM1 đã xác nhận inhibition AS-05/09 | Đạt phạm vi VM2; AS-07 chưa kiểm thử                                                     |
| BUG-W7-02 (Du)   | Chạy script AS-05/07 và kiểm tra log                        | Ghi đầy đủ firing, gửi, resolved               | Script cũ không ghi đủ; giờ UTC chưa gắn nhãn không xác nhận Telegram                             | Open; đo thủ công từ log debug                                                           |
| BUG-W7-03 (Du)   | AS-07 R2, dừng và khôi phục MySQL, max-wait 180             | TCP/3306 reachable trong hạn                   | Timeout TCP, không có RECOVERY_UTC; nguyên nhân gốc chưa xác định                                 | FAIL quan sát, cần xác minh nguyên nhân                                                  |
| OBS-AS04-01      | Kiểm tra SHA, runtime IH-1, đồng hồ, log debug trước lượt 1 | Runtime khớp phiên đã duyệt, có Notify success | SHA khớp snapshot; thiếu Notify success và đo offset                                              | Thiếu dữ liệu đo X/W                                                                     |
| AS-04 bug mới    | Điền sau nếu phát hiện                                      | Ghi đúng hành vi mong đợi                      | Ghi bước tái hiện, timestamp, log/ảnh, ảnh hưởng, nguyên nhân nếu đã xác nhận                     | Chưa xác nhận bug chức năng mới; có sai lệch thao tác đọc mốc boot R1-Retest, đã ghi chú |

## 7. Bàn giao và kết luận

Đã hoàn thành tổng hợp kết quả của chín lượt kiểm thử thuộc ba kịch bản sự cố, bao gồm quá trình phát hiện cảnh báo, gửi thông báo, khôi phục hệ thống và kiểm tra cơ chế inhibition. Kết quả ghi nhận khả năng phát hiện sự cố của hệ thống, đồng thời xác định các vấn đề phát sinh trong quá trình kiểm thử và khôi phục. Toàn bộ số liệu và minh chứng đã được tổng hợp để phục vụ Nhóm 1 đối chiếu Baseline và đánh giá các tiêu chí nghiệm thu. Các kết quả hiện tại được sử dụng làm cơ sở tham khảo, chưa đưa ra kết luận chính thức về việc đáp ứng các ngưỡng thời gian quy định trong Baseline.
