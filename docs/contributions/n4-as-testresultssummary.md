# Kết quả kiểm thử thủ công AS-04, AS-05 và AS-07

**Người thực hiện AS-04:** Nguyễn Ngọc Cẩm Ngò – Nhóm 4
**Nguồn AS-05, AS-07:** Phan Khánh Du, [PR #68 – SCRUM-108](https://github.com/MayaThao/hkdn-monitoring/pull/68) (bản head `a979e5314b0f4d55ef1123b498a0ab6c3c2bdf16`).  
**Mục đích:** Ghi kết quả từng lượt (9 lượt dự kiến; 11 lượt thực hiện, gồm 2 lượt kiểm thử lại), số liệu đo, minh chứng và lỗi để Nhóm 1 đối chiếu Baseline.

## 1. Đối chiếu Baseline và alert rule

Nguồn: [Baseline](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/baseline.md), [alert_rules.yml](https://github.com/MayaThao/hkdn-monitoring/blob/main/monitoring/prometheus/alert_rules.yml), [alertmanager.yml](https://github.com/MayaThao/hkdn-monitoring/blob/main/monitoring/alertmanager/alertmanager.yml).

| AS    | Alert            | Điều kiện                                 | Thời gian duy trì F | X (sự cố đến thông báo)  | W (khắc phục đến thông báo Resolved) |
| ----- | ---------------- | ----------------------------------------- | ------------------- | ------------------------ | ------------------------------------ |
| AS-04 | HostDown         | `probe_success{job="blackbox-icmp"} == 0` | 60 s                | X_HOST = 180 s (BL-13.1) | 240 s (BL-13.10)                     |
| AS-05 | WebServiceDown   | `probe_success{job="blackbox-http"} == 0` | 60 s                | X_WEB = 180 s (BL-13.5)  | 240 s                                |
| AS-07 | MySQLUnavailable | `probe_success{job="blackbox-tcp"} == 0`  | 60 s                | X_DB = 180 s (BL-13.6)   | 240 s                                |

## 2. Bảng kết quả đã được tổng hợp:

| AS    | Lượt      | INCIDENT_START_UTC | t0 (stop hoàn tất) | Active Since       | Detection (giây; proxy/ước tính)  | Notify success (firing) / Notification | RECOVERY_UTC / Inactive                              | Notify success (resolved) / W                      | Kết quả                                                                |
| ----- | --------- | ------------------ | ------------------ | ------------------ | --------------------------------- | -------------------------------------- | ---------------------------------------------------- | -------------------------------------------------- | ---------------------------------------------------------------------- |
| AS-04 | R1        | 12:33:38Z          | N/A                | 12:33:58.52863839Z | 80 (ước tính Active Since + 60 s) | N/A; Telegram FIRING 12:35 UTC         | BOOT 12:39:25Z; Inactive quan sát 12:40:15Z          | N/A; EndsAt 12:40:13Z; Telegram RESOLVED 12:40 UTC | Không kết luận – chưa lưu đầy đủ ảnh minh chứng                        |
| AS-04 | R2        | 12:46:32Z          | N/A                | 12:46:58.52863839Z | 86 (ước tính Active Since + 60 s) | N/A; Telegram FIRING 12:48 UTC         | BOOT 12:53:33Z                                       | N/A; EndsAt 12:54:13Z; Telegram RESOLVED 12:54 UTC | Không kết luận – chưa lưu đầy đủ ảnh minh chứng                        |
| AS-04 | R3        | 13:16:28Z          | N/A                | 13:16:43.52863839Z | 75 (StartsAt Telegram 13:17:43Z)  | N/A; Telegram FIRING có nội dung       | BOOT 13:21:22Z; Inactive thấy lúc 13:22:34Z          | N/A; EndsAt 13:22:13Z                              | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2                         |
| AS-04 | R1-Retest | 13:31:32Z          | N/A                | 13:31:43.52863839Z | 71 (StartsAt Telegram 13:32:43Z)  | N/A; Telegram FIRING có nội dung       | BOOT 13:34:13Z; Inactive thấy lúc 13:35:11Z          | N/A; EndsAt 13:34:43Z                              | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2                         |
| AS-04 | R2-Retest | 13:40:22Z          | N/A                | 13:40:43.52863839Z | 81 (StartsAt Telegram 13:41:43Z)  | N/A; Telegram FIRING có nội dung       | BOOT 13:44:13Z; Inactive thấy lúc 13:44:51Z          | N/A; EndsAt 13:44:43Z                              | FIRING/Resolved xác nhận; IH-1 đạt phạm vi VM2                         |
| AS-05 | R1        | 11:35:58Z          | 11:36:02Z          | 11:36:29.869Z      | ≈87.869–102.869 (ước tính)        | Không có log; N/A                      | Dịch vụ 11:37:58Z; script 11:38:05Z; Inactive ảnh 02 | N/A                                                | Tham khảo; FIRING và phục hồi có minh chứng                            |
| AS-05 | R2        | 11:39:02Z          | 11:39:04Z          | 11:39:14.869Z      | ≈70.869–85.869 (ước tính)         | Không có log; N/A                      | Dịch vụ 11:40:57Z; script 11:41:04Z; Inactive ảnh 04 | N/A                                                | Không kết luận – phiên chạy chồng, HostDown active; chưa xác định host |
| AS-05 | R3        | 11:42:29Z          | 11:42:30Z          | 11:42:44.869Z      | ≈74.869–89.869 (ước tính)         | Không có log; N/A                      | Dịch vụ 11:46:56Z; script 11:47:19Z; Inactive ảnh 06 | N/A                                                | Tham khảo; FIRING và phục hồi có minh chứng                            |
| AS-07 | R1        | 11:55:06Z          | 11:55:22Z          | 11:55:45.763Z      | ≈83.763–98.763 (ước tính)         | Không có log; N/A                      | 11:57:58Z; TCP reachable; Inactive ảnh 08            | N/A                                                | Tham khảo; FIRING và phục hồi có minh chứng                            |
| AS-07 | R2        | 12:07:07Z          | 12:07:25Z          | 12:07:45.763Z      | ≈80.763–95.763 (ước tính)         | Không có log; N/A                      | 12:10:34Z; TCP reachable; Inactive ảnh 10            | N/A                                                | Tham khảo; đã phục hồi TCP                                             |
| AS-07 | R3        | 12:12:35Z          | 12:12:43Z          | 12:13:00.763Z      | ≈77.763–92.763 (ước tính)         | Không có log; N/A                      | 12:14:53Z; TCP reachable; Inactive ảnh 12            | N/A                                                | Tham khảo; FIRING và phục hồi có minh chứng                            |

Phương pháp tính Detection AS-04: Detection = StartsAt − INCIDENT_START_UTC, với StartsAt lấy từ tin Telegram FIRING. Riêng R1 và R2 không lưu tin Telegram nên ước tính bằng Active Since + 60 s − INCIDENT_START_UTC, lấy phần giây nguyên theo số liệu review. Giá trị nhỏ nhất/trung vị/lớn nhất của 5 lượt là 71/80/86 s; lớn nhất là 86 s (R2, thiếu ảnh minh chứng, Không kết luận). Detection không thay thế phép đo Notification X hoặc W.

Ghi chú minh chứng R1-Retest: AS04-R1-Retest-Recovery.png được chụp lúc 14:09Z, hiển thị mốc boot 13:44:13Z của R2-Retest, không dùng để xác nhận boot R1-Retest. Mốc boot đúng 13:34:13Z được dẫn từ AS04-R2-Retest-Firing.png; mốc hết cảnh báo 13:34:43Z lấy từ EndsAt trong AS04-R1-Retest-Telegram.txt. Mốc Inactive quan sát 13:35:11Z trong bảng cũ chưa được đối chiếu lại với ảnh gốc.

### 2.1. Tổng hợp theo tình huống

| AS    | Firing quan sát                          | Phục hồi quan sát                 | Detection                                                                          | Notification đối chiếu X | W   | Kết luận                                  |
| ----- | ---------------------------------------- | --------------------------------- | ---------------------------------------------------------------------------------- | ------------------------ | --- | ----------------------------------------- |
| AS-04 | 3/5 có minh chứng; 2 lượt không kết luận | Inactive và Telegram Resolved 3/3 | Min/median/max: 71/80/86 s (R2 thiếu ảnh; ước tính)                                | N/A                      | N/A | Đạt chức năng quan sát; chưa kết luận X/W |
| AS-05 | 3/3 quan sát; R2 không kết luận          | HTTP và Inactive 3/3              | Ước tính, R1/R3: ≈74.869–102.869 s; cận trên lớn nhất 102.869 s (không phải số đo) | N/A                      | N/A | Tham khảo; R2 chạy chồng                  |
| AS-07 | 3/3                                      | TCP và Inactive 3/3               | Ước tính ≈77.763–98.763 s; cận trên lớn nhất 98.763 s (không phải số đo)           | N/A                      | N/A | Tham khảo; R2 đã phục hồi                 |

### 2.2. Quan sát riêng – ScrapeTargetFailure sau HostDown (AS-04 R2-Retest)

| Mốc UTC          | Quan sát                                                                                                                                                                            |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 13:44:13Z        | VM2 bắt đầu khởi động (BOOT_UTC).                                                                                                                                                   |
| 13:44:43Z        | HostDown có EndsAt theo Telegram.                                                                                                                                                   |
| Khoảng 13:44:51Z | Prometheus ghi AS-04 INACTIVE; Alertmanager còn ScrapeTargetFailure ở trạng thái active, fingerprint `52396fa52ea54722`. Mốc CHECK_UTC của dòng active không hiện đầy đủ trong ảnh. |
| 13:44:57Z        | Lần kiểm tra Alertmanager tiếp theo không còn cảnh báo của vm-web trong kết quả lọc.                                                                                                |

Đã đối chiếu nhóm Telegram trong khoảng 20:44–20:46 ngày 18/12/2026 (giờ Việt Nam). Không ghi nhận tin nhắn cảnh báo ScrapeTargetFailure trong khoảng thời gian này. Cảnh báo chỉ được quan sát ở trạng thái active trên Alertmanager trong thời gian ngắn sau khi HostDown kết thúc, sau đó biến mất. Chưa đủ căn cứ kết luận có lỗi cơ chế inhibition hoặc gửi thông báo Telegram.

## 3. Bug log và các vấn đề cần kiểm tra sớm

| ID               | Nguồn / bước tái hiện                                       | Mong đợi                                       | Thực tế / ảnh hưởng                                                                               | Trạng thái                                                                        |
| ---------------- | ----------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| ISSUE-W7-01 (Du) | So rule IH-1 với Alertmanager config/runtime                | AS-04 inhibit AS-05/AS-07/AS-09 cùng host      | PR #68 ghi nhận IH-1 còn thiếu; main hiện đã có IH-1; runtime VM1 đã xác nhận inhibition AS-05/09 | Đạt phạm vi VM2; AS-07 chưa kiểm thử                                              |
| BUG-W7-02 (Du)   | Chạy script AS-05/07 và kiểm tra log                        | Ghi đầy đủ firing, gửi, resolved               | Script cũ không ghi đủ; giờ UTC chưa gắn nhãn không xác nhận Telegram                             | Open; đo thủ công từ log debug                                                    |
| BUG-W7-03 (Du)   | AS-07 R2 ngày 15/12, dừng và khôi phục MySQL, max-wait 180  | TCP/3306 reachable trong hạn                   | Timeout TCP, không có RECOVERY_UTC; nguyên nhân gốc chưa xác định                                 | FAIL lịch sử ngày 15/12; R2 ngày 18/12 đã phục hồi; nguyên nhân gốc chưa xác định |
| OBS-AS04-01      | Kiểm tra SHA, runtime IH-1, đồng hồ, log debug trước lượt 1 | Runtime khớp phiên đã duyệt, có Notify success | SHA khớp snapshot; thiếu Notify success và đo offset                                              | Thiếu dữ liệu đo X/W                                                              |

## 4. Bàn giao và kết luận

Đã hoàn thành tổng hợp kết quả của 11 lượt kiểm thử (9 lượt dự kiến và 2 lượt kiểm thử lại) thuộc ba kịch bản sự cố, bao gồm quá trình phát hiện cảnh báo, gửi thông báo, khôi phục hệ thống và kiểm tra cơ chế inhibition. Kết quả ghi nhận khả năng phát hiện sự cố của hệ thống, đồng thời xác định các vấn đề phát sinh trong quá trình kiểm thử và khôi phục. Các số liệu và minh chứng hiện có đã được tổng hợp để phục vụ Nhóm 1 đối chiếu Baseline và đánh giá các tiêu chí nghiệm thu. Các kết quả hiện tại được sử dụng làm cơ sở tham khảo, chưa đưa ra kết luận chính thức về việc đáp ứng các ngưỡng thời gian quy định trong Baseline.
