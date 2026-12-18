# SCRUM-85 – Hoàn thành tạo các script sự cố và chạy script

**Người thực hiện:** Nguyễn Ngọc Cẩm Ngò, Nhóm 4  
**Ngày thực hiện kiểm thử:** 17/12/2026  
**Môi trường:** VM2-Webserver tạo sự cố; VM1-Monitoring giám sát bằng Prometheus.  
**Múi giờ:** UTC.

## 1. Bảng tổng hợp kết quả ngày 17/12/2026

| AS    | Lệnh / thao tác chạy                                                                                                                           | Bắt đầu (UTC)                                            | Cảnh báo quan sát được                                                                                          | Khôi phục / kết thúc (UTC)                                                                                | Đánh giá                                                                                                                         |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| AS-01 | `simulate_resource.py`, CPU, 4 workers, 600 giây; stress-ng hoàn thành, 0 lỗi.                                                                 | `2026-12-17T11:26:50Z`                                   | `CPUUsageHighWarning` FIRING, 93,99%; Active Since `2026-12-17T11:27:49.325130687Z`; >80%, for 5m.              | `PROCESS_END_UTC=2026-12-17T11:36:51Z`                                                                    | FIRING bằng metric thật; chưa xác nhận Resolved.                                                                                 |
| AS-02 | Tạo tải RAM thật trên VM2 bằng `stress-ng --vm 1 --vm-bytes 2677816k --vm-keep --timeout 600s --metrics-brief`.                                | `2026-12-17T12:04:21Z`                                   | `RAMUsageHighWarning` FIRING, 88,78%; Active Since `2026-12-17T12:08:25.21497791Z`; >85%, for 5m.               | Dự kiến `2026-12-17T12:14:21Z` theo thời lượng 600s; chưa có log kết thúc thực tế.                        | FIRING bằng metric RAM thật; **chưa xác nhận `simulate_resource.py --incident ram`** hoặc Resolved. Lần chạy sau sử dụng script. |
| AS-03 | `python3 ~/as03_disk.py --execute`; cấp phát 840 MB trên `/mnt/testfs` (`/dev/loop5`), giữ 300s; usage từ 1,7% lên 88%.                        | `2026-12-17T12:42:34Z`                                   | `DiskUsageHighWarning` FIRING, 88,00056180902506%; Active Since `2026-12-17T12:42:44.387232479Z`; >85%, for 2m. | `RECOVERY_UTC=2026-12-17T12:47:34Z`                                                                       | FIRING bằng metric filesystem thật từ `as03_disk.py`; chưa xác nhận phiên bản `simulate_disk.py` đã sửa hoặc Resolved.           |
| AS-04 | VM2 mất kết nối; Blackbox Exporter giám sát ICMP, rule HostDown chính thức.                                                                    | `2026-12-17T14:27:37Z` (mốc ghi trên VM2 trước khi tắt). | `HostDown` FIRING, value 0; Active Since `2026-12-17T14:27:58.52863839Z`; probe_success == 0, for 1m.           | `BOOT_UTC=2026-12-17T14:33:27Z` (giờ khởi động VM2 từ `TZ=UTC uptime -s`); chưa có RECOVERY_UTC qua ICMP. | FIRING bằng metric ICMP thật; chưa xác nhận thời điểm ICMP phục hồi hoặc Resolved.                                               |
| AS-09 | `python3 -u ~/simulate_host.py --incident scrape --host 100.96.202.53 --port 9100 --duration 420 --execute`; dừng rồi khởi động Node Exporter. | `2026-12-17T13:19:44Z`                                   | `ScrapeTargetFailure` FIRING, value 0; Active Since `2026-12-17T13:19:56.676810096Z`; up == 0, for 2m.          | `RECOVERY_UTC=2026-12-17T13:26:50Z`                                                                       | FIRING bằng sự cố scrape thật; log xác nhận Node Exporter started; chưa xác nhận Resolved.                                       |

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

**Đánh giá:** Lần chạy mới xác nhận khả năng phát hiện tải RAM thật bằng lệnh `stress-ng` trực tiếp. **Chưa xác nhận `simulate_resource.py --incident ram`.** Thời điểm kết thúc dự kiến 12:14:21Z không phải mốc khôi phục đã đo. Dòng RECOVERY_UTC 12:03:51Z thuộc lần chạy lỗi tham số trước đó. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**.

**Lần chạy sau:** Sử dụng `simulate_resource.py --incident ram` trên VM2, kiểm tra DRY-RUN trước và chỉ thực thi trong phiên kiểm thử được nhóm phê duyệt. Nếu giới hạn cấp phát RAM an toàn của script không đủ đưa metric vượt ngưỡng Warning, ghi nhận chưa đạt điều kiện thử; không tự bỏ giới hạn an toàn. Lưu đúng lệnh thực tế, mốc UTC, trạng thái FIRING/Resolved và minh chứng Alertmanager/Telegram.

### 2.3. AS-03 – Disk Usage High

**Mục tiêu:** Kiểm tra cảnh báo dung lượng filesystem vượt 85% trong 2 phút mà không làm đầy phân vùng hệ thống VM1 hoặc VM2.

**Thực hiện:** Chạy `python3 ~/as03_disk.py --execute` trên VM2. Filesystem thử nghiệm `/mnt/testfs`, thiết bị `/dev/loop5`, loại ext4. Script cấp phát 840 MB, nâng mức sử dụng từ 1,7% lên 88% và giữ trong 300 giây.

```text
INCIDENT_START_UTC=2026-12-17T12:42:34Z
RECOVERY_UTC=2026-12-17T12:47:34Z
```

**Đối chiếu tiêu chí:** Rule chính thức trong ảnh có selector filesystem loại trừ tmpfs, overlay, squashfs, rootfs và bao gồm mountpoint `/mnt/testfs`. Giá trị quan sát 88,00056180902506% vượt ngưỡng 85%; thời lượng 300 giây lớn hơn `for: 2m`. Alert `DiskUsageHighWarning` FIRING với đúng mountpoint và device; Critical inactive trong ảnh.

**Đánh giá:** Có bằng chứng tạo tải đĩa thật và log khôi phục từ `as03_disk.py`. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**. Cần metric sau dọn dẹp và ảnh Resolved để xác nhận đầy đủ phục hồi.

**Đồng bộ script:** File `tests/incident/simulate_disk.py` trước khi sửa chưa có điểm vào chương trình. Bản sửa đề xuất bổ sung `argparse`, `main()`, `if __name__ == "__main__"`, các tham số `--directory`, `--duration`, `--execute`, DRY-RUN mặc định, kiểm tra VM2 và loop filesystem riêng, ghi log UTC và xóa file thử nghiệm sau khi chạy. Bản sửa sử dụng mục tiêu 88% theo giá trị quan sát, không dùng metric synthetic.

Lệnh kiểm tra giao diện của bản sửa (không tạo tải):

```bash
python3 simulate_disk.py --help
python3 simulate_disk.py --directory /mnt/testfs --duration 300
```

Chưa xác nhận bản sửa này là nội dung nguyên gốc của `~/as03_disk.py` đã chạy. Để đáp ứng yêu cầu script trong repo phải là script đã chạy, ưu tiên sao chép nguyên file `/home/suong/as03_disk.py` từ VM2 vào `tests/incident/simulate_disk.py` và đối chiếu SHA-256. Nếu giữ bản sửa CLI thay vì đồng bộ file nguyên gốc, cần chạy xác nhận bản sửa trong phiên kiểm thử được duyệt và cập nhật minh chứng tương ứng. Không gán kết quả ngày 17/12 cho mã nguồn chưa xác nhận.

### 2.4. AS-04 – Host Down

**Mục tiêu:** Kiểm tra Blackbox Exporter phát hiện VM2 mất kết nối qua ICMP và rule HostDown chuyển FIRING sau 1 phút.

**Thực hiện và quan sát:** Căn cứ duy nhất cho các mốc thời gian của lần chạy AS-04 trong báo cáo này là ảnh [as-04.png](../../tests/incident/as-04.png). Trên VM2, mốc bắt đầu được lưu vào `/var/tmp/as04_start_utc.txt` trước thao tác tắt máy. Sau khi VM2 được bật lại, người kiểm thử đọc file đã lưu và sử dụng `TZ=UTC uptime -s` để lấy thời điểm boot:

```text
INCIDENT_START_UTC=2026-12-17T14:27:37Z
TZ=UTC uptime -s
2026-12-17 14:33:27
```

| Mốc                              | Thời gian (UTC)                 | Ý nghĩa                                                              |
| -------------------------------- | ------------------------------- | -------------------------------------------------------------------- |
| INCIDENT_START_UTC               | `2026-12-17T14:27:37Z`          | Ghi trên VM2 trước khi tắt; không phải thời điểm mất ICMP chính xác. |
| Active Since                     | `2026-12-17T14:27:58.52863839Z` | Thời điểm điều kiện cảnh báo HostDown bắt đầu có hiệu lực.           |
| BOOT_UTC                         | `2026-12-17T14:33:27Z`          | Thời điểm VM2 khởi động lại, đọc từ uptime.                          |
| RECOVERY_UTC qua ICMP / RESOLVED | Chưa ghi nhận cho lần chạy này  | Không thay bằng giờ boot hoặc dùng log từ lần chạy khác.             |

VM1 tự giám sát VM2 bằng Blackbox Exporter với rule chính thức:

```promql
probe_success{job="blackbox-icmp"} == 0
```

Ảnh Prometheus xác nhận `HostDown` ở trạng thái FIRING, severity critical, instance `100.96.202.53`, job `blackbox-icmp`, value 0, rule `for: 1m`. Instance không có cổng 9100 vì đây là giám sát ICMP, không phải scrape Node Exporter.

**Đối chiếu tiêu chí:** Từ INCIDENT_START_UTC đến BOOT_UTC là 350 giây (5 phút 50 giây). Khoảng này không phải thời lượng downtime ICMP chính xác. Active Since không phải giờ chuyển FIRING. Không sử dụng log TCP hoặc log khôi phục ICMP của lần chạy khác để tính thời gian phát hiện hay phục hồi của lần chạy này.

**Đánh giá:** Có minh chứng HostDown FIRING bằng metric ICMP thật và giờ VM2 khởi động lại. Chưa có thời điểm ICMP phục hồi chính xác, ảnh Alertmanager/Telegram FIRING và RESOLVED tương ứng để đánh giá toàn bộ tiêu chí. Không dùng hàm `monitor_host` làm căn cứ xác nhận AS-04. Kết quả synthetic lịch sử vẫn ghi **Không kết luận – synthetic**.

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

### 4.1. Ảnh kết quả thực tế

Các ảnh dưới đây đã được đối chiếu với đường dẫn PNG hiện có trên nhánh PR #57.

| AS    | Ảnh trong repository                        | Nội dung                                                                                |
| ----- | ------------------------------------------- | --------------------------------------------------------------------------------------- |
| AS-01 | [as-01.png](../../tests/incident/as-01.png) | CPU FIRING và log bắt đầu/kết thúc tiến trình.                                          |
| AS-02 | [as-02.png](../../tests/incident/as-02.png) | RAM FIRING từ metric RAM thật; lệnh stress-ng chạy trực tiếp, chưa xác nhận script RAM. |
| AS-03 | [as-03.png](../../tests/incident/as-03.png) | Disk FIRING từ metric filesystem thật; log bắt đầu/khôi phục của as03_disk.py.          |
| AS-04 | [as-04.png](../../tests/incident/as-04.png) | HostDown FIRING, mốc ghi trước khi tắt VM2 14:27:37Z và giờ boot 14:33:27Z.             |
| AS-09 | [as-09.png](../../tests/incident/as-09.png) | ScrapeTargetFailure FIRING và log khởi động lại Node Exporter.                          |

### 4.2. Xác minh rule chính thức trên VM1

Đã đối chiếu file [alert_rules.yml trên main](https://github.com/MayaThao/hkdn-monitoring/blob/main/monitoring/prometheus/alert_rules.yml) tại thời điểm cập nhật báo cáo. File này có 16 alert rule, không chứa rule AS-03/AS-04 synthetic.

| Nguồn                                                                     | SHA-256                                                            | Trạng thái                                                                       |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| `monitoring/prometheus/alert_rules.yml` trên main tại thời điểm đối chiếu | `e944922b9174772842d69c9f0508f5a464c223a7210d659f1e12f6322ef207e4` | 16 rule chính thức                                                               |
| `/etc/prometheus/alert_rules.yml` trên VM1, log ngày 17/12/2026 15:09:39Z | `2746c0c8986a10c34ae72457b885eea1bf6f87736ec3415c753bda46691975c5` | Hash cũ khác main tại thời điểm đối chiếu; chưa có hash VM1 mới để xác minh lại. |

**Trạng thái minh chứng:** Chưa xác nhận cấu hình đang nạp trên VM1 hiện khớp main hoặc đã gỡ hết rule test. Cần bổ sung ảnh trang Rules của VM1 hiển thị 16 rule chính thức, không còn `as03_test_rules.yml`, `as04_test_rules.yml`, hoặc hash hiện tại của file rule VM1 khớp main.

Kiểm tra chỉ đọc từ VM2, không thay đổi cấu hình trên VM1:

```bash
ssh -t vboxuser@100.88.182.70 'sudo sha256sum /etc/prometheus/alert_rules.yml'
curl -fsS http://100.88.182.70:9090/api/v1/rules | python3 -c '
import json, sys
d = json.load(sys.stdin)
groups = d["data"]["groups"]
rules = [(g["file"], r["name"], r["health"]) for g in groups for r in g["rules"]]
print("TOTAL_RULES=" + str(len(rules)))
for file, name, health in rules:
    print(file, name, health)
'
```

Đối chiếu SHA-256 với phiên bản main tương ứng tại thời điểm xác minh. Nếu hash khác hoặc còn rule test trong dữ liệu đang nạp, ghi nhận chênh lệch và phối hợp Nhóm 3C; không tự sửa file rule để làm khớp kết quả. Có thể chụp ảnh trực tiếp tại `http://100.88.182.70:9090/rules` và bổ sung vào thư mục minh chứng sau khi xác nhận.

## 5. Kết luận

Kết quả kiểm thử cho thấy hệ thống giám sát có khả năng phát hiện và kích hoạt cảnh báo FIRING trên Prometheus đối với các sự cố về CPU, RAM, dung lượng đĩa, mất kết nối máy chủ và lỗi thu thập metric thông qua các metric và rule giám sát chính thức.

Các kết quả sử dụng metric giả lập trước đó của AS-02, AS-03 và AS-04 được đánh giá là **Không kết luận – synthetic**, chỉ lưu lại để đối chiếu lịch sử kiểm thử và không sử dụng làm căn cứ nghiệm thu. Lần chạy RAM thật dùng lệnh trực tiếp nên chưa xác nhận `simulate_resource.py --incident ram`; lần chạy đĩa thật dùng `as03_disk.py` nên cần đồng bộ chính xác script đã chạy hoặc xác nhận lại bản sửa CLI. Minh chứng xác minh 16 rule đang nạp trên VM1 còn cần bổ sung.

Kết quả hiện tại xác nhận khả năng phát hiện sự cố của hệ thống, nhưng chưa đủ cơ sở để kết luận toàn bộ tiêu chí nghiệm thu hoặc xác định các giá trị X\_\* và W trong baseline. Cần bổ sung minh chứng về thời điểm chuyển trạng thái FIRING, RESOLVED và quá trình gửi thông báo qua Alertmanager/Telegram để hoàn thiện đánh giá kiểm thử end-to-end.
