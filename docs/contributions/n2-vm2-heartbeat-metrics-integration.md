# [N2 - VM2] TASK 2 – TÍCH HỢP HEARTBEAT METRICS VỚI NODE EXPORTER TEXTFILE COLLECTOR

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu\
**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET\
**Nhóm thực hiện:** Nhóm 2\
**Thành viên thực hiện:** Mai Trần Thu Sương\
**Máy ảo phụ trách:** VM2 – Web Server\
**Giai đoạn:** Tuần 7 – Task 2



## I. MỤC TIÊU

Tích hợp các metrics của thành phần Heartbeat thuộc RD-2 với Node Exporter thông qua Textfile Collector trên VM2, bảo đảm thông tin về trạng thái và thời điểm kiểm tra Heartbeat được cập nhật định kỳ, đồng thời cho phép Prometheus trên VM1 thu thập và sử dụng các metrics phục vụ giám sát.

Các mục tiêu cụ thể:

- Kiểm tra cấu hình Node Exporter Textfile Collector trên VM2.
- Chuẩn hóa định dạng và ý nghĩa của Heartbeat metrics theo đặc tả RD-2.
- Kiểm tra cấu trúc thư mục và phân quyền truy cập file metrics.
- Xây dựng cơ chế ghi và cập nhật metrics an toàn bằng Atomic Write.
- Tích hợp Metrics Writer vào chu kỳ thực thi Heartbeat Runner.
- Kiểm thử việc cập nhật metrics theo các trạng thái Heartbeat.
- Xác minh khả năng cung cấp metrics tại endpoint Node Exporter.
- Xác minh khả năng thu thập metrics trên Prometheus VM1.
- Kiểm tra khả năng cùng tồn tại của Heartbeat metrics và các metrics hệ thống hiện có.
- Hoàn thiện mã nguồn, tài liệu kỹ thuật và hình ảnh minh chứng.

## II. CƠ SỞ ĐẶC TẢ VÀ PHẠM VI THỰC HIỆN

### 1. Tài liệu tham chiếu

- `docs/design/rd2-rd3-specification.md` – Đặc tả RD-2 và RD-3, phiên bản v0.2 được đối chiếu trên nhánh main tại thời điểm rà soát.
- Mã nguồn Heartbeat Engine và Heartbeat Notification do thành viên phụ trách logic Heartbeat của Nhóm 2 phát triển.
- Mã nguồn logic Heartbeat thuộc PR #67. Phiên bản kiểm thử cuối cùng là RD-2 v0.7 tại commit `88bfe55`.
- Tài liệu triển khai Heartbeat và tích hợp Telegram trên VM2 thuộc Task 1: `docs/contributions/n2-vm2-heartbeat-telegram-deployment.md`.

### 2. Yêu cầu metrics theo RD-2

Theo đặc tả RD-2, Heartbeat cần cung cấp tối thiểu hai metrics:

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| `heartbeat_last_check_timestamp_seconds` | Gauge | Thời điểm thực hiện lần kiểm tra Heartbeat gần nhất, biểu diễn dưới dạng Unix timestamp theo giây. |
| `heartbeat_status` | Gauge | Trạng thái kiểm tra Heartbeat: 1 nếu OK, 0 nếu xảy ra lỗi. |

Ngoài hai metrics bắt buộc, mã nguồn tích hợp hiện tại cung cấp thêm:

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| `heartbeat_alerting_enabled` | Gauge | Trạng thái cho phép gửi cảnh báo theo lịch hoạt động và cơ chế điều chỉnh lịch của Heartbeat: 1 nếu được phép, 0 nếu không được phép. |

Metric bổ sung hỗ trợ theo dõi trạng thái cho phép cảnh báo, không thay thế hai metrics bắt buộc của RD-2.

### 3. Phạm vi thực hiện

Task 2 tập trung vào cơ chế xuất, cập nhật và thu thập Heartbeat metrics.

Không thay đổi thuật toán kiểm tra Watchdog, xử lý Incident, Recovery hoặc cấu hình cảnh báo của Alertmanager trong phạm vi kiểm thử này.

Các bài kiểm thử chức năng của Task 2 được thực hiện trong môi trường cô lập trên VM2. Các bài kiểm tra endpoint thực tế sử dụng service đang hoạt động, không chủ động gây gián đoạn hệ thống. Việc chuyển Heartbeat sang đường dẫn triển khai chuẩn được thực hiện sau đó trong Task 1 và được ghi nhận riêng.

## III. KIẾN TRÚC TÍCH HỢP

### 1. Thông tin môi trường

| Thành phần | Thông tin |
|---|---|
| VM2 | Web Server |
| Hệ điều hành | Ubuntu Server |
| IP Tailscale VM2 | `100.96.202.53` |
| Node Exporter | Phiên bản 1.10.2 |
| Node Exporter port | 9100 |
| Heartbeat service | `heartbeat-runner.service` |
| Node Exporter service | `prometheus-node-exporter.service` |
| IP Tailscale VM1 | `100.88.182.70` |
| Prometheus port | 9090 |
| Chu kỳ kiểm tra Heartbeat cấu hình | 30 giây |

### 2. Luồng xử lý metrics

```text
Heartbeat Engine
       |
       v
Heartbeat Runner
       |
       +----> Heartbeat Notification
       |
       v
Metrics Writer
       |
       v
heartbeat.prom
       |
       v
Node Exporter Textfile Collector (VM2)
       |
       v
http://100.96.202.53:9100/metrics
       |
       v
Prometheus (VM1)
       |
       v
Dashboard / Alert Rules
```

Quy trình hoạt động:

1. Heartbeat Engine thực hiện kiểm tra trạng thái Watchdog.
2. Heartbeat Engine trả về kết quả kiểm tra và dữ liệu metrics tương ứng.
3. Heartbeat Runner chuyển kết quả đến thành phần xử lý thông báo.
4. Metrics Writer kiểm tra dữ liệu và cập nhật file `heartbeat.prom`.
5. Node Exporter Textfile Collector đọc file metrics.
6. Prometheus VM1 thu thập metrics thông qua endpoint Node Exporter của VM2.
7. Metrics được cung cấp làm dữ liệu đầu vào cho dashboard và các rule giám sát liên quan.

## IV. CẤU HÌNH NODE EXPORTER TEXTFILE COLLECTOR

### 1. Kiểm tra service

Thực hiện kiểm tra trên VM2:

```bash
systemctl status prometheus-node-exporter --no-pager
systemctl is-enabled prometheus-node-exporter
ss -lntp | grep ':9100'
```

Kết quả:

- Node Exporter đang hoạt động.
- Service được cấu hình tự khởi động.
- Endpoint metrics sử dụng cổng 9100.

### 2. Cấu hình Textfile Collector

File cấu hình:

```text
/etc/default/prometheus-node-exporter
```

Nội dung cấu hình được kiểm tra:

```bash
ARGS="--collector.textfile.directory=/var/lib/prometheus/node-exporter --collector.textfile.directory=/var/lib/heartbeat/metrics --collector.filesystem.mount-points-exclude=^/(dev|proc|run|sys|media|var/lib/docker/.+|var/lib/containers/storage/.+)($|/)"
```

Hai thư mục Textfile Collector được sử dụng:

| Thư mục | Mục đích |
|---|---|
| `/var/lib/prometheus/node-exporter` | Thu thập các metrics textfile hiện có của hệ thống. |
| `/var/lib/heartbeat/metrics` | Thu thập metrics của thành phần Heartbeat. |

Việc sử dụng thư mục riêng cho Heartbeat giúp phân tách dữ liệu metrics theo chức năng và hạn chế ảnh hưởng đến các file metrics hiện có.

Cấu hình trên đã được thiết lập trong quá trình tích hợp Heartbeat trước đó. Trong Task 2, thực hiện rà soát và xác minh lại cấu hình, không thay đổi hoặc khởi động lại Node Exporter.

**Minh chứng:** Hình 01, Hình 02.

## V. CẤU TRÚC THƯ MỤC VÀ PHÂN QUYỀN

### 1. Cấu trúc thư mục

```text
/var/lib/heartbeat/
├── metrics/
│   └── heartbeat.prom
└── overrides/
```

Trong đó:

- `metrics/`: Thư mục lưu file Heartbeat metrics.
- `heartbeat.prom`: File metrics được cập nhật trong mỗi chu kỳ xử lý thành công của Heartbeat Runner.
- `overrides/`: Thư mục phục vụ cơ chế điều chỉnh lịch hoạt động Heartbeat, không thay đổi trong Task 2.

### 2. Cấu hình phân quyền

Cấu hình phân quyền mục tiêu sau khi chuyển Heartbeat Runner sang tài khoản hệ thống `heartbeat`:

| Đường dẫn | Owner | Group | Permission |
|---|---|---|---|
| `/var/lib/heartbeat` | root | prometheus | 0750 |
| `/var/lib/heartbeat/metrics` | heartbeat | prometheus | 0750 |
| `/var/lib/heartbeat/metrics/heartbeat.prom` | heartbeat | heartbeat | 0644 |

Thư mục `/var/lib/heartbeat` được bổ sung ACL cho tài khoản `heartbeat` với quyền traverse (`--x`), cho phép truy cập thư mục metrics bên trong.

### 3. Kiểm tra quyền truy cập

| Nội dung kiểm tra | Kết quả |
|---|---|
| Tài khoản heartbeat có quyền ghi thư mục metrics | PASS |
| Tài khoản prometheus có quyền đọc file heartbeat.prom | PASS |
| Tài khoản prometheus có quyền truy cập thư mục metrics | PASS |
| Tài khoản prometheus không có quyền ghi thư mục metrics | PASS |

Kết quả xác nhận Heartbeat có quyền cập nhật file metrics, trong khi Node Exporter có quyền đọc dữ liệu mà không cần quyền ghi thư mục.

**Minh chứng:** Hình 03, Hình 04.

## VI. THIẾT KẾ METRICS WRITER

### 1. Mã nguồn

```text
monitoring/heartbeat/metrics_writer.py
```

Hàm xử lý chính:

```python
write_metrics(metrics: dict, output_path=DEFAULT_METRICS_PATH) -> bool
```

Đường dẫn mặc định:

```python
DEFAULT_METRICS_PATH = Path(
    "/var/lib/heartbeat/metrics/heartbeat.prom"
)
```

Hàm hỗ trợ truyền đường dẫn đầu ra riêng để phục vụ kiểm thử cô lập, không ghi đè file metrics của service đang hoạt động.

### 2. Kiểm tra dữ liệu đầu vào

Metrics Writer thực hiện các kiểm tra:

- Dữ liệu đầu vào phải có kiểu dictionary.
- Phiên bản kiểm thử ban đầu gồm ba metrics Heartbeat. Phiên bản RD-2 v0.7 gồm năm metrics, bổ sung `heartbeat_telegram_up` và `heartbeat_telegram_failures_total`.
- Giá trị metrics phải thuộc kiểu `int` hoặc `float`, không chấp nhận kiểu boolean.
- Không chấp nhận giá trị NaN hoặc Infinity.
- Timestamp không được âm.
- Các metrics trạng thái chỉ nhận giá trị 0 hoặc 1.

Nếu dữ liệu không hợp lệ, hàm trả về `False` và ghi log lỗi.

### 3. Định dạng file metrics

Ví dụ định dạng:

```text
# TYPE heartbeat_last_check_timestamp_seconds gauge
heartbeat_last_check_timestamp_seconds 1797445822.141273
# TYPE heartbeat_status gauge
heartbeat_status 1
# TYPE heartbeat_alerting_enabled gauge
heartbeat_alerting_enabled 0
```

File sử dụng định dạng Prometheus Text Exposition Format với kiểu Gauge.

Timestamp được lưu dưới dạng giá trị của metric, không phải timestamp tùy chỉnh của mẫu dữ liệu Prometheus.

### 4. Cơ chế Atomic Write

Quy trình ghi file:

1. Kiểm tra tính hợp lệ của toàn bộ dữ liệu metrics.
2. Tạo file tạm trong cùng thư mục với file đích.
3. Ghi đầy đủ nội dung metrics vào file tạm.
4. Thực hiện `flush()` để đẩy dữ liệu khỏi bộ đệm Python.
5. Thực hiện `os.fsync()` để đồng bộ dữ liệu file.
6. Thiết lập quyền file `0644`.
7. Sử dụng `os.replace()` để thay thế file metrics hiện tại.
8. Dọn file tạm còn tồn tại sau khi xử lý.

File tạm có phần mở rộng `.tmp`, không thuộc nhóm file `.prom` được Textfile Collector thu thập.

Cơ chế thay thế nguyên tử giúp hạn chế tình trạng Node Exporter đọc phải file metrics chưa được ghi hoàn chỉnh.

### 5. Xử lý lỗi

Metrics Writer xử lý các nhóm lỗi:

- `OSError`
- `ValueError`
- `TypeError`
- `OverflowError`

Khi xảy ra lỗi trong quá trình kiểm tra hoặc ghi file trước khi thay thế thành công, file metrics hợp lệ trước đó được giữ nguyên.

Hàm trả về trạng thái thành công hoặc thất bại để Heartbeat Runner ghi nhận kết quả.

## VII. TÍCH HỢP VỚI HEARTBEAT RUNNER

### 1. Mã nguồn

```text
monitoring/heartbeat/heartbeat_runner.py
```

Hàm xử lý một chu kỳ:

```python
def run_cycle_once(engine, notification):
    result = engine.run_cycle()

    notification.process_result(result)

    if not write_metrics(result["metrics"]):
        LOGGER.error("Unable to update Heartbeat metrics.")

    return result
```

Heartbeat Runner lấy dữ liệu metrics trực tiếp từ kết quả do Heartbeat Engine trả về, bảo đảm metrics phản ánh trạng thái của cùng một lần kiểm tra.

### 2. Quy ước trạng thái

| Trạng thái Heartbeat | heartbeat_status |
|---|---:|
| OK | 1 |
| UNREACHABLE | 0 |
| STALE | 0 |

Metric `heartbeat_last_check_timestamp_seconds` phản ánh thời điểm thực hiện kiểm tra, kể cả khi kết quả kiểm tra là UNREACHABLE hoặc STALE.

Metric `heartbeat_alerting_enabled` phản ánh trạng thái cho phép cảnh báo, độc lập với kết quả kiểm tra Heartbeat.

### 3. Chu kỳ cập nhật

Heartbeat Runner sử dụng tham số:

```text
check_interval_seconds = 30
```

Sau mỗi chu kỳ xử lý, Runner chờ theo khoảng thời gian cấu hình trước khi thực hiện chu kỳ tiếp theo.

Do thời gian thực thi kiểm tra, xử lý thông báo và ghi file, khoảng cách thực tế giữa hai lần cập nhật metrics có thể lớn hơn 30 giây.

Trong mã nguồn hiện tại, xử lý thông báo được thực hiện trước khi ghi metrics. Vì vậy, độ trễ hoặc lỗi phát sinh tại bước xử lý thông báo có thể ảnh hưởng đến thời điểm cập nhật metrics.

## VIII. KIỂM THỬ CHỨC NĂNG

### 1. Môi trường kiểm thử cô lập

Mã nguồn tích hợp ban đầu được chuẩn bị từ commit `99d066d` của PR #67, kết hợp với các module do VM2 phụ trách. Phiên bản kiểm thử cuối cùng sử dụng RD-2 v0.7 tại commit `88bfe55`, kết quả xác minh được trình bày tại Mục XII.5.

Cấu trúc thư mục kiểm thử cô lập:

```text
<test-directory>/
├── monitoring/
│   └── heartbeat/
├── test-metrics/
└── test-overrides/
```

Các bài kiểm thử ghi metrics sử dụng file đầu ra trong `test-metrics/`, không ghi đè file metrics của service đang hoạt động.

### 2. Kiểm thử đơn vị Metrics Writer

Lệnh thực hiện:

```bash
python3 -B -W error::ResourceWarning \
  -m unittest monitoring.heartbeat.test_metrics_writer -v
```

| Mã kiểm thử | Nội dung | Kết quả |
|---|---|---|
| MW-01 | Ghi metrics hợp lệ | PASS |
| MW-02 | Cập nhật file metrics | PASS |
| MW-03 | Thiếu metric bắt buộc | PASS |
| MW-04 | Dictionary không hợp lệ | PASS |
| MW-05 | Kiểu dữ liệu metric không hợp lệ | PASS |
| MW-06 | Timestamp âm | PASS |
| MW-07 | Giá trị NaN | PASS |
| MW-08 | Giá trị Infinity | PASS |
| MW-09 | Heartbeat status không hợp lệ | PASS |
| MW-10 | Alerting enabled không hợp lệ | PASS |
| MW-11 | Thư mục đầu ra không tồn tại | PASS |
| MW-12 | Không có quyền ghi file | PASS |
| MW-13 | Bảo toàn file metrics hiện có khi lỗi | PASS |
| MW-14 | Dọn file tạm | PASS |

Kết quả:

- Tổng số test: 14.
- Thành công: 14/14.
- Exit code: 0.
- Không phát hiện ResourceWarning trong kết quả kiểm thử.

**Minh chứng:** Hình 05.

### 3. Kiểm thử ghi và cập nhật file metrics

Thực hiện ghi file metrics lần đầu, sau đó cập nhật dữ liệu tại lần ghi tiếp theo.

| Nội dung | Kết quả |
|---|---|
| Tạo file metrics | PASS |
| Đầy đủ ba metrics tại lần kiểm thử ban đầu | PASS |
| Timestamp được cập nhật | PASS |
| Khoảng cách timestamp | Khoảng 1,013 giây |
| Quyền file | 0644 |
| File tạm còn tồn tại | 0 |
| Exit code | 0 |

Khoảng cách timestamp trong bài kiểm thử này được tạo phục vụ xác minh thao tác cập nhật file, không phải chu kỳ hoạt động thực tế của Heartbeat.

**Minh chứng:** Hình 06.

### 4. Kiểm thử Atomic Write đồng thời

Thực hiện 100 lần cập nhật file metrics kết hợp với một luồng đọc đồng thời.

Luồng đọc kiểm tra tính đầy đủ và nhất quán của dữ liệu trong file.

| Nội dung | Kết quả |
|---|---:|
| Số lần cập nhật | 100 |
| Số lần đọc đồng thời | 812 |
| Số lỗi ghi nhận | 0 |
| File tạm còn tồn tại | 0 |
| Exit code | 0 |

Không phát hiện trường hợp đọc phải file thiếu metrics hoặc dữ liệu không nhất quán trong 812 lượt đọc của bài kiểm thử.

Bài kiểm thử sử dụng luồng đọc độc lập để xác minh cơ chế Atomic Write, không phải kiểm thử đồng thời trực tiếp bằng Prometheus.

**Minh chứng:** Hình 07.

### 5. Kiểm thử bảo vệ file khi xảy ra lỗi

Thực hiện kiểm thử trên file metrics riêng với các tình huống:

| Tình huống | Kết quả |
|---|---|
| Heartbeat status không hợp lệ | PASS |
| Mô phỏng lỗi tại `os.fsync()` | PASS |
| Mô phỏng lỗi tại `os.replace()` | PASS |
| Checksum file trước đó được giữ nguyên | PASS |
| Không còn file tạm sau lỗi | PASS |
| Ghi lại thành công sau khi hết lỗi | PASS |

Kết quả xác nhận file metrics hợp lệ trước đó không bị thay đổi trong các tình huống lỗi đã kiểm thử.

**Minh chứng:** Hình 08.

### 6. Kiểm thử metrics theo trạng thái Heartbeat

Thực hiện kiểm thử kết hợp Heartbeat Engine và Metrics Writer với các trạng thái mô phỏng.

| Nhóm tình huống | Nội dung kiểm tra |
|---|---|
| OK | Status bằng 1, timestamp được cập nhật. |
| UNREACHABLE | Status bằng 0, timestamp tiếp tục được cập nhật. |
| STALE | Status bằng 0, timestamp tiếp tục được cập nhật. |
| Incident | Metrics phản ánh trạng thái lỗi khi Engine phát sinh Incident. |
| Recovery | Status trở về 1 khi Heartbeat phục hồi. |
| Ngoài lịch cảnh báo | Alerting enabled bằng 0, metrics trạng thái vẫn được cập nhật. |

Kết quả:

- 13/13 trường hợp kiểm thử thành công.
- Timestamp được cập nhật đúng theo thời điểm kiểm tra mô phỏng.
- Giá trị trạng thái phù hợp với kết quả Heartbeat Engine.
- Không còn file tạm.
- Exit code: 0.

**Minh chứng:** Hình 09.

### 7. Kiểm thử tích hợp Heartbeat Runner

Thực hiện kiểm thử hàm `run_cycle_once()` bằng kết quả trạng thái được tạo từ Heartbeat Engine trong môi trường cô lập. Phương thức `engine.run_cycle()` được mock để trả về từng kết quả kiểm tra đã chuẩn bị; Notification cũng được mock. Metrics Writer thực tế được gọi với đường dẫn đầu ra riêng.

| Nội dung | Kết quả |
|---|---:|
| Số chu kỳ kiểm thử | 9 |
| Số chu kỳ thành công | 9 |
| Số lần gọi Metrics Writer | 9 |
| Số lần gọi Notification | 9 |
| File tạm còn tồn tại | 0 |
| Exit code | 0 |

Các trạng thái được kiểm tra bao gồm OK, UNREACHABLE, STALE, Incident và Recovery.

Bài kiểm thử không gửi Telegram thực tế và không gây gián đoạn VM1 hoặc các service đang hoạt động.

**Minh chứng:** Hình 10.

## IX. XÁC MINH METRICS TẠI NODE EXPORTER VM2

### 1. Kiểm tra endpoint metrics

Endpoint kiểm tra trực tiếp:

```text
http://127.0.0.1:9100/metrics
```

Endpoint phục vụ Prometheus VM1:

```text
http://100.96.202.53:9100/metrics
```

Lệnh kiểm tra:

```bash
curl -s http://127.0.0.1:9100/metrics |
grep -E '^(heartbeat_|node_textfile_scrape_error)'
```

Kết quả tại thời điểm kiểm tra:

| Nội dung | Kết quả |
|---|---|
| HTTP status | 200 |
| Heartbeat metrics | 3/3 |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 0 |
| Tuổi metrics | 7,52 giây |
| node_textfile_scrape_error | 0 |
| Đối chiếu với file heartbeat.prom | Khớp |
| Heartbeat service | Active |
| Node Exporter service | Active |

Giá trị `heartbeat_alerting_enabled = 0` phù hợp với thời điểm kiểm tra nằm ngoài khung giờ cho phép cảnh báo theo lịch cấu hình.

**Minh chứng:** Hình 11.

### 2. Kiểm tra cập nhật định kỳ

Thực hiện lấy 21 mẫu từ endpoint Node Exporter, với khoảng chờ 5 giây giữa các lần kiểm tra.

| Nội dung | Kết quả |
|---|---:|
| Số mẫu kiểm tra | 21 |
| Số mẫu thành công | 21 |
| Số lần phát hiện timestamp cập nhật | 3 |
| Khoảng cập nhật lần 1 | 30,29 giây |
| Khoảng cập nhật lần 2 | 30,59 giây |
| Khoảng cập nhật lần 3 | 30,25 giây |
| Chu kỳ cập nhật trung bình | 30,38 giây |
| Tuổi metrics lớn nhất quan sát được | 29,72 giây |
| Lỗi Textfile Collector | 0 |

Kết quả cho thấy Heartbeat metrics được cập nhật định kỳ và phù hợp với chu kỳ cấu hình 30 giây trong khoảng thời gian quan sát.

**Minh chứng:** Hình 12.

## X. XÁC MINH PROMETHEUS VM1 THU THẬP METRICS

### 1. Thông tin kết nối

Prometheus HTTP API:

```text
http://100.88.182.70:9090
```

Target VM2:

```text
100.96.202.53:9100
```

Selector sử dụng:

```promql
{job="node",instance="100.96.202.53:9100"}
```

Nhãn `instance` sử dụng địa chỉ và cổng của target theo cấu hình giám sát hiện tại.

### 2. Truy vấn kiểm tra

```promql
up{job="node",instance="100.96.202.53:9100"}
```

```promql
heartbeat_last_check_timestamp_seconds{
  job="node",instance="100.96.202.53:9100"
}
```

```promql
heartbeat_status{
  job="node",instance="100.96.202.53:9100"
}
```

```promql
heartbeat_alerting_enabled{
  job="node",instance="100.96.202.53:9100"
}
```

```promql
time() - heartbeat_last_check_timestamp_seconds{
  job="node",instance="100.96.202.53:9100"
}
```

```promql
node_textfile_scrape_error{
  job="node",instance="100.96.202.53:9100"
}
```

### 3. Kết quả thu thập

| Nội dung | Kết quả |
|---|---|
| Prometheus HTTP API | 200 |
| VM2 node target | UP |
| Heartbeat metrics | 3/3 |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 0 |
| Tuổi metrics tại lần kiểm tra | 22,13 giây |
| node_textfile_scrape_error | 0 |

Các nhãn giám sát được xác nhận:

| Label | Giá trị |
|---|---|
| job | node |
| instance | 100.96.202.53:9100 |
| host | vm-web |
| site | site-01 |
| rack | rack-02 |
| environment | Server |
| role | webserver |

**Minh chứng:** Hình 13.

### 4. Kiểm tra thu thập định kỳ trên Prometheus

Thực hiện 11 lần truy vấn Prometheus HTTP API, với khoảng chờ 10 giây giữa các lần kiểm tra.

| Nội dung | Kết quả |
|---|---:|
| Số mẫu kiểm tra | 11 |
| Số mẫu thành công | 11 |
| Số lần phát hiện timestamp cập nhật | 4 |
| Khoảng cập nhật lần 1 | 30,61 giây |
| Khoảng cập nhật lần 2 | 30,38 giây |
| Khoảng cập nhật lần 3 | 30,27 giây |
| Khoảng cập nhật lần 4 | 30,46 giây |
| Chu kỳ cập nhật trung bình quan sát được | 30,43 giây |
| Tuổi metrics lớn nhất | 44,90 giây |
| Lỗi Textfile Collector | 0 |

Trong toàn bộ khoảng thời gian kiểm tra:

- VM2 node target duy trì trạng thái UP.
- Heartbeat status bằng 1.
- Các metrics được cập nhật định kỳ.
- Không phát hiện lỗi Textfile Collector.

Chu kỳ cập nhật quan sát được trên VM1 được tính từ các giá trị timestamp do Heartbeat cung cấp, không phải chu kỳ scrape riêng của Prometheus.

**Minh chứng:** Hình 14.

### 5. Khả năng hỗ trợ giám sát HeartbeatStale

Theo đặc tả RD-2, metric timestamp có thể được sử dụng để phát hiện tình trạng Heartbeat ngừng cập nhật:

```promql
time() - heartbeat_last_check_timestamp_seconds > 90
```

Theo đặc tả RD-2 được đối chiếu, điều kiện này cần duy trì trong 1 phút trước khi phát sinh cảnh báo HeartbeatStale.

Task 2 xác minh dữ liệu metrics đầu vào phục vụ điều kiện giám sát này. Việc kiểm thử phát sinh và khôi phục cảnh báo HeartbeatStale thuộc phạm vi kiểm thử phối hợp HB-5, không thực hiện lại trong Task 2.

## XI. KIỂM TRA KHẢ NĂNG CÙNG TỒN TẠI CỦA METRICS

### 1. Danh sách metrics hệ thống kiểm tra

| STT | Metric | Số series tại VM2 | Số series tại VM1 |
|---|---|---:|---:|
| 1 | node_cpu_seconds_total | 16 | 16 |
| 2 | node_memory_MemTotal_bytes | 1 | 1 |
| 3 | node_memory_MemAvailable_bytes | 1 | 1 |
| 4 | node_filesystem_size_bytes | 4 | 4 |
| 5 | node_filesystem_avail_bytes | 4 | 4 |
| 6 | node_disk_read_bytes_total | 3 | 3 |
| 7 | node_disk_written_bytes_total | 3 | 3 |
| 8 | node_network_receive_bytes_total | 4 | 4 |
| 9 | node_network_transmit_bytes_total | 4 | 4 |
| 10 | node_load1 | 1 | 1 |
| 11 | node_boot_time_seconds | 1 | 1 |

### 2. Phát hiện vấn đề filesystem thử nghiệm

Trong lần kiểm tra ban đầu trên VM2, bài kiểm thử dừng tại điều kiện xác nhận filesystem `/mnt/testfs` có quyền ghi.

Kết quả chẩn đoán:

| Nội dung | Trạng thái |
|---|---|
| Mountpoint | `/mnt/testfs` |
| Loop device | `/dev/loop5` |
| Backing file | `/var/tmp/testfs.img` |
| Filesystem | ext4 |
| Mount options | ro,relatime |
| Block device readonly | 1 |
| node_filesystem_readonly | 1 |
| Root filesystem readonly | 0 |
| Node Exporter | Active |
| Heartbeat | Active |

Node Exporter vẫn cung cấp đúng các metrics dung lượng và trạng thái read-only của filesystem thử nghiệm. Điều kiện kiểm thử ban đầu yêu cầu filesystem có quyền ghi nên không phù hợp với trạng thái mount thực tế.

Nhóm 4 xác nhận trạng thái read-only liên quan đến quá trình kiểm thử AS-03 và cho phép phục hồi với yêu cầu giữ nguyên mountpoint `/mnt/testfs`. Kết quả phục hồi được trình bày tại Mục XI.5.

**Minh chứng:** Hình 15.

### 3. Kiểm tra khả năng cùng tồn tại trên VM2

Sau khi xác minh trạng thái filesystem thực tế, điều kiện kiểm thử được điều chỉnh để đánh giá khả năng thu thập metrics và tính phù hợp của giá trị readonly với trạng thái mount, thay vì yêu cầu mọi filesystem đều phải có quyền ghi.

| Nội dung | Kết quả |
|---|---|
| Metrics hệ thống | 11/11 nhóm |
| Filesystem root | Thu thập thành công |
| Filesystem /mnt/testfs | Thu thập thành công, readonly = 1 |
| Textfile metrics hiện có | 3 file |
| Heartbeat textfile | 1 file |
| Heartbeat metrics | 3/3 |
| node_textfile_scrape_error | 0 |
| Cảnh báo hạ tầng | 1 |
| Exit code | 0 |

Các file textfile hiện có được ghi nhận:

```text
/var/lib/prometheus/node-exporter/apt.prom
/var/lib/prometheus/node-exporter/nvme.prom
/var/lib/prometheus/node-exporter/smartmon.prom
```

File Heartbeat metrics:

```text
/var/lib/heartbeat/metrics/heartbeat.prom
```

Kết quả: PASS đối với khả năng cùng tồn tại của các metrics được kiểm tra, kèm cảnh báo filesystem read-only.

**Minh chứng:** Hình 16.

### 4. Kiểm tra khả năng cùng tồn tại trên VM1

Thực hiện truy vấn các metrics hệ thống và Heartbeat metrics thông qua Prometheus HTTP API.

| Nội dung | Kết quả |
|---|---|
| Prometheus HTTP API | 200 |
| VM2 node target | UP |
| Metrics hệ thống | 11/11 nhóm |
| Filesystem metrics | 2/2 mountpoint kiểm tra |
| Textfile metrics hiện có | 3 file |
| Heartbeat textfile | 1 file |
| Heartbeat metrics | 3/3 |
| Tuổi Heartbeat metrics | 24,40 giây |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 0 |
| node_textfile_scrape_error | 0 |
| Cảnh báo hạ tầng | 1 |
| Exit code | 0 |
| Heartbeat service | Active |
| Node Exporter service | Active |

Prometheus VM1 ghi nhận trạng thái `/mnt/testfs` read-only phù hợp với kết quả kiểm tra trực tiếp trên VM2.

Kết quả xác nhận các nhóm metrics hệ thống được kiểm tra và Heartbeat metrics có thể được thu thập đồng thời.

**Minh chứng:** Hình 17.

### 5. Phục hồi và xác minh filesystem sau kiểm thử AS-03

Sau khi phối hợp với Nhóm 4, kiểm tra lại cho thấy filesystem vẫn ở trạng thái read-only. Thực hiện kiểm tra tiến trình sử dụng mountpoint, unmount an toàn, kiểm tra tính toàn vẹn filesystem bằng `e2fsck -fn` (exit code 0) và mount lại file image hiện có ở chế độ read-write.

Sau đó xác minh quyền ghi, đọc, xóa file thử nghiệm và khả năng thu thập metrics trên VM2 và VM1. Không format filesystem hoặc thay đổi mountpoint phục vụ AS-03.

#### a. Kết quả trên VM2

| Nội dung | Trước phục hồi | Sau phục hồi |
|---|---|---|
| Mountpoint | `/mnt/testfs` | `/mnt/testfs` |
| Loop device | `/dev/loop5` | `/dev/loop5` |
| Backing file | `/var/tmp/testfs.img` | `/var/tmp/testfs.img` |
| Filesystem | ext4 | ext4 |
| Mount options | ro,relatime | rw,relatime |
| Block device readonly | 1 | 0 |
| node_filesystem_readonly | 1 | 0 |
| Dung lượng khả dụng | 906 MiB | 906 MiB |
| Thư mục as03-test | Tồn tại | Tồn tại |
| File test-file.txt | Tồn tại | Tồn tại |
| Heartbeat service | Active | Active |
| Node Exporter service | Active | Active |

| Nội dung kiểm tra sau phục hồi | Kết quả |
|---|---|
| Tạo, ghi và đọc file thử nghiệm không cần sudo | PASS |
| Xóa file thử nghiệm | PASS |
| Heartbeat metrics | 3/3 |
| Heartbeat timestamp | Được cập nhật |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 0 |
| node_textfile_scrape_error | 0 |

**Minh chứng:** Hình 18.

#### b. Xác minh trên Prometheus VM1

| Nội dung kiểm tra | Giá trị | Kết quả |
|---|---:|---|
| VM2 target up | 1 | PASS |
| TestFS readonly | 0 | PASS |
| TestFS size | 1020702720 bytes | PASS |
| TestFS available | 949944320 bytes | PASS |
| Heartbeat status | 1 | PASS |
| Heartbeat timestamp | Tuổi metrics trong ngưỡng kiểm tra | PASS |
| Heartbeat alerting enabled | 0 | PASS |
| Textfile scrape error | 0 | PASS |

Kết quả: 8/8 PASS, exit code 0. Tuổi timestamp nằm trong ngưỡng kiểm tra từ 0 đến dưới 90 giây. Hai service vẫn active tại thời điểm xác minh.

**Minh chứng:** Hình 19.

#### c. Đánh giá sau phục hồi

Filesystem đã trở về chế độ read-write. Mountpoint, backing file và các thư mục, file kiểm thử được quan sát vẫn tồn tại. Node Exporter và Prometheus phản ánh đúng trạng thái filesystem; Heartbeat metrics vẫn được thu thập và không phát hiện lỗi Textfile Collector trong lần kiểm tra.

Không format filesystem, không thay đổi mã nguồn Heartbeat hoặc cấu hình Prometheus, không restart Heartbeat hoặc Node Exporter. Giữ nguyên `/mnt/testfs` để Nhóm 4 tiếp tục kiểm thử AS-03. Kết quả này không thay thế kiểm thử cảnh báo AS-03 của Nhóm 4.

## XII. TỔNG HỢP KẾT QUẢ VÀ GIỚI HẠN KIỂM THỬ

### 1. Tổng hợp kết quả

| STT | Nội dung kiểm thử | Kết quả |
|---|---|---|
| 1 | Cấu hình Node Exporter Textfile Collector | PASS |
| 2 | Đối chiếu metrics với RD-2 | PASS |
| 3 | Kiểm tra phân quyền | PASS |
| 4 | Metrics Writer Unit Test | 14/14 PASS |
| 5 | Ghi và cập nhật file metrics | PASS |
| 6 | Atomic Write | 100 lần ghi, 812 lần đọc, 0 lỗi |
| 7 | Bảo vệ file metrics khi lỗi | PASS |
| 8 | Kiểm thử trạng thái Heartbeat | 13/13 PASS |
| 9 | Tích hợp Heartbeat Runner | 9/9 PASS |
| 10 | Endpoint Node Exporter | PASS |
| 11 | Cập nhật metrics định kỳ tại VM2 | 21/21 mẫu PASS |
| 12 | Thu thập metrics trên VM1 | PASS |
| 13 | Thu thập định kỳ tại VM1 | 11/11 mẫu PASS |
| 14 | Metrics cùng tồn tại trên VM2 | PASS, kèm cảnh báo hạ tầng tại thời điểm kiểm tra |
| 15 | Metrics cùng tồn tại trên VM1 | PASS, kèm cảnh báo hạ tầng tại thời điểm kiểm tra |
| 16 | Kiểm tra tính toàn vẹn filesystem thử nghiệm | PASS, exit code 0 |
| 17 | Phục hồi filesystem read-write | PASS |
| 18 | Xác minh filesystem và Heartbeat metrics sau phục hồi tại VM2 | PASS |
| 19 | Xác minh metrics sau phục hồi tại VM1 | 8/8 PASS |

### 2. Kết quả đạt được

- Cung cấp đầy đủ hai metrics bắt buộc theo đặc tả RD-2 và một metric bổ sung phục vụ theo dõi trạng thái cho phép cảnh báo.
- Metrics Writer hỗ trợ kiểm tra dữ liệu và cập nhật file an toàn.
- Metrics được cập nhật phù hợp với các trạng thái Heartbeat trong môi trường kiểm thử cô lập.
- Node Exporter cung cấp đầy đủ ba Heartbeat metrics.
- Prometheus VM1 thu thập được các metrics của VM2.
- Chu kỳ cập nhật trung bình quan sát được phù hợp với cấu hình 30 giây.
- Không phát hiện lỗi Textfile Collector trong các lần kiểm tra.
- Các nhóm metrics hệ thống được kiểm tra vẫn được thu thập đồng thời với Heartbeat metrics.
- Phối hợp với Nhóm 4 xác định nguyên nhân và phục hồi filesystem thử nghiệm `/mnt/testfs` về chế độ read-write.
- Xác minh filesystem metrics và Heartbeat metrics trên VM2 và Prometheus VM1 sau phục hồi.

### 3. Xác minh sau triển khai Heartbeat

Sau các bài kiểm thử Task 2, Heartbeat được triển khai tại đường dẫn chuẩn `/opt/hkdn-monitoring` trong Task 1 với bộ mã nguồn tích hợp đã kiểm thử hồi quy.

Kết quả xác minh bổ sung được ghi nhận trong báo cáo Task 1:

- Heartbeat Runner hoạt động tại đường dẫn triển khai chuẩn.
- Heartbeat và Node Exporter đều ở trạng thái active.
- Metrics vẫn được cập nhật định kỳ và `node_textfile_scrape_error = 0`.
- Prometheus VM1 xác minh 9/9 nội dung kiểm tra Heartbeat và filesystem thử nghiệm thành công sau triển khai.

Tham chiếu hình 34–37 thuộc thư mục `infra/evidence/week7-vm2-heartbeat-telegram/`. Đây là kết quả kiểm tra sau triển khai của Task 1, không thay thế hoặc làm thay đổi số liệu kiểm thử riêng của Task 2.

### 4. Vấn đề tồn tại và giới hạn kiểm thử

- Trạng thái read-only của filesystem thử nghiệm phát sinh trong quá trình kiểm thử AS-03 của Nhóm 4, đã được xử lý và xác minh trên VM2 và VM1.
- Việc phục hồi filesystem chỉ được xác minh tại thời điểm kiểm tra, chưa kiểm thử duy trì mountpoint sau khi khởi động lại VM2.
- Kiểm thử Atomic Write và các trạng thái lỗi Heartbeat được thực hiện trong môi trường cô lập.
- Các lần kiểm tra endpoint thực tế ghi nhận Heartbeat status bằng 1; trạng thái lỗi được xác minh thông qua kiểm thử mô phỏng, không chủ động gây gián đoạn hệ thống.
- Kết quả kiểm tra metrics cùng tồn tại chỉ xác nhận các nhóm metrics được lấy mẫu, không thay thế việc đối chiếu toàn bộ metrics trước và sau tích hợp.
- Chưa thực hiện kiểm thử vận hành dài hạn hoặc kiểm thử sau khi khởi động lại VM2 trong phạm vi Task 2.
- Các kết quả live tại Mục IX–XI được ghi nhận trước khi chuyển sang đường dẫn triển khai chuẩn; kết quả xác minh sau triển khai được trình bày riêng tại Mục XII.3.

### 5. Xác minh bổ sung sau cập nhật RD-2 v0.7

Ngày 19/12/2026, sau khi cập nhật Heartbeat trên VM2 theo commit `88bfe55`
của PR #67, Node Exporter xuất đủ **5/5 metrics**. Phi xác nhận Prometheus
VM1 cũng thu thập đủ **5/5 metrics**, timestamp tiếp tục cập nhật và
labels khớp với target VM2.

| Chỉ số | Kết quả tại lần kiểm tra ban đầu |
|---|---:|
| `heartbeat_telegram_up` | 1 |
| `heartbeat_telegram_failures_total` | 0 |
| `node_textfile_scrape_error` | 0 |

Minh chứng VM2: [Ảnh 20](../../infra/evidence/week7-vm2-heartbeat-metrics/20-vm2-heartbeat-v07-five-metrics.png).
Phi xác nhận kết quả Prometheus VM1 và phụ trách bổ sung minh chứng ở PR #74.

Trong khoảng 17:07–17:14 ngày 19/12/2026 (UTC+7), journal VM2 ghi nhận
10 lần service gửi `INCIDENT` thất bại với lỗi kết nối hoặc timeout,
tương ứng với bộ đếm tăng từ 0 lên 10 trên Prometheus. Service ghi nhận
gửi thành công trở lại lúc 17:14:37. Kết quả 5/5 ở trên xác nhận
khả năng thu thập metrics. Journal ghi nhận riêng kết quả gửi Telegram.

## XIII. MÃ NGUỒN VÀ MINH CHỨNG

### 1. Mã nguồn liên quan

```text
monitoring/heartbeat/
├── metrics_writer.py
├── heartbeat_runner.py
├── test_metrics_writer.py
└── test_heartbeat_runner.py
```

Các module trên được sử dụng chung trong quá trình tích hợp Heartbeat của Task 1 và Task 2. Mã nguồn và file kiểm thử đã được đưa lên GitHub cùng Task 1 tại commit `7a9ee28`, nhánh `feat/week7-vm2-heartbeat-telegram`.

Phần đóng góp riêng của Task 2 gồm tài liệu cấu hình, kết quả kiểm thử và 20 hình ảnh minh chứng. Task 2 sử dụng mã nguồn chung của Task 1, không bổ sung bản sao trùng lặp.

Mã nguồn logic Heartbeat Engine và các thành phần xử lý liên quan được phối hợp tích hợp từ phần phát triển của thành viên phụ trách logic Heartbeat.

### 2. Thư mục minh chứng

```text
infra/evidence/week7-vm2-heartbeat-metrics/
```

### 3. Danh sách hình ảnh minh chứng

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 01 | `01-vm2-node-exporter-textfile-configuration.png` | Kiểm tra cấu hình Node Exporter và Textfile Collector. |
| 02 | `02-vm2-heartbeat-and-existing-metrics.png` | Kiểm tra Heartbeat metrics và metrics hệ thống hiện có. |
| 03 | `03-vm2-heartbeat-metrics-directory-permissions.png` | Kiểm tra quyền sở hữu, permission và ACL. |
| 04 | `04-vm2-heartbeat-metrics-access-verification.png` | Xác minh quyền ghi và đọc metrics. |
| 05 | `05-vm2-heartbeat-metrics-writer-unit-tests.png` | Kết quả 14/14 Metrics Writer Unit Test. |
| 06 | `06-vm2-heartbeat-metrics-file-write-update.png` | Kiểm thử ghi và cập nhật file metrics. |
| 07 | `07-vm2-heartbeat-metrics-atomic-write-stress-test.png` | Kiểm thử Atomic Write với 100 lần ghi và 812 lần đọc đồng thời. |
| 08 | `08-vm2-heartbeat-metrics-write-failure-protection.png` | Kiểm thử bảo vệ file metrics khi xảy ra lỗi. |
| 09 | `09-vm2-heartbeat-state-metrics-integration.png` | Kiểm thử 13 trường hợp trạng thái Heartbeat. |
| 10 | `10-vm2-heartbeat-runner-metrics-integration.png` | Kiểm thử tích hợp Metrics Writer với Heartbeat Runner. |
| 11 | `11-vm2-heartbeat-live-node-exporter-endpoint.png` | Xác minh metrics trên endpoint Node Exporter thực tế. |
| 12 | `12-vm2-heartbeat-periodic-metrics-update.png` | Kiểm tra cập nhật metrics định kỳ trên VM2. |
| 13 | `13-vm1-prometheus-heartbeat-metrics-verification.png` | Xác minh Prometheus VM1 thu thập Heartbeat metrics. |
| 14 | `14-vm1-prometheus-heartbeat-periodic-collection.png` | Kiểm tra thu thập metrics định kỳ trên VM1. |
| 15 | `15-vm2-testfs-readonly-diagnostic.png` | Chẩn đoán trạng thái read-only của filesystem thử nghiệm. |
| 16 | `16-vm2-existing-metrics-coexistence.png` | Kiểm tra khả năng cùng tồn tại của metrics trên VM2. |
| 17 | `17-vm1-existing-metrics-coexistence.png` | Kiểm tra khả năng cùng tồn tại của metrics trên VM1. |
| 18 | `18-vm2-testfs-post-as03-recovery-verification.png` | Xác minh filesystem read-write, quyền ghi và Heartbeat metrics trên VM2 sau phục hồi. |
| 19 | `19-vm1-testfs-post-as03-recovery-verification.png` | Xác minh 8/8 nội dung kiểm tra filesystem và Heartbeat metrics trên Prometheus VM1 sau phục hồi. |

| 20 | `20-vm2-heartbeat-v07-five-metrics.png` | Endpoint Node Exporter VM2 xuất đủ 5 metrics Heartbeat v0.7. |

**Tổng số hình ảnh minh chứng: 20.**

## XIV. KẾT LUẬN

Trong phạm vi Task 2 – Tích hợp Heartbeat Metrics với Node Exporter Textfile Collector, đã hoàn thành việc rà soát cấu hình, kiểm tra phân quyền, xây dựng cơ chế ghi metrics an toàn và kiểm thử tích hợp với Heartbeat Runner.

Kết quả kiểm thử xác nhận Metrics Writer hoạt động đúng trong các trường hợp đã kiểm tra, bao gồm ghi và cập nhật dữ liệu, xử lý dữ liệu không hợp lệ, bảo vệ file metrics khi xảy ra lỗi và cập nhật theo các trạng thái Heartbeat.

Đợt kiểm tra ban đầu ghi nhận ba metrics Heartbeat tại Node Exporter VM2 và Prometheus VM1. Sau khi cập nhật RD-2 v0.7, cả hai đầu đều được xác nhận có đủ 5/5 metrics theo Mục XII.5.

Trong khoảng thời gian quan sát, chu kỳ cập nhật metrics trung bình đạt 30,38 giây tại VM2 và 30,43 giây khi quan sát thông qua Prometheus VM1, phù hợp với chu kỳ cấu hình 30 giây.

Vấn đề filesystem `/mnt/testfs` ở trạng thái read-only đã được xác định nguyên nhân thông qua phối hợp với Nhóm 4 và phục hồi thành công về chế độ read-write. Kiểm tra quyền ghi trên VM2 và xác minh 8/8 nội dung thông qua Prometheus VM1 đều thành công. Quá trình phục hồi giữ nguyên mountpoint phục vụ AS-03, không restart Heartbeat hoặc Node Exporter và không thay đổi mã nguồn Heartbeat đang hoạt động.

Kết quả thực hiện đáp ứng các mục tiêu kỹ thuật của Task 2 trong phạm vi kiểm thử. Kết quả xác minh bổ sung sau triển khai tại Task 1 cho thấy các metrics tiếp tục được thu thập trên hệ thống thực tế. Mã nguồn dùng chung, tài liệu cấu hình và hình ảnh minh chứng là cơ sở phục vụ giám sát Heartbeat, xây dựng dashboard và kiểm thử tích hợp RD-2 ở các giai đoạn tiếp theo.