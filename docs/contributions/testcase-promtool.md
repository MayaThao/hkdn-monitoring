# Test Case and Promtool Validation

**Owner:** Phan Khánh Du  
**Status:** Draft; review/design only. Assigned cases remain **Not Run**.

## Mục tiêu và phạm vi

Rà soát và hoàn thiện các test case được phân công trong đợt này, đối chiếu với scenario, FR/NFR/AC và baseline hiện có. 

- **TC01–TC12:** AS-01–AS-05 — CPU, RAM, disk, host down và web service down.
- **TC26–TC29:** metrics/labels, dashboard monitoring, dashboard dịch vụ/bộ lọc và severity/inhibition.
- **TC34–TC39:** thời gian phát hiện/thông báo, phục hồi, độ tin cậy, soak test, tài nguyên và lưu trữ.
- **Số case được giao:** 22. Trường kết quả thực tế để trống; trạng thái **Not Run** cho tới khi có bằng chứng chạy thật.

## Ghi chú rà soát và phụ thuộc

- Các ngưỡng Y_*, thời lượng F_*, X_*, W, T và R phải lấy từ baseline đã duyệt. Baseline hiện là Draft; không thay bằng giá trị tự chọn.
- **TC05 / AC06:** xác nhận lại tiêu chí F_DISK giữa acceptance criteria và baseline trước khi chạy.
- **TC26:** BL-01 là scrape interval; dùng metrics inventory và FR/AC để xác nhận độ phủ metric.
- **TC34:** ghi riêng Detection Time và Notification Time, xác định t0 theo scenario/baseline.
- Mapping Test Case ID trong acceptance criteria còn khác bộ 45 TC; cần Nhóm 1 thống nhất mapping trước nghiệm thu.
- Cần xác minh Blackbox probe và môi trường test trước AS-04/AS-05. Các ca TC36–TC39 chỉ được rà soát thiết kế trong tuần 5; chưa chạy soak/đo tài nguyên.

## Test case

| ID | Scenario / test case | Scope / truy vết | Tiền điều kiện | Các bước kiểm thử | Kết quả mong đợi | Kết quả thực tế / trạng thái |
| --- | --- | --- | --- | --- | --- | --- |
| TC01 | AS-01 CPU<br>Kích hoạt cảnh báo CPU cao | Scope: Must / P<br>Trace: FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC04 | Node Exporter của VM được chọn đang UP; metric/target đã được xác minh; Y_CPU, F_CPU và X_CPU sẽ lấy từ baseline sau khi được chốt. Ghi rõ giới hạn tải an toàn. | Chạy một workload CPU có giới hạn trên một VM mỗi lần; ghi t0 khi CPU thực tế vượt Y_CPU; theo dõi metric, Pending/Firing, labels và thời điểm nhận Telegram. | Chỉ Firing khi CPU vượt Y_CPU liên tục đủ F_CPU; ghi riêng Detection Time và Notification Time, đối chiếu X_CPU đã duyệt. Không kết luận đạt từ cấu hình hoặc giá trị Draft. | Actual: <br>Status: Not Run |
| TC02 | AS-01 CPU<br>Kiểm tra spike ngắn và phục hồi CPU | Scope: Must / P<br>Trace: FR-16, FR-23; NFR-02–03; AC10, AC15 | Y_CPU, F_CPU và W đã được xác nhận; có cách dừng workload và khôi phục VM an toàn. | Tạo spike ngắn hơn F_CPU; xác nhận không Firing. Sau đó chạy tải đủ điều kiện, ghi nhận Firing, dừng tải và theo dõi Resolved. | Spike ngắn không Firing; tải đủ điều kiện mới Firing; sau khắc phục có Resolved trong W đã duyệt. Trạng thái hiện tại Not Run. | Actual: <br>Status: Not Run |
| TC03 | AS-02 RAM<br>Kích hoạt cảnh báo RAM Usage cao | Scope: Must / P<br>Trace: FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC05 | Node Exporter target UP; thống nhất một phương pháp RAM theo baseline: 100 × (1 − MemAvailable/MemTotal); Y_RAM/F_RAM đã được chốt. | Tạo áp lực RAM có giới hạn trên một VM test; theo dõi metric RAM đã thống nhất và trạng thái alert. | Firing khi RAM Usage vượt Y_RAM đủ F_RAM; nhãn host/environment đúng. Dừng workload trước khi có nguy cơ OOM. | Actual: <br>Status: Not Run |
| TC04 | AS-02 RAM<br>Kiểm tra dưới ngưỡng và hồi phục RAM | Scope: Must / P<br>Trace: FR-16, FR-23; NFR-02–03; AC10, AC15 | Y_RAM, F_RAM và điều kiện Resolved đã được chốt; workload có thể dừng an toàn. | Xác nhận dưới ngưỡng không phát sinh alert mới; tạo tải để kích hoạt; giải phóng tải và theo dõi Resolved. | Không Firing dưới ngưỡng; Firing đúng điều kiện; Resolved trong W đã duyệt sau khi RAM phục hồi. | Actual: <br>Status: Not Run |
| TC05 | AS-03 Disk<br>Kích hoạt cảnh báo filesystem gần đầy | Scope: Must / P<br>Trace: FR-01, FR-16, FR-21–23, FR-27; NFR-01–03; AC06 | Đã xác định filesystem test riêng, mountpoint được giám sát và thao tác dọn. Y_DISK/F_DISK còn Draft; AC06 và baseline hiện có nội dung cần đối chiếu. | Chỉ sau khi mountpoint và giới hạn an toàn được duyệt: tạo file thử có giới hạn trên filesystem test riêng; theo dõi avail/size và alert; không làm đầy filesystem hệ điều hành. | Cảnh báo chỉ áp dụng đúng mount/host sau khi đạt tiêu chí AC06 đã thống nhất. Hiện Chờ xác nhận vì baseline Draft và nội dung F_DISK giữa AC 0.3 với ghi chú baseline chưa nhất quán. | Actual: <br>Status: Not Run |
| TC06 | AS-03 Disk<br>Loại filesystem ngoài phạm vi và dọn dữ liệu | Scope: Must / P<br>Trace: FR-16, FR-23; NFR-02–03; AC10, AC15 | Danh sách filesystem trong/ngoài phạm vi và rule filter đã được xác nhận; có môi trường test. Không ghi lượng dữ liệu lớn lên filesystem ngoài phạm vi. | Rà rule/metric selector để xác nhận loại trừ mount ngoài phạm vi (ví dụ tmpfs/overlay); nếu cần dùng fixture nhỏ trong môi trường test, dọn ngay sau kiểm tra. | Không có alert cho filesystem ngoài phạm vi; không làm đầy hoặc gây thay đổi đáng kể lên filesystem; trạng thái/config trở về sạch sau kiểm tra. | Actual: <br>Status: Not Run |
| TC07 | AS-04 Host Down<br>Probe host thất bại | Scope: Must / P+M<br>Trace: FR-02, FR-17, FR-21–24, FR-27; NFR-01,12; AC03 | Blackbox ICMP probe hoạt động; nếu ICMP không khả dụng, phương án TCP probe đã được xác nhận; target là VM2 hoặc VM3; F_HOST đã được chốt. | Ngắt probe có kiểm soát tới một host test mà không tắt VM1; quan sát probe result, Node Exporter scrape và alert riêng biệt. | Probe độc lập thất bại đủ F_HOST thì Host Down Firing; không dùng riêng up=0 để kết luận Host Down. Chưa chạy cho tới khi probe/môi trường sẵn sàng. | Actual: <br>Status: Not Run |
| TC08 | AS-04 Host Down<br>Phân biệt Node Exporter lỗi với host down | Scope: Must / P+M<br>Trace: FR-02, FR-07, FR-17; AC03, AC19 | Probe ICMP/TCP tới host test đang thành công; có thể dừng riêng Node Exporter và khởi động lại. | Dừng riêng Node Exporter trong khi giữ probe host thành công; so sánh up với probe result. | Scrape failure được phân biệt với Host Down; probe vẫn thành công thì không kết luận host down. Khởi động lại exporter sau kiểm tra. | Actual: <br>Status: Not Run |
| TC09 | AS-04 Host Down<br>Khôi phục probe và kiểm tra inhibition | Scope: Should / P+M<br>Trace: FR-23–24, FR-27; NFR-02; AC10–11 | Host Down probe đã được xác minh tin cậy; inhibition và nhãn host/scenario đã được review; có quyền chạy kiểm tra trong môi trường test. | Sau khi xác nhận Host Down, kiểm tra cảnh báo dịch vụ/scrape phụ thuộc cùng host được hạn chế đúng theo AC11; so sánh với host khác và role=monitoring. | Inhibition chỉ áp dụng cho cảnh báo phụ thuộc cùng host theo thiết kế được duyệt; không chặn cảnh báo của host khác/role monitoring. Dịch vụ vẫn được cảnh báo khi host còn truy cập. | Actual: <br>Status: Not Run |
| TC10 | AS-05 Web Down<br>Dừng Nginx khi VM2 vẫn chạy | Scope: Must / P+M<br>Trace: FR-03, FR-18, FR-21–23, FR-27; NFR-01; AC07 | VM2 còn hoạt động; HTTP probe/endpoint test ban đầu thành công; endpoint không phục vụ production; F_WEB_DOWN đã được chốt. | Dừng riêng Nginx hoặc làm endpoint test không truy cập được; không tắt VM2; quan sát probe_success/status và alert. | Web Down Firing sau điều kiện đã duyệt; phân biệt dịch vụ dừng với host down. Khôi phục Nginx sau kiểm tra. | Actual: <br>Status: Not Run |
| TC11 | AS-05 Web Down<br>Kiểm tra HTTP code được phép và bị từ chối | Scope: Must / P+M<br>Trace: FR-03, FR-18; AC07 | Blackbox module và danh sách HTTP code được chấp nhận đã được cấu hình tường minh; có endpoint test. | Kiểm tra endpoint trả code thuộc danh sách cho phép rồi code không thuộc danh sách; quan sát probe result/status. | Probe success/failure khớp chính xác cấu hình module; không coi code được chấp nhận nếu chưa được khai báo. | Actual: <br>Status: Not Run |
| TC12 | AS-05 Web Down<br>Khởi động lại Nginx và xác nhận Resolved | Scope: Must / P<br>Trace: FR-18, FR-23, FR-27; NFR-02; AC10 | TC10 đã Firing; endpoint test khôi phục được; W đã được chốt và Alertmanager gửi resolved. | Khởi động lại Nginx/khôi phục endpoint; xác nhận HTTP probe thành công và theo dõi alert cùng Telegram. | Alert Resolved trong W đã duyệt; probe trở lại bình thường; test rule tạm được dọn. | Actual: <br>Status: Not Run |
| TC26 | Thu thập Metrics / Labels<br>Metrics và nhãn có trên 3 VM | Scope: Must / P<br>Trace: FR-01, FR-05, FR-07, FR-09; AC01–02,17 | Ba VM/exporter theo topology đã sẵn sàng. | Kiểm tra targets và metrics CPU, RAM, Swap, filesystem, Network, boot time trên cả 3 VM; kiểm tra DB metrics; rà host/environment/role labels. | Metric coverage đối chiếu với metrics-inventory.md và yêu cầu FR/AC; BL-01 chỉ dùng để xác nhận scrape interval. Nhãn host/environment/role theo quy ước; metric DB xác minh tại /metrics. | Actual: <br>Status: Not Run |
| TC27 | Dashboard Monitoring<br>Dashboard tài nguyên và trạng thái monitoring | Scope: Must / P<br>Trace: FR-11, FR-14; AC02,19,22 | Grafana datasource/dashboard và dữ liệu từ target trong phạm vi đã sẵn sàng; giá trị Y_* chỉ dùng nếu baseline/AC đã chốt. | Kiểm tra panel CPU/RAM/disk/network/uptime, target state, Pending/Firing ALERTS và notification failures. | Dashboard hiển thị đúng target/metric và trạng thái alert khớp Prometheus. Ngưỡng trên dashboard chỉ đối chiếu với Y_* đã duyệt; nếu còn Draft, ghi Chờ xác nhận. | Actual: <br>Status: Not Run |
| TC28 | Dashboard Dịch vụ / Filter<br>Web, DB dashboard và lọc environment/host | Scope: Must/Should / P+M<br>Trace: FR-12–14; AC02 mở rộng; AC23 đề xuất | HTTP/TCP/DB metrics và nhãn environment/host đã được xác minh; dashboard dịch vụ sẵn sàng. AC23 về bộ lọc là đề xuất, chưa phải tiêu chí nghiệm thu chính thức. | Kiểm tra trạng thái HTTP/latency, TCP/connections; lọc lần lượt theo environment và host. | Panel phản ánh đúng nguồn metric. Kiểm tra bộ lọc như coverage bổ sung; không kết luận AC23 đạt cho đến khi được phê duyệt. | Actual: <br>Status: Not Run |
| TC29 | Severity / Inhibition<br>Labels cảnh báo và inhibition theo host | Scope: Must/Should / P<br>Trace: FR-09, FR-21, FR-24; AC09,11,17 | Labels severity/host/environment/scenario đã được xác minh; probe Host Down hoạt động trước khi thử inhibition; AC11 và cấu hình inhibition được review. | Dùng alert test có kiểm soát để kiểm tra nội dung severity/host/environment; so sánh host giống/khác nhau và cảnh báo dịch vụ khi host còn UP. | Notification có labels theo AC09; inhibition khớp AC11 và chỉ ảnh hưởng host phụ thuộc; không chặn role=monitoring. Các kết quả vẫn Not Run. | Actual: <br>Status: Not Run |
| TC34 | NFR-01 Notification Time<br>Đo thời gian phát hiện và gửi thông báo | Scope: Must / P<br>Trace: NFR-01; FR-22; BL-13.x | Đồng hồ đã đồng bộ; receiver test hoạt động; X_* và phương pháp đo đã được duyệt. T0 cho từng scenario theo baseline, không mặc định là lúc bấm chạy test. | Ghi t0 theo scenario; ghi t_firing và thời điểm Telegram nhận; tính riêng Detection Time=t_firing−t0 và Notification Time=t_received−t0. | So sánh Notification Time với X_* đã duyệt; lưu timestamps/evidence. Baseline X_* hiện Draft nên chưa thể kết luận Pass. | Actual: <br>Status: Not Run |
| TC35 | NFR-02 Recovery Time<br>Đo thời gian phục hồi cảnh báo | Scope: Must / P<br>Trace: NFR-02; FR-23; BL-13.10 | Alert test đang Firing; W và điều kiện xác định thời điểm khắc phục đã được duyệt; đồng hồ đồng bộ. | Ghi thời điểm khắc phục theo baseline (t_fix); ghi thời điểm nhận Resolved (t_resolved); tính t_resolved−t_fix. | Resolved đến trong W đã duyệt; trạng thái Prometheus/Telegram nhất quán. W còn Draft thì kết quả chưa thể được nghiệm thu. | Actual: <br>Status: Not Run |
| TC36 | NFR-03 Reliability<br>Kiểm thử lặp và false positive | Scope: Must / P<br>Trace: NFR-03; AC03–08, AC19; P-21 | Các AS bắt buộc hoạt động; có baseline/AC phê duyệt, đủ dữ liệu và thời gian; đồng hồ đồng bộ. | Theo lịch kiểm thử đã duyệt, chạy lặp các AS thuộc AC15; ghi từng kết quả và các khoảng không tạo sự cố. Không thực hiện trong nhiệm vụ rà soát tuần 5. | Đánh giá theo AC15 đã chốt; báo số lượt, min/max/median và false positives. Hiện Not Run, chờ điều kiện nghiệm thu tuần 7. | Actual: <br>Status: Not Run |
| TC37 | NFR-04 Stability<br>Soak test 24–48 giờ | Scope: Should / P; thực hiện ở đợt soak test sau khi môi trường ổn định<br>Trace: NFR-04; FR-07 | Môi trường Monitoring ổn định; baseline/AC14 được duyệt; lịch 24–48 giờ và người theo dõi đã thống nhất. | Trong đợt soak test đã lên lịch, theo dõi up/ALERTS và ghi target mất ngoài dự kiến, restart cùng thời điểm. | Tổng hợp gián đoạn và truy vết theo tiêu chí AC14 được duyệt. Không chạy hoặc kết luận soak test trong tuần 5. | Actual: <br>Status: Not Run |
| TC38 | NFR-05 Resource<br>Đo tài nguyên Monitoring và exporters | Scope: Should / P; đo trong đợt soak test theo kế hoạch<br>Trace: NFR-05; BL-15.1–15.4 | Baseline giới hạn R được đo/chốt; tải nền và môi trường đã ghi nhận; không chạy stress test song song. | Trong đợt soak test đã lên lịch, đo CPU/RAM/disk Prometheus và overhead exporter trên cả ba VM, đối chiếu với R đã duyệt. | Kết quả so với R đã duyệt, có số liệu và thời điểm đo. R hiện là Draft, chưa thể Pass; không chạy trong tuần 5. | Actual: <br>Status: Not Run |
| TC39 | NFR-06 Storage<br>Retention và dung lượng TSDB | Scope: Must / P<br>Trace: NFR-06; FR-10; BL-14 | Retention requirement, BL-14 và Y_DISK đã được phê duyệt; có đủ lịch sử để kiểm tra. | Kiểm tra cấu hình retention; đo lịch sử khả dụng và dung lượng TSDB/Disk VM1 theo kế hoạch test. | Lịch sử đáp ứng requirement đã duyệt và Disk VM1 trong giới hạn đã duyệt. BL-14/Y_DISK hiện Draft nên chưa kết luận Pass. | Actual: <br>Status: Not Run |

## Kiểm tra cấu hình bằng promtool

Script Python: [promtool_manual_check.py](../../tests/promtool_manual_check.py). Script kiểm tra cấu hình/rules và ghi log; không kiểm chứng alert firing hoặc luồng Alertmanager → Telegram.

### Điều kiện cần

- Python 3 và promtool tương thích với phiên bản Prometheus của dự án.
- Đường dẫn tới file Prometheus config thật và từng rule file thật, đã được commit; không dùng đường dẫn mẫu làm bằng chứng.
- Chạy PowerShell từ thư mục gốc repo. Không chia sẻ log/ảnh có token, mật khẩu hoặc secret.

### Lệnh chạy

Trước hết kiểm tra công cụ và tìm file thật trong repo:

    Set-Location C:\HKDN\hkdn-monitoring
    Get-Command promtool -ErrorAction Stop
    promtool --version
    Get-ChildItem -Path . -Recurse -File -Include prometheus.yml,prometheus.yaml,*rules*.yml,*rules*.yaml | Select-Object -ExpandProperty FullName

Sau khi xác định đúng file, thay các giá trị mẫu bằng đường dẫn thật:

    $config = ".\path\to\prometheus.yml"
    $rules = @(".\path\to\alert-rules.yml")
    $scriptArgs = @("--config", $config, "--rules") + $rules
    python .\tests\promtool_manual_check.py @scriptArgs

Có thể truyền nhiều rule file trong mảng $rules. Script tự lưu log có timestamp; dùng --log để chọn đường dẫn khác.

### Đọc kết quả

- **Pass / exit code 0:** các lệnh promtool check config và check rules hoàn thành thành công ở revision được ghi trong log.
- **Fail / exit code 1:** ít nhất một lệnh kiểm tra thất bại; xem thông báo file/dòng lỗi, sửa nguồn rồi chạy lại.
- **Blocked/Not Run / exit code 2:** thiếu promtool hoặc file config/rule không tồn tại. Không ghi nhận Pass và không tạo kết quả giả.
- Kết quả promtool chỉ xác nhận config/rule hợp lệ; không tự chuyển các testcase chức năng hoặc end-to-end sang Pass.

### Tình trạng hiện tại

Trong checkout hiện tại, promtool chưa có trên PATH và thư mục monitoring/ chưa có file Prometheus config/rule. Vì vậy kiểm tra đang **Blocked/Not Run**; chưa có log thành công.
