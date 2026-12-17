# SCRUM-85 – Hoàn thành tạo các script sự cố và chạy script

**Người thực hiện:** Nguyễn Ngọc Cẩm Ngò, Nhóm 4  
**Cập nhật:** 17/12/2026  
**Môi trường:** VM2-Webserver tạo sự cố; VM1-Monitoring giám sát bằng Prometheus.  
**Múi giờ:** UTC.

## 1. Bảng tổng hợp kết quả ngày 17/12/2026

| AS    | Lệnh / thao tác chạy                                                                                                                           | Bắt đầu (UTC)                                                                               | Cảnh báo quan sát được                                                                                          | Khôi phục / kết thúc (UTC)                                                         | Đánh giá                                                                                       |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| AS-01 | `simulate_resource.py`, CPU, 4 workers, 600 giây; stress-ng hoàn thành, 0 lỗi.                                                                 | `2026-12-17T11:26:50Z`                                                                      | `CPUUsageHighWarning` FIRING, 93,99%; Active Since `2026-12-17T11:27:49.325130687Z`; >80%, for 5m.              | `PROCESS_END_UTC=2026-12-17T11:36:51Z`                                             | FIRING bằng metric thật; chưa xác nhận Resolved.                                               |
| AS-02 | Tạo tải RAM thật trên VM2 bằng `stress-ng --vm 1 --vm-bytes 2677816k --vm-keep --timeout 600s --metrics-brief`.                                | `2026-12-17T12:04:21Z`                                                                      | `RAMUsageHighWarning` FIRING, 88,78%; Active Since `2026-12-17T12:08:25.21497791Z`; >85%, for 5m.               | Dự kiến `2026-12-17T12:14:21Z` theo thời lượng 600s; chưa có log kết thúc thực tế. | FIRING bằng metric RAM thật; chạy lệnh trực tiếp, chưa xác nhận script hiện tại hoặc Resolved. |
| AS-03 | `python3 ~/as03_disk.py --execute`; cấp phát 840 MB trên `/mnt/testfs` (`/dev/loop5`), giữ 300s; usage từ 1,7% lên 88%.                        | `2026-12-17T12:42:34Z`                                                                      | `DiskUsageHighWarning` FIRING, 88,00056180902506%; Active Since `2026-12-17T12:42:44.387232479Z`; >85%, for 2m. | `RECOVERY_UTC=2026-12-17T12:47:34Z`                                                | FIRING bằng metric filesystem thật; chưa xác nhận Resolved.                                    |
| AS-04 | VM2 mất kết nối; Blackbox Exporter giám sát ICMP, rule HostDown chính thức.                                                                    | `2026-12-17T14:27:37Z` (TCP DOWN đầu tiên quan sát được; không phải giờ tắt VM2 chính xác). | `HostDown` FIRING, value 0; Active Since `2026-12-17T14:27:58.52863839Z`; probe_success == 0, for 1m.           | `RECOVERY_UTC=2026-12-17T14:33:27Z` (ICMP phục hồi).                               | FIRING bằng metric ICMP thật; chưa xác nhận Resolved.                                          |
| AS-09 | `python3 -u ~/simulate_host.py --incident scrape --host 100.96.202.53 --port 9100 --duration 420 --execute`; dừng rồi khởi động Node Exporter. | `2026-12-17T13:19:44Z`                                                                      | `ScrapeTargetFailure` FIRING, value 0; Active Since `2026-12-17T13:19:56.676810096Z`; up == 0, for 2m.          | `RECOVERY_UTC=2026-12-17T13:26:50Z`                                                | FIRING bằng sự cố scrape thật; log xác nhận Node Exporter started; chưa xác nhận Resolved.     |

## 2. Phân tích chi tiết từng kịch bản

### 2.1. AS-01 – CPU Usage High

**Mục tiêu:** Kiểm tra khả năng phát hiện CPU sử dụng vượt 80% liên tục trong 5 phút trên VM2, thông qua metric `node_cpu_seconds_total` của Node Exporter.

**Thực hiện:** Sử dụng `simulate_resource.py` với 4 workers, thời lượng 600 giây. Ảnh không hiển thị đầy đủ câu lệnh khởi chạy, nên chỉ ghi các tham số đọc được. Stress-ng báo 4 workers passed, 0 failed và hoàn thành sau 10 phút.

```text
INCIDENT_START_UTC=2026-12-17T11:26:50Z
PROCESS_END_UTC=2026-12-17T11:36:51Z
```

Biểu thức cảnh báo quan sát được:

```promql
100 * (1 - avg without (cpu, mode) (rate(node_cpu_seconds_total{job="node",mode="idle"}[1m]))) > 80
```

**Đối chiếu tiêu chí:** Giá trị 93,99% vượt ngưỡng Warning. Khoảng thời gian từ bắt đầu đến kết thúc tiến trình là 601 giây, lớn hơn thời gian duy trì 300 giây của rule. Prometheus hiển thị `CPUUsageHighWarning` FIRING; Critical inactive tại thời điểm chụp. Không suy ra Critical chưa từng firing trong toàn bộ phiên từ một ảnh.

**Đánh giá:** Script chạy được, cảnh báo Warning được xác nhận. Chưa có metric sau khi ngừng tải hoặc timestamp Resolved; không đồng nhất thời điểm tiến trình kết thúc với thời điểm hệ thống phục hồi.

### 2.2. AS-02 – RAM Usage High

**Mục tiêu:** Kiểm tra cảnh báo RAM thật khi tỷ lệ sử dụng vượt 85% trong 5 phút. Không dùng endpoint 9200 hay metric synthetic làm bằng chứng nghiệm thu.

**Thực hiện:** Trên VM2, tính lượng RAM cấp phát từ MemAvailable và MemTotal, dự kiến chừa 12% tổng RAM. Lệnh thực tế trong ảnh:

```bash
stress-ng --vm 1 --vm-bytes 2677816k --vm-keep --timeout 600s --metrics-brief
```

```text
INCIDENT_START_UTC=2026-12-17T12:04:21Z
```

Biểu thức rule chính thức:

```promql
100 * (1 - node_memory_MemAvailable_bytes{job="node"} / node_memory_MemTotal_bytes{job="node"}) > 85
```

**Đối chiếu tiêu chí:** Prometheus ghi nhận 88,77810674010087%, cao hơn ngưỡng 85% khoảng 3,78 điểm phần trăm. Các truy vấn trên VM1 cũng hiển thị giá trị xấp xỉ 88,75–88,78%. Rule Warning FIRING; Critical inactive trong ảnh. Active Since là 12:08:25.21497791Z, không phải timestamp chuyển FIRING.

**Đánh giá:** Lần chạy mới xác nhận khả năng phát hiện tải RAM thật, nhưng dùng lệnh trực tiếp nên chưa xác nhận `simulate_resource.py` phiên bản hiện tại chạy thành công. Thời điểm kết thúc dự kiến 12:14:21Z không phải mốc khôi phục đã đo. Dòng RECOVERY_UTC 12:03:51Z thuộc lần chạy lỗi tham số trước đó. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**.

### 2.3. AS-03 – Disk Usage High

**Mục tiêu:** Kiểm tra cảnh báo dung lượng filesystem vượt 85% trong 2 phút mà không làm đầy phân vùng hệ thống VM1 hoặc VM2.

**Thực hiện:** Chạy `python3 ~/as03_disk.py --execute` trên VM2. Filesystem thử nghiệm `/mnt/testfs`, thiết bị `/dev/loop5`, loại ext4. Script cấp phát 840 MB, nâng mức sử dụng từ 1,7% lên 88% và giữ trong 300 giây.

```text
INCIDENT_START_UTC=2026-12-17T12:42:34Z
RECOVERY_UTC=2026-12-17T12:47:34Z
```

**Đối chiếu tiêu chí:** Rule chính thức trong ảnh có selector filesystem loại trừ tmpfs, overlay, squashfs, rootfs và bao gồm mountpoint `/mnt/testfs`. Giá trị quan sát 88,00056180902506% vượt ngưỡng 85%; thời lượng 300 giây lớn hơn `for: 2m`. Alert `DiskUsageHighWarning` FIRING với đúng mountpoint và device; Critical inactive trong ảnh.

**Đánh giá:** Có bằng chứng tạo tải đĩa thật và log khôi phục. Tuy nhiên, file thực thi trong ảnh là `as03_disk.py`, chưa xác nhận đồng nhất với `simulate_disk.py` trong repository. Cần metric sau dọn dẹp và ảnh Resolved để xác nhận đầy đủ phục hồi. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**.

### 2.4. AS-04 – Host Down

**Mục tiêu:** Kiểm tra Blackbox Exporter phát hiện VM2 mất kết nối qua ICMP và rule HostDown chuyển FIRING sau 1 phút.

**Thực hiện và quan sát:** VM1 tự thu thập `probe_success` từ Blackbox Exporter. Log TCP cho thấy lần kiểm tra còn UP lúc 13:11:25Z, DOWN đầu tiên lúc 13:11:33Z. Đây chỉ là mốc quan sát bổ trợ, không phải thời điểm tắt VM2 chính xác và không phải nguồn tạo cảnh báo AS-04.

```promql
probe_success{job="blackbox-icmp"} == 0
```

Ảnh Prometheus xác nhận HostDown FIRING, severity critical, instance `100.96.202.53`, value 0 và Active Since `2026-12-17T14:27:58.52863839Z`. Instance không có cổng 9100 vì đây là giám sát ICMP, không phải scrape Node Exporter.

**Đối chiếu tiêu chí:** Khoảng từ TCP DOWN đầu tiên đến khi quan sát ICMP phục hồi là 5 phút 55 giây; đây là khoảng giữa hai mốc quan sát khác phương thức, không phải thời lượng downtime chính xác. Log truy vấn Prometheus xác nhận probe trở lại 1 lúc 13:17:28Z.

**Đánh giá:** Cảnh báo chính thức và phục hồi kết nối ICMP có bằng chứng. Chưa có giờ thao tác tắt/bật VM2 chính xác hoặc ảnh Alertmanager/Telegram Resolved. Không dùng hàm monitor_host làm căn cứ xác nhận cảnh báo. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**.

### 2.5. AS-09 – Scrape Target Failure

**Mục tiêu:** Kiểm tra Prometheus phát hiện mất khả năng scrape Node Exporter thật trên VM2, không sử dụng endpoint giả 127.0.0.1:9201.

**Lệnh thực hiện trên VM2:**

```bash
python3 -u ~/simulate_host.py --incident scrape --host 100.96.202.53 --port 9100 --duration 420 --execute
```

```text
INCIDENT_START_UTC=2026-12-17T13:19:44Z
[DOWN] Node Exporter stopped.
[INFO] Holding incident for 420s.
[RECOVERY] Node Exporter started.
RECOVERY_UTC=2026-12-17T13:26:50Z
[RESULT] AS-09 simulation completed.
```

Biểu thức rule trong ảnh:

```promql
up{job=~"node|mysql|prometheus|alertmanager|blackbox"} == 0
```

**Đối chiếu tiêu chí:** Rule có `for: 2m`, thời lượng giữ sự cố 420 giây. Alert `ScrapeTargetFailure` FIRING với job=node, host=vm-web, instance=100.96.202.53:9100, value 0. Khoảng thời gian giữa hai mốc log là 426 giây, bao gồm thao tác dịch vụ. Chỉ sử dụng series VM2 để đánh giá, không gộp cảnh báo MySQL hoặc Watchdog.

**Đánh giá:** Script chạy được, dừng và khởi động lại Node Exporter có log xác nhận. Chưa có ảnh `up=1` hoặc timestamp Resolved sau phục hồi. Không kết luận toàn bộ target khác đều khỏe từ kết quả này.

## 3. Nhãn cảnh báo

| Label     | AS-01               | AS-02               | AS-03                | AS-04         | AS-09               |
| --------- | ------------------- | ------------------- | -------------------- | ------------- | ------------------- |
| alertname | CPUUsageHighWarning | RAMUsageHighWarning | DiskUsageHighWarning | HostDown      | ScrapeTargetFailure |
| scenario  | AS-01               | AS-02               | AS-03                | AS-04         | AS-09               |
| host      | vm-web              | vm-web              | vm-web               | vm-web        | vm-web              |
| instance  | 100.96.202.53:9100  | 100.96.202.53:9100  | 100.96.202.53:9100   | 100.96.202.53 | 100.96.202.53:9100  |
| job       | node                | node                | node                 | blackbox-icmp | node                |
| severity  | warning             | warning             | warning              | critical      | warning             |
| State     | FIRING              | FIRING              | FIRING               | FIRING        | FIRING              |
| Value     | 93,99%              | 88,78%              | 88,00%               | 0             | 0                   |

Nhãn chung: environment=Server, site=site-01, rack=rack-02, role=webserver. AS-03 có thêm device=/dev/loop5, fstype=ext4, mountpoint=/mnt/testfs. MySQLUnavailable và Watchdog không thuộc kết quả AS-09 của VM2.

## 4. Minh chứng

| AS    | Ảnh mới được cung cấp    | Nội dung                                                                                         |
| ----- | ------------------------ | ------------------------------------------------------------------------------------------------ |
| AS-01 | `as-01.webp`             | CPU FIRING và log bắt đầu/kết thúc tiến trình.                                                   |
| AS-02 | `as-02.webp`             | RAM FIRING từ node_memory_MemAvailable_bytes và node_memory_MemTotal_bytes; log tạo tải thật.    |
| AS-03 | `as-03.webp`             | Disk FIRING từ node_filesystem_avail_bytes và node_filesystem_size_bytes; log bắt đầu/khôi phục. |
| AS-04 | `as-04.webp` và log ICMP | HostDown FIRING từ Blackbox Exporter; TCP DOWN chỉ là mốc tham khảo.                             |
| AS-09 | `as-09.webp`             | ScrapeTargetFailure FIRING và log khởi động lại Node Exporter.                                   |

## 5. Kết luận

Kết quả kiểm thử cho thấy hệ thống giám sát có khả năng phát hiện và kích hoạt cảnh báo FIRING trên Prometheus đối với các sự cố về CPU, RAM, dung lượng đĩa, mất kết nối máy chủ và lỗi thu thập metric thông qua các metric và rule giám sát chính thức.

Các kết quả sử dụng metric giả lập trước đó được đánh giá là Không kết luận – synthetic, chỉ lưu lại để đối chiếu lịch sử kiểm thử và không sử dụng làm căn cứ nghiệm thu.

Kết quả hiện tại xác nhận khả năng phát hiện sự cố của hệ thống, nhưng chưa đủ cơ sở để kết luận toàn bộ tiêu chí nghiệm thu hoặc xác định các giá trị X\_\* và W trong baseline. Cần bổ sung minh chứng về thời điểm chuyển trạng thái FIRING, RESOLVED và quá trình gửi thông báo qua Alertmanager/Telegram để hoàn thiện đánh giá kiểm thử end-to-end.
