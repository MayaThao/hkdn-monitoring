# [N4] BÁO CÁO CÔNG VIỆC TUẦN 8 – KIỂM THỬ HỆ THỐNG GIÁM SÁT

| Thông tin          | Nội dung                                                                                |
| ------------------ | --------------------------------------------------------------------------------------- |
| Đồ án              | N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu (HKDN Monitoring) |
| Nhóm thực hiện     | Nhóm 4 – Testing                                                                        |
| Thành viên         | Ngò Nguyễn Ngọc Cẩm                                                                     |
| Phạm vi            | Tạo sự cố, kiểm tra luồng cảnh báo thực tế; ghi bug                                     |
| Ngày kiểm thử      | 23/12/2026 – 24/12/2026                                                                 |
| Khung giờ kiểm thử | 15:15–23:50 ICT (08:15–16:50 UTC)                                                       |
| Trạng thái         | Hoàn thành thực nghiệm 7 kịch bản; còn tiêu chí và minh chứng cần đối chiếu bổ sung     |

## 1. Mục tiêu

- Thực hiện kiểm thử lại các kịch bản sự cố trên môi trường VM thực tế, sử dụng metric và alert rule chính thức thay cho metric synthetic.
- Xác minh quá trình phát hiện, kích hoạt cảnh báo và khôi phục của hệ thống Prometheus – Alertmanager – Telegram.
- Đo thời gian phát hiện sự cố từ mốc bắt đầu thực nghiệm đến thời điểm cảnh báo chuyển FIRING; đối với Heartbeat, đo đến thời điểm Telegram API ghi nhận thông báo.
- Kiểm tra cơ chế inhibition IH-1 (AC11) trong trường hợp mất kết nối toàn bộ VM2.
- Kiểm thử khả năng giám sát độc lập của Heartbeat Runner trên VM2 khi Alertmanager dừng hoạt động hoặc VM1 bị tắt hoàn toàn.
- Lưu minh chứng cấu hình, trạng thái cảnh báo, nhật ký, thông báo Telegram và kết quả khôi phục phục vụ đối chiếu Baseline.

## 2. Nội dung công việc được phân công

| Task   | Nội dung                                              | Kịch bản                  | Tiến độ                                                                                                           |
| ------ | ----------------------------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Task 1 | Kiểm thử sự cố máy chủ, thu thập metric và inhibition | AS-04, AS-09, IH-1 (AC11) | AS-04 và AS-09 hoạt động đúng; IH-1 xác minh được một alert phụ thuộc, cần bổ sung minh chứng AC11                |
| Task 2 | Kiểm thử tài nguyên máy chủ bằng tải thật             | AS-01, AS-02, AS-03       | Hoàn thành cả 3 kịch bản ở mức Warning                                                                            |
| Task 3 | Kiểm thử cơ chế Heartbeat độc lập                     | HB-3, HB-1 (TC43)         | Hoàn thành cả 2 kịch bản; có FIRING và RESOLVED, thời gian gửi được Telegram API ghi nhận trong giới hạn 110 giây |

Phạm vi báo cáo chỉ bao gồm công việc của thành viên 1. AS-05, AS-06, AS-07, AS-08, AS-10 và HB-2 độc lập thuộc phần việc của thành viên còn lại, không được tính vào số lượt hoàn thành trong báo cáo này.

## 3. Môi trường và kiểm tra trước khi thực nghiệm

### 3.1. Môi trường kiểm thử

| Thành phần             | Môi trường                              | Vai trò                                                                                     |
| ---------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------- |
| VM1 – `vm1-monitoring` | 100.88.182.70                           | Prometheus (9090), Alertmanager (9093), hệ thống giám sát tập trung                         |
| VM2 – `vm2-webserver`  | 100.96.202.53; label `host=vm-web`      | Máy chủ được giám sát, Node Exporter (9100), Heartbeat Runner; nơi tạo tải CPU, RAM và Disk |
| VM3 – Database         | Máy chủ cơ sở dữ liệu riêng             | Không tạo sự cố trong phạm vi công việc cá nhân này                                         |
| Telegram               | HKDN Monitoring Alerts                  | Tiếp nhận thông báo FIRING và RESOLVED                                                      |
| Windows PowerShell     | `D:\monitoring-testing\hkdn-monitoring` | Đối chiếu phiên bản và SHA256 cấu hình từ repository                                        |

Chỉ tạo tải tài nguyên trên VM2. Với HB-3 và HB-1, thao tác tác động lên VM1 là dừng Alertmanager và tắt VM1 theo kịch bản; VM2 tiếp tục hoạt động để quan sát Heartbeat và gửi thông báo độc lập.

### 3.2. Đối chiếu phiên bản và SHA256

Commit main ghi nhận trong ảnh kiểm tra ngày 23/12/2026:

```
70289a031ccbe2cef67d00c7b1f84933575f4209
```

| File cấu hình      | SHA256                                                             | Đối chiếu VM1 |
| ------------------ | ------------------------------------------------------------------ | ------------- |
| `prometheus.yml`   | `076017606721ddbef8246d8c5eefa037d7f8f5e3965e1ac01fd767a9914a9853` | Khớp          |
| `alert_rules.yml`  | `f9be0a8170147b70771e25edee8e2d2f5ce2bfecded83efffc427e0dad8d8043` | Khớp          |
| `alertmanager.yml` | `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e` | Khớp          |

**Kết quả: 3/3 file cấu hình khớp SHA256** giữa các file tham chiếu trên Windows và các file đang sử dụng trên VM1 tại những lần đối chiếu có ảnh. Chữ hoa/chữ thường trong chuỗi hash không làm thay đổi giá trị SHA256.

| Phiên | Mốc kiểm tra cấu hình VM1 (UTC) |
| ----- | ------------------------------- |
| AS-04 | 23/12 13:05:24                  |
| AS-09 | 23/12 13:43:59                  |
| AS-01 | 24/12 11:51:06                  |
| AS-02 | 24/12 12:31:28                  |
| AS-03 | 24/12 12:52:00                  |
| HB-3  | 24/12 13:18:55                  |
| HB-1  | 24/12 13:31:31                  |

Mốc commit main xuất hiện rõ trong ảnh AS-04 và bộ hash tiếp tục trùng khớp ở các ảnh sau. Tuy nhiên, ảnh của một số phiên không hiện lại toàn bộ SHA của commit main; riêng lượt AS-09 thành công cách lần kiểm tra cấu hình đã lưu khoảng 43 phút. Vì vậy, không suy diễn rằng mọi phiên đều có bản ghi commit và SHA256 ngay sát thời điểm bắt đầu.

Minh chứng: [Commit và hash tham chiếu](../../tests/evidence-w8/as04-precheck-github.png), [SHA256 trên VM1](../../tests/evidence-w8/as04-precheck-vm1.png).

### 3.3. Kiểm tra trạng thái nền

- Prometheus và Alertmanager hoạt động, endpoint `/-/ready` phản hồi HTTP 200 OK ở các precheck có ảnh.
- Kiểm tra trên VM2: ICMP, HTTP và Node Exporter có giá trị 1 trước khi gây sự cố trong Task 1.
- Kiểm tra rule chính thức và trạng thái health của rule.
- Kiểm tra cấu hình inhibition của Alertmanager.
- Trước HB-1, xác nhận `prometheus`, `alertmanager`, `tailscaled` đều `active` và `enabled`, giúp dịch vụ tự khởi động khi VM1 được bật lại.
- Heartbeat Runner trên VM2 `active`, ghi nhận trạng thái `OK` qua nhiều chu kỳ liên tiếp trước phiên HB-1; chức năng cảnh báo được bật (`Alerting enabled: True`).

Minh chứng: [Hash tham chiếu trên Windows](../../tests/evidence-w8/precheck-services.png), [Trạng thái dịch vụ và readiness trước HB-3](../../tests/evidence-w8/hb3-precheck-baseline.png), [Rule cảnh báo](../../tests/evidence-w8/precheck-alert-rules.png), [Inhibition](../../tests/evidence-w8/precheck-ih1.png), [Baseline VM2](../../tests/evidence-w8/precheck-vm2.png).

### 3.4. Quy ước đo và đánh giá

Tất cả mốc thời gian trong các bảng thực nghiệm sử dụng UTC, trừ khi ghi rõ ICT (UTC+7).

- `INCIDENT_START_UTC`: thời điểm bắt đầu tác động tạo sự cố.
- `Active Since / ActiveAt`: thời điểm điều kiện rule trở thành active, có thể đang Pending; không dùng trực tiếp làm thời điểm FIRING.
- `StartsAt`: thời điểm cảnh báo bắt đầu FIRING được ghi trong nội dung Telegram đối với các kịch bản AS.
- `RECOVERY_UTC`: thời điểm dừng tải hoặc phục hồi dịch vụ được script/lệnh ghi nhận; không mặc định trùng thời điểm alert hết hiệu lực.
- `EndsAt`: thời điểm kết thúc cảnh báo trong nội dung Telegram.
- Với Heartbeat, sử dụng `Telegram response date` (Unix epoch) trong nhật ký runner, chuyển về UTC để đo thời điểm Telegram ghi nhận tin. Mốc này không phải thời điểm chính xác thiết bị người dùng hiển thị thông báo.

```text
Detection_AS (s) = StartsAt - INCIDENT_START_UTC
Notification_HB (s) = Telegram response date (UTC) - INCIDENT_START_UTC
Resolve_delay_AS (s) = EndsAt - RECOVERY_UTC
```

Kết quả PASS chức năng nghĩa là ghi nhận cảnh báo đúng đối tượng, đúng mức dự kiến và có khôi phục; không thay thế kết luận nghiệm thu mọi severity, mọi tiêu chí hoặc mọi điều kiện chứng từ.

## 4. Task 1 – Kiểm thử AS-04, AS-09 và IH-1

### 4.1. AS-04 – HostDown (Critical)

**Mục tiêu:** xác minh hệ thống nhận biết khi VM2 bị tắt thật qua Blackbox ICMP.

**Điều kiện và thực hiện:**

- VM2 có ICMP, HTTP và Node Exporter hoạt động bình thường trước sự cố.
- Rule `HostDown`: `probe_success{job="blackbox-icmp"} == 0`, thời gian duy trì 1 phút.
- Ghi `INCIDENT_START_UTC` và lưu mốc vào file `/var/tmp/as04_start_utc.txt`, sau đó dùng `poweroff` tắt VM2.
- Quan sát Prometheus và Alertmanager từ VM1, kiểm tra thông báo Telegram, đồng thời lấy bằng chứng inhibition của cảnh báo phụ thuộc.
- Sau khi bật lại VM2, kiểm tra alert trở về inactive và Telegram gửi RESOLVED.

| Thông số                                        | Kết quả                                                  |
| ----------------------------------------------- | -------------------------------------------------------- |
| Ngày                                            | 23/12/2026                                               |
| Host / instance / job                           | vm-web / 100.96.202.53 / blackbox-icmp                   |
| Alert / severity                                | HostDown / critical                                      |
| INCIDENT_START_UTC                              | 13:27:40                                                 |
| Active Since                                    | 13:27:58.528638                                          |
| StartsAt (FIRING)                               | 13:28:58                                                 |
| Thời gian phát hiện                             | **78 giây**                                              |
| Giá trị metric khi FIRING                       | 0                                                        |
| EndsAt (RESOLVED)                               | 13:37:43                                                 |
| Recovery                                        | Alert inactive; Telegram RESOLVED                        |
| Thời điểm VM2 boot hoặc truy cập được chính xác | Chưa có mốc giây riêng trong ảnh; không thay bằng EndsAt |
| Kết quả                                         | **PASS chức năng HostDown**                              |

**Nhận xét:** Hệ thống phát hiện VM2 mất kết nối thật sau 78 giây kể từ thời điểm bắt đầu sự cố, bao gồm thời gian chờ rule 60 giây. Telegram gửi cảnh báo Critical tới nhóm giám sát và gửi thông báo khôi phục sau khi VM2 hoạt động trở lại.

Minh chứng: [HostDown FIRING và kết quả Alertmanager](../../tests/evidence-w8/as04-prometheus-firing.png), [HostDown RESOLVED](../../tests/evidence-w8/as04-promethues-resolved.png).

### 4.2. IH-1 – Kiểm tra inhibition (AC11)

**Mục tiêu:** giảm cảnh báo phụ thuộc cùng máy chủ khi nguyên nhân gốc là HostDown.

Ảnh cấu hình Alertmanager ghi nhận inhibition rule:

```yaml
- source_matchers:
    - scenario="AS-04"
  target_matchers:
    - role!="monitoring"
    - scenario=~"AS-05|AS-07|AS-09"
  equal:
    - host
```

Kết quả kiểm tra trong chính phiên AS-04:

| Alert                       | Trạng thái quan sát được                                                        | Đánh giá                                                                             |
| --------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| HostDown (AS-04)            | Alertmanager active; fingerprint `24f3c05995c3b095`                             | Alert nguồn hoạt động                                                                |
| WebServiceDown (AS-05)      | Prometheus firing; Alertmanager suppressed; `inhibitedBy: ['24f3c05995c3b095']` | Xác minh inhibition thành công                                                       |
| ScrapeTargetFailure (AS-09) | Pending trong ảnh truy vấn tại thời điểm quan sát                               | Chưa có snapshot Alertmanager chứng minh suppressed khi target đủ điều kiện FIRING   |
| Alert AS-07                 | Không có target AS-07 cùng host VM2 trong ảnh                                   | Chưa có tình huống áp dụng riêng; VM3 khác host không dùng thay minh chứng cùng host |

**Kết luận:** IH-1 hoạt động đúng đối với WebServiceDown; cơ chế inhibition không ngăn Prometheus đánh giá rule mà ức chế việc gửi cảnh báo phụ thuộc ở Alertmanager. Chưa đủ minh chứng để đánh dấu **PASS toàn bộ AC11**, vì chưa lưu trạng thái inhibition của ScrapeTargetFailure sau khi FIRING và lịch sử Telegram trọn phiên để xác nhận không có thông báo phụ thuộc ngoài mong đợi. Không coi thiếu minh chứng là một lỗi chức năng đã được xác nhận.

Minh chứng: [Cấu hình IH-1](../../tests/evidence-w8/precheck-ih1.png), [HostDown active và WebServiceDown suppressed](../../tests/evidence-w8/as04-prometheus-firing.png).

### 4.3. AS-09 – ScrapeTargetFailure (Warning)

**Mục tiêu:** kiểm tra Prometheus phát hiện không thu thập được metric từ Node Exporter, trong khi không cần tắt toàn bộ VM2.

**Thực hiện:** dừng riêng `prometheus-node-exporter.service` trên VM2, quan sát scrape target chuyển lỗi, chờ rule chính thức, sau đó khởi động lại exporter.

```text
up{job=~"node|mysql|prometheus|alertmanager|blackbox"} == 0
for: 2m
```

| Thông số                                       | Kết quả                            |
| ---------------------------------------------- | ---------------------------------- |
| Ngày                                           | 23/12/2026                         |
| Host / instance / job                          | vm-web / 100.96.202.53:9100 / node |
| Alert / severity                               | ScrapeTargetFailure / warning      |
| INCIDENT_START_UTC                             | 14:26:45                           |
| Active Since                                   | 14:26:56.676810                    |
| StartsAt (FIRING)                              | 14:28:56                           |
| Thời gian phát hiện                            | **131 giây**                       |
| Giá trị metric khi FIRING                      | 0                                  |
| RECOVERY_UTC                                   | 14:32:29                           |
| EndsAt (RESOLVED)                              | 14:32:41                           |
| Độ trễ kết thúc cảnh báo sau khôi phục service | 12 giây                            |
| Kết quả                                        | **PASS chức năng**                 |

Lượt 13:47:59–13:50:39 xuất hiện trong terminal là lượt trước đó; báo cáo chỉ sử dụng lượt 14:26:45 có đầy đủ cặp minh chứng FIRING/RESOLVED để tính kết quả. Cần bổ sung bản ghi precheck riêng ngay trước lượt này để hoàn thiện hồ sơ nghiệm thu.

Minh chứng: [Baseline AS-09](../../tests/evidence-w8/as09-precheck-baseline.png), [SHA tham chiếu](../../tests/evidence-w8/as09-precheck-github.png), [SHA VM1](../../tests/evidence-w8/as09-precheck-vm1.png), [AS-09 FIRING](../../tests/evidence-w8/as09-prometheus-firing.png), [AS-09 RESOLVED](../../tests/evidence-w8/as09-prometheus-resolved.png).

## 5. Task 2 – Kiểm thử tài nguyên VM2

Hai script trong [tests/incident/](../../tests/incident/) được sao chép từ VM2 sau phiên kiểm thử. Mục 5.2 và 5.3 đối chiếu mã nguồn với `main` tại [70289a0](https://github.com/MayaThao/hkdn-monitoring/tree/70289a031ccbe2cef67d00c7b1f84933575f4209/tests/incident) và nhật ký của từng lượt. Các mã SHA256 dưới đây xác định bản sao được bàn giao sau phiên. Nhóm chưa ghi hash của hai script tại thời điểm bắt đầu tạo tải.

| Script từ VM2                                                       | SHA256 của file gốc                                                |
| ------------------------------------------------------------------- | ------------------------------------------------------------------ |
| [`simulate_resource.py`](../../tests/incident/simulate_resource.py) | `9bae8ea97c1926eaeac3cc045659e4931e1ad535922c492f74e77c092e32579d` |
| [`simulate_disk.py`](../../tests/incident/simulate_disk.py)         | `1e97a5491ca6a6cbcd00c4567b3d61ac75184d006fca53aff2b7e0466fce7a63` |

### 5.1. AS-01 – CPUUsageHighWarning

**Mục tiêu:** tạo tải CPU thật bằng stress-ng và xác nhận CPU vượt ngưỡng Warning liên tục trong thời gian yêu cầu.

- VM2 sử dụng 2 vCPU, thiết lập 2 worker, CPU load mục tiêu 95%, thời lượng 480 giây.
- Rule đang hiển thị trong ảnh: CPU sử dụng >80%, FOR 5 phút.
- Theo dõi metric CPU do Node Exporter cung cấp, không dùng metric synthetic.
- Chương trình tạo tải hoàn thành với `EXIT_CODE=0`. Bản `simulate_resource.py` từ VM2 dùng `--cpu-method matrixprod` và ghi `PROCESS_END_UTC` khi tiến trình kết thúc. Trong ảnh AS-01, lệnh bao ngoài ghi thêm `RECOVERY_UTC` khi mã thoát bằng 0.

| Thông số                                | Kết quả                            |
| --------------------------------------- | ---------------------------------- |
| Ngày                                    | 24/12/2026                         |
| Alert / severity                        | CPUUsageHighWarning / warning      |
| Host / instance / job                   | vm-web / 100.96.202.53:9100 / node |
| INCIDENT_START_UTC                      | 12:05:01                           |
| Active Since                            | 12:06:04.325131                    |
| StartsAt (FIRING)                       | 12:11:04                           |
| Thời gian phát hiện                     | **363 giây (6 phút 03 giây)**      |
| CPU hiển thị trên Prometheus khi FIRING | Khoảng 91,13%                      |
| CPU trong thông báo Telegram FIRING     | Khoảng 91,90%                      |
| RECOVERY_UTC                            | 12:13:01                           |
| EndsAt (RESOLVED)                       | 12:13:34                           |
| Độ trễ kết thúc cảnh báo                | 33 giây                            |
| Kết quả                                 | **PASS mức Warning**               |

**Nhận xét:** CPU thực tế vượt 80%, hệ thống phát hiện và cảnh báo đúng rule. Mức tải mục tiêu 95% không đồng nghĩa CPU đo được luôn vượt 95%; ảnh không ghi nhận CPUUsageHighCritical FIRING. Chưa nghiệm thu mức Critical.

Minh chứng: [Precheck CPU](../../tests/evidence-w8/as01-precheck.png), [AS-01 FIRING](../../tests/evidence-w8/as01-promethues-firing.png), [AS-01 RESOLVED](../../tests/evidence-w8/as01-promethus-resolved.png).

### 5.2. AS-02 – RAMUsageHighWarning

**Mục tiêu:** sử dụng bộ nhớ thật trên VM2 để vượt ngưỡng cảnh báo RAM Warning trong 5 phút.

Rule chính thức trong ảnh:

```text
100 * (1 - node_memory_MemAvailable_bytes{job="node"}
           / node_memory_MemTotal_bytes{job="node"}) > 85
for: 5m
```

**Khác biệt giữa script trên main và bản chạy trên VM2**

| Nội dung             | [`simulate_resource.py` trên main](https://github.com/MayaThao/hkdn-monitoring/blob/70289a031ccbe2cef67d00c7b1f84933575f4209/tests/incident/simulate_resource.py) | Lượt AS-02 trên VM2                                                                                                                                             |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mục tiêu và giới hạn | Mục tiêu mặc định 90%, cho phép 86–93%. Tham số `--max-available-percent` chỉ nhận 10–50%.                                                                        | Bản VM2 cho phép giới hạn 10–95% RAM khả dụng, mặc định 50%. Lượt thử dùng `--target-percent 86 --max-available-percent 85` trong 480 giây.                     |
| Cấp phát             | Cấp phát một khối `bytearray` theo giá trị nhỏ hơn giữa nhu cầu và giới hạn RAM khả dụng.                                                                         | Cấp phát theo từng khối `mmap` tối đa 32 MiB, đọc lại `MemAvailable` trước mỗi khối. Nhu cầu ban đầu là 2.408 MiB. Thực cấp 2.439 MiB, dưới giới hạn 2.451 MiB. |
| Nhật ký              | Hàm `simulate_ram` thông báo các bước cấp phát, giữ và giải phóng RAM.                                                                                            | Có thêm `INCIDENT_START_UTC`, `RAM_ALLOCATED_MIB`, `LOAD_READY_UTC`, `RAM RELEASED` và `RECOVERY_UTC`.                                                          |

Bản VM2 dự phòng mức lớn hơn giữa 400 MiB và 12% tổng RAM, tương ứng 407 MiB trong lượt này. Script từ chối mục tiêu nếu phần RAM còn lại thấp hơn mức dự phòng cộng 32 MiB. Trong khi cấp phát và giữ tải, script dừng nếu bộ nhớ khả dụng xuống dưới mức dự phòng hoặc lượng swap sử dụng tăng quá 32 MiB so với ban đầu. Các ngưỡng này dựa trên `/proc/meminfo`, chưa xét riêng giới hạn của cgroup.

**Lượt thử ban đầu.** Trong lần thử tạo tải RAM ban đầu, kernel ghi nhận `Memory cgroup out of memory: Killed process ... (stress-ng-vm)` lúc 12:28:08 UTC. Sau khi kiểm tra khôi phục, Node Exporter và Heartbeat Runner đều active; test scope ở trạng thái failed. Lượt này không được tính là PASS. Bảng dưới đây chỉ ghi nhận lượt cấp phát RAM thật lúc 12:38:49 UTC, với rule cảnh báo giữ nguyên.

| Thông số                               | Kết quả                                     |
| -------------------------------------- | ------------------------------------------- |
| Ngày                                   | 24/12/2026                                  |
| Alert / severity                       | RAMUsageHighWarning / warning               |
| Host / instance / job                  | vm-web / 100.96.202.53:9100 / node          |
| RAM nền                                | 15,14%                                      |
| Mục tiêu                               | 86%                                         |
| Giới hạn cấp phát                      | 2451 MiB                                    |
| Dung lượng dự phòng                    | 407 MiB                                     |
| RAM cấp phát thực tế                   | 2439 MiB                                    |
| Thời lượng giữ tải                     | 480 giây                                    |
| INCIDENT_START_UTC                     | 12:38:49                                    |
| LOAD_READY_UTC                         | 12:39:14                                    |
| Active Since                           | 12:39:25.214978                             |
| StartsAt (FIRING)                      | 12:44:25                                    |
| Thời gian phát hiện                    | **336 giây (5 phút 36 giây)**               |
| Thời gian từ LOAD_READY đến FIRING     | 311 giây                                    |
| Giá trị RAM trên Prometheus khi FIRING | Khoảng 86,24%                               |
| RECOVERY_UTC                           | 12:47:15                                    |
| EndsAt (RESOLVED)                      | 12:47:25                                    |
| Độ trễ kết thúc cảnh báo               | 10 giây                                     |
| Kết quả                                | **PASS mức Warning ở lượt chạy thành công** |

**Nhận xét:** RAM sau khi đạt mục tiêu và giữ tải đủ lâu đã làm cảnh báo đúng rule. Sau khi kết thúc script, RAM được giải phóng (`RAM RELEASED`) và cảnh báo trở về inactive. Mức Critical >95% không được thực nghiệm trong lượt này để tránh rủi ro quá tải máy.

Minh chứng: [Precheck và nhật ký OOM của lượt thử trước](../../tests/evidence-w8/as02-precheck.png), [AS-02 FIRING](../../tests/evidence-w8/as02-prometheus-firing.png), [AS-02 RESOLVED](../../tests/evidence-w8/as02-promethues-resolved.png).

### 5.3. AS-03 – DiskUsageHighWarning

**Mục tiêu:** tạo mức sử dụng đĩa thật vượt 85% trên filesystem riêng của VM2, không tác động phân vùng root.

**Khác biệt giữa script trên main và bản chạy trên VM2**

| Nội dung | [`simulate_disk.py` trên main](https://github.com/MayaThao/hkdn-monitoring/blob/70289a031ccbe2cef67d00c7b1f84933575f4209/tests/incident/simulate_disk.py) | Lượt AS-03 trên VM2                                                                         |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Mức tải  | Hằng số `TARGET_PERCENT = 88`.                                                                                                                            | Mục tiêu 90%, cần cấp phát 808,60 MiB. Ngưỡng Warning của rule vẫn là 85%.                  |
| File tải | Dùng tên cố định `as03_disk_test.tmp` và xóa file trong khối `finally`.                                                                                   | Nhật ký ghi file `/mnt/testfs/as03-load-0mthx7j8.bin`, sau đó xác nhận `TEST FILE REMOVED`. |
| Nhật ký  | Ghi `INCIDENT_START_UTC` và `RECOVERY_UTC`.                                                                                                               | Ghi thêm `OBSERVED_UTC`, `TEST_FILE`, `LOAD_READY_UTC` và mức sử dụng đĩa sau khi xóa file. |

Bản VM2 tính tỷ lệ sử dụng theo dung lượng khả dụng (`f_bavail`) và chỉ chấp nhận `/mnt/testfs` trên thiết bị loop định dạng ext4 có file nền `/var/tmp/testfs.img`. Script từ chối chạy nếu mức sử dụng ban đầu từ 85% trở lên hoặc nếu sau cấp phát, phân vùng chứa file nền dự kiến còn dưới 1 GiB hay đạt từ 80% sử dụng. Trong lúc giữ tải, script dừng nếu mức sử dụng trên filesystem thử nghiệm đạt 95%.

VM2 giữ tải 300 giây trên `/mnt/testfs` thuộc loop device `/dev/loop1` (ext4). Mức sử dụng đĩa tăng từ 6,93% lên 90,00% và trở về 6,93% sau khi xóa file.

| Thông số                              | Kết quả                            |
| ------------------------------------- | ---------------------------------- |
| Ngày                                  | 24/12/2026                         |
| Alert / severity                      | DiskUsageHighWarning / warning     |
| Host / instance / job                 | vm-web / 100.96.202.53:9100 / node |
| Mountpoint / device                   | /mnt/testfs / /dev/loop1           |
| Disk nền                              | 6,93%                              |
| Disk mục tiêu                         | 90%                                |
| Dung lượng file tải                   | Khoảng 808,60 MiB                  |
| Thời gian duy trì rule                | 120 giây                           |
| INCIDENT_START_UTC / LOAD_READY_UTC   | 12:57:56                           |
| StartsAt (FIRING, trong tin RESOLVED) | 13:00:14                           |
| Thời gian phát hiện                   | **138 giây (2 phút 18 giây)**      |
| Giá trị trong thông báo               | Khoảng 90,00%                      |
| RECOVERY_UTC                          | 13:02:57                           |
| EndsAt (RESOLVED)                     | 13:03:14                           |
| Độ trễ kết thúc cảnh báo              | 17 giây                            |
| Disk sau khôi phục                    | 6,93%                              |
| Kết quả                               | **PASS mức Warning**               |

**Nhận xét:** Log ghi rõ file thử đã được xóa (`TEST FILE REMOVED`); giá trị disk trở về đúng mức nền 6,93%. Telegram RESOLVED ghi đúng alert, host, mountpoint, device và thời gian StartsAt/EndsAt. Rule DiskUsageHighWarning tại ảnh sau khôi phục có 0 active. Không đánh giá mức Critical vì chỉ tạo tải đến 90%.

Minh chứng: [Precheck Disk](../../tests/evidence-w8/as03-precheck.png), [AS-03 FIRING](../../tests/evidence-w8/as03-promethues-firing.png), [AS-03 RESOLVED, log tạo tải và cleanup](../../tests/evidence-w8/as03-promethues-resolved.png).

## 6. Task 3 – Kiểm thử Heartbeat (TC43)

### 6.1. Phiên bản và điều kiện triển khai Heartbeat

**HB-1 và HB-3 đều chạy trên phiên bản Heartbeat trước [PR #99](https://github.com/MayaThao/hkdn-monitoring/pull/99).** Hai lượt kết thúc trước khi nhóm hợp nhất PR #99 lúc 13:52:23 UTC ngày 24/12/2026. Kết quả 78 giây của HB-1 và 85 giây của HB-3 chỉ áp dụng cho phiên bản đã chạy. Việc kiểm chứng khung giờ gửi cảnh báo mới và cách tính chu kỳ 30 giây từ đầu mỗi vòng nằm ngoài phạm vi hai lượt này.

- Heartbeat Runner được triển khai trên VM2 tại `/opt/hkdn-monitoring`; service `heartbeat-runner` hoạt động.
- Mốc kiểm tra hash mã nguồn trên VM2: 24/12/2026 13:13:26 UTC.
- Sau khi chuyển ký tự xuống dòng của các file tham chiếu từ LF sang CRLF, SHA256 của 9/9 file Python tại [88bfe55](https://github.com/MayaThao/hkdn-monitoring/tree/88bfe55814bb0bcbc32c47838a74765822a1bb2c/monitoring/heartbeat) khớp với các giá trị trong ảnh VM2. Đối chiếu này chỉ bao gồm 9 file trong ảnh.
- Service bắt đầu lúc 14:57:23 ICT (07:57:23 UTC); phép kiểm tra thời gian sửa file sau mốc khởi động không liệt kê file Python mới hơn. Đây là minh chứng phụ về phiên bản chạy, không thay thế commit checkout trực tiếp.
- Bản trước PR #99 chờ 30 giây sau khi xử lý xong mỗi vòng. Vì vậy, khoảng cách giữa hai lần kiểm tra có thể vượt 30 giây. Runner gửi cảnh báo sau 3 lần thất bại liên tiếp.

Minh chứng: [Hash 9 file Python Heartbeat trên VM2](../../tests/evidence-w8/hb3-version-github.png), [Kiểm tra cấu hình và thời điểm bắt đầu service](../../tests/evidence-w8/hb3-precheck-sha256.png), [Kiểm tra baseline](../../tests/evidence-w8/hb3-precheck-baseline.png).

### 6.2. HB-3 – Dừng Alertmanager trên VM1

**Mục tiêu:** xác minh khi Alertmanager không hoạt động nhưng Prometheus và VM2 vẫn chạy, Heartbeat độc lập gửi cảnh báo Critical trong giới hạn 110 giây.

**Thực hiện:**

1. Kiểm tra Prometheus và Alertmanager active, readiness HTTP 200; 0 active alerts khi loại Watchdog.
2. Thiết lập timer khôi phục Alertmanager sau 150 giây, ghi INCIDENT_START_UTC rồi dừng riêng Alertmanager.
3. Quan sát Prometheus vẫn active và dịch vụ Alertmanager inactive.
4. Theo dõi nhật ký VM2 và nhận thông báo Telegram từ Heartbeat.
5. Xác nhận khôi phục Alertmanager, readiness 200 OK và Heartbeat trở lại OK.

| Thông số                                          | UTC / kết quả                                          |
| ------------------------------------------------- | ------------------------------------------------------ |
| Ngày                                              | 24/12/2026                                             |
| INCIDENT_START_UTC                                | 13:23:55                                               |
| Heartbeat UNREACHABLE lần 1                       | 13:24:20                                               |
| Heartbeat UNREACHABLE lần 2                       | 13:24:50                                               |
| Telegram API ghi nhận INCIDENT                    | 13:25:20 (epoch 1798118720)                            |
| Runner ghi nhận gửi thành công                    | 13:25:21                                               |
| Thời gian đến khi Telegram API ghi nhận           | **85 giây**                                            |
| Giới hạn                                          | 110 giây                                               |
| Biên so với giới hạn                              | Còn 25 giây                                            |
| Alertmanager ActiveEnterTimestamp                 | 13:26:25                                               |
| Telegram API ghi nhận RECOVERY                    | 13:26:52 (epoch 1798118812)                            |
| Thời gian từ Alertmanager active đến gửi RECOVERY | 27 giây                                                |
| Kiểm tra readiness sau khôi phục                  | 13:27:19; HTTP 200 OK                                  |
| Kết quả                                           | **PASS chức năng; đạt giới hạn theo mốc Telegram API** |

Nội dung tin sự cố: `[FIRING][CRITICAL] Mất tín hiệu hệ thống giám sát – vm-monitoring`, lỗi `UNREACHABLE`, không kết nối được Alertmanager, đã thất bại 3 lần liên tiếp; nguồn gửi là heartbeat trên vm-web. Tin khôi phục mang trạng thái RESOLVED, ghi nhận gián đoạn 2 phút 31 giây theo cách tính của module.

Trong phiên HB-3, Prometheus còn ghi nhận `ScrapeTargetFailure` đối với `job=alertmanager`, `instance=localhost:9093`, `host=vm-monitoring`. Đây là cảnh báo liên quan đến cùng sự cố Alertmanager, không phải lượt AS-09 độc lập trên VM2.

Minh chứng: [HB-3 FIRING và trạng thái dịch vụ](../../tests/evidence-w8/hb3-firing.png), [HB-3 RECOVERY, Telegram và journalctl](../../tests/evidence-w8/hb3-recovery.png).

### 6.3. HB-1 – Tắt toàn bộ VM1

**Mục tiêu:** kiểm chứng Heartbeat trên VM2 vẫn có thể cảnh báo khi toàn bộ máy giám sát VM1 bị tắt.

**Thực hiện:** kiểm tra dịch vụ và khả năng tự khởi động; phối hợp với người giữ VM1 để bật máy lại. Ghi thời điểm sự cố vào `/var/tmp/hb1_start_utc.txt` và tắt VM1 bằng poweroff. Quan sát mất phiên SSH, giao diện Prometheus không truy cập được, đồng thời Heartbeat Runner trên VM2 vẫn ghi nhật ký và gửi Telegram.

| Thông số                                  | UTC / kết quả                                                                   |
| ----------------------------------------- | ------------------------------------------------------------------------------- |
| Ngày                                      | 24/12/2026                                                                      |
| Precheck VM1                              | 13:37:03; Prometheus, Alertmanager, Tailscale active và enabled                 |
| Heartbeat baseline                        | 13:37:56; các chu kỳ OK                                                         |
| INCIDENT_START_UTC                        | 13:38:52                                                                        |
| Heartbeat UNREACHABLE lần 1               | 13:38:59                                                                        |
| Heartbeat UNREACHABLE lần 2               | 13:39:34                                                                        |
| Telegram API ghi nhận INCIDENT            | 13:40:10 (epoch 1798119610)                                                     |
| Thời gian đến khi Telegram API ghi nhận   | **78 giây**                                                                     |
| Giới hạn                                  | 110 giây                                                                        |
| Biên so với giới hạn                      | Còn 32 giây                                                                     |
| VM_BOOT_UTC                               | 13:41:20                                                                        |
| Heartbeat STALE trong quá trình khởi động | 13:41:50                                                                        |
| Mốc khôi phục trong nội dung tin          | 13:42:20.558272                                                                 |
| Telegram API ghi nhận RECOVERY            | 13:42:22 (epoch 1798119742)                                                     |
| Thời gian từ VM boot đến gửi RECOVERY     | 62 giây                                                                         |
| Trạng thái sau khôi phục                  | Heartbeat OK; Prometheus, Alertmanager, Tailscale active; readiness phản hồi OK |
| Kết quả                                   | **PASS chức năng; đạt giới hạn theo mốc Telegram API**                          |

**Nhận xét:** Khi VM1 tắt toàn bộ, hệ thống giám sát tập trung không thể phục vụ truy vấn, nhưng VM2 vẫn nhận biết sự cố và gửi cảnh báo trực tiếp đến Telegram. Sau khi VM1 được bật lại, Heartbeat có giai đoạn STALE ngắn rồi chuyển OK và gửi RESOLVED. Tin Telegram ghi gián đoạn 3 phút 20 giây theo cách tính của runner; con số này khác với thời gian phát hiện sự cố 78 giây.

Minh chứng: [SHA256 precheck HB-1](../../tests/evidence-w8/hb1-precheck-sha256.png), [HB-1 FIRING](../../tests/evidence-w8/hb1-firing.png), [HB-1 RECOVERY, thời gian boot và log](../../tests/evidence-w8/hb1-recovery.png).

## 7. Bảng tổng hợp kết quả thực nghiệm

### 7.1. Các kịch bản AS

| Kịch bản | Mức kiểm thử | FOR (s) | Bắt đầu (UTC)  | FIRING / StartsAt (UTC) | Detection (s) | EndsAt (UTC)   | Kết quả chức năng |
| -------- | ------------ | ------: | -------------- | ----------------------- | ------------: | -------------- | ----------------- |
| AS-04    | Critical     |      60 | 23/12 13:27:40 | 23/12 13:28:58          |            78 | 23/12 13:37:43 | PASS              |
| AS-09    | Warning      |     120 | 23/12 14:26:45 | 23/12 14:28:56          |           131 | 23/12 14:32:41 | PASS              |
| AS-01    | Warning      |     300 | 24/12 12:05:01 | 24/12 12:11:04          |           363 | 24/12 12:13:34 | PASS              |
| AS-02    | Warning      |     300 | 24/12 12:38:49 | 24/12 12:44:25          |           336 | 24/12 12:47:25 | PASS              |
| AS-03    | Warning      |     120 | 24/12 12:57:56 | 24/12 13:00:14          |           138 | 24/12 13:03:14 | PASS              |

Các thời gian phát hiện bao gồm thời gian chờ điều kiện metric được ghi nhận, cửa sổ tính metric (nếu có), chu kỳ xử lý và FOR của rule. Không gộp các kịch bản có FOR khác nhau thành một chỉ số SLA chung. Chưa có số liệu nhận tin Telegram đến giây trên thiết bị cho các AS; mốc StartsAt không được xem là thời điểm nhận tin.

### 7.2. Các kịch bản Heartbeat trước PR #99

| Kịch bản | Trạng thái lỗi | Thời gian đến Telegram API (s) | Giới hạn (s) | Biên còn lại (s) | FIRING / RESOLVED | Kết quả           |
| -------- | -------------- | -----------------------------: | -----------: | ---------------: | ----------------- | ----------------- |
| HB-3     | UNREACHABLE    |                             85 |          110 |               25 | Có / Có           | PASS theo mốc API |
| HB-1     | UNREACHABLE    |                             78 |          110 |               32 | Có / Có           | PASS theo mốc API |

Cả hai tin sự cố đều có nhật ký Telegram response date và ảnh tin đến nhóm. Đây là bằng chứng có giây cho thời điểm Telegram ghi nhận; nếu tiêu chí nghiệm thu yêu cầu thời điểm thiết bị nhận chính xác tới giây thì cần ghi bổ sung mốc tại thiết bị. HB-2 không thuộc phạm vi báo cáo này nên chưa kết luận PASS toàn bộ TC43.

### 7.3. Đối chiếu phạm vi hoàn thành

- 5/5 kịch bản AS được giao: có kết quả phát hiện và khôi phục đúng mức thực nghiệm (4 Warning, 1 Critical).
- 2/2 kịch bản Heartbeat được giao: có INCIDENT và RECOVERY, đạt giới hạn thời gian gửi theo mốc Telegram API.
- IH-1: xác nhận trực tiếp inhibition của WebServiceDown; chưa đủ minh chứng toàn bộ AC11.
- 3/3 cấu hình YAML: hash khớp ở các lần đối chiếu được lưu.
- 7/7 lượt thành công được tổng hợp diễn ra trong khung 15:15–23:50 giờ Việt Nam. Lượt thử chưa thành công hoặc lượt thử trước đó không được cộng vào số lượt PASS.

## 8. Vấn đề phát sinh và công việc cần bổ sung

| Vấn đề                                             | Kết quả quan sát                                                          | Xử lý / hướng tiếp theo                                                                                                 |
| -------------------------------------------------- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Tải RAM gây OOM cgroup ở lượt đầu                  | Tiến trình stress-ng-vm bị kernel kill, test scope failed                 | Đã giảm rủi ro bằng giới hạn cấp phát và dự phòng; lượt sau PASS Warning; rà soát và chuẩn hóa script, giữ log lượt lỗi |
| Minh chứng AC11 chưa đầy đủ                        | WebServiceDown suppressed; chưa có trạng thái inhibition AS-09 sau FIRING | Bổ sung ảnh/API Alertmanager và lịch sử Telegram toàn phiên ở lần nghiệm thu được phép                                  |
| Precheck AS-09 cách lượt thành công khoảng 43 phút | Chưa xác minh riêng hash/commit ngay trước lần chạy cuối                  | Bổ sung bản ghi phiên; không hồi tạo mốc thời gian                                                                      |
| Các mức Critical tài nguyên                        | Không ghi nhận CPU/RAM/Disk Critical FIRING trong các lượt báo cáo        | Chưa nghiệm thu; không tăng tải thiếu kiểm soát chỉ để đạt ngưỡng                                                       |
| Thời điểm gửi và nhận Telegram                     | Có server-side epoch cho Heartbeat; giao diện Telegram hiển thị phút      | Bổ sung timestamp ở thiết bị nếu tiêu chí bắt buộc                                                                      |
| Phiên bản script thực nghiệm                       | Đã bổ sung hai script từ VM2 và SHA256 của bản sao tại mục 5              | Ghi hash trực tiếp trên VM2 trước khi tạo tải ở các phiên sau                                                           |
| TC43 toàn bộ                                       | HB-1 và HB-3 được thử; HB-2 thuộc thành viên 2                            | Bàn giao kết quả cho người tổng hợp TC43                                                                                |

Đây là các vấn đề và khoảng trống minh chứng được ghi nhận trong quá trình kiểm thử; bảng không gán mã Jira hay tuyên bố đã mở bug khi chưa có xác nhận.

## 9. Kết luận

Qua các phiên kiểm thử thực tế, hệ thống giám sát đã thể hiện khả năng phát hiện các sự cố tài nguyên, mất kết nối máy chủ và lỗi thu thập metric bằng rule và dữ liệu chính thức. Các cảnh báo được ghi nhận đúng đối tượng và mức độ đã thử, đồng thời có thông báo khôi phục khi điều kiện sự cố kết thúc. Ở phiên bản trước PR #99, Heartbeat độc lập vẫn hoạt động khi thành phần giám sát trung tâm không khả dụng, với hai lượt gửi thông báo đều trong giới hạn thời gian theo nhật ký Telegram API. Việc kiểm tra SHA256 giúp xác nhận tính nhất quán của cấu hình giám sát trong các phiên có minh chứng.

Phần kiểm thử được phân công đã hoàn thành về mặt thực nghiệm và đủ dữ liệu để bàn giao kết quả chức năng. Tuy nhiên, cần hoàn thiện hồ sơ inhibition và các mốc thời gian còn thiếu trước khi kết luận nghiệm thu toàn bộ tiêu chí. Kết quả chỉ đại diện cho các mức và tình huống thực sự được kiểm thử; không suy rộng thành bảo đảm cho mọi mức cảnh báo hoặc toàn bộ hệ thống.

## 10. Tài liệu và minh chứng

- Repository: [HKDN Monitoring](https://github.com/MayaThao/hkdn-monitoring).
- Commit cấu hình tham chiếu: [70289a0](https://github.com/MayaThao/hkdn-monitoring/commit/70289a031ccbe2cef67d00c7b1f84933575f4209).
- Đặc tả tham chiếu: `docs/design/rd2-rd3-specification.md` (mục Heartbeat và tiêu chí AC11).
- Kế hoạch phân công Tuần 8 trong `n4-week08-task-plan.md`.
