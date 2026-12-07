# Test Case and Promtool Validation

**Người thực hiện:** Phan Khánh Du, Nhóm 4
**Phạm vi testcase:** TC01–TC12, TC26–TC29 và TC34–TC39. Nội dung dưới đây dùng cấu trúc trường theo mẫu N4; các case được giữ đúng phạm vi công việc của Du.
**Trạng thái ban đầu:** Not Run. Ngưỡng/thời lượng chưa được phê duyệt phải ghi Chờ xác nhận; không tự đặt giá trị.

## Test case của Du

Khung mỗi case gồm mục tiêu, truy vết, đối tượng/chỉ số, tiền điều kiện, bước chạy, kết quả mong đợi, khôi phục/an toàn, bằng chứng và trạng thái.

### TC01 – AS-01 CPU: Kích hoạt cảnh báo CPU cao

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kích hoạt cảnh báo CPU cao. |
| Phạm vi / truy vết | Must / P; FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC04 |
| Đối tượng/chỉ số | AS-01 CPU. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Node Exporter của VM được chọn đang UP; metric/target đã được xác minh; Y_CPU, F_CPU và X_CPU sẽ lấy từ baseline sau khi được chốt. Ghi rõ giới hạn tải an toàn. |
| Bước chạy | Chạy một workload CPU có giới hạn trên một VM mỗi lần; ghi t0 khi CPU thực tế vượt Y_CPU; theo dõi metric, Pending/Firing, labels và thời điểm nhận Telegram. |
| Kết quả mong đợi | Chỉ Firing khi CPU vượt Y_CPU liên tục đủ F_CPU; ghi riêng Detection Time và Notification Time, đối chiếu X_CPU đã duyệt. Không kết luận đạt từ cấu hình hoặc giá trị Draft. |
| Khôi phục/an toàn | Tạo tải có giới hạn trên một VM mỗi lần; dừng workload ngay khi chạm giới hạn an toàn; khôi phục tải nền. |
| Bằng chứng | Metric CPU, trạng thái alert, labels, T0, thời điểm firing/Telegram và thời điểm dừng tải. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC02 – AS-01 CPU: Kiểm tra spike ngắn và phục hồi CPU

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kiểm tra spike ngắn và phục hồi CPU. |
| Phạm vi / truy vết | Must / P; FR-16, FR-23; NFR-02–03; AC10, AC15 |
| Đối tượng/chỉ số | AS-01 CPU. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Y_CPU, F_CPU và W đã được xác nhận; có cách dừng workload và khôi phục VM an toàn. |
| Bước chạy | Tạo spike ngắn hơn F_CPU; xác nhận không Firing. Sau đó chạy tải đủ điều kiện, ghi nhận Firing, dừng tải và theo dõi Resolved. |
| Kết quả mong đợi | Spike ngắn không Firing; tải đủ điều kiện mới Firing; sau khắc phục có Resolved trong W đã duyệt. Trạng thái hiện tại Not Run. |
| Khôi phục/an toàn | Không chạy stress đồng thời; dừng workload sau lượt thử và xác nhận CPU trở về mức nền. |
| Bằng chứng | Chuỗi metric trước/trong/sau spike; alert state và thời gian Resolved. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC03 – AS-02 RAM: Kích hoạt cảnh báo RAM Usage cao

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kích hoạt cảnh báo RAM Usage cao. |
| Phạm vi / truy vết | Must / P; FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC05 |
| Đối tượng/chỉ số | AS-02 RAM. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Node Exporter target UP; thống nhất một phương pháp RAM theo baseline: 100 × (1 − MemAvailable/MemTotal); Y_RAM/F_RAM đã được chốt. |
| Bước chạy | Tạo áp lực RAM có giới hạn trên một VM test; theo dõi metric RAM đã thống nhất và trạng thái alert. |
| Kết quả mong đợi | Firing khi RAM Usage vượt Y_RAM đủ F_RAM; nhãn host/environment đúng. Dừng workload trước khi có nguy cơ OOM. |
| Khôi phục/an toàn | Giới hạn áp lực bộ nhớ; dừng trước nguy cơ OOM; chỉ chạy trên VM test được duyệt. |
| Bằng chứng | Metric RAM đã thống nhất, MemAvailable nếu áp dụng, trạng thái alert và mức nền. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC04 – AS-02 RAM: Kiểm tra dưới ngưỡng và hồi phục RAM

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kiểm tra dưới ngưỡng và hồi phục RAM. |
| Phạm vi / truy vết | Must / P; FR-16, FR-23; NFR-02–03; AC10, AC15 |
| Đối tượng/chỉ số | AS-02 RAM. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Y_RAM, F_RAM và điều kiện Resolved đã được chốt; workload có thể dừng an toàn. |
| Bước chạy | Xác nhận dưới ngưỡng không phát sinh alert mới; tạo tải để kích hoạt; giải phóng tải và theo dõi Resolved. |
| Kết quả mong đợi | Không Firing dưới ngưỡng; Firing đúng điều kiện; Resolved trong W đã duyệt sau khi RAM phục hồi. |
| Khôi phục/an toàn | Giải phóng workload sau thử; kiểm tra RAM phục hồi; không để lại tiến trình test. |
| Bằng chứng | Metric RAM và alert state trước/trong/sau khi giải phóng tải. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC05 – AS-03 Disk: Kích hoạt cảnh báo filesystem gần đầy

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kích hoạt cảnh báo filesystem gần đầy. |
| Phạm vi / truy vết | Must / P; FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC06 |
| Đối tượng/chỉ số | AS-03 Disk. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Đã xác định filesystem test riêng, mountpoint được giám sát và thao tác dọn. Y_DISK/F_DISK còn Draft; AC06 và baseline hiện có nội dung cần đối chiếu. |
| Bước chạy | Chỉ sau khi mountpoint và giới hạn an toàn được duyệt: tạo file thử có giới hạn trên filesystem test riêng; theo dõi avail/size và alert; không làm đầy filesystem hệ điều hành. |
| Kết quả mong đợi | Cảnh báo chỉ áp dụng đúng mount/host sau khi đạt tiêu chí AC06 đã thống nhất. Hiện Chờ xác nhận vì baseline Draft và nội dung F_DISK giữa AC 0.3 với ghi chú baseline chưa nhất quán. |
| Khôi phục/an toàn | Chỉ dùng filesystem test riêng và file có giới hạn; không làm đầy filesystem hệ điều hành; xóa file sau thử. |
| Bằng chứng | Filesystem/mountpoint, avail/size trước-trong-sau, alert state và xác nhận file thử đã xóa. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC06 – AS-03 Disk: Loại filesystem ngoài phạm vi và dọn dữ liệu

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Loại filesystem ngoài phạm vi và dọn dữ liệu. |
| Phạm vi / truy vết | Must / P; FR-16, FR-23; NFR-02–03; AC10, AC15 |
| Đối tượng/chỉ số | AS-03 Disk. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Danh sách filesystem trong/ngoài phạm vi và rule filter đã được xác nhận; có môi trường test. Không ghi lượng dữ liệu lớn lên filesystem ngoài phạm vi. |
| Bước chạy | Rà rule/metric selector để xác nhận loại trừ mount ngoài phạm vi (ví dụ tmpfs/overlay); nếu cần dùng fixture nhỏ trong môi trường test, dọn ngay sau kiểm tra. |
| Kết quả mong đợi | Không có alert cho filesystem ngoài phạm vi; không làm đầy hoặc gây thay đổi đáng kể lên filesystem; trạng thái/config trở về sạch sau kiểm tra. |
| Khôi phục/an toàn | Không ghi dữ liệu lớn vào mount ngoài phạm vi; dọn fixture ngay và kiểm tra dung lượng đã trở lại. |
| Bằng chứng | Selector/mount được rà, kết quả không báo nhầm và xác nhận cleanup. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC07 – AS-04 Host Down: Probe host thất bại

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Probe host thất bại. |
| Phạm vi / truy vết | Must / P+M; FR-02, FR-17, FR-21–24, FR-27; NFR-01,12; AC03 |
| Đối tượng/chỉ số | AS-04 Host Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Blackbox ICMP probe hoạt động; nếu ICMP không khả dụng, phương án TCP probe đã được xác nhận; target là VM2 hoặc VM3; F_HOST đã được chốt. |
| Bước chạy | Ngắt probe có kiểm soát tới một host test mà không tắt VM1; quan sát probe result, Node Exporter scrape và alert riêng biệt. |
| Kết quả mong đợi | Probe độc lập thất bại đủ F_HOST thì Host Down Firing; không dùng riêng up=0 để kết luận Host Down. Chưa chạy cho tới khi probe/môi trường sẵn sàng. |
| Khôi phục/an toàn | Không dừng VM1; chỉ làm probe tới VM test thất bại theo phê duyệt; khôi phục probe ngay. |
| Bằng chứng | Probe result, target/host, trạng thái Node Exporter, alert labels và timestamps. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC08 – AS-04 Host Down: Phân biệt Node Exporter lỗi với host down

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Phân biệt Node Exporter lỗi với host down. |
| Phạm vi / truy vết | Must / P+M; FR-02, FR-07, FR-17; AC03, AC19 |
| Đối tượng/chỉ số | AS-04 Host Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Probe ICMP/TCP tới host test đang thành công; có thể dừng riêng Node Exporter và khởi động lại. |
| Bước chạy | Dừng riêng Node Exporter trong khi giữ probe host thành công; so sánh up với probe result. |
| Kết quả mong đợi | Scrape failure được phân biệt với Host Down; probe vẫn thành công thì không kết luận host down. Khởi động lại exporter sau kiểm tra. |
| Khôi phục/an toàn | Chỉ dừng Node Exporter, giữ probe host thành công; khởi động lại exporter sau thử. |
| Bằng chứng | Probe thành công cùng lúc exporter scrape lỗi, để chứng minh phân biệt hai trạng thái. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC09 – AS-04 Host Down: Khôi phục probe và kiểm tra inhibition

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Khôi phục probe và kiểm tra inhibition. |
| Phạm vi / truy vết | Should / P+M; FR-23–24, FR-27; NFR-02; AC10–11 |
| Đối tượng/chỉ số | AS-04 Host Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Host Down probe đã được xác minh tin cậy; inhibition và nhãn host/scenario đã được review; có quyền chạy kiểm tra trong môi trường test. |
| Bước chạy | Sau khi xác nhận Host Down, kiểm tra cảnh báo dịch vụ/scrape phụ thuộc cùng host được hạn chế đúng theo AC11; so sánh với host khác và role=monitoring. |
| Kết quả mong đợi | Inhibition chỉ áp dụng cho cảnh báo phụ thuộc cùng host theo thiết kế được duyệt; không chặn cảnh báo của host khác/role monitoring. Dịch vụ vẫn được cảnh báo khi host còn truy cập. |
| Khôi phục/an toàn | Chỉ kiểm tra inhibition sau khi probe tin cậy; xóa alert thử và xác nhận không ảnh hưởng host khác/role monitoring. |
| Bằng chứng | Alert/labels cùng-host và khác-host, kết quả inhibition, trạng thái role monitoring và cleanup. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC10 – AS-05 Web Down: Dừng Nginx khi VM2 vẫn chạy

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Dừng Nginx khi VM2 vẫn chạy. |
| Phạm vi / truy vết | Must / P+M; FR-03, FR-18, FR-21–23, FR-27; NFR-01; AC07 |
| Đối tượng/chỉ số | AS-05 Web Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | VM2 còn hoạt động; HTTP probe/endpoint test ban đầu thành công; endpoint không phục vụ production; F_WEB_DOWN đã được chốt. |
| Bước chạy | Dừng riêng Nginx hoặc làm endpoint test không truy cập được; không tắt VM2; quan sát probe_success/status và alert. |
| Kết quả mong đợi | Web Down Firing sau điều kiện đã duyệt; phân biệt dịch vụ dừng với host down. Khôi phục Nginx sau kiểm tra. |
| Khôi phục/an toàn | Chỉ dừng Nginx hoặc endpoint test; không tắt VM2; khởi động lại dịch vụ sau lượt thử. |
| Bằng chứng | HTTP probe/status, trạng thái VM2/Nginx, alert firing và kết quả khôi phục. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC11 – AS-05 Web Down: Kiểm tra HTTP code được phép và bị từ chối

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kiểm tra HTTP code được phép và bị từ chối. |
| Phạm vi / truy vết | Must / P+M; FR-03, FR-18; AC07 |
| Đối tượng/chỉ số | AS-05 Web Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Blackbox module và danh sách HTTP code được chấp nhận đã được cấu hình tường minh; có endpoint test. |
| Bước chạy | Kiểm tra endpoint trả code thuộc danh sách cho phép rồi code không thuộc danh sách; quan sát probe result/status. |
| Kết quả mong đợi | Probe success/failure khớp chính xác cấu hình module; không coi code được chấp nhận nếu chưa được khai báo. |
| Khôi phục/an toàn | Chỉ dùng endpoint test; không thay đổi mã HTTP của dịch vụ production; hoàn tác cấu hình thử. |
| Bằng chứng | HTTP status được phép/bị từ chối, probe result và cấu hình module đã kiểm tra. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC12 – AS-05 Web Down: Khởi động lại Nginx và xác nhận Resolved

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Khởi động lại Nginx và xác nhận Resolved. |
| Phạm vi / truy vết | Must / P; FR-18, FR-23, FR-27; NFR-02; AC10 |
| Đối tượng/chỉ số | AS-05 Web Down. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | TC10 đã Firing; endpoint test khôi phục được; W đã được chốt và Alertmanager gửi resolved. |
| Bước chạy | Khởi động lại Nginx/khôi phục endpoint; xác nhận HTTP probe thành công và theo dõi alert cùng Telegram. |
| Kết quả mong đợi | Alert Resolved trong W đã duyệt; probe trở lại bình thường; test rule tạm được dọn. |
| Khôi phục/an toàn | Khôi phục Nginx/endpoint, dọn rule/config test và xác nhận dịch vụ về trạng thái nền. |
| Bằng chứng | Probe success sau phục hồi, alert Resolved và thông báo nếu AC yêu cầu. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC26 – Thu thập Metrics / Labels: Metrics và nhãn có trên 3 VM

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Metrics và nhãn có trên 3 VM. |
| Phạm vi / truy vết | Must / P; FR-01, FR-05, FR-07, FR-09; AC01–02,17 |
| Đối tượng/chỉ số | Thu thập Metrics / Labels. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Ba VM/exporter theo topology đã sẵn sàng. |
| Bước chạy | Kiểm tra targets và metrics CPU, RAM, Swap, filesystem, Network, boot time trên cả 3 VM; kiểm tra DB metrics; rà host/environment/role labels. |
| Kết quả mong đợi | Metric coverage đối chiếu với metrics-inventory.md và yêu cầu FR/AC; BL-01 chỉ dùng để xác nhận scrape interval. Nhãn host/environment/role theo quy ước; metric DB xác minh tại /metrics. |
| Khôi phục/an toàn | Chỉ truy vấn/đọc Targets và /metrics; không sửa cấu hình hoặc tạo tải khi đang kiểm tra độ phủ. |
| Bằng chứng | Prometheus Targets và các metric/labels được đối chiếu với inventory/FR/AC. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC27 – Dashboard Monitoring: Dashboard tài nguyên và trạng thái monitoring

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Dashboard tài nguyên và trạng thái monitoring. |
| Phạm vi / truy vết | Must / P; FR-11, FR-14; AC02,19,22 |
| Đối tượng/chỉ số | Dashboard Monitoring. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Grafana datasource/dashboard và dữ liệu từ target trong phạm vi đã sẵn sàng; giá trị Y_* chỉ dùng nếu baseline/AC đã chốt. |
| Bước chạy | Kiểm tra panel CPU/RAM/disk/network/uptime, target state, Pending/Firing ALERTS và notification failures. |
| Kết quả mong đợi | Dashboard hiển thị đúng target/metric và trạng thái alert khớp Prometheus. Ngưỡng trên dashboard chỉ đối chiếu với Y_* đã duyệt; nếu còn Draft, ghi Chờ xác nhận. |
| Khôi phục/an toàn | Rà dashboard ở chế độ đọc; không thay threshold/provisioning trong lúc kiểm tra. |
| Bằng chứng | Ảnh dashboard, query/target state và so sánh với Prometheus. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC28 – Dashboard Dịch vụ / Filter: Web, DB dashboard và lọc environment/host

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Web, DB dashboard và lọc environment/host. |
| Phạm vi / truy vết | Must/Should / P+M; FR-12–14; AC02 mở rộng; AC23 đề xuất |
| Đối tượng/chỉ số | Dashboard Dịch vụ / Filter. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | HTTP/TCP/DB metrics và nhãn environment/host đã được xác minh; dashboard dịch vụ sẵn sàng. AC23 về bộ lọc là đề xuất, chưa phải tiêu chí nghiệm thu chính thức. |
| Bước chạy | Kiểm tra trạng thái HTTP/latency, TCP/connections; lọc lần lượt theo environment và host. |
| Kết quả mong đợi | Panel phản ánh đúng nguồn metric. Kiểm tra bộ lọc như coverage bổ sung; không kết luận AC23 đạt cho đến khi được phê duyệt. |
| Khôi phục/an toàn | Chỉ dùng bộ lọc/dashboard test; không thay đổi datasource hoặc cấu hình dịch vụ. |
| Bằng chứng | Ảnh panel Web/DB cùng kết quả lọc theo host/environment. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC29 – Severity / Inhibition: Labels cảnh báo và inhibition theo host

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Labels cảnh báo và inhibition theo host. |
| Phạm vi / truy vết | Must/Should / P; FR-09, FR-21, FR-24; AC09,11,17 |
| Đối tượng/chỉ số | Severity / Inhibition. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Labels severity/host/environment/scenario đã được xác minh; probe Host Down hoạt động trước khi thử inhibition; AC11 và cấu hình inhibition được review. |
| Bước chạy | Dùng alert test có kiểm soát để kiểm tra nội dung severity/host/environment; so sánh host giống/khác nhau và cảnh báo dịch vụ khi host còn UP. |
| Kết quả mong đợi | Notification có labels theo AC09; inhibition khớp AC11 và chỉ ảnh hưởng host phụ thuộc; không chặn role=monitoring. Các kết quả vẫn Not Run. |
| Khôi phục/an toàn | Dùng alert test có nhận diện riêng; khôi phục inhibition/config và xóa alert thử sau kiểm tra. |
| Bằng chứng | Alert labels, receiver/notification thử, phép so sánh inhibition và cleanup. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC34 – NFR-01 Notification Time: Đo thời gian phát hiện và gửi thông báo

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Đo thời gian phát hiện và gửi thông báo. |
| Phạm vi / truy vết | Must / P; NFR-01; FR-22; BL-13.x |
| Đối tượng/chỉ số | NFR-01 Notification Time. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Đồng hồ đã đồng bộ; receiver test hoạt động; X_* và phương pháp đo đã được duyệt. T0 cho từng scenario theo baseline, không mặc định là lúc bấm chạy test. |
| Bước chạy | Ghi t0 theo scenario; ghi t_firing và thời điểm Telegram nhận; tính riêng Detection Time=t_firing−t0 và Notification Time=t_received−t0. |
| Kết quả mong đợi | So sánh Notification Time với X_* đã duyệt; lưu timestamps/evidence. Baseline X_* hiện Draft nên chưa thể kết luận Pass. |
| Khôi phục/an toàn | Dùng receiver test và đồng hồ đã đồng bộ; không chỉnh giờ hệ thống; che thông tin nhận Telegram. |
| Bằng chứng | T0, thời điểm firing, thời điểm Telegram nhận; tính riêng Detection Time và Notification Time. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC35 – NFR-02 Recovery Time: Đo thời gian phục hồi cảnh báo

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Đo thời gian phục hồi cảnh báo. |
| Phạm vi / truy vết | Must / P; NFR-02; FR-23; BL-13.10 |
| Đối tượng/chỉ số | NFR-02 Recovery Time. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Alert test đang Firing; W và điều kiện xác định thời điểm khắc phục đã được duyệt; đồng hồ đồng bộ. |
| Bước chạy | Ghi thời điểm khắc phục theo baseline (t_fix); ghi thời điểm nhận Resolved (t_resolved); tính t_resolved−t_fix. |
| Kết quả mong đợi | Resolved đến trong W đã duyệt; trạng thái Prometheus/Telegram nhất quán. W còn Draft thì kết quả chưa thể được nghiệm thu. |
| Khôi phục/an toàn | Dùng alert thử được duyệt; ghi thời điểm khắc phục rồi xác nhận Resolved; khôi phục điều kiện nền. |
| Bằng chứng | T_fix, T_resolved, trạng thái alert/Telegram và phép tính recovery time. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC36 – NFR-03 Reliability: Kiểm thử lặp và false positive

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Kiểm thử lặp và false positive. |
| Phạm vi / truy vết | Must / P; NFR-03; AC03–08, AC19; P-21 |
| Đối tượng/chỉ số | NFR-03 Reliability. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Các AS bắt buộc hoạt động; có baseline/AC phê duyệt, đủ dữ liệu và thời gian; đồng hồ đồng bộ. |
| Bước chạy | Theo lịch kiểm thử đã duyệt, chạy lặp các AS thuộc AC15; ghi từng kết quả và các khoảng không tạo sự cố. Không thực hiện trong nhiệm vụ rà soát tuần 5. |
| Kết quả mong đợi | Đánh giá theo AC15 đã chốt; báo số lượt, min/max/median và false positives. Hiện Not Run, chờ điều kiện nghiệm thu tuần 7. |
| Khôi phục/an toàn | Chỉ chạy lặp theo lịch/AC đã duyệt; chưa chốt tiêu chí thì không tự chạy hoặc kết luận reliability. |
| Bằng chứng | Bảng số lượt, từng kết quả, thời gian, false positive và AC áp dụng. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC37 – NFR-04 Stability: Soak test 24–48 giờ

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Soak test 24–48 giờ. |
| Phạm vi / truy vết | Should / P; thực hiện ở đợt soak test sau khi môi trường ổn định; NFR-04; FR-07 |
| Đối tượng/chỉ số | NFR-04 Stability. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Môi trường Monitoring ổn định; baseline/AC14 được duyệt; lịch 24–48 giờ và người theo dõi đã thống nhất. |
| Bước chạy | Trong đợt soak test đã lên lịch, theo dõi up/ALERTS và ghi target mất ngoài dự kiến, restart cùng thời điểm. |
| Kết quả mong đợi | Tổng hợp gián đoạn và truy vết theo tiêu chí AC14 được duyệt. Không chạy hoặc kết luận soak test trong tuần 5. |
| Khôi phục/an toàn | Soak test chỉ chạy theo lịch đã duyệt trên môi trường ổn định; không tuyên bố đã chạy trong tuần rà soát. |
| Bằng chứng | Timeline soak, target/uptime, restart và gián đoạn quan sát được. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC38 – NFR-05 Resource: Đo tài nguyên Monitoring và exporters

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Đo tài nguyên Monitoring và exporters. |
| Phạm vi / truy vết | Should / P; đo trong đợt soak test theo kế hoạch; NFR-05; BL-15.1–15.4 |
| Đối tượng/chỉ số | NFR-05 Resource. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Baseline giới hạn R được đo/chốt; tải nền và môi trường đã ghi nhận; không chạy stress test song song. |
| Bước chạy | Trong đợt soak test đã lên lịch, đo CPU/RAM/disk Prometheus và overhead exporter trên cả ba VM, đối chiếu với R đã duyệt. |
| Kết quả mong đợi | Kết quả so với R đã duyệt, có số liệu và thời điểm đo. R hiện là Draft, chưa thể Pass; không chạy trong tuần 5. |
| Khôi phục/an toàn | Đo thụ động trong điều kiện tải nền; không chạy stress đồng thời; ghi rõ giới hạn tài nguyên đã duyệt. |
| Bằng chứng | Tải nền, CPU/RAM/disk theo thời điểm, VM/dịch vụ được đo và giới hạn R. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

### TC39 – NFR-06 Storage: Retention và dung lượng TSDB

| Trường | Nội dung cần thực hiện/ghi nhận |
| --- | --- |
| Mục tiêu | Retention và dung lượng TSDB. |
| Phạm vi / truy vết | Must / P; NFR-06; FR-10; BL-14 |
| Đối tượng/chỉ số | NFR-06 Storage. Xác minh target, job, instance, host và metric thực tế theo tiền điều kiện trước khi chạy. |
| Tiền điều kiện | Retention requirement, BL-14 và Y_DISK đã được phê duyệt; có đủ lịch sử để kiểm tra. |
| Bước chạy | Kiểm tra cấu hình retention; đo lịch sử khả dụng và dung lượng TSDB/Disk VM1 theo kế hoạch test. |
| Kết quả mong đợi | Lịch sử đáp ứng requirement đã duyệt và Disk VM1 trong giới hạn đã duyệt. BL-14/Y_DISK hiện Draft nên chưa kết luận Pass. |
| Khôi phục/an toàn | Kiểm tra retention và dung lượng ở chế độ đọc; không xóa lịch sử hoặc đổi retention khi chưa được duyệt. |
| Bằng chứng | Retention config, thời lượng lịch sử khả dụng và số liệu dung lượng TSDB/Disk. Che token, mật khẩu và dữ liệu nhạy cảm trước khi chia sẻ. |
| Trạng thái | Not Run. Chỉ đổi Pass/Fail sau khi chạy thật và lưu bằng chứng; thiếu baseline/môi trường thì ghi Blocked hoặc Chờ xác nhận. |

## Mục đích của config fixture

Repo cần có monitoring/prometheus_check.yml để thành viên khác chạy lại lệnh. File này là fixture tối thiểu dành riêng cho kiểm tra cú pháp, không phải cấu hình triển khai Prometheus và không xác nhận target hay dịch vụ đang hoạt động. Không đưa token, mật khẩu hoặc secret vào fixture.

Nội dung fixture:

    # Fixture for syntax-only promtool validation.
    # This file is not the deployment configuration for the monitoring VM.
    global:
      scrape_interval: 15s
      evaluation_interval: 15s

    scrape_configs:
      - job_name: promtool-syntax-check
        static_configs:
          - targets: ["localhost:9090"]

Nếu file chưa có trong checkout, tạo file tại monitoring/prometheus_check.yml với nội dung trên rồi đưa cùng PR. Đây là cách tạo cố định, không phụ thuộc file cục bộ trên máy khác.

## Lệnh kiểm tra trong PowerShell

Chạy từ thư mục gốc C:\HKDN\hkdn-monitoring:

    Set-Location C:\HKDN\hkdn-monitoring
    $promtool = (Get-Command promtool -ErrorAction Stop).Source
    & $promtool --version
    & $promtool check config --syntax-only ".\monitoring\prometheus_check.yml"
    & $promtool check rules ".\monitoring\prometheus\rules\vm2-alerts.yml"

Lệnh check config --syntax-only chỉ xác nhận cú pháp của fixture. Lệnh check rules kiểm tra rule file được truyền vào. Ghi lại phiên bản promtool, nhánh/commit, đúng đường dẫn file, đầu ra và ảnh/log.

## Kết quả và phạm vi bằng chứng hiện có

Ảnh terminal được cung cấp hiển thị:

- prometheus_check.yml: SUCCESS về cú pháp.
- vm2-alerts.yml: SUCCESS, tìm thấy 1 rule.
- Terminal trong ảnh đang ở D:\hkdn-monitoring. Fixture tại repo C:\HKDN\hkdn-monitoring cần được chạy lại để tạo minh chứng khớp với file trong PR.
- Chưa có bằng chứng kiểm tra toàn bộ rule files, alert firing, Alertmanager hoặc Telegram.
