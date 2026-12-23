# [N2-VM2] TUẦN 8 – TASK 2 – KIỂM TRA KẾT NỐI VÀ KHẢ NĂNG TÍCH HỢP GIÁM SÁT

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Nhóm thực hiện:** Nhóm 2 – Hạ tầng

**Thành viên thực hiện:** Mai Trần Thu Sương

**Phụ trách:** VM2 – Web Server

**Tuần thực hiện:** Tuần 8 (20/12/2026 – 26/12/2026)

**Ngày kiểm thử:** 22/12/2026 và 23/12/2026 (UTC+7)

**Phối hợp thực hiện:** Phi – VM1 (Monitoring Server)

**Jira:** [SCRUM-126](https://hkdn-monitoring.atlassian.net/browse/SCRUM-126)

---

## I. MỤC ĐÍCH VÀ PHẠM VI

- Đảm bảo khả năng kết nối giữa VM2 và VM1 thông qua mạng Tailscale.
- Đảm bảo các dịch vụ và metrics trên VM2 có thể được giám sát tập trung từ Prometheus trên VM1.
- Kiểm tra tính ổn định của các chức năng giám sát đã triển khai trong những tuần trước.
- Rà soát môi trường thực thi bộ script quản lý target động thông qua Prometheus File Service Discovery.
- Phát hiện, xử lý và ghi nhận các vấn đề phát sinh trong quá trình kiểm thử.

**Phạm vi đánh giá.** Sương kiểm tra dịch vụ tại VM2 và truy vấn Prometheus trên VM1. Phi phối hợp kiểm tra chiều VM1 đến VM2 và môi trường File SD trên VM1. Kết quả phản ánh các thời điểm lấy mẫu ngày 22/12/2026 và phiên kiểm thử bổ sung file override ngày 23/12/2026. Nhóm không chủ động gây gián đoạn, gửi cảnh báo thử hoặc chạy các thao tác thay đổi target trong phiên này.

## II. MÔI TRƯỜNG KIỂM THỬ

| Thành phần | Thông tin |
| --- | --- |
| VM1 – Monitoring | 100.88.182.70 |
| VM2 – Web Server | 100.96.202.53 |
| Hệ điều hành | Ubuntu Server 26.04.1 LTS |
| Mạng kết nối | Tailscale |
| Nginx | 100.96.202.53:80 |
| Node Exporter | 100.96.202.53:9100 |
| Prometheus | 100.88.182.70:9090 |
| Alertmanager | 100.88.182.70:9093 |
| Blackbox Exporter | localhost:9115 trên VM1 |
| Heartbeat Runner | heartbeat-runner.service |
| Heartbeat Metrics | /var/lib/heartbeat/metrics/heartbeat.prom |

## III. KIỂM TRA KẾT NỐI VÀ DỊCH VỤ TRÊN VM2

### 1. Kiểm tra kết nối Tailscale giữa VM1 và VM2

VM2 kiểm tra kết nối đến VM1 lúc 17:29:53. VM1 kiểm tra chiều ngược lại lúc 17:37:12. Mỗi chiều gửi bốn gói ICMP qua địa chỉ Tailscale.

| Nội dung | Kết quả | Đánh giá |
| --- | --- | --- |
| VM2 đến VM1 | 4/4 gói tin phản hồi | PASS |
| VM1 đến VM2 | 4/4 gói tin phản hồi | PASS |
| Packet loss VM2 đến VM1 | 0% | PASS |
| Packet loss VM1 đến VM2 | 0% | PASS |
| RTT trung bình VM2 đến VM1 | 20.811 ms | PASS |
| RTT trung bình VM1 đến VM2 | 20.734 ms | PASS |

Hai máy chủ kết nối thành công tại thời điểm kiểm thử hai chiều.

### 2. Kiểm tra dịch vụ Nginx

| Nội dung | Kết quả | Đánh giá |
| --- | --- | --- |
| Trạng thái dịch vụ | active (running) | PASS |
| Tự khởi động cùng hệ thống | enabled | PASS |
| Cổng 80 | LISTEN | PASS |
| Truy cập localhost | HTTP 200 OK | PASS |
| Truy cập qua IP Tailscale trên VM2 | HTTP 200 OK | PASS |
| Truy cập từ VM1 | HTTP 200 OK | PASS |

Nginx hoạt động bình thường và có thể được truy cập từ VM1 thông qua mạng Tailscale.

### 3. Kiểm tra Node Exporter

| Nội dung | Kết quả | Đánh giá |
| --- | --- | --- |
| Trạng thái dịch vụ | active (running) | PASS |
| Tự khởi động cùng hệ thống | enabled | PASS |
| Cổng 9100 | LISTEN | PASS |
| Endpoint metrics tại localhost | HTTP 200 | PASS |
| Endpoint metrics qua IP Tailscale | HTTP 200 | PASS |
| Truy cập metrics từ VM1 | HTTP 200 | PASS |
| node_textfile_scrape_error | 0 | PASS |

Node Exporter được cấu hình Textfile Collector để thu thập metrics Heartbeat tại `/var/lib/heartbeat/metrics`.

Các nhóm metrics hệ thống được kiểm tra gồm:

- CPU.
- Memory.
- Filesystem.
- Disk I/O.
- Network.

## IV. KIỂM TRA HEARTBEAT RD-2

### 1. Kiểm tra dịch vụ Heartbeat Runner

| Thuộc tính | Kết quả |
| --- | --- |
| Service | heartbeat-runner.service |
| Tự khởi động | enabled |
| ActiveState | active |
| SubState | running |
| User | heartbeat |
| Group | heartbeat |
| MainPID | 1049 |
| NRestarts | 0 |
| Restart | on-failure |
| WorkingDirectory | /opt/hkdn-monitoring |

Heartbeat Runner hoạt động bằng tài khoản hệ thống riêng và được cấu hình tự khởi động cùng hệ thống.

File `heartbeat.prom` tồn tại và tài khoản `prometheus` có quyền đọc.

### 2. Kiểm tra khả năng cung cấp metrics Heartbeat

Đối chiếu dữ liệu giữa file `heartbeat.prom` và endpoint `/metrics` của Node Exporter.

| Metric | Giá trị khi VM1 mất kết nối |
| --- | --- |
| heartbeat_last_check_timestamp_seconds | 1797937009.939185 |
| heartbeat_status | 0 |
| heartbeat_alerting_enabled | 1 |
| heartbeat_telegram_up | 1 |
| heartbeat_telegram_failures_total | 0 |

Node Exporter cung cấp đầy đủ 5 metrics có trong file tại thời điểm kiểm tra.

Metric `node_textfile_scrape_error` có giá trị 0.

### 3. Kiểm tra khả năng cập nhật metrics định kỳ

VM2 truy vấn Node Exporter lúc 17:57:49 và 17:58:30. Khoảng cách giữa hai lần đọc là 41 giây. Độ chênh bên dưới được tính từ hai giá trị timestamp do Runner ghi.

| Nội dung | Kết quả |
| --- | --- |
| Timestamp lần 1 | 1797937045.740155 |
| Timestamp lần 2 | 1797937081.228689 |
| Độ chênh lệch | 35.49 giây |
| Trạng thái Heartbeat Runner | active |
| Textfile Collector Error | 0 |

Giá trị `heartbeat_last_check_timestamp_seconds` tăng giữa hai lần kiểm tra, xác nhận Heartbeat Runner tiếp tục cập nhật metrics ngay cả khi VM1 mất kết nối.

### 4. Kiểm tra kết nối API Alertmanager

Lúc 18:05:00, sau khi kết nối phục hồi, VM2 dùng `curl` kiểm tra ba endpoint trên `http://100.88.182.70:9093`. Nhật ký ở mục IV.5 xác nhận trạng thái của tiến trình Heartbeat trong cùng giai đoạn.

| Endpoint | Kết quả | Đánh giá |
| --- | --- | --- |
| /-/ready | HTTP 200 | PASS |
| /api/v2/status | HTTP 200 | PASS |
| /api/v2/alerts | HTTP 200 | PASS |

VM2 truy cập thành công API Alertmanager trên VM1 thông qua cổng 9093.

### 5. Kiểm tra khả năng tự phục hồi

Trong quá trình kiểm thử, VM1 có thời điểm mất kết nối Tailscale. Heartbeat Runner ghi nhận trạng thái `UNREACHABLE`.

Sau khi kết nối được khôi phục, Heartbeat Runner tự động chuyển về trạng thái `OK`.

| Nội dung | Khi mất kết nối | Sau phục hồi |
| --- | --- | --- |
| heartbeat_status | 0 | 1 |
| Heartbeat Runner | active | active |
| MainPID | 1049 | 1049 |
| NRestarts | 0 | 0 |
| Nhật ký | UNREACHABLE | OK |

Runner báo `OK` lúc 18:02:41 rồi trở lại `UNREACHABLE` lúc 18:03:16 và 18:03:51. Từ 18:04:21 đến 18:07:24 ghi nhận 7 chu kỳ liên tiếp có trạng thái `OK`.

Heartbeat Runner tự phục hồi mà không cần khởi động lại dịch vụ.

### 6. Rà soát nhật ký hoạt động

| Dịch vụ | Kết quả | Đánh giá |
| --- | --- | --- |
| Heartbeat Runner | 6 chu kỳ liên tiếp OK trong 3 phút kiểm tra | PASS |
| Nginx | active | PASS |
| Node Exporter | active | PASS |
| Tailscale | active | PASS |

Sau khi khắc phục lỗi phân quyền, không ghi nhận thêm lỗi `Permission denied` trong các chu kỳ được kiểm tra.

Không ghi nhận nhật ký mức Error trở lên của Nginx, Node Exporter và Tailscale trong khoảng 10 phút rà soát.

## V. KIỂM TRA TÍCH HỢP GIÁM SÁT TRÊN PROMETHEUS VM1

### 1. Kiểm tra trạng thái target VM2

Lúc 18:10:22, VM2 truy vấn `/api/v1/targets?state=active` trên VM1 và lọc các target của `vm-web`. Trường `health` phản ánh kết quả scrape. Để xác nhận khả năng truy cập VM2, nhóm kiểm tra thêm `probe_success` ở hai mục tiếp theo.

| Job | Instance | Health | Last Error |
| --- | --- | --- | --- |
| node | 100.96.202.53:9100 | UP | None |
| blackbox-icmp | 100.96.202.53 | UP | None |
| blackbox-http | 100.96.202.53 | UP | None |

Kết quả ghi nhận 3/3 target thuộc VM2 có trạng thái UP và không phát sinh lỗi scrape.

### 2. Kiểm tra Blackbox ICMP

Truy vấn `probe_success{job="blackbox-icmp",instance="100.96.202.53"}` lúc 18:11:18.

| Metric | Giá trị | Đánh giá |
| --- | --- | --- |
| up | 1 | PASS |
| probe_success | 1 | PASS |
| probe_duration_seconds | 0.04468965 | PASS |

Blackbox thực hiện ICMP probe thành công với thời gian khoảng 44.69 ms.

### 3. Kiểm tra Blackbox HTTP

Truy vấn `probe_success{job="blackbox-http",instance="100.96.202.53"}` và `probe_http_status_code` với cùng bộ nhãn lúc 18:12:00.

| Metric | Giá trị | Đánh giá |
| --- | --- | --- |
| up | 1 | PASS |
| probe_success | 1 | PASS |
| probe_http_status_code | 200 | PASS |
| probe_duration_seconds | 0.038442554 | PASS |

Blackbox thực hiện HTTP probe thành công với thời gian khoảng 38.44 ms.

### 4. Kiểm tra Prometheus thu thập metrics hệ thống

Lúc 18:12:44, nhóm truy vấn các metric thuộc job `node`, instance `100.96.202.53:9100`.

| Metric | Số series | Đánh giá |
| --- | --- | --- |
| node_cpu_seconds_total | 16 | PASS |
| node_memory_MemTotal_bytes | 1 | PASS |
| node_memory_MemAvailable_bytes | 1 | PASS |
| node_filesystem_size_bytes | 4 | PASS |
| node_filesystem_avail_bytes | 4 | PASS |
| node_disk_read_bytes_total | 3 | PASS |
| node_disk_written_bytes_total | 3 | PASS |
| node_network_receive_bytes_total | 4 | PASS |
| node_network_transmit_bytes_total | 4 | PASS |
| **Tổng cộng** | **40** | **9/9 PASS** |

Prometheus thu thập thành công 9 loại metrics hệ thống với tổng cộng 40 chuỗi thời gian tại thời điểm kiểm tra.

### 5. Kiểm tra Prometheus thu thập Heartbeat metrics

Lúc 18:13:28, truy vấn Prometheus cho instance `100.96.202.53:9100` trả về các giá trị sau. Runner ghi nhận lần kiểm tra gần nhất lúc 18:12:58,942 (UTC+7), trước thời điểm truy vấn khoảng 29 giây.

| Metric | Giá trị |
| --- | --- |
| heartbeat_last_check_timestamp_seconds | 1797937978.941684 |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 1 |
| heartbeat_telegram_up | 1 |
| heartbeat_telegram_failures_total | 0 |
| node_textfile_scrape_error | 0 |

Prometheus thu thập đầy đủ 5 metric Heartbeat theo đặc tả RD-2. `node_textfile_scrape_error` là chỉ số riêng của Node Exporter. Giá trị 0 cho biết collector không báo lỗi đọc file ở lần đo này.

Phiên này không kiểm thử gửi Telegram đầu cuối.

## VI. RÀ SOÁT MÔI TRƯỜNG THỰC THI FILE SERVICE DISCOVERY

### 1. Phạm vi rà soát

Căn cứ tài liệu triển khai tại [Báo cáo tuần 6](week6-vm2-report.md), phối hợp kiểm tra môi trường thực thi bộ script quản lý target động trên VM1.

| Thành phần | Đường dẫn |
| --- | --- |
| Thư mục script | /home/vboxuser/pr58-review-test/scripts/ |
| File SD thực tế | /etc/prometheus/file_sd/targets.yml |
| Source code trong repository | infra/target-management/vm2/scripts/ |

### 2. Kiểm tra môi trường và thư viện phụ thuộc

| Thành phần | Phiên bản hoặc kết quả | Đánh giá |
| --- | --- | --- |
| Ubuntu | 26.04.1 LTS | PASS |
| Bash | 5.3.9 | PASS |
| Python | 3.14.4 | PASS |
| PyYAML | 6.0.3 | PASS |
| GNU Coreutils | 9.7 | PASS |
| Python dependencies | Import thành công | PASS |
| Các lệnh phụ thuộc đã kiểm tra | 8/8 | PASS |
| Prometheus | active | PASS |

Các lệnh có trong môi trường gồm `bash`, `python3`, `mv`, `cp`, `mkdir`, `date`, `dirname` và `realpath`.

### 3. Kiểm tra bộ script quản lý target động

| Nội dung | add-target.sh | remove-target.sh | rebuild.sh |
| --- | --- | --- | --- |
| File tồn tại | PASS | PASS | PASS |
| Quyền đọc | PASS | PASS | PASS |
| Quyền thực thi | PASS | PASS | PASS |
| Cú pháp Bash | PASS | PASS | PASS |
| Đường dẫn mặc định | PASS | PASS | PASS |

Cả ba script sử dụng cấu hình đường dẫn mặc định:

```bash
FILE="${TARGET_FILE:-/etc/prometheus/file_sd/targets.yml}"
```

Tài khoản `vboxuser` có quyền đọc và thực thi ba script. `bash -n` kiểm tra cú pháp Bash. Phiên rà soát không chạy phần Python nhúng, không thử ghi file hoặc thực hiện thêm, xóa, khôi phục target.

### 4. Kiểm tra cấu trúc và quyền truy cập File SD

| Nội dung | Kết quả |
| --- | --- |
| File targets.yml | Tồn tại |
| Owner | root:prometheus |
| Permission | 0644 |
| Quyền đọc của Prometheus | PASS |
| Cú pháp YAML | PASS |
| Cấu trúc YAML | PASS |
| Target groups | 0 |
| Total targets | 0 |
| Nội dung | [] |

Theo QĐ-10, các máy chủ cố định VM1, VM2 và VM3 được quản lý bằng `static_configs`. File SD được sử dụng cho target Cloud Simulation động.

Danh sách rỗng phù hợp với thời điểm không có target Cloud Simulation được khai báo trong File SD.

### 5. Kiểm tra tính toàn vẹn của File SD

Thực hiện đối chiếu SHA-256 tại hai thời điểm 18:23:35 và 18:24:38.

Giá trị SHA-256:

```
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570
```

Kết quả đối chiếu `OK`, xác nhận nội dung file giống nhau tại hai thời điểm. Chưa có danh sách toàn bộ target đầu phiên để so sánh từng target với cuối phiên.

Không thực hiện thao tác ghi hoặc chỉnh sửa danh sách target trong quá trình rà soát.

## VII. CÁC VẤN ĐỀ PHÁT SINH VÀ HƯỚNG XỬ LÝ

### 1. Lỗi phân quyền thư mục Heartbeat overrides

**Hiện tượng**

Heartbeat Runner ghi nhận lỗi `Permission denied` khi kiểm tra hai đường dẫn:

- `/var/lib/heartbeat/overrides/pause-until`
- `/var/lib/heartbeat/overrides/active-until`

**Nguyên nhân**

Thư mục `overrides` thuộc quyền sở hữu của user `suong` với permission 0700. Tài khoản hệ thống `heartbeat` chưa có quyền đi qua thư mục.

**Biện pháp xử lý**

Bổ sung ACL theo nguyên tắc cấp quyền tối thiểu:

```bash
sudo setfacl -m u:heartbeat:--x /var/lib/heartbeat/overrides
```

**Kết quả**

- User heartbeat có quyền đi qua thư mục.
- Không cấp quyền ghi hoặc liệt kê nội dung thư mục.
- Hai file override chưa tồn tại tại thời điểm kiểm tra.
- Bốn chu kỳ từ 17:52:08 đến 17:53:53 không còn lỗi `Permission denied`. Runner vẫn báo `UNREACHABLE` trong thời gian này.
- Không thay đổi logic Heartbeat hoặc cơ chế gửi thông báo.

**Kiểm thử bổ sung với file thực tế ngày 23/12/2026**

Thư mục `/var/lib/heartbeat/overrides` đã được chuyển sang chủ sở hữu `heartbeat:heartbeat`, quyền `0750`.

- 14:43:46: Tạo file `pause-until` với chủ sở hữu `root:root`, quyền `0644`, thời gian hết hạn 14:48:46. Tài khoản `heartbeat` đọc được nội dung file.
- 14:44:01: Journal của `heartbeat-runner` ghi nhận `Override activated` đối với `pause-until`.
- 14:46:58: Xóa file thử nghiệm, xác nhận thư mục overrides trống và Heartbeat Runner vẫn ở trạng thái `active`.

**Kết quả:** PASS – Heartbeat Runner đọc và kích hoạt thành công file `pause-until`.

**Minh chứng:** Ảnh 21, 22, 23.

### 2. VM1 mất kết nối trong quá trình kiểm thử

**Hiện tượng**

- Tailscale ghi nhận VM1 offline.
- ICMP ping mất 100% gói tin.
- Prometheus và Alertmanager API timeout.
- Heartbeat ghi nhận trạng thái UNREACHABLE.

**Biện pháp xử lý**

Phối hợp khôi phục kết nối VM1 và thực hiện kiểm tra lại các dịch vụ liên quan.

**Kết quả**

- Alertmanager API phản hồi HTTP 200.
- Heartbeat tự động chuyển về trạng thái OK.
- Không cần restart Heartbeat Runner.
- Prometheus tiếp tục thu thập metrics VM2.

### 3. Ghi nhận target VM3 ở trạng thái DOWN

Tại thời điểm 18:24:38 ngày 22/12/2026, Prometheus ghi nhận:

| Nội dung | Số lượng |
| --- | --- |
| Tổng số target | 11 |
| Target UP | 9 |
| Target DOWN | 2 |

Hai target DOWN gồm:

| Job | Instance | Trạng thái |
| --- | --- | --- |
| mysql | 100.75.248.109:9104 | DOWN |
| node | 100.75.248.109:9100 | DOWN |

Prometheus scrape thành công hai job Blackbox ICMP và TCP 3306 của VM3. Cần xem thêm `probe_success` để đánh giá kết quả probe của VM3.

Đề nghị thành viên phụ trách VM3 kiểm tra trạng thái Node Exporter, MySQL Exporter và lỗi scrape tương ứng.

Các target thuộc phạm vi VM2 vẫn đạt 3/3 UP.

## VIII. ĐỐI CHIẾU TIÊU CHÍ HOÀN THÀNH SCRUM-126

| STT | Tiêu chí | Kết quả | Mã ảnh |
| --- | --- | --- | --- |
| 1 | VM1 và VM2 kết nối thông qua Tailscale | PASS | 01, 03 |
| 2 | Nginx truy cập được từ VM1 | PASS | 02, 03 |
| 3 | Node Exporter cung cấp metrics qua cổng 9100 | PASS | 03–05 |
| 4 | Các target VM2 ở trạng thái UP | PASS | 12, 20 |
| 5 | Blackbox ICMP và HTTP thành công | PASS | 13, 14 |
| 6 | Kết nối từ VM2 đến Alertmanager | 3 endpoint trả HTTP 200, Runner ghi nhận OK sau phục hồi | 09, 09a |
| 7 | Heartbeat cập nhật và Prometheus thu thập metrics | PASS | 06, 07, 08, 09a, 10, 16 |
| 8 | Môi trường thực thi script File SD đáp ứng các điều kiện đã kiểm tra | PASS | 17–19 |
| 9 | Không làm thay đổi hoặc mất target hiện có | SHA-256 File SD trùng ở hai lần đo. VM2 vẫn đủ 3 target. Chưa đối chiếu toàn bộ hệ thống đầu và cuối phiên | 12, 19, 20 |
| 10 | Không thay đổi logic Heartbeat, alert rules và cơ chế gửi thông báo | Điều chỉnh quyền thư mục overrides và kiểm thử file pause-until, giữ nguyên logic Heartbeat | 07a, 21–23 (xem VII.1) |
| 11 | Tổng hợp kết quả và hình ảnh minh chứng | 25 ảnh minh chứng | Mục IX |

## IX. DANH MỤC HÌNH ẢNH MINH CHỨNG

Mã ảnh ở mục VIII là tiền tố tên file. Ví dụ, ảnh `07a` nằm ở dòng 08. Các ảnh 10 và 11 ghi lại kết quả rà soát nhật ký.

**Thư mục lưu ảnh trong repository:** `infra/evidence/week8-vm2-monitoring-integration/`

| STT | Hình ảnh | Nội dung |
| --- | --- | --- |
| 01 | `01-vm2-to-vm1-tailscale-connectivity.png` | Kết nối Tailscale từ VM2 đến VM1. |
| 02 | `02-vm2-nginx-http-service-verification.png` | Kiểm tra dịch vụ Nginx. |
| 03 | `03-vm1-to-vm2-network-service-connectivity.png` | Kết nối và truy cập dịch vụ từ VM1 đến VM2. |
| 04 | `04-vm2-node-exporter-service-verification.png` | Kiểm tra Node Exporter. |
| 05 | `05-vm2-node-exporter-system-metrics.png` | Kiểm tra metrics hệ thống. |
| 06 | `06-vm2-heartbeat-runner-service-verification.png` | Kiểm tra Heartbeat Runner. |
| 07 | `07-vm2-heartbeat-metrics-verification.png` | Kiểm tra metrics Heartbeat. |
| 08 | `07a-vm2-heartbeat-override-permission-fix.png` | Khắc phục lỗi phân quyền overrides. |
| 09 | `08-vm2-heartbeat-periodic-metrics-update.png` | Kiểm tra cập nhật metrics định kỳ. |
| 10 | `09-vm2-alertmanager-api-connectivity.png` | Kiểm tra kết nối Alertmanager API. |
| 11 | `09a-vm2-heartbeat-automatic-recovery.png` | Kiểm tra Heartbeat tự phục hồi. |
| 12 | `10-vm2-heartbeat-runner-log-review.png` | Rà soát nhật ký Heartbeat. |
| 13 | `11-vm2-related-services-log-review.png` | Rà soát nhật ký dịch vụ liên quan. |
| 14 | `12-vm2-prometheus-target-status.png` | Trạng thái target VM2. |
| 15 | `13-vm2-blackbox-icmp-probe-verification.png` | Kiểm tra Blackbox ICMP. |
| 16 | `14-vm2-blackbox-http-probe-verification.png` | Kiểm tra Blackbox HTTP. |
| 17 | `15-vm2-prometheus-system-metrics-verification.png` | Prometheus thu thập metrics hệ thống. |
| 18 | `16-vm2-prometheus-heartbeat-metrics-verification.png` | Prometheus thu thập metrics Heartbeat. |
| 19 | `17-vm1-file-sd-runtime-environment.png` | Môi trường thực thi và thư viện phụ thuộc. |
| 20 | `18-vm1-file-sd-script-verification.png` | Kiểm tra ba script quản lý target. |
| 21 | `19-vm1-file-sd-yaml-verification.png` | Kiểm tra quyền truy cập và cấu trúc YAML. |
| 22 | `20-vm1-file-sd-target-integrity-verification.png` | Đối chiếu checksum và trạng thái target. |
| 23 | `21-vm2-heartbeat-pause-until-creation.png` | Tạo file pause-until quyền 0644 và kiểm tra quyền đọc. |
| 24 | `22-vm2-heartbeat-override-activated-journal.png` | Xác nhận journal ghi nhận Override activated. |
| 25 | `23-vm2-heartbeat-pause-until-removal.png` | Xóa file thử nghiệm và kiểm tra trạng thái Heartbeat Runner. |

## X. KẾT LUẬN

Lúc 18:24:38, cả 3 target của VM2 đều UP. Trong phiên kiểm thử, VM1 truy cập được Nginx và Node Exporter trên VM2. Hai phép đo Blackbox ICMP và HTTP đều thành công. Prometheus trả về 40 chuỗi thời gian thuộc 9 metric hệ thống. Truy vấn Heartbeat riêng trả về đầy đủ 5 metric theo đặc tả RD-2.

Sau khi bổ sung ACL trên VM2, nhật ký không còn ghi nhận lỗi truy cập thư mục `overrides` trong các chu kỳ đã kiểm tra. Heartbeat tiếp tục cập nhật timestamp khi mất kết nối và tự trở về trạng thái `OK` khi kết nối ổn định. Nhóm giữ nguyên logic Heartbeat, quy tắc cảnh báo và cơ chế gửi thông báo.

Trên VM1, ba script qua kiểm tra cú pháp Bash và file YAML có cùng SHA-256 ở hai lần đo. Nhóm không chạy thao tác thay đổi target. Toàn hệ thống ghi nhận 9/11 target UP. Hai target DOWN thuộc VM3 cần được kiểm tra riêng.
