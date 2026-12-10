# Hoàn thiện Khung Test Plan

N4.7  |  Hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

Kế hoạch kiểm thử prototype Monitoring trên 3 VM. Tài liệu liên kết yêu cầu FR/NFR, tình huống AS và tiêu chí AC; xác định cách chạy, bằng chứng và điều kiện đạt. Đây là khung lập kế hoạch, chưa phải biên bản kết quả chạy. Mọi ngưỡng và thời gian đo lấy từ `baseline.md` (BL-xx), không đặt lại trong tài liệu này.

## 1. Thông tin và mục tiêu

| Mục | Nội dung |
| --- | --- |
| Dự án / mã yêu cầu | N4.7 Monitoring / SCRUM-46; Test Plan Nhóm 4 |
| Mốc | Tuần 6 – rà soát và hoàn thiện khung kiểm thử |
| Mục tiêu | Xác định coverage và phương pháp kiểm chứng yêu cầu FR-01–FR-28, NFR-01–NFR-16 và AS-01–AS-10 trong phạm vi prototype. |
| Phạm vi hạ tầng | 3 VM: VM1 Monitoring (Prometheus, Grafana, Alertmanager, Blackbox Exporter, Node Exporter); VM2 Web (Nginx, Node Exporter); VM3 Database (MySQL, mysqld_exporter, Node Exporter). |
| Kênh cảnh báo | Telegram, 1 receiver chính; không ghi token hoặc bí mật trong tài liệu. |
| Phiên bản / trạng thái | 0.2 – cập nhật theo requirements-fr-nfr; kế hoạch. Trạng thái test case mặc định: Not Run. |
| Người chạy / ngày / commit | Điền tại mỗi phiên thực hiện. |

## 2. Quy ước, phạm vi và giới hạn

| Quy ước | Áp dụng trong kế hoạch |
| --- | --- |
| Phạm vi P | Prototype – triển khai và kiểm thử thật trên 3 VM. |
| Phạm vi M | Mô phỏng logic trên chính 3 VM, dùng nhãn `environment` và kịch bản sự cố có kiểm soát; không thêm hạ tầng. |
| Phạm vi K | Khảo sát; không triển khai và không nghiệm thu. |
| Nhãn | `environment` chỉ nhận `Server`, `Cloud Simulation`, `Data Center Simulation`; mọi target có `host`; thành phần Monitoring dùng `role="monitoring"`. |
| Cloud / Data Center | Dùng đúng thuật ngữ `Cloud Simulation` / `Data Center Simulation`. Nền tảng Cloud thực tế, phần cứng Data Center thực tế và các hạng mục ngoài 3 VM không thuộc prototype. |
| Baseline | `baseline.md` là nguồn duy nhất cho BL-xx, gồm Y/F/X/W/N/T/R và tham số cấu hình. Nếu chưa có/chưa được duyệt, test case tương ứng Blocked hoặc ghi giá trị Draft theo baseline. |
| Tiêu chí nghiệm thu | Tham chiếu mã AC trong `acceptance_criteria_0.3.md`; không tự suy diễn nội dung AC khi nguồn tiêu chí chi tiết chưa nằm trong tài liệu đầu vào. |
| Ưu tiên | Dùng đúng mức trong RTM: Bắt buộc, Nên có, Mở rộng. Ghi riêng Phạm vi P/M/K. |

Ngoài phạm vi K: API/autoscaling hoặc dịch vụ thương mại trên nền tảng Cloud thực tế; thiết bị vật lý, IPMI/BMC/RAID, UPS, điện, làm mát, rack, thiết bị mạng SNMP chuyên dụng; nhiều site/cụm; Kubernetes quy mô lớn; tự động khắc phục và giám sát bảo mật chuyên sâu.

## 3. Điều kiện vào, ra và nguyên tắc an toàn

| Điều kiện vào | Điều kiện ra |
| --- | --- |
| Topology 3 VM và target thực tế được ghi nhận; VM1 được bật theo lịch hẹn với Nhóm 2 trước phiên kiểm thử; thời gian các VM và máy đo đồng bộ sai lệch ≤ 1 giây theo NFR-12. | Mỗi ca có Pass/Fail/Blocked/Not Run, dấu thời gian, commit/phiên bản và bằng chứng. |
| Các BL cần cho ca đã có trong baseline; khi thiếu baseline value thì không tự đặt ngưỡng để kết luận. | Bắt buộc trong phạm vi và điều kiện đủ đã chạy; defect và phần phụ thuộc còn mở được ghi rõ. |
| Có quyền thực hiện sự cố kiểm soát được và kế hoạch khôi phục; dùng môi trường test. | Cấu hình/dịch vụ được khôi phục; rule test được dọn; không còn tác động ngoài dự kiến. |
| Rule/config qua `promtool check config`, `promtool check rules`, `amtool check-config` theo loại file. | Báo cáo không tuyên bố đạt nếu chỉ có thiết kế hoặc metric chưa xác minh. |

- Không dừng VM1 để kiểm thử AS-04: Monitoring không thể tự cảnh báo khi chính VM1, Prometheus hoặc Alertmanager ngừng hoạt động (NFR-13). VM1 phải được bật theo lịch hẹn với Nhóm 2 trước phiên kiểm thử.

- AS-04 phải dùng probe kết nối ICMP hoặc TCP độc lập Node Exporter; `up == 0` chỉ dùng cho AS-09, không đủ để kết luận Host Down.

- Chỉ bật inhibition AS-04 → AS-05/AS-07/AS-09 sau khi probe Host Down đã được xác minh tin cậy. AS-09 của role monitoring không bị inhibition.

- Không chạy tải đồng thời; giới hạn stress-ng và thao tác disk; không gây sự cố trên dịch vụ production.

## 4. Ma trận kiểm thử chức năng theo Alert Scenario

Các mã FR/NFR/AC dưới đây là truy vết từ đặc tả. Metric/target ở VM3 hoặc Blackbox chỉ được đánh dấu đạt sau khi kiểm chứng trên môi trường thật. Với AC chỉ mới đề xuất, ghi rõ trạng thái đề xuất; không xem là tiêu chí đã duyệt.

| Alert Scenario | Tên | Đối tượng / metric | Truy vết FR / NFR / AC | Phương pháp | Kết quả mong đợi | Ưu tiên / phạm vi |
| --- | --- | --- | --- | --- | --- | --- |
| AS-01 | CPU Usage High | 3 VM; Node Exporter; `node_cpu_seconds_total` | FR-01,16,21–23,27; NFR-01–03; AC04,09,10,15 | Tạo CPU load giới hạn trên từng VM trong phạm vi test; đo thời gian phát hiện và khôi phục. | Chỉ firing khi vượt Y_CPU đủ F_CPU; nhãn, Telegram và Resolved đúng tiêu chí đã duyệt. | Bắt buộc / P |
| AS-02 | Memory Available Low | 3 VM; Node Exporter; MemAvailable, MemTotal | FR-01,16,21–23,27; NFR-01–03; AC05,09,10,15 | Tạo áp lực RAM có giới hạn; dùng phương pháp đo đã chốt trong baseline. | Chỉ firing khi vượt Y_RAM đủ F_RAM; không báo spike ngắn; khôi phục đúng tiêu chí. | Bắt buộc / P |
| AS-03 | Disk Usage High | 3 VM; filesystem trong phạm vi; avail/size metric | FR-01,16,21–23,27; NFR-01–03; AC06,09,10,15 | Ghi dữ liệu thử có giới hạn trên filesystem test; xác nhận mountpoint và dọn dữ liệu sau test. | Firing theo Y_DISK/F_DISK đã duyệt; không báo filesystem ngoài phạm vi; khôi phục đúng tiêu chí. | Bắt buộc / P |
| AS-04 | Host Down | VM2, VM3; ICMP hoặc TCP probe độc lập exporter | FR-02,17,21–24,27; NFR-01–03,12; AC03,09–11,15 | Theo AC03, tắt VM2 hoặc VM3 trong phiên đã hẹn với Nhóm 2; không tắt VM1. Thực hiện hai ca inhibition tại mục 4.1. | Khi VM3 tắt, chỉ nhận AS-04; khi VM3 vẫn hoạt động nhưng dừng riêng MySQL, AS-07 vẫn firing/được nhận. Phân biệt Host Down với lỗi exporter; đối chiếu F_HOST và inhibition theo mục 8.2 của alert-scenarios. | Bắt buộc / P+M; ICMP phụ thuộc GĐ-08 |
| AS-05 | Web Service Down | VM2; HTTP Blackbox probe; `probe_success`, HTTP status | FR-03,18,21–24,27; NFR-01–03; AC07,09–11,15 | Dừng Nginx hoặc tạo endpoint HTTP lỗi trên VM2 khi VM vẫn hoạt động. | Phát hiện service down theo F_WEB_DOWN; phân biệt với host down; notification và khôi phục đúng tiêu chí. | Bắt buộc / P+M |
| AS-06 | Web Response Time High | VM2; `probe_duration_seconds`, trạng thái HTTP probe | FR-03,18,21–23,27; NFR-02; AC20 (đề xuất) | Tạo độ trễ có kiểm soát khi probe vẫn thành công. | Firing theo Y_WEB_TIME/F_WEB_TIME đã duyệt; không nhầm probe lỗi hoặc timeout thành latency cao. | Nên có / P+M; AC đề xuất |
| AS-07 | Database Unreachable | VM3 MySQL TCP 3306; mysqld_exporter bổ trợ | FR-04,05,19,21–24,27; NFR-01–03; AC08–11,15 | Giữ VM3 hoạt động; dừng riêng MySQL hoặc làm TCP/3306 không truy cập trong phiên test đã duyệt; kiểm tra riêng exporter và kết nối DB. | Khi chỉ MySQL dừng, AS-07 phải firing/được nhận, không bị inhibition bởi AS-04; phân biệt với VM3 down hoặc exporter lỗi; khôi phục thì Resolved. | Bắt buộc / P+M |
| AS-08 | Database Connections High | VM3; metric kết nối từ mysqld_exporter | FR-05,19,21–23,27; NFR-02; AC21 (đề xuất) | Tạo kết nối có kiểm soát trên MySQL test; xác minh metric trước khi chạy và dọn session sau test. | Chỉ firing khi vượt Y_DB_CONN đủ F_DB_CONN đã duyệt; nhãn và khôi phục đúng tiêu chí. | Nên có / P; metric cần xác minh |
| AS-09 | Prometheus Scrape Target Failure | Các target; `up`, scrape metrics; role monitoring | FR-07,20–24,27; NFR-01,03,04,13; AC19 | Dừng exporter test hoặc chặn scrape tạm thời; sau đó khôi phục target. | `up=0` đủ F_SCRAPE thì cảnh báo; khi phục hồi `up=1` và alert Resolved; không inhibition cảnh báo role monitoring. | Bắt buộc / P |
| AS-10 | Alertmanager Notification Failure | Alertmanager metrics, log và dashboard | FR-08,20–22,27; NFR-13; AC22 (đề xuất) | Tạo lỗi gửi có kiểm soát trên receiver test; xác minh metric/series trước khi kiểm tra. | Ghi nhận lỗi theo tiêu chí đã duyệt; không yêu cầu Telegram báo lỗi qua chính receiver đang hỏng. | Nên có / P; AC đề xuất |

### 4.1 Hai ca xác minh inhibition theo alert-scenarios mục 8.2

| Ca | Thao tác | Kết quả mong đợi |
| --- | --- | --- |
| VM3 down theo AC03 | Trong phiên đã hẹn với Nhóm 2, tắt VM3; giữ VM1 hoạt động để theo dõi. | Chỉ nhận cảnh báo AS-04 cho VM3; các cảnh báo phụ thuộc VM3 bị inhibition theo cấu hình. |
| MySQL down riêng | Giữ VM3 hoạt động và probe host thành công; dừng riêng MySQL hoặc làm TCP/3306 không truy cập trong môi trường test. | AS-07 vẫn firing/được nhận; không phát AS-04 và không bị inhibition bởi AS-04. |

## 5. Kiểm thử phi chức năng

| Mã | Yêu cầu | Cách kiểm chứng / tiêu chí |
| --- | --- | --- |
| NFR-01 | Notification Time | AS tương ứng; đo từ mốc bắt đầu sự cố đến nhận Telegram; báo riêng Detection Time và Notification Time. Đối chiếu X_* trong BL-13.x. |
| NFR-02 | Recovery Time | Đo từ mốc khắc phục đến notification Resolved; so với W tại BL-13.10. |
| NFR-03 | Độ tin cậy cảnh báo | AS-01–AS-05, AS-07, AS-09: 10–20 lượt; tỷ lệ phát hiện đúng 100%; báo min/max/median; kiểm tra không false alert khi không có sự cố trong phiên. AS-09 có khuyến nghị 10 lần nếu thiếu thời gian theo ghi chú P-21. |
| NFR-04 | Ổn định | Soak test liên tục 24–48 giờ; quan sát `up`, `ALERTS`, target ngoài dự kiến. |
| NFR-05 | Tài nguyên | Trong soak test đo tài nguyên Prometheus và tải exporter trên cả 3 VM; đối chiếu R và BL-15.1–15.4. Không chạy stress case đồng thời. |
| NFR-06 | Lưu trữ | Kiểm tra retention theo BL-14 và dung lượng TSDB; bảo đảm không làm Disk VM1 vượt Y_DISK. |
| NFR-07 | Tái tạo | Thành viên khác dựng theo tài liệu trong ≤ T giờ và đạt AC01, AC02. |
| NFR-08 | Bảo trì | Rà soát cấu hình theo lớp Server/dịch vụ/Monitoring, file rule tách theo AS, không hard-code IP trong rule. |
| NFR-09 | Mở rộng | Đánh giá FR-28 (Mở rộng): thêm target/nhãn/nguồn không đổi thành phần lõi; chỉ thực hiện khi có nguồn lực. |
| NFR-10 | Bảo mật cơ bản | Rà Git và firewall: không commit token Telegram, mật khẩu DB/Grafana; đổi Grafana default; exporter chỉ cho VM1 truy cập; DB exporter dùng quyền đọc thống kê. AC24 mới là đề xuất. |
| NFR-11 | Cardinality | Rà relabel; không dùng nhãn biến đổi liên tục; tập `environment`, `host`, `role` hữu hạn và được liệt kê. |
| NFR-12 | Đồng bộ giờ | Trước mỗi phiên đo kiểm tra NTP/chrony trên 3 VM và máy đo; sai lệch ≤ 1 giây. |
| NFR-13 | Giới hạn tự giám sát | Heartbeat ngoài được triển khai theo QĐ-07 để giám sát khả năng hoạt động của hệ thống monitoring. Prometheus/Alertmanager không thể tự bảo đảm gửi cảnh báo qua chính thành phần hoặc kênh đang gặp lỗi; lỗi Telegram cần được phát hiện qua cơ chế độc lập. |
| NFR-14 | Usability | Rà notification trên điện thoại: dòng tiêu đề có severity, alert name, host; dashboard threshold khớp Y_*. |
| NFR-15 | Thuật ngữ/tài liệu | Rà đúng nhãn environment, thuật ngữ Cloud Simulation/Data Center Simulation, mã truy vết, phạm vi P/M/K. |
| NFR-16 | Bền vững qua restart | Ghi số series/khoảng lịch sử; restart dịch vụ rồi restart VM1; xác nhận dữ liệu, Grafana dashboard/datasource, Alertmanager silence/log còn; không gửi notification trùng. Liên quan AC12/14 gián tiếp, chưa có AC trực tiếp. |

## 6. Truy vết và tình trạng điểm cần chốt

| Nhóm coverage | Liên kết chính | Ghi chú kiểm soát |
| --- | --- | --- |
| AS-01–AS-03 | FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC04–06, 09, 10, 15 | Lấy Y_* và F_* theo baseline đã chốt; dùng phương pháp RAM thống nhất trong baseline. F_DISK đã được xác định trong baseline và cần áp dụng cùng AC06 khi kiểm thử. |
| AS-04 | FR-02, FR-17, FR-21–24, FR-27; NFR-01–03,12; AC03,09–11,15 | Theo AC03, tắt VM2 hoặc VM3 theo lịch; xác minh hai ca inhibition tại mục 4.1; phân biệt Host Down và scrape. |
| AS-05–AS-06 | FR-03, FR-18, FR-21–23, FR-27; AC07, AC20 đề xuất | Kiểm thử âm: dừng Nginx khi VM2 vẫn chạy phải phát hiện AS-05; response time chỉ đánh giá khi probe thành công. |
| AS-07–AS-08 | FR-04, FR-05, FR-19; AC08, AC21 đề xuất | MySQL/port 3306 đã chốt; metric mysqld_exporter phải kiểm chứng trên `/metrics`; SQL check FR-06 là Mở rộng. |
| AS-09–AS-10 | FR-07, FR-08, FR-20–24; NFR-13; AC19 bắt buộc, AC22 đề xuất | AS-10 chỉ phát hiện qua metric/dashboard; Telegram lỗi có thể khiến chính alert không được gửi. |
| Dashboard/provisioning/security | FR-11–15, FR-26; NFR-08,10,11,14; AC12,13,17 | AC23 (lọc environment/host) và AC24 (secrets/password) là đề xuất bổ sung, chưa phải AC đã phê duyệt. |
| Vận hành dài hạn | FR-10; NFR-04–07,12,16; AC01,02,12,14 | Tách soak, đo tài nguyên, retention, tái tạo môi trường và restart persistence thành các phiên riêng. |

## 7. Quy trình thực hiện và mẫu ghi nhận

1. Ghi phiên bản cấu hình, branch/commit, phiên bản dịch vụ, VM/target, giờ hệ thống và BL áp dụng.

1. Kiểm tra điều kiện vào, metric nền và target health; lưu truy vấn hoặc ảnh trước khi gây sự cố.

1. Sao lưu config; áp dụng đúng một kịch bản sự cố có kiểm soát; ghi các mốc T0 sự cố, T1 detection, T2 Telegram, T3 khắc phục, T4 Resolved.

1. Đối chiếu điều kiện alert, labels, Dashboard, notification, thời gian và trạng thái khôi phục với tiêu chí tương ứng.

1. Khôi phục dịch vụ/tài nguyên; xác nhận metrics bình thường và resolved; xóa alert rule/kịch bản tạm; xác nhận cấu hình sạch.

1. Đặt trạng thái ca; lưu bằng chứng theo ID test case; tạo defect nếu sai khác; không ghi secrets trong ảnh hoặc log.

| Test Case ID | Run # | Trạng thái | T0–T4 / đo được | Bằng chứng | Defect / ghi chú |
| --- | --- | --- | --- | --- | --- |
| Điền mã | 01 | Not Run | TBD | TBD | TBD |

| Trạng thái | Quy tắc |
| --- | --- |
| Pass | Kết quả khớp tiêu chí đã duyệt và có bằng chứng. |
| Fail | Sai khác tái hiện được; ghi bước, dấu thời gian, log/ảnh và defect. |
| Blocked | Thiếu metric, target, baseline, quyết định hoặc quyền thao tác; nêu phụ thuộc. |
| Not Run | Chưa thực hiện; không tính là đạt. |

## 8. Checklist hoàn thiện tuần 6

- [ ] Xác nhận topology và target trên đủ 3 VM; hẹn với Nhóm 2 để bật VM1 trước phiên kiểm thử; Node Exporter hiện diện cả VM1/VM2/VM3 theo FR-01.

- [ ] Chốt ngưỡng/phương pháp/for và liên kết giá trị BL từ baseline.md; không chép ngưỡng riêng vào test plan.

- [ ] Xác minh Blackbox ICMP/TCP, HTTP probe và MySQL TCP 3306; xác minh metric mysqld_exporter trên VM3.

- [ ] Xác nhận tiêu chí AC nguồn; đánh dấu rõ AC20/21/22/23/24 nếu còn là đề xuất.

- [ ] Chuẩn bị kịch bản test an toàn, bằng chứng, khôi phục và cleanup cho từng case.

- [ ] Đăng ký các ca NFR-01–16 theo môi trường và lịch của Nhóm 4; NFR-03 cần thời lượng lặp và NFR-04 cần 24–48 giờ.

- [ ] Rà soát hai ca inhibition theo mục 4.1: tắt VM3 chỉ nhận AS-04; dừng riêng MySQL vẫn nhận AS-07.

---

## Phụ lục A. Kiến thức nền về kiểm thử

Phụ lục giữ lại nội dung lý thuyết riêng từ tài liệu khung. Phần kế hoạch kiểm thử phía trên là nội dung áp dụng cho đề tài; bảng checklist khung chung đã được lược bỏ vì phạm vi, điều kiện và quy trình cụ thể đã có trong kế hoạch.

### A.1. Tổng quan về kiểm thử phần mềm

#### A.1.1. Kiểm thử phần mềm là gì?

**Kiểm thử phần mềm (Software Testing)** là hoạt động đánh giá phần mềm hoặc hệ thống nhằm xem xét sản phẩm có đáp ứng các yêu cầu đã đặt ra hay không và phát hiện những sai lệch có thể xảy ra.

Ở góc độ nhóm kiểm thử, công việc không chỉ là chạy thử hệ thống. Nhóm cần tìm hiểu yêu cầu, xác định phạm vi cần kiểm tra, chuẩn bị kế hoạch, theo dõi kết quả và ghi nhận những vấn đề phát hiện được.

#### A.1.2. Mục đích của kiểm thử

- Phát hiện sai sót hoặc những điểm chưa phù hợp với yêu cầu.
- Kiểm tra xem hệ thống có đáp ứng mục tiêu đã đề ra hay không.
- Cung cấp thông tin về chất lượng và tình trạng hoạt động của hệ thống.
- Hỗ trợ nhóm dự án nhận biết rủi ro trước khi nghiệm thu hoặc trình diễn.
- Tạo cơ sở để theo dõi, trao đổi và xử lý các vấn đề phát sinh.

#### A.1.3. Kiểm thử và gỡ lỗi

| Nội dung            | Kiểm thử (Testing)                                          | Gỡ lỗi (Debugging)                                     |
| ------------------- | ----------------------------------------------------------- | ------------------------------------------------------ |
| Mục đích            | Phát hiện và ghi nhận sai lệch                              | Tìm nguyên nhân và khắc phục lỗi                       |
| Công việc chính     | Đối chiếu kết quả thực tế với yêu cầu hoặc kết quả mong đợi | Phân tích mã nguồn, cấu hình hoặc thành phần liên quan |
| Kết quả             | Kết quả kiểm thử và thông tin vấn đề                        | Nguyên nhân và phần đã được sửa                        |
| Vai trò trong dự án | Nhóm kiểm thử kiểm tra, mô tả và báo cáo vấn đề             | Nhóm phụ trách kỹ thuật phân tích và sửa chữa          |

### A.2. Một số thuật ngữ kiểm thử cơ bản

| Thuật ngữ          | Ý nghĩa                                                                                                    |
| ------------------ | ---------------------------------------------------------------------------------------------------------- |
| Software Testing   | Hoạt động đánh giá phần mềm/hệ thống để tìm sai lệch và xem xét mức độ đáp ứng yêu cầu                     |
| Defect / Bug       | Sai sót khiến kết quả hoặc hoạt động thực tế khác với yêu cầu                                              |
| Test Plan          | Tài liệu kế hoạch kiểm thử, xác định mục tiêu, phạm vi, chiến lược, môi trường, dữ liệu, tiến độ và rủi ro |
| Test Scenario (TS) | Kịch bản kiểm thử mô tả tình huống cần kiểm tra ở mức tổng quát                                            |
| Test Case (TC)     | Ca kiểm thử mô tả điều kiện, dữ liệu, các bước thực hiện và kết quả mong đợi cụ thể                        |
| Test Data          | Dữ liệu được chuẩn bị hoặc sử dụng cho hoạt động kiểm thử                                                  |
| Test Environment   | Môi trường phần cứng, phần mềm, hệ điều hành, mạng và cấu hình phục vụ kiểm thử                            |
| Expected Result    | Kết quả mong đợi theo yêu cầu                                                                              |
| Actual Result      | Kết quả thực tế thu được khi thực hiện kiểm thử                                                            |
| Entry Criteria     | Điều kiện cần đáp ứng trước khi bắt đầu một hoạt động kiểm thử                                             |
| Exit Criteria      | Điều kiện dùng để xác định khi nào có thể kết thúc hoạt động kiểm thử                                      |
| Retesting          | Kiểm tra lại nội dung đã được sửa để xác nhận vấn đề trước đó đã được khắc phục                            |
| Regression Testing | Kiểm tra những chức năng liên quan để xem thay đổi có gây ảnh hưởng ngoài dự kiến hay không                |

#### A.2.1. Phân biệt Test Plan, Test Scenario và Test Case

- **Test Plan:** xác định định hướng và cách tổ chức hoạt động kiểm thử: kiểm thử nội dung gì, trong phạm vi nào, sử dụng môi trường và công cụ nào, ai phụ trách và thực hiện theo tiến độ nào.
- **Test Scenario:** mô tả một tình huống hoặc luồng cần kiểm tra ở mức tổng quát.
- **Test Case:** cụ thể hóa tình huống thành các điều kiện, dữ liệu, bước thực hiện và kết quả mong đợi.

### A.3. Bảy nguyên tắc kiểm thử

1. **Kiểm thử cho thấy sự hiện diện của lỗi:** kiểm thử có thể phát hiện lỗi nhưng không thể chứng minh chắc chắn hệ thống hoàn toàn không còn lỗi.
2. **Không thể kiểm thử toàn diện mọi trường hợp:** số lượng tổ hợp dữ liệu và tình huống có thể rất lớn.
3. **Kiểm thử sớm giúp tiết kiệm thời gian và chi phí:** phát hiện vấn đề từ sớm thường giúp việc xử lý thuận lợi hơn.
4. **Lỗi thường tập trung ở một số khu vực:** những thành phần phức tạp hoặc thường xuyên thay đổi có thể cần được chú ý nhiều hơn.
5. **Lặp lại cùng một bộ kiểm thử có thể giảm hiệu quả:** cần xem xét cập nhật nội dung kiểm thử khi hệ thống thay đổi.
6. **Kiểm thử phụ thuộc vào bối cảnh:** phương pháp kiểm thử cần phù hợp với loại hệ thống và mục tiêu dự án.
7. **Không có lỗi được phát hiện không đồng nghĩa sản phẩm đáp ứng mọi nhu cầu:** hệ thống vẫn cần được đánh giá dựa trên yêu cầu thực tế.

### A.4. Các mức kiểm thử

| Mức kiểm thử             | Nội dung khái quát                                        | Liên hệ với đề tài                                                                        |
| ------------------------ | --------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Unit / Component Testing | Kiểm tra một đơn vị hoặc thành phần riêng lẻ              | Có thể xem xét từng thành phần giám sát khi phạm vi và trách nhiệm kiểm thử được xác định |
| Integration Testing      | Kiểm tra sự kết nối và phối hợp giữa các thành phần       | Xem xét luồng trao đổi dữ liệu giữa Exporter, Prometheus, Grafana và Alertmanager         |
| System Testing           | Đánh giá hệ thống tổng thể theo yêu cầu                   | Xem xét hoạt động chung của hệ thống giám sát                                             |
| Acceptance Testing       | Đánh giá hệ thống có đáp ứng tiêu chí chấp nhận hay không | Đối chiếu kết quả hệ thống với yêu cầu đã thống nhất trước khi nghiệm thu hoặc trình diễn |

### A.5. Các kỹ thuật và loại kiểm thử

#### A.5.1. Kỹ thuật kiểm thử theo mức độ hiểu biết về bên trong hệ thống

| Kỹ thuật          | Nội dung                                                                       |
| ----------------- | ------------------------------------------------------------------------------ |
| Black-box Testing | Kiểm thử dựa trên đầu vào và đầu ra, không cần xem cấu trúc mã nguồn bên trong |
| White-box Testing | Kiểm thử dựa trên cấu trúc, logic hoặc mã nguồn bên trong                      |
| Grey-box Testing  | Kết hợp kiểm tra đầu vào/đầu ra với một phần hiểu biết về cấu trúc bên trong   |

#### A.5.2. Một số loại kiểm thử thường gặp

| Loại kiểm thử            | Nội dung khái quát                                                     |
| ------------------------ | ---------------------------------------------------------------------- |
| Functional Testing       | Kiểm tra chức năng có hoạt động theo yêu cầu hay không                 |
| Non-functional Testing   | Đánh giá các đặc tính chất lượng như hiệu năng, độ ổn định và khả dụng |
| API Testing              | Kiểm tra khả năng tiếp nhận và phản hồi yêu cầu của API                |
| Performance Testing      | Đánh giá thời gian phản hồi và khả năng xử lý tải                      |
| Stability / Soak Testing | Theo dõi hệ thống trong một khoảng thời gian để xem xét độ ổn định     |
| Alert Testing            | Kiểm tra hoạt động cảnh báo theo điều kiện đã được cấu hình            |

### A.6. Khái quát về quy trình kiểm thử

Một quy trình kiểm thử tổng quát có thể gồm các hoạt động sau:

```text
Tìm hiểu và phân tích yêu cầu
             ↓
Xây dựng Test Plan
             ↓
Thiết kế Test Scenario và Test Case
             ↓
Chuẩn bị môi trường và dữ liệu
             ↓
Thực hiện kiểm thử
             ↓
Ghi nhận và báo cáo kết quả
             ↓
Kiểm thử lại / kiểm thử hồi quy khi cần
             ↓
Tổng hợp và kết thúc đợt kiểm thử
```

### A.7. Kiến thức nền về hệ thống giám sát

Để xây dựng khung Test Plan phù hợp với đề tài, cần hiểu sơ bộ vai trò của những thành phần chính trong hệ thống giám sát.

| Thuật ngữ / Thành phần | Ý nghĩa khái quát                                                                  |
| ---------------------- | -----------------------------------------------------------------------------------|
| Metric                 | Số liệu đo lường theo thời gian, ví dụ CPU, RAM, Disk, Network hoặc Uptime         |
| Exporter               | Thành phần cung cấp metric để Prometheus thu thập                                  |
| Scrape                 | Quá trình Prometheus định kỳ lấy dữ liệu từ một target                             |
| Target                 | Đối tượng hoặc endpoint được Prometheus cấu hình để thu thập dữ liệu               |
| PromQL                 | Ngôn ngữ truy vấn dữ liệu của Prometheus                                           |
| Alert Rule             | Điều kiện được cấu hình để phát sinh cảnh báo                                      |
| Alertmanager           | Thành phần tiếp nhận và xử lý thông báo cảnh báo                                   |
| Dashboard              | Giao diện trực quan hóa dữ liệu giám sát, ví dụ trên Grafana                       |
| Cloud Simulation       | Mô phỏng việc thêm/bớt target giám sát trên VM; không giám sát nền tảng Cloud thật |

#### A.7.1. Vai trò tổng quát của các thành phần trong đề tài

| Thành phần        | Vai trò                                                                                        |
| ----------------- | ---------------------------------------------------------------------------------------------- |
| Prometheus        | Thu thập, lưu trữ và hỗ trợ truy vấn metric                                                    |
| Node Exporter     | Cung cấp metric liên quan đến máy chủ                                                          |
| Grafana           | Hiển thị dữ liệu giám sát dưới dạng dashboard                                                  |
| Alertmanager      | Tiếp nhận và xử lý thông báo cảnh báo                                                          |
| Blackbox Exporter | Hỗ trợ kiểm tra khả năng truy cập endpoint hoặc dịch vụ theo cấu hình                          |
| Cloud Simulation  | Mô phỏng việc thêm/bớt target giám sát trên VM; không kết nối hay giám sát nền tảng Cloud thật |
