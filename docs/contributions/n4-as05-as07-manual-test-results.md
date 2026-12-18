# Tuần 7 – Kiểm thử thủ công AS-05 và AS-07

**Mục tiêu:** chạy mỗi tình huống 3 lượt (6 lượt tổng), đo thời gian phát hiện và thời gian tới Telegram, xác nhận khôi phục/Resolved, và ghi bug có thể tái hiện.
**Trạng thái:** đã thực hiện 6 lượt (3 AS-05, 3 AS-07). Các ảnh mới ghi nhận ba lượt AS-07 ngày 18/12 có khôi phục TCP. Các ảnh không hiển thị Telegram; mốc UTC không gắn nhãn được giữ riêng, chưa dùng để xác nhận `X_*`.
**Thời gian:** ISO 8601 UTC. Tất cả timestamp dưới đây được đọc từ ảnh; không nội suy mốc Telegram.

## 1. Đối chiếu rule trước khi chạy

| Tình huống | Rule trong `monitoring/prometheus/alert_rules.yml` | Điều kiện | Baseline nghiệm thu |
|---|---|---|---|
| AS-05 | `WebServiceDown`; `probe_success{job="blackbox-http"} == 0`; severity `critical`; `for: 1m` | URL Blackbox của VM2 trả lỗi/không truy cập trong thời gian duy trì | `X_WEB = 3 phút` (giá trị giả định đã chốt ở BL-13.5; kiểm tra thời gian từ sự cố đến Telegram) |
| AS-07 | `MySQLUnavailable`; `probe_success{job="blackbox-tcp"} == 0`; severity `critical`; `for: 1m` | TCP/3306 trên VM3 không truy cập được trong thời gian duy trì | `X_DB = 3 phút` (giá trị giả định đã chốt ở BL-13.6; kiểm tra thời gian từ sự cố đến Telegram) |

Repository cấu hình Prometheus dùng scrape/evaluation interval 15 giây. Alertmanager trong repo có `group_wait: 30s`, `group_interval: 1m`, và `send_resolved: true`. Các giá trị này chỉ xác nhận cấu hình repo; trước khi đo, đối chiếu cấu hình đang chạy trên VM1 với repo và ghi mọi khác biệt.

### Sai lệch inhibition cần xác minh trước ca có Host Down

`docs/requirements/alert-scenarios.md` mục 8 mô tả IH-1: AS-04 cùng `host` chặn AS-05/AS-07/AS-09. `monitoring/alertmanager/alertmanager.yml` hiện chỉ có IH-2 (`severity="critical"` chặn `severity="warning"` theo `scenario`,`host`); không thấy IH-1. Ghi đây là sai lệch cấu hình repo cần xử lý/đối chiếu với VM1. Sáu lượt dưới đây chỉ dừng riêng Nginx hoặc MySQL, giữ VM2/VM3 hoạt động; nếu `HostDown` cùng host đang firing thì dừng lượt, ghi `Blocked`, xử lý trạng thái nền trước khi thử tiếp.

## 2. Cách ghi nhận từng mốc

Hash cấu hình trước phiên được ghi theo kết quả `sha256sum` trên VM1 cho `prometheus.yml`, `alert_rules.yml` và `alertmanager.yml`. Chỉ ghi giá trị có minh chứng.

- `INCIDENT_START_UTC`: mốc script in ngay trước khi người vận hành dừng dịch vụ. Theo baseline, dùng thời điểm lệnh stop hoàn tất làm `t0`; báo cáo giữ cả hai mốc để thấy độ trễ thao tác.
- `FIRING_UTC`: lúc Prometheus lần đầu quan sát alert ở trạng thái FIRING. `Active Since` thường là lúc bắt đầu Pending, không phải thời điểm FIRING; không dùng nó làm timestamp FIRING nếu chưa xác minh. Dùng Prometheus Alerts/Graph và ghi độ phân giải/độ bất định của phép đo.
- Có thể xác định khoảng chuyển trạng thái bằng Graph với `ALERTS{alertname="WebServiceDown",alertstate="firing"}` cho AS-05 hoặc `ALERTS{alertname="MySQLUnavailable",alertstate="firing"}` cho AS-07. Dùng đúng khoảng UTC của lượt chạy; ghi thời điểm điểm dữ liệu firing đầu tiên và sai số tối đa theo chu kỳ evaluation 15 giây.
- `NOTIFY_SUCCESS_UTC`: thời điểm gửi thành công theo timestamp UTC của dòng `Notify success` trong log Alertmanager ở mức debug. Ghi riêng cho từng lượt khi có minh chứng; đồng hồ Telegram chỉ hiển thị đến phút.
- `RECOVERY_UTC`: mốc script báo endpoint/TCP hoạt động trở lại sau khi start dịch vụ.
- `RESOLVED_UTC`: lúc Prometheus quan sát alert Inactive/Resolved. Ghi thêm lúc Telegram nhận tin Resolved nếu có.
- Tính `Detection = FIRING_UTC − INCIDENT_START_UTC`; `Notification = NOTIFY_SUCCESS_UTC − INCIDENT_START_UTC`; `Recovery-to-Resolved = RESOLVED_UTC − RECOVERY_UTC`. So `Notification` với `X_WEB`/`X_DB = 3m`; báo cả giá trị từng lượt, không chỉ trung bình.

## 3. Chạy ba lượt AS-05 – Nginx VM2

Trong PowerShell trên máy có checkout repo, xác nhận URL đúng target `blackbox-http` hiện chạy:

```powershell
Set-Location C:\HKDN\hkdn-monitoring
$WebUrl = "http://100.96.202.53/"
py .\tests\incident\simulate_webserver.py --incident AS-05 --url $WebUrl --max-wait 180
```

Khi script yêu cầu nhấn Enter:

1. Nhấn Enter ở PowerShell; ngay sau đó, tại SSH VM2 chạy `sudo systemctl stop nginx`.
2. Ghi/chụp `INCIDENT_START_UTC`, lúc Nginx dừng, `SERVICE_FAILURE_OBSERVED_UTC`, Prometheus FIRING và Telegram firing.
3. Khi script hỏi khôi phục, tại VM2 chạy `sudo systemctl start nginx`; nhấn Enter ở PowerShell.
4. Ghi `RECOVERY_UTC`, Prometheus Resolved/Inactive và Telegram Resolved.
5. Điền hàng AS-05 R1, R2 hoặc R3. Mỗi lượt phải bắt đầu với Nginx khỏe và alert cũ đã Inactive.

## 4. Chạy ba lượt AS-07 – MySQL VM3

Chạy script từ **SSH vào VM1**, nơi có thể kiểm tra đường mạng Prometheus → VM3; không chạy từ PowerShell nếu máy Windows không truy cập trực tiếp cổng 3306. Trước lượt đầu, từ PowerShell ở thư mục repo chép đúng phiên bản script lên VM1:

```powershell
scp .\tests\incident\simulate_database.py vboxuser@100.88.182.70:/tmp/simulate_database.py
```

Nếu dùng IP/username SSH khác cho VM1 thì thay đúng thông tin kết nối của bạn.

```bash
python3 /tmp/simulate_database.py --incident AS-07 --host 100.75.248.109 --port 3306 --max-wait 180
```

Khi script yêu cầu nhấn Enter:

1. Nhấn Enter ở SSH VM1; ngay sau đó, tại SSH VM3 chạy `sudo systemctl stop mysql`.
2. Ghi/chụp `INCIDENT_START_UTC`, lúc MySQL dừng, `MYSQL_TCP_DOWN_UTC`, Prometheus FIRING và Telegram firing.
3. Khi script hỏi khôi phục, tại VM3 chạy `sudo systemctl start mysql`, xác nhận `sudo systemctl is-active mysql` trả `active`, rồi nhấn Enter ở VM1.
4. Ghi `RECOVERY_UTC`, Prometheus Resolved/Inactive và Telegram Resolved.
5. Điền hàng AS-07 R1, R2 hoặc R3. Giữ VM3 hoạt động trong toàn bộ ca; nếu SSH rớt hoặc target ban đầu không UP, ghi `Blocked`, không tính là lượt Pass.

## 5. Kết quả sáu lượt theo ảnh ngày 18/12/2026

Các mốc dưới đây theo UTC. `Active Since` là thời điểm điều kiện bắt đầu có hiệu lực, chưa phải thời điểm chuyển FIRING. Ảnh ghi trạng thái FIRING hoặc inactive tại lúc chụp, chưa ghi chính xác thời điểm chuyển trạng thái.

### AS-05 – Nginx VM2

| Lượt | INCIDENT_START_UTC / stop hoàn tất | Script thấy lỗi | Prometheus | Khôi phục | Trạng thái và minh chứng |
|---|---|---|---|---|---|
| R1 | `11:35:58Z` / `11:36:02Z` | `11:36:09Z` | WebServiceDown FIRING, Active Since `11:36:29.869Z` | Dịch vụ `11:37:58Z`, script `11:38:05Z`; ảnh 02 cho thấy inactive | Script chạy được. [01 FIRING](../../tests/evidence/W7-AS05-AS07/01_W7-AS05-R1-WebServiceDown-Firing.png), [02 khôi phục](../../tests/evidence/W7-AS05-AS07/02_W7-AS05-R1-Recovery-Resolved.png). |
| R2 | `11:39:02Z` / `11:39:04Z` | `11:39:11Z` | WebServiceDown FIRING, Active Since `11:39:14.869Z` | Dịch vụ `11:40:57Z`, script `11:41:04Z`; ảnh 04 cho thấy inactive | Script chạy được. [03 FIRING](../../tests/evidence/W7-AS05-AS07/03_W7-AS05-R2-WebServiceDown-Firing.png), [04 khôi phục](../../tests/evidence/W7-AS05-AS07/04_W7-AS05-R2-Recovery-Resolved.png). HostDown cũng active trong ảnh 03, chưa xác định host. |
| R3 | `11:42:29Z` / `11:42:30Z` | `11:42:37Z` | WebServiceDown FIRING, Active Since `11:42:44.869Z` | Dịch vụ `11:46:56Z`, script `11:47:19Z`; ảnh 06 cho thấy inactive | Script chạy được. [05 FIRING](../../tests/evidence/W7-AS05-AS07/05_W7-AS05-R3-WebServiceDown-Firing.png), [06 khôi phục](../../tests/evidence/W7-AS05-AS07/06_W7-AS05-R3-Recovery-Resolved.png). |

### AS-07 – MySQL VM3

| Lượt | INCIDENT_START_UTC / stop hoàn tất | Script thấy TCP down | Prometheus | Khôi phục | Trạng thái và minh chứng |
|---|---|---|---|---|---|
| R1 | `11:55:06Z` / `11:55:22Z` | `11:55:20Z` | MySQLUnavailable FIRING, Active Since `11:55:45.763Z` | Script `11:57:58Z`; ảnh 08 cho thấy inactive | Script chạy được. [07 FIRING](../../tests/evidence/W7-AS05-AS07/07_W7-AS07-R1-Firing-Telegram.png), [08 khôi phục](../../tests/evidence/W7-AS05-AS07/08_W7-AS07-R1-Recovery-Resolved.png). |
| R2 | `12:07:07Z` / `12:07:25Z` | `12:07:24Z` | Ảnh 9 cho thấy FIRING, Active Since `12:07:45.763Z` | Script `12:10:34Z`; ảnh 10 cho thấy inactive | Script chạy được. [9 FIRING](../../tests/evidence/W7-AS05-AS07/9_W7-AS07-R2-Firing-Telegram.png), [10 khôi phục](../../tests/evidence/W7-AS05-AS07/10_W7-AS07-R2-Recovery-Resolved.png). Liên kết FIRING và khôi phục theo tên ảnh hiện tại. |
| R3 | `12:12:35Z` / `12:12:43Z` | `12:12:42Z` | Ảnh 11 cho thấy FIRING, Active Since `12:13:00.763Z` | Script `12:14:53Z`; ảnh 12 cho thấy inactive | Script chạy được. [11 FIRING](../../tests/evidence/W7-AS05-AS07/11_W7-AS07-R3-Firing-Telegram.png), [12 khôi phục](../../tests/evidence/W7-AS05-AS07/12_W7-AS07-R3-Recovery-Resolved.png). |
## 6. Bug log

### ISSUE-W7-01 – IH-1 chưa có trong Alertmanager repo (đã được ghi là việc cần làm Tuần 7)

- **Phát hiện:** so sánh `docs/requirements/alert-scenarios.md` mục 8 với `monitoring/alertmanager/alertmanager.yml`.
- **Tái hiện:** áp dụng/kiểm tra cấu hình hiện tại; so danh sách `inhibit_rules` với IH-1 (source scenario AS-04, target AS-05/AS-07/AS-09, equal `host`).
- **Kết quả mong đợi:** cấu hình có inhibition IH-1; khi HostDown và service alert cùng host firing, Telegram chỉ gửi HostDown.
- **Kết quả thực tế trong repo:** chỉ thấy rule critical→warning theo `scenario`,`host`; không thấy rule source AS-04. Cần xác minh VM1 có chạy cấu hình khác không.
- **Ảnh hưởng:** có thể gửi cảnh báo trùng khi cả HostDown và lỗi dịch vụ cùng firing. Không gây nhiễu phép đo sáu ca chỉ dừng service nếu VM vẫn UP.
- **Trạng thái:** Open/đã biết – baseline BL-19 ghi IH-1 sẽ được thêm ở Tuần 7; chưa xác minh runtime VM1. Không coi đây là lỗi mới phát sinh trong sáu lượt test.

### BUG-W7-02 – Script không ghi các mốc Prometheus/Telegram

- **Phát hiện:** rà `simulate_webserver.py` và `simulate_database.py` trước khi chạy lặp.
- **Tái hiện:** chạy một ca; so output script với yêu cầu ghi `FIRING_UTC`, Telegram receive và `RESOLVED_UTC`.
- **Kết quả mong đợi:** log có đầy đủ các mốc và thời gian tính được.
- **Kết quả thực tế:** script ghi mốc bắt đầu, endpoint/TCP phát hiện và hồi phục; FIRING/Resolved chỉ được nhắc kiểm tra thủ công, thời điểm Telegram không được ghi tự động.
- **Ảnh hưởng:** cần ghi các mốc từ Prometheus/Telegram thủ công; không lấy `SERVICE_FAILURE_OBSERVED_UTC`/`MYSQL_TCP_DOWN_UTC` thay FIRING.
- **Trạng thái:** Open – cải tiến instrumentation có thể làm sau; báo cáo này cung cấp trường ghi thủ công.

### BUG-W7-03 – AS-07 R2 ngày 15/12 hết thời gian chờ phục hồi TCP

- **Tái hiện:** trên VM1 chạy AS-07 với `--max-wait 180`; trên VM3 dừng MySQL, sau đó khôi phục theo lời nhắc của script.
- **Kết quả mong đợi:** sau khi MySQL được start, script quan sát TCP/3306 reachable và in `RECOVERY_UTC`.
- **Kết quả thực tế lịch sử:** ảnh của lượt trước ghi `FAIL: TCP/3306 did not recover before timeout. Restore MySQL on VM3 immediately.`; không có mốc recovery cho lượt R2. Ảnh không đủ để xác định MySQL đã được start sai/later hay đường mạng phục hồi chậm.
- **Trạng thái:** Fail của lượt ngày 15/12, nguyên nhân gốc chưa xác định. Lượt R2 ngày 18/12 có RECOVERY_UTC trong mục 5.