# Hoàn thiện khung AS-06–AS-10 và rà soát TC-F06–TC-F12

**Nhóm:** 4  
**Mục đích:** hoàn thiện khung testcase, truy vết yêu cầu và ghi nhận độ phủ/gap.  
**Trạng thái trước khi chạy:** Not Run.

## 1. Phạm vi và nguyên tắc

Phần việc gồm:

1. Hoàn thiện khung testcase cho AS-06 đến AS-10: Web phản hồi chậm; Database không truy cập được; Database có nhiều kết nối; Prometheus scrape target thất bại; Alertmanager notification thất bại.
2. Đối chiếu lần lượt AS-06–AS-10 với TC-F06–TC-F10 và testcase chi tiết tuần 4.
3. Rà độ phủ TC-F11: luồng tích hợp Prometheus → Alertmanager → Telegram, gồm firing, nội dung, routing và resolved.
4. Rà độ phủ TC-F12: kiểm tra cấu hình, provisioning/rebuild, cleanup và persistence có liên quan.
5. Rà nhất quán mã test, tên trường, trạng thái, truy vết FR/NFR/AC/baseline giữa yêu cầu, tài liệu tuần 4 và workbook tuần 4.

## 2. ID và nguồn đối chiếu

Phạm vi nhiệm vụ gồm **TC-F06–TC-F10**, cùng rà soát **TC-F11** (tích hợp Telegram) và **TC-F12** (cấu hình/provisioning/cleanup). TC-F06–TC-F12 là mã nhóm testcase trong nhiệm vụ; TC13–TC45 là ID testcase nguồn của bộ tuần 4; TC-007… là ID trong workbook hợp nhất. Đây là ba hệ mã khác nhau, không được thay thế cho nhau.

| ID nhiệm vụ | Scenario / nội dung                                  | Testcase tuần 4 đối chiếu                     | Workbook hợp nhất đối chiếu  | Kết luận truy vết ban đầu                                                                                  |
| ----------- | ---------------------------------------------------- | --------------------------------------------- | ---------------------------- | ---------------------------------------------------------------------------------------------------------- |
| TC-F06      | AS-06 Web Response Time High                         | TC13–TC15                                     | TC-007; SC-06                | Có ca dương, ca phân biệt Web Down và ca phục hồi; AC20 còn đề xuất.                                       |
| TC-F07      | AS-07 Database Unreachable                           | TC16–TC18                                     | TC-008; SC-07                | Có ca lỗi DB, phân biệt exporter và phục hồi; phải xác nhận AC/baseline.                                   |
| TC-F08      | AS-08 Database Connections High                      | TC19–TC20                                     | TC-009; SC-08                | Có ca trên/dưới ngưỡng và giải phóng session; phải xác minh metric thật, AC21 còn đề xuất.                 |
| TC-F09      | AS-09 Prometheus Scrape Target Failure               | TC21–TC23                                     | TC-010; SC-09                | Có lỗi đúng target, target đối chứng và phục hồi; reliability AC15 có gap P-21.                            |
| TC-F10      | AS-10 Alertmanager Notification Failure              | TC24–TC25; TC35 có liên quan phép đo recovery | TC-011; SC-10; TC-035 hỗ trợ | Có ca failure và ca âm; không kỳ vọng cảnh báo qua receiver Telegram đang lỗi (P-04).                      |
| TC-F11      | Tích hợp Prometheus → Alertmanager → Telegram        | TC30–TC31, TC34–TC35; SC-11                   | TC-012/028/033 hỗ trợ        | Có các mảnh kiểm tra alert, nội dung, Resolved và thời gian; cần một luồng end-to-end được ghi nhận riêng. |
| TC-F12      | Cấu hình, provisioning/rebuild, cleanup, persistence | TC32–TC33, TC45; TC40/44 liên quan rà soát    | TC-014/015/017/032 hỗ trợ    | Có validate/rebuild/persistence; cleanup sau phiên cần checklist và bằng chứng rõ ràng.                    |

Nguồn đã đối chiếu:

- `C:\Users\Ngo\Downloads\requirements-fr-nfr.md` – file requirements người dùng gửi; bản Draft cập nhật 25/11/2026, định nghĩa FR-01–FR-28, NFR-01–NFR-16, AS-01–AS-10, tham chiếu AC và rủi ro P-xx.
- `outputs/converted/Test_Case_HKDN_Monitoring_Tuan_4.md` – 45 testcase TC01–TC45 và SC-01–SC-11.

## 3. Truy vết AS-06–AS-10

| AS / testcase liên quan                   | Yêu cầu FR                       | NFR                            | AC / trạng thái                                                                                                                  |
| ----------------------------------------- | -------------------------------- | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| AS-06 / TC-F06 – Web Response Time High   | FR-03, FR-18, FR-21–FR-23, FR-27 | NFR-02                         | AC20 đề xuất cho AC 0.4; chưa xem là AC được duyệt                                                                               |
| AS-07 – Database Unreachable              | FR-04, FR-19, FR-21–FR-24, FR-27 | NFR-01, NFR-02, NFR-03         | AC08–AC11, AC15; AC15/NFR-03 phải theo bản được duyệt                                                                            |
| AS-08 – Database Connections High         | FR-05, FR-19, FR-21–FR-23, FR-27 | NFR-02                         | AC21 đề xuất; metric MySQL phải xác minh trên `/metrics`                                                                         |
| AS-09 – Prometheus Scrape Target Failure  | FR-07, FR-20–FR-24, FR-27        | NFR-01, NFR-03, NFR-04, NFR-13 | AC19 bắt buộc từ AC 0.3; AC15 0.3 chưa đưa AS-09 vào lượt kiểm thử lặp (P-21)                                                    |
| AS-10 – Alertmanager Notification Failure | FR-08, FR-20–FR-22, FR-27        | NFR-13                         | AC22 đề xuất; theo P-04 chỉ yêu cầu phát hiện bằng metric/dashboard, không đòi Telegram báo qua chính receiver Telegram đang lỗi |

**NFR liên quan cần áp dụng đúng phạm vi:**

- NFR-01: đo riêng Detection Time và Notification Time; Notification Time tính từ lúc bắt đầu sự cố tới lúc nhận Telegram, đối chiếu `X_*` trong BL-13.x.
- NFR-02: đo từ lúc bắt đầu khắc phục tới notification Resolved; so với `W` tại BL-13.10.
- NFR-03: kiểm thử lặp AS-01–AS-05, AS-07, AS-09 từ 10–20 lượt; phát hiện đúng 100%, thống kê min/max/median và false alert. P-21 khuyến nghị AS-09 chạy 10 lượt nếu thiếu thời gian; cần ghi rõ phương án được chốt.
- NFR-04: soak liên tục 24–48 giờ; theo dõi `up`, `ALERTS` và target ngoài dự kiến.
- NFR-12: trước phiên đo, kiểm tra NTP/chrony trên ba VM và máy đo; sai lệch không quá 1 giây. Nếu không đạt, không dùng số đo thời gian.
- NFR-13: ghi rõ hệ thống không tự cảnh báo được khi chính VM Monitoring/Prometheus/Alertmanager hoặc receiver Telegram chính hỏng; heartbeat ngoài là Could.

## 4. Khung testcase AS-06–AS-10

### TC-F06 — AS-06: Web Response Time High

| Trường               | Nội dung                                                                                                                                                                                                                                                                                                                           |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu             | Phát hiện web chậm khi HTTP probe vẫn thành công; phân biệt với AS-05 Web Down.                                                                                                                                                                                                                                                    |
| Truy vết             | FR-03/18/21–23/27; NFR-02; NFR-01 nếu AC yêu cầu đo notification; AC20 đề xuất; BL-09.x.                                                                                                                                                                                                                                           |
| Tiền điều kiện       | Endpoint test và HTTP probe hoạt động; metric duration/success đã xác minh; có cách tạo và bỏ latency an toàn; `Y_WEB_TIME`, `F_WEB_TIME`, probe timeout, `X_*`, `W` lấy từ baseline được duyệt.                                                                                                                                   |
| Bước thực hiện       | 1) Ghi target, labels, time range, trạng thái và response duration bình thường. 2) Ghi T0, người được duyệt tạo độ trễ nhỏ trên endpoint test. 3) Xác nhận probe vẫn success. 4) Quan sát metric, alert Pending/Firing và Telegram. 5) Ghi riêng thời điểm detection và Telegram nhận. 6) Đối chiếu threshold/for với AC/baseline. |
| Expected             | Alert latency chỉ phát sinh khi probe success và duration vượt ngưỡng trong thời gian đã duyệt. Probe failure/timeout không bị phân loại nhầm thành latency cao. Định lượng chờ AC20/baseline.                                                                                                                                     |
| Khôi phục và an toàn | Bỏ độ trễ; xác nhận response duration trở lại bình thường; đo thời gian tới Resolved theo W; xóa cấu hình test. Chỉ dùng endpoint test, không tác động production.                                                                                                                                                                 |
| Bằng chứng           | Ảnh trước/trong/sau; query/metric; alert state; Telegram nếu thuộc AC; T0/detection/notification/resolved; đường dẫn evidence.                                                                                                                                                                                                     |
| Trạng thái           | Not Run.                                                                                                                                                                                                                                                                                                                           |

### AS-07 — Database Unreachable

| Trường               | Nội dung                                                                                                                                                                                                                                                                                                                    |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu             | Phát hiện MySQL trên VM3 không nhận TCP/3306, phân biệt dịch vụ DB lỗi với host down hoặc exporter scrape lỗi.                                                                                                                                                                                                              |
| Truy vết             | FR-04/19/21–24/27; NFR-01/02/03; AC08–AC11/15; BL-10/BL-13.x. MySQL, `mysqld_exporter` và cổng 3306 đã chốt nội bộ (GĐ-04); SQL `SELECT 1` là Could (GĐ-07), không bắt buộc tối thiểu.                                                                                                                                      |
| Tiền điều kiện       | DB test; TCP probe thành công lúc nền; VM3 và Node Exporter có thể quan sát độc lập; có phê duyệt chặn cổng/dừng riêng MySQL và thao tác khôi phục; `F_DB`, `X_*`, `W` lấy từ baseline. Giờ đồng bộ theo NFR-12.                                                                                                            |
| Bước thực hiện       | 1) Chụp baseline TCP probe, `up` của exporter và labels. 2) Ghi T0. 3) Người được duyệt chặn riêng TCP/3306 hoặc dừng MySQL test, giữ VM3 chạy. 4) Quan sát probe, rule, labels, Telegram và thời gian phát hiện/nhận riêng. 5) Thực hiện số lượt theo AC15 được chốt; ghi cả phiên không có sự cố để kiểm tra false alert. |
| Expected             | DB Unreachable firing theo điều kiện AC/baseline và định danh đúng VM3. `up=1` của Node Exporter không được dùng để kết luận MySQL khỏe; `up=0` exporter không tự chứng minh host down. NFR-03 báo detection rate, false alert, min/max/median.                                                                             |
| Khôi phục và an toàn | Mở lại cổng/khởi động MySQL; xác nhận TCP probe thành công; ghi T2 khắc phục và thời điểm Resolved/Telegram Resolved; so W; kiểm tra firewall/service trở lại trạng thái cũ.                                                                                                                                                |
| Bằng chứng           | Ảnh baseline/fault/recovery; probe và exporter state; labels; alert/Telegram; bảng lượt chạy và timestamp.                                                                                                                                                                                                                  |
| Trạng thái           | Not Run.                                                                                                                                                                                                                                                                                                                    |

### AS-08 — Database Connections High

| Trường               | Nội dung                                                                                                                                                                                                                                                                                  |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu             | Phát hiện số lượng hoặc tỷ lệ kết nối MySQL cao dựa trên metric exporter thật.                                                                                                                                                                                                            |
| Truy vết             | FR-05/19/21–23/27; NFR-02; NFR-01 nếu AC yêu cầu Notification Time; AC21 đề xuất; BL-11.x.                                                                                                                                                                                                |
| Tiền điều kiện       | MySQL/`mysqld_exporter` hoạt động; tên metric số kết nối hiện tại và giới hạn xác minh trực tiếp qua `/metrics` (P-13); threshold/for/recovery lấy từ baseline; DB test và giới hạn an toàn đã thống nhất.                                                                                |
| Bước thực hiện       | 1) Ghi metric connections và limit lúc nền. 2) Ghi T0. 3) Người DB tạo session thử từng bước, có trần an toàn. 4) Quan sát metric, alert, host/severity labels và Telegram nếu thuộc AC. 5) Dừng trước khi ảnh hưởng DB/connection pool. 6) Giải phóng session và ghi thời điểm Resolved. |
| Expected             | Không alert khi dưới ngưỡng; alert theo điều kiện được duyệt khi vượt ngưỡng; không cạn `max_connections`; recovery theo W nếu thuộc tiêu chí. AC21 vẫn là đề xuất, không dùng làm AC nghiệm thu đã duyệt.                                                                                |
| Khôi phục và an toàn | Đóng toàn bộ session test; xác nhận metric về nền, DB khỏe và alert Resolved; tránh chạy trên DB dùng chung nếu chưa được duyệt.                                                                                                                                                          |
| Bằng chứng           | `/metrics` đã xác minh; ảnh metric trước/trong/sau; số session; rule/alert; timestamp và cleanup.                                                                                                                                                                                         |
| Trạng thái           | Not Run.                                                                                                                                                                                                                                                                                  |

### AS-09 — Prometheus Scrape Target Failure

| Trường               | Nội dung                                                                                                                                                                                                                                                                                                                                                              |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu             | Phát hiện scrape failure của đúng target (thí dụ Node Exporter VM2); không báo nhầm target khác và không suy ra host down chỉ từ `up=0`.                                                                                                                                                                                                                              |
| Truy vết             | FR-07/20–24/27; NFR-01/03/04/13; AC19 bắt buộc từ AC 0.3; NFR-03/AC15 có gap P-21.                                                                                                                                                                                                                                                                                    |
| Tiền điều kiện       | Target test UP lúc đầu; xác nhận job/instance/host/environment/role; ít nhất một target khác vẫn UP; ngưỡng `F_SCRAPE`, `X_*`, `W` lấy từ baseline; có phê duyệt dừng exporter/chặn cổng. Không dùng VM1/Monitoring làm target gây lỗi. Đồng hồ đạt NFR-12.                                                                                                           |
| Bước thực hiện       | 1) Chụp Targets và `up` ban đầu. 2) Ghi T0. 3) Người được duyệt dừng riêng exporter hoặc chặn cổng scrape của target thử. 4) Theo dõi `up`, alert, dashboard, labels, Telegram; ghi detection và notification time tách riêng. 5) Xác nhận target khác không bị alert nhầm. 6) Lặp theo AC15 sau khi phạm vi được cập nhật; nếu áp dụng đề xuất P-21, ghi rõ 10 lượt. |
| Expected             | Chỉ target lỗi bị đánh dấu scrape failure sau `F_SCRAPE`; các target khác tiếp tục UP; labels đúng; không gọi đây là Host Down khi thiếu probe độc lập. NFR-04 soak 24–48 giờ là hoạt động ổn định toàn hệ thống, báo riêng, không thay cho kịch bản fault này.                                                                                                       |
| Khôi phục và an toàn | Khởi động lại exporter/gỡ chặn ngay; xác nhận `up=1`, scrape mới và alert Resolved trong W; khôi phục cấu hình mạng/service. Không tắt VM1.                                                                                                                                                                                                                           |
| Bằng chứng           | Ảnh Targets trước/trong/sau; query `up`; alert/Telegram; target bị lỗi và target đối chứng; bảng lặp; timestamps.                                                                                                                                                                                                                                                     |
| Trạng thái           | Not Run.                                                                                                                                                                                                                                                                                                                                                              |

### AS-10 — Alertmanager Notification Failure

| Trường               | Nội dung                                                                                                                                                                                                                                                                                          |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu             | Nhận diện notification gửi thất bại qua metric/dashboard/log Alertmanager.                                                                                                                                                                                                                        |
| Truy vết             | FR-08/20–22/27; NFR-13; AC22 đề xuất; BL-12.1; P-04.                                                                                                                                                                                                                                              |
| Tiền điều kiện       | Xác minh metric failure thật trên endpoint Alertmanager; xác minh series đã có giá trị 0 trước lỗi nếu rule dựa trên `increase`; có receiver thử; chốt cửa sổ/metric theo baseline. Không dùng bot/receiver production.                                                                           |
| Bước thực hiện       | 1) Gửi thử thành công và lưu metric/log nền. 2) Ghi T0. 3) Người được duyệt làm receiver test thất bại có kiểm soát. 4) Quan sát counter/increase, alert/dashboard/log trong cửa sổ BL-12.1. 5) Ghi thời điểm phát hiện; không yêu cầu Telegram thông báo lỗi qua chính Telegram receiver bị lỗi. |
| Expected             | Failure được nhận diện bằng metric/dashboard theo AC22 nếu được duyệt; không giả định series chưa khởi tạo tương đương giá trị 0. P-04 loại trừ yêu cầu tự gửi cảnh báo qua kênh Telegram đang hỏng.                                                                                              |
| Khôi phục và an toàn | Khôi phục receiver/đường gửi; gửi test thành công; xác nhận failure không tăng thêm và alert Resolved; xóa cấu hình lỗi thử, giữ bí mật token.                                                                                                                                                    |
| Bằng chứng           | Endpoint metric đã xác minh; ảnh/metric/log trước và sau; dashboard/alert state; receiver test; thời điểm; ảnh Telegram chỉ khi nhận được.                                                                                                                                                        |
| Trạng thái           | Not Run.                                                                                                                                                                                                                                                                                          |

## 5. Rà soát TC-F06–TC-F10 theo từng scenario

Các mã TC-F06–TC-F10 là phạm vi rà soát của nhiệm vụ. Mỗi mã được đối chiếu với scenario AS tương ứng và các testcase tuần 4 dưới đây. “Có testcase liên kết” chỉ là độ phủ thiết kế/tài liệu; cả bộ nguồn hiện ghi `Not Run`, nên chưa có bằng chứng runtime hay kết luận Pass.

| ID             | Đối chiếu testcase nguồn                                                                                  | Phần đã được mô tả                                                                             | Điểm còn thiếu / cần xác nhận                                                                                                               | Đánh giá                                    |
| -------------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| TC-F06 / AS-06 | TC13 latency cao khi probe success; TC14 phân biệt probe failure; TC15 recovery; workbook TC-007          | Ca dương, ca âm, phục hồi, labels, timestamp và cleanup                                        | Xác minh metric duration; AC20 đang đề xuất; chốt `Y_WEB_TIME`, `F_WEB_TIME`, probe timeout, X/W từ baseline                                | Có khung; chờ AC/baseline, Not Run          |
| TC-F07 / AS-07 | TC16 DB TCP/3306 lỗi; TC17 exporter không thay DB probe; TC18 recovery; workbook TC-008                   | Giữ VM3 hoạt động để cô lập DB; đối chiếu DB probe với Node Exporter; khôi phục và đo Resolved | Chốt AC08–11/15 phiên bản áp dụng, `F_DB`, X/W; không diễn giải `up` của exporter thành DB health; lặp theo NFR-03                          | Có khung; cần xác nhận baseline/AC, Not Run |
| TC-F08 / AS-08 | TC19 connections vượt ngưỡng; TC20 dưới ngưỡng/release session; workbook TC-009                           | Ca vượt/dưới ngưỡng, kiểm tra alert/labels và đóng session                                     | Xác minh metric names/series trên `/metrics` trước khi viết assertion; AC21 mới đề xuất; chốt threshold/for/recovery và giới hạn an toàn DB | Có khung; metric/AC cần xác minh, Not Run   |
| TC-F09 / AS-09 | TC21 scrape fail; TC22 không báo nhầm target khác; TC23 recovery; workbook TC-010                         | Target lỗi và target đối chứng, `up`, firing/resolved, không tắt VM1                           | Chốt `F_SCRAPE`, X/W; cập nhật AC15 vì P-21; xác minh network/port và nhãn; chạy reliability theo phạm vi được duyệt                        | Có khung; AC15 có gap, Not Run              |
| TC-F10 / AS-10 | TC24 failure metric tăng; TC25 ca bình thường không alert; workbook TC-011; TC35 chỉ hỗ trợ recovery time | Phát hiện qua metric/dashboard/log, receiver thử, khôi phục và ca âm                           | Xác minh metric thực có trên Alertmanager `/metrics`; AC22 mới đề xuất; theo P-04 không đòi Telegram tự báo lỗi của receiver Telegram chính | Có khung; metric/AC cần xác minh, Not Run   |

### Kiểm tra trường dữ liệu và tính nhất quán của các khung AS

Đối chiếu các hàng AS-06–AS-10 ở mục 4 với cấu trúc tuần 4 cho thấy cùng các trường lõi: mục tiêu, truy vết, tiền điều kiện, bước thực hiện, expected result, khôi phục/an toàn, bằng chứng và trạng thái. Các giá trị biến thiên phải được ghi thành giá trị baseline/AC chứ không tự điền: threshold `Y_*`, thời gian duy trì `F_*`, Notification Time `X_*`, Recovery Time `W`, job/instance/host/environment/role, metric name, timestamp và đường dẫn evidence.

| Hạng mục rà | Quy tắc thống nhất                                                                                                      | Kết quả / việc cần làm                                                                                      |
| ----------- | ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| ID          | TC-F06–TC-F12 = mã phạm vi nhiệm vụ; AS-06–AS-10 = mã scenario; TC13–TC45 = testcase tuần 4; TC-xxx = workbook hợp nhất | Giữ cả ID nhiệm vụ và ID nguồn ở bảng crosswalk; không đổi TC13 thành TC-F13 hoặc TC-007.                   |
| Trạng thái  | Not Run / Blocked / Pass / Fail                                                                                         | Mặc định Not Run; Blocked khi thiếu metric, config, quyền hoặc AC; Pass/Fail chỉ sau chạy và có bằng chứng. |
| Truy vết    | FR/NFR/AC + baseline + source testcase                                                                                  | Gắn theo từng scenario; AC20/21/22 và AC24 ghi là đề xuất, không ghi đã duyệt.                              |
| Thời gian   | T0 sự cố; T_detect; T_telegram; T2 bắt đầu khôi phục; T_resolved                                                        | Tách Detection Time, Notification Time, Recovery Time; dùng đồng hồ đồng bộ NFR-12 và X/W baseline.         |
| Labels      | job, instance, host, environment, role, severity/alertname theo cấu hình                                                | Lưu giá trị thực khi chạy; không giả định label chưa kiểm tra.                                              |
| Evidence    | ảnh/query/log/metric cùng thời điểm và ID test                                                                          | Đặt tên evidence có ID testcase, lượt chạy, thời gian; không lưu token/password.                            |

## 6. Rà soát TC-F11 – tích hợp Prometheus → Alertmanager → Telegram

TC-F11 là kiểm tra tích hợp cả luồng: Prometheus đánh giá rule → alert chuyển sang Alertmanager → route/receiver xử lý → Telegram nhận thông báo. Kiểm tra riêng `promtool` chỉ xác nhận cú pháp/cấu hình rule, không thay cho kiểm tra luồng runtime này.

| Bước luồng                 | Cách rà / cách kiểm thử                                                                               | Kết quả mong đợi theo tài liệu                                                               | Nguồn đối chiếu / gap                                                                      |
| -------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| 1. Tạo điều kiện alert     | Dùng alert test hoặc fault đã được duyệt; ghi query/target, T0 và trạng thái trước lỗi                | Điều kiện thực sự đạt ngưỡng/for theo AC và rule đang triển khai                             | TC21/24 hoặc test alert được duyệt; threshold/for vẫn chờ baseline                         |
| 2. Prometheus rule         | Xem Alerts/Prometheus query; ghi Pending/Firing, labels, `activeAt` và thời điểm                      | Rule đúng tên, severity, host/instance; không firing sớm hoặc nhầm target                    | TC21–25, SC-11; cấu hình thật phải được xác nhận                                           |
| 3. Prometheus chuyển alert | Kiểm tra Alertmanager nhận alert và labels được giữ nguyên                                            | Alert xuất hiện ở Alertmanager trong thời gian quy định; grouping/inhibition theo cấu hình   | FR-20–22; ghi lại thời gian và ảnh/log                                                     |
| 4. Route/receiver          | Kiểm tra receiver test được chọn, group/repeat/dedup theo cấu hình                                    | Route đúng nhóm/receiver; không gửi trùng ngoài cấu hình                                     | TC30/31; ghi receiver alias, không ghi secret                                              |
| 5. Telegram nhận           | Chụp thông báo trên thiết bị test; ghi T_telegram, title/body, severity, alert name, host/environment | Nội dung đọc được và đúng labels; Notification Time đối chiếu X\_\* nếu NFR-01 thuộc lượt đo | TC30, TC34; NFR-14; Telegram/receiver phải hoạt động                                       |
| 6. Recovery/Resolved       | Gỡ fault; ghi T2, trạng thái rule và thời điểm Resolved đến Telegram                                  | Rule hết firing; gửi Resolved đúng route và Recovery Time ≤ W nếu baseline quy định          | TC15/18/20/23/31/35 hỗ trợ; không gộp Resolved với Notification Time                       |
| 7. Kết thúc và bằng chứng  | Khôi phục môi trường; đối chiếu timeline Prometheus→Alertmanager→Telegram                             | Có bằng chứng cho từng chặng, hoặc chỉ rõ chặng bị lỗi                                       | Hiện có test rời rạc; bổ sung một record end-to-end có cùng Run ID để chứng minh tích hợp. |

#### TC-F11 coverage input table

Đây là **độ phủ thiết kế theo checklist**, không phải kết quả chạy runtime. `Covered` nghĩa có testcase nguồn và bước kiểm tra rõ; `Partial` nghĩa có liên quan nhưng chưa xác nhận trực tiếp đủ chặng; `Missing` nghĩa chưa có testcase/evidence được liên kết. Tỷ lệ tính: **số tiêu chí Covered / tổng tiêu chí × 100**; Partial không tính vào tử số.

| CheckID | Tiêu chí cần được testcase bao phủ                                                    | Testcase nguồn tuần 4 | CoverageStatus | Gap / ghi chú                                                                                              |
| ------- | ------------------------------------------------------------------------------------- | --------------------- | -------------- | ---------------------------------------------------------------------------------------------------------- |
| F11-01  | Prometheus rule phát sinh alert từ điều kiện test và có trạng thái Pending/Firing     | TC21, TC24            | Covered        | Runtime vẫn Not Run.                                                                                       |
| F11-02  | Alert đến Alertmanager và giữ đúng labels/định danh                                   | TC30, TC31            | Partial        | Có kiểm tra routing/grouping, nhưng chưa có assertion riêng chứng minh handoff và labels tại Alertmanager. |
| F11-03  | Alertmanager chọn đúng route/receiver test                                            | TC30, TC31            | Covered        | Ghi receiver alias, không ghi token/secret.                                                                |
| F11-04  | Telegram nhận firing notification với severity, alert name, host                      | TC30                  | Covered        | Kiểm tra trên thiết bị/receiver test.                                                                      |
| F11-05  | Khôi phục điều kiện và Telegram nhận Resolved                                         | TC31                  | Covered        | Runtime vẫn Not Run.                                                                                       |
| F11-06  | Đo riêng thời gian phát hiện, gửi notification và recovery                            | TC34, TC35            | Covered        | Dùng X/W baseline đã duyệt; giờ đồng bộ theo NFR-12.                                                       |
| F11-07  | Bằng chứng một luồng end-to-end có cùng Run ID từ Prometheus đến Telegram và Resolved | Chưa có               | Missing        | Cần thêm record/ảnh/log liên kết cùng lượt chạy.                                                           |

#### TC-F11 calculated coverage

<!-- TC-F11_COVERAGE_START -->
**TC-F11 design coverage: 5/7 = 71.43%** (Covered: 5; Partial: 1; Missing: 1).
<!-- TC-F11_COVERAGE_END -->


Script sẽ đếm số tiêu chí `Covered`, `Partial`, `Missing` và ghi phần trăm design coverage vào mục `Calculated results` khi chạy. Đây chỉ là độ phủ testcase trên tài liệu, không chứng minh hệ thống đã chạy thành công; trạng thái runtime TC-F11 hiện vẫn `Not Run`. P-04 vẫn áp dụng: Telegram không thể được kỳ vọng báo lỗi của chính receiver Telegram đang hỏng.

## 7. Rà soát TC-F12 – cấu hình, provisioning/rebuild, cleanup và persistence

| NFR/FR        | Nội dung cần rà                                                                                                                                                                             | Testcase nguồn hỗ trợ                          | Bằng chứng cần lưu                                                                                                                  |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| FR-26, NFR-08 | Chạy `promtool check config`, `promtool check rules`, `amtool check-config` trên đúng file có trong repository; rà rule tách theo AS và IP/secret không hard-code trong alert rule.         | TC32; workbook TC-032                          | Ghi lệnh chính xác, thư mục chạy, phiên bản tool, file kiểm tra, exit code/stdout/stderr. Thiếu file/tool: Blocked, không ghi Pass. |
| FR-15, NFR-07 | Thành viên khác dựng lại dashboard/datasource từ Git; đo thời gian và đối chiếu T, AC01/02.                                                                                                 | TC33; workbook TC-014/TC-017                   | Lưu commit/tag, người dựng, T bắt đầu/kết thúc, log và ảnh dashboard/datasource sau rebuild.                                        |
| Cleanup       | Sau kiểm thử bỏ fault; khôi phục service/firewall/config; đóng DB session; bỏ rule/target/file tạm; kiểm tra trạng thái sạch.                                                               | TC13–25, TC32/33; cần checklist hậu kiểm riêng | Lưu checklist từng tài nguyên trước/sau, người xác nhận, thời điểm và evidence; không tự restart/xóa khi chưa được duyệt.           |
| NFR-10        | Rà Git/firewall, token/mật khẩu, Grafana default, quyền exporter và DB exporter; AC24 là đề xuất, chưa có AC trực tiếp.                                                                     | TC40; P-09                                     | Lưu checklist đã che bí mật, kết quả rà và người xác nhận. Không đưa giá trị secret vào evidence.                                   |
| NFR-15        | Rà thuật ngữ, `environment`, mã truy vết và phạm vi P/M/K nhất quán.                                                                                                                        | TC44; workbook TC-033 hỗ trợ usability         | Ghi file/mục đã rà, sai khác và đề xuất chỉnh.                                                                                      |
| NFR-16        | Ghi series/history trước restart; sau restart service rồi VM1 kiểm tra lịch sử, dashboard/datasource, silence/log và notification trùng. AC12/14 liên quan gián tiếp, chưa có AC trực tiếp. | TC45; workbook TC-015 persistence              | Snapshot/query trước-sau, trạng thái dashboard/silence/log và nhật ký restart có phê duyệt.                                         |
| NFR-09        | Mở rộng theo FR-28 là Could; chỉ chạy nếu có nguồn lực và yêu cầu cụ thể.                                                                                                                   | TC33 phần extension                            | Nếu chưa duyệt, ghi Not Run/Out of scope; không tính là lỗi Must.                                                                   |

## 8. Các NFR cần ghi kèm trong báo cáo chạy

- **NFR-04:** soak 24–48 giờ, ghi mốc quan sát `up`, `ALERTS`, target ngoài dự kiến.
- **NFR-05:** trong soak đo tài nguyên Prometheus và tải exporter trên cả ba VM, đối chiếu R/BL-15.1–15.4; không chạy stress case đồng thời.
- **NFR-06:** retention/TSDB theo BL-14; kiểm tra Disk VM1 không vượt `Y_DISK`.
- **NFR-09:** mở rộng là Could.
- **NFR-11:** rà relabel/cardinality; không dùng label biến thiên liên tục; `environment`, `host`, `role` có tập giá trị hữu hạn.
- **NFR-12:** giờ sai lệch >1 giây thì dừng phép đo thời gian NFR-01/02 và đồng bộ lại.
- **NFR-13:** mô tả giới hạn tự giám sát và receiver; không ghi kỳ vọng Telegram tự báo khi chính Telegram lỗi.
- **NFR-14:** kiểm tra tiêu đề Telegram có severity, alert name, host; ngưỡng trên dashboard khớp `Y_*` đã duyệt.

## 9. Mâu thuẫn, phụ thuộc và giới hạn

| Mã               | Phát hiện                                                                                                                                    | Cách xử lý trong testcase                                                                                                                                                                                       |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| P-04             | AS-10 phụ thuộc receiver Telegram chính đang lỗi.                                                                                            | Chỉ yêu cầu phát hiện Metric + Dashboard theo AC22; không kỳ vọng cảnh báo Telegram qua chính receiver đó.                                                                                                      |
| P-09             | NFR-10 chưa có AC trực tiếp; AC24 chỉ là đề xuất. NFR-12 là điều kiện tiên quyết AC15.                                                       | Báo cáo security review là kết quả NFR; không tuyên bố AC24 đã nghiệm thu.                                                                                                                                      |
| P-13             | Chưa xác minh tên metric `mysqld_exporter`.                                                                                                  | Trước AS-08, mở `/metrics`, xác nhận metric thực tế và lưu bằng chứng; chưa xác minh thì Blocked.                                                                                                               |
| P-21             | NFR-03 bao gồm AS-09 nhưng AC15 v0.3 chỉ phủ AC03–AC08.                                                                                      | Không ghi AS-09 reliability đã nghiệm thu theo AC15 hiện tại; cần cập nhật AC15 v0.4. Đề xuất 10 lượt khi thiếu thời gian phải được ghi nhận.                                                                   |
| TC43 / NFR-13    | TC43 tuần 4 ghi “xác nhận giới hạn tự giám sát”, trong khi yêu cầu cập nhật của nhóm nói VM Monitoring dừng hoạt động nay nằm trong phạm vi. | Cần sửa testcase/AC để xác định cách phát hiện VM1 bằng nguồn giám sát độc lập. Prometheus trên VM1 không thể tự cảnh báo khi chính VM1 tắt; không thể lấy Telegram receiver cùng VM1 làm bằng chứng phát hiện. |
| Baseline/AC      | Ngưỡng, `for`, X/W và một số AC20/21/22 chưa được duyệt.                                                                                     | Giữ Chờ xác nhận; không tự điền số hoặc kết luận Pass theo tiêu chí đề xuất.                                                                                                                                    |
| Giờ hệ thống     | Ảnh Prometheus trước đó báo lệch browser/server khoảng 12 phút 50 giây, query `up` trả rỗng.                                                 | Lưu ảnh làm bằng chứng blocker; sửa đồng bộ giờ và xác nhận có dữ liệu mới trước các phép đo thời gian.                                                                                                         |
| Mạng/ICMP        | VirtualBox/NAT/ICMP chưa được xác minh; host probe có thể không chạy.                                                                        | Xác minh cấu hình mạng; nếu ICMP không khả dụng, dùng TCP probe đã thống nhất. Không ảnh hưởng trực tiếp tới target scrape test nếu dùng đúng target/cổng.                                                      |
| Nhiễu tài nguyên | Ba VM dùng chung host; stress có thể làm sai NFR-01.                                                                                         | Giới hạn tải; chạy một kịch bản một thời điểm; lưu tài nguyên host.                                                                                                                                             |

## 10. Coverage truy vết tài liệu trong phạm vi nhiệm vụ

### Coverage framework

| Loại coverage             | Công thức                                                                | Dữ liệu                                                                   |     |
| ------------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------------------------- | --- |
| TC-F11 design coverage    | Số tiêu chí TC-F11 `Covered` / tổng tiêu chí TC-F11 × 100                | CoverageStatus trong TC-F11 coverage input table                          |
| Truy vết yêu cầu FR       | Số FR có ít nhất một testcase liên kết / tổng FR trong inventory × 100   | Mapping requirement trong testcase tuần 4 và `requirements_inventory.csv` |
| Truy vết yêu cầu NFR      | Số NFR có ít nhất một testcase liên kết / tổng NFR trong inventory × 100 | Mapping requirement trong testcase tuần 4 và `requirements_inventory.csv` |
| Prometheus target theo VM | Số VM trong scope có target `UP` / tổng VM trong scope × 100             | `TargetStatus` trong VM input table                                       |
| Metric CPU/RAM theo VM    | Số cặp VM-metric có dữ liệu / tổng cặp CPU và RAM cần có × 100           | `CPUMetric` và `RAMMetric` trong VM input table                           |
| Thực thi testcase         | Số testcase có kết quả Pass hoặc Fail / tổng testcase trong scope × 100  | `Status` trong testcase execution input table                             |
| Pass rate                 | Số testcase Pass / (Pass + Fail) × 100                                   | `Status` trong testcase execution input table                             |

## 10.Kết quả rà môi trường tại thời điểm rà

- Không tìm thấy `baseline.md`, `prometheus.yml`, rule YAML hoặc promtool executable trong workspace lúc rà. Vì vậy chưa xác nhận được threshold/for/X/W và chưa thể tạo log promtool Pass.
- Runtime TC-F06–TC-F11: **Not Run**; các mã TC-F06–TC-F12 là phạm vi rà soát, không được coi là đã chạy chỉ vì có crosswalk.
- TC-F12 validator: **Blocked** nếu vẫn thiếu promtool hoặc file config/rules thật.
- Rebuild/restart/cleanup và review: **Not Run/Chờ thực hiện**; báo cáo không ghi nhận kết quả chưa có.
- Mã testcase nhiệm vụ trong phạm vi báo cáo là TC-F06–TC-F12; các ID TC13–TC45 vẫn được giữ làm mã nguồn tuần 4 và được ánh xạ ở crosswalk, không đổi tên.
