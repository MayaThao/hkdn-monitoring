# Báo cáo công việc – Nhóm 4 (Testing)

**Người thực hiện:** Nguyễn Ngọc Cẩm Ngò  
**Phạm vi phụ trách:** Kiểm thử thủ công AS-04 (Host Down); tổng hợp kết quả AS-04, AS-05, AS-07 để Nhóm 1 đối chiếu Baseline.

## 1. Mục tiêu

- Kiểm tra alert rule AS-04 sau khi Nhóm 3C bổ sung cấu hình, phát hiện sai lệch sớm.
- Thực hiện và ghi nhận đủ năm lượt kiểm thử thủ công AS-04 trên VM2 (R1, R2, R3, R1-Retest, R2-Retest); hai lượt đầu thiếu ảnh minh chứng, không kết luận; ba lượt sau có minh chứng.
- Tiếp nhận kết quả AS-05, AS-07 của Phan Khánh Du tại [PR #68 – SCRUM-108](https://github.com/MayaThao/hkdn-monitoring/pull/68).
- Tổng hợp đủ 11 lượt thực hiện thuộc ba tình huống (5 AS-04 và 6 AS-05/AS-07), giữ các lượt không hợp lệ với lý do cụ thể để Nhóm 1 đối chiếu Baseline.
- Ghi nhận rõ các dữ liệu chưa có hoặc chưa đủ điều kiện đối chiếu; không thay giả định Baseline trước khi có số đo phù hợp.

## 2. Nội dung công việc đã thực hiện

### 2.1. Đối chiếu alert rule và cấu hình trong repository

Đã đọc các file cấu hình, Baseline và **báo cáo cuối** của Du trong [PR #68](https://github.com/MayaThao/hkdn-monitoring/pull/68) tại [commit `a979e53`](https://github.com/MayaThao/hkdn-monitoring/commit/a979e5314b0f4d55ef1123b498a0ab6c3c2bdf16), với sáu lượt ngày 18/12/2026; không dùng dữ liệu cũ ngày 15/12. Xác định ba alert rule liên quan:

| Tình huống                   | Alert rule       | Điều kiện kích hoạt | Thời gian duy trì |
| ---------------------------- | ---------------- | ------------------- | ----------------- |
| AS-04 – Host Down            | HostDown         | ICMP probe thất bại | 1 phút            |
| AS-05 – Web Service Down     | WebServiceDown   | HTTP probe thất bại | 1 phút            |
| AS-07 – Database Unreachable | MySQLUnavailable | TCP probe thất bại  | 1 phút            |

Theo Baseline, X_HOST, X_WEB và X_DB đều là 180 giây; W là 240 giây. Đây là giá trị giả định được đưa ra để đối chiếu trong đợt đo thử, chưa phải kết luận đã đạt.

Đã xác nhận cấu hình **main** có IH-1 để inhibit AS-05, AS-07 và AS-09 cùng host khi AS-04 hoạt động. Đã xác minh IH-1 trong runtime VM1 và quan sát inhibition thực tế trên VM2.

### 2.2. Thực hiện kiểm thử thủ công AS-04

| Lượt (theo thời gian thực tế) | INCIDENT_START_UTC | FIRING quan sát UTC             | Detection proxy | BOOT_UTC  | Telegram EndsAt | IH-1 | Ghi chú                                                                   |
| ----------------------------- | ------------------ | ------------------------------- | --------------- | --------- | --------------- | ---- | ------------------------------------------------------------------------- |
| R1                            | 12:33:38Z          | Active Since 12:33:58.52863839Z | 80 s (ước tính) | 12:39:25Z | 12:40:13Z       | N/A  | Không kết luận – chưa lưu đầy đủ ảnh minh chứng trong quá trình kiểm thử. |
| R2                            | 12:46:32Z          | Active Since 12:46:58.52863839Z | 86 s (ước tính) | 12:53:33Z | 12:54:13Z       | N/A  | Không kết luận – chưa lưu đầy đủ ảnh minh chứng trong quá trình kiểm thử. |
| R3                            | 13:16:28Z          | 13:17:45Z                       | 75 s            | 13:21:22Z | 13:22:13Z       | PASS | Có minh chứng.                                                            |
| R1-Retest                     | 13:31:32Z          | 13:32:44Z                       | 71 s            | 13:34:13Z | 13:34:43Z       | PASS | Kiểm thử lại R1 để bổ sung minh chứng.                                    |
| R2-Retest                     | 13:40:22Z          | 13:41:44Z                       | 81 s            | 13:44:13Z | 13:44:43Z       | PASS | Kiểm thử lại R2 để bổ sung minh chứng.                                    |

Phương pháp tính Detection AS-04: Detection = StartsAt − INCIDENT_START_UTC, với StartsAt lấy từ tin Telegram FIRING. Riêng R1 và R2 không lưu tin Telegram nên ước tính bằng Active Since + 60 s − INCIDENT_START_UTC, lấy phần giây nguyên theo số liệu review. Giá trị nhỏ nhất/trung vị/lớn nhất của 5 lượt là 71/80/86 s; lớn nhất là 86 s (R2, thiếu ảnh minh chứng, Không kết luận). Detection không thay thế phép đo Notification X hoặc W.

Ghi chú minh chứng R1-Retest: AS04-R1-Retest-Recovery.png được chụp lúc 14:09Z, hiển thị mốc boot 13:44:13Z của R2-Retest, không dùng để xác nhận boot R1-Retest. Mốc boot đúng 13:34:13Z được dẫn từ AS04-R2-Retest-Firing.png; mốc hết cảnh báo 13:34:43Z lấy từ EndsAt trong AS04-R1-Retest-Telegram.txt. Mốc Inactive quan sát 13:35:11Z trong bảng cũ chưa được đối chiếu lại với ảnh gốc.

## 3. Kết quả và tiến độ hiện tại

| Nội dung                   | Kết quả / tiến độ                                                                                 | Trạng thái                                    |
| -------------------------- | ------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Đối chiếu rule và Baseline | Xác định điều kiện và tham số AS-04/05/07                                                         | Hoàn thành                                    |
| SHA-256 và runtime IH-1    | Đã đối chiếu cấu hình và kiểm tra inhibition                                                      | Hoàn thành trong phạm vi quan sát             |
| Kiểm thử AS-04             | 5 lượt đã ghi bảng; R1/R2 thiếu ảnh, không kết luận; 3 lượt có minh chứng FIRING/RESOLVED và IH-1 | Hoàn thành trong phạm vi 3 lượt có minh chứng |
| Tổng hợp AS-05             | Lượt 18/12: FIRING 3/3; HTTP recovery và inactive 3/3; R2 có HostDown chồng phiên                 | **R2 Không kết luận**; R1/R3 tham khảo        |
| Tổng hợp AS-07             | Lượt 18/12: FIRING 3/3; TCP recovery và inactive **3/3**, kể cả R2                                | Tham khảo; chưa đo X/W                        |
| Bảng 11 lượt cho Nhóm 1    | 5 lượt AS-04 và 6 lượt AS-05/07; ghi rõ lý do lượt không kết luận                                 | Đã tổng hợp                                   |

### Tổng hợp theo tình huống

| AS    | Thời gian phát hiện (s)                            | Thời gian gửi thông báo           | Nhận xét                                                                 |
| ----- | -------------------------------------------------- | --------------------------------- | ------------------------------------------------------------------------ |
| AS-04 | 71–86; median 80 (5 lượt; R2 thiếu ảnh)            | Có Telegram; thiếu Notify success | Chức năng đạt trong phạm vi quan sát                                     |
| AS-05 | Chưa đo chính xác FIRING UTC; không tính Detection | Chưa xác nhận                     | R2 Không kết luận vì có HostDown chồng phiên; bản cuối PR #68 ngày 18/12 |
| AS-07 | Chưa đo chính xác FIRING UTC; không tính Detection | Chưa xác nhận                     | Cả 3 lượt ngày 18/12 phục hồi TCP; R2 không timeout                      |

## 4. Lỗi, rủi ro và vấn đề phát hiện sớm

| Mã tham chiếu       | Vấn đề                                                             | Trạng thái / hướng xử lý                                                         |
| ------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| ISSUE-W7-01 (từ Du) | IH-1 trước đây còn thiếu trong cấu hình Alertmanager.              | Runtime VM1 đã có IH-1; xác nhận AS-05/09 suppressed trên VM2 trong 3 lượt chọn. |
| BUG-W7-02 (từ Du)   | Script chưa ghi đầy đủ giờ FIRING, gửi thông báo và Resolved.      | Đo thủ công, đối chiếu log Notify success; không suy ra từ giờ Telegram.         |
| BUG-W7-03 (từ Du)   | Lượt R2 **lịch sử 15/12** từng timeout TCP/3306.                   | R2 ngày 18/12 có RECOVERY_UTC 12:10:34Z; không gán lỗi cũ cho lượt mới.          |
| OBS-AS04-01         | Thời gian phát hiện sự cố có sự chênh lệch giữa các lượt kiểm thử. | Đã ghi nhận và tổng hợp số liệu thực tế để Nhóm 1 đối chiếu Baseline.            |

Các lỗi có nguồn từ PR #68 là kết quả tiếp nhận của Du, không phải lỗi mới được phát hiện trong ba lượt AS-04 của người thực hiện. Chưa xác nhận bug chức năng mới của AS-04. R2-Retest có ScrapeTargetFailure active thoáng qua sau khi HostDown hết, sau đó biến mất; chưa đủ căn cứ kết luận lỗi IH-1. Sai lệch đọc mốc boot R1-Retest đã được ghi chú trong báo cáo chi tiết do chạy lại nên thời gian giữa các lần test có sự chênh lệch.

## 5. Công việc tiếp theo

1. Hoàn thiện lưu trữ ảnh PNG, TXT Telegram và theo tên file thực tế; giữ nguyên ảnh gốc.
2. Bàn giao bảng tổng hợp 11 lượt cho Nhóm 1, phân biệt kết quả quan sát, lượt không kết luận và số liệu tham khảo.
3. Phối hợp Nhóm 3C bổ sung phép đo Notify success, mốc shutdown hoàn tất, ICMP phục hồi và kiểm tra sai lệch đồng hồ nếu cần đối chiếu X/W chính thức.
4. Nếu cần phân tích bug lịch sử AS-07 R2 ngày 15/12, xác minh nguyên nhân riêng; lượt R2 chạy lại 18/12 đã phục hồi, không coi là FAIL hiện tại.

## 6. Minh chứng và tài liệu bàn giao

- [Kết quả kiểm thử AS-04, AS-05 và AS-07](n4-as-testresultssummary.md).
- [PR #68 của Du – commit cuối `a979e53`](https://github.com/MayaThao/hkdn-monitoring/commit/a979e5314b0f4d55ef1123b498a0ab6c3c2bdf16); [báo cáo và ảnh minh chứng ngày 18/12](https://github.com/MayaThao/hkdn-monitoring/blob/a979e5314b0f4d55ef1123b498a0ab6c3c2bdf16/docs/contributions/n4-as05-as07-manual-test-results.md).
- [Baseline](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/baseline.md).
- Minh chứng AS-04 Tuần 7: lưu tại `tests/evidence-w7-as-04/`

## 7. Kết luận

Đã ghi nhận 5 lượt AS-04 (2 lượt đầu không kết luận vì thiếu ảnh và 3 lượt có minh chứng) và tổng hợp 6 lượt AS-05/AS-07 theo bản cuối PR #68 ngày 18/12. Ba lượt AS-04 có minh chứng đều quan sát HostDown FIRING, Telegram FIRING/RESOLVED, trở về Inactive và inhibition AS-05/AS-09 cùng host; Detection theo StartsAt của ba lượt có minh chứng là 71–81 giây; tính cả hai lượt ước tính, giá trị lớn nhất là 86 giây (R2, thiếu ảnh, Không kết luận), chưa đủ để kết luận đạt X/W. Trong sáu lượt tiếp nhận, AS-05 R2 Không kết luận do HostDown chạy chồng; AS-07 R2 ngày 18/12 đã phục hồi TCP, không phải lượt timeout của ngày 15/12. Chưa có timestamp Notify success để nghiệm thu X/W; khi đánh giá AC 0.4 phải giữ toàn bộ lượt và dùng giá trị lớn nhất của các phép đo hợp lệ.

## Ghi chú:

Ảnh `AS04-R1-Retest-Recovery.png` được chụp vào khoảng 14:09Z, sau khi đã thực hiện R2-Retest. Do lệnh `uptime -s` trả về thời điểm khởi động gần nhất của VM2 nên ảnh hiển thị mốc 13:44:13Z thuộc R2-Retest, không phải R1-Retest.

Mốc BOOT_UTC của R1-Retest là 13:34:13Z, tham chiếu `AS04-R2-Retest-Firing.png`. Mốc kết thúc cảnh báo là 13:34:43Z, căn cứ vào EndsAt trong `AS04-R1-Retest-Telegram.txt`. Ảnh gốc được giữ nguyên để đảm bảo tính trung thực của minh chứng.
