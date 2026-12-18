# Báo cáo công việc – Nhóm 4 (Testing)

**Người thực hiện:** Nguyễn Ngọc Cẩm Ngò  
**Phạm vi phụ trách:** Kiểm thử thủ công AS-04 (Host Down); tổng hợp kết quả AS-04, AS-05, AS-07 để Nhóm 1 đối chiếu Baseline.

## 1. Mục tiêu

- Kiểm tra alert rule AS-04 sau khi Nhóm 3C bổ sung cấu hình, phát hiện sai lệch sớm.
- Thực hiện ba lượt kiểm thử thủ công AS-04 trên VM2, ghi thời gian phát hiện sự cố, gửi thông báo và khôi phục.
- Tiếp nhận kết quả AS-05, AS-07 của Phan Khánh Du tại [PR #68 – SCRUM-108](https://github.com/MayaThao/hkdn-monitoring/pull/68).
- Tổng hợp đủ chín lượt kiểm thử thuộc ba tình huống, kèm minh chứng và các vấn đề phát sinh để Nhóm 1 đối chiếu Baseline.
- Ghi nhận rõ các dữ liệu chưa có hoặc chưa đủ điều kiện đối chiếu; không thay giả định Baseline trước khi có số đo phù hợp.

## 2. Nội dung công việc đã thực hiện

### 2.1. Đối chiếu alert rule và cấu hình trong repository

Đã đọc các file cấu hình, Baseline và báo cáo của Du. Xác định ba alert rule liên quan:

| Tình huống                   | Alert rule       | Điều kiện kích hoạt | Thời gian duy trì |
| ---------------------------- | ---------------- | ------------------- | ----------------- |
| AS-04 – Host Down            | HostDown         | ICMP probe thất bại | 1 phút            |
| AS-05 – Web Service Down     | WebServiceDown   | HTTP probe thất bại | 1 phút            |
| AS-07 – Database Unreachable | MySQLUnavailable | TCP probe thất bại  | 1 phút            |

Theo Baseline, X_HOST, X_WEB và X_DB đều là 180 giây; W là 240 giây. Đây là giá trị giả định được đưa ra để đối chiếu trong đợt đo thử, chưa phải kết luận đã đạt.

Đã xác nhận cấu hình **main** có IH-1 để inhibit AS-05, AS-07 và AS-09 cùng host khi AS-04 hoạt động. Đã xác minh IH-1 trong runtime VM1 và quan sát inhibition thực tế trên VM2.

### 2.2. Thực hiện kiểm thử thủ công AS-04

| Lượt (theo thời gian thực tế) | INCIDENT_START_UTC | FIRING quan sát UTC | Detection proxy | BOOT_UTC  | Telegram EndsAt | IH-1 |
| ----------------------------- | ------------------ | ------------------- | --------------- | --------- | --------------- | ---- |
| R3                            | 13:16:28Z          | 13:17:45Z           | 77 s            | 13:21:22Z | 13:22:13Z       | PASS |
| R1-Retest                     | 13:31:32Z          | 13:32:44Z           | 72 s            | 13:34:13Z | 13:34:43Z       | PASS |
| R2-Retest                     | 13:40:22Z          | 13:41:44Z           | 82 s            | 13:44:13Z | 13:44:43Z       | PASS |

## 3. Kết quả và tiến độ hiện tại

| Nội dung                   | Kết quả / tiến độ                                                   | Trạng thái                        |
| -------------------------- | ------------------------------------------------------------------- | --------------------------------- |
| Đối chiếu rule và Baseline | Xác định điều kiện và tham số AS-04/05/07                           | Hoàn thành                        |
| SHA-256 và runtime IH-1    | Đã đối chiếu cấu hình và kiểm tra inhibition                        | Hoàn thành trong phạm vi quan sát |
| Kiểm thử AS-04             | 5 lượt thực hiện, 3 lượt chọn tổng hợp; FIRING/RESOLVED và IH-1 3/3 | Hoàn thành kiểm thử chức năng     |
| Tổng hợp AS-05             | FIRING 3/3; HTTP recovery 3/3, Inactive có minh chứng 2/3           | Tham khảo                         |
| Tổng hợp AS-07             | FIRING 3/3; TCP recovery 2/3, R2 timeout                            | Tham khảo                         |
| Bảng chín lượt cho Nhóm 1  | 3 lượt AS-04 và 6 lượt AS-05/07                                     | Đã tổng hợp                       |

### Tổng hợp theo tình huống

| AS    | Thời gian phát hiện (s)         | Thời gian gửi thông báo           | Nhận xét                             |
| ----- | ------------------------------- | --------------------------------- | ------------------------------------ |
| AS-04 | 72–82; median 77 (proxy)        | Có Telegram; thiếu Notify success | Chức năng đạt trong phạm vi quan sát |
| AS-05 | Khoảng 64,869–86,869 (ước tính) | Chưa xác nhận                     | Tham khảo PR #68                     |
| AS-07 | Khoảng 71,763–96,763 (ước tính) | Chưa xác nhận                     | R2 lỗi phục hồi TCP                  |

## 4. Lỗi, rủi ro và vấn đề phát hiện sớm

| Mã tham chiếu       | Vấn đề                                                             | Trạng thái / hướng xử lý                                                             |
| ------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------ |
| ISSUE-W7-01 (từ Du) | IH-1 trước đây còn thiếu trong cấu hình Alertmanager.              | Runtime VM1 đã có IH-1; xác nhận AS-05/09 suppressed trên VM2 trong 3 lượt chọn.     |
| BUG-W7-02 (từ Du)   | Script chưa ghi đầy đủ giờ FIRING, gửi thông báo và Resolved.      | Đo thủ công, đối chiếu log Notify success; không suy ra từ giờ Telegram.             |
| BUG-W7-03 (từ Du)   | AS-07 R2 hết thời gian chờ khôi phục TCP/3306.                     | FAIL ở bước phục hồi của lượt thử; nguyên nhân chưa xác định, cần phối hợp xác minh. |
| OBS-AS04-01         | Thời gian phát hiện sự cố có sự chênh lệch giữa các lượt kiểm thử. | Đã ghi nhận và tổng hợp số liệu thực tế để Nhóm 1 đối chiếu Baseline.                |

Các lỗi có nguồn từ PR #68 là kết quả tiếp nhận của Du, không phải lỗi mới được phát hiện trong ba lượt AS-04 của người thực hiện. Chưa xác nhận bug chức năng mới của AS-04. R2-Retest có ScrapeTargetFailure active thoáng qua sau khi HostDown hết, sau đó biến mất; chưa đủ căn cứ kết luận lỗi IH-1. Sai lệch đọc mốc boot R1-Retest đã được ghi chú trong báo cáo chi tiết do chạy lại nên thời gian giữa các lần test có sự chênh lệch.

## 5. Công việc tiếp theo

1. Hoàn thiện lưu trữ ảnh PNG, TXT Telegram và theo tên file thực tế; giữ nguyên ảnh gốc.
2. Bàn giao bảng tổng hợp chín lượt cho Nhóm 1, phân biệt kết quả quan sát và số liệu tham khảo.
3. Phối hợp Nhóm 3C bổ sung phép đo Notify success, mốc shutdown hoàn tất, ICMP phục hồi và kiểm tra sai lệch đồng hồ nếu cần đối chiếu X/W chính thức.
4. Phối hợp xác minh lỗi phục hồi TCP của AS-07 R2; bổ sung minh chứng.

## 6. Minh chứng và tài liệu bàn giao

- [Kết quả kiểm thử AS-04, AS-05 và AS-07](n4-incidentsimulationscript.md).
- [PR #68 của Du](https://github.com/MayaThao/hkdn-monitoring/pull/68), gồm báo cáo và ảnh minh chứng AS-05/AS-07.
- [Baseline](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/baseline.md).
- Minh chứng AS-04 Tuần 7: lưu tại `tests/evidence-w7-as-04/`

## 7. Kết luận

Đã hoàn thành kiểm thử thủ công AS-04 trên VM2 và tổng hợp kết quả AS-04, AS-05, AS-07 phục vụ Nhóm 1 đối chiếu Baseline. Ba lượt AS-04 được chọn đều xác nhận HostDown FIRING, nhận thông báo Telegram FIRING/RESOLVED, khôi phục về Inactive và inhibition AS-05/AS-09 cùng host. Thời gian phát hiện xấp xỉ từ 72 đến 82 giây, trung vị 77 giây. Sáu lượt AS-05/07 được giữ ở mức tham khảo, trong đó AS-07 R2 có lỗi phục hồi TCP.
