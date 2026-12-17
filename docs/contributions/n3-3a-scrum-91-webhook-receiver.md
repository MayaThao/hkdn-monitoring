# SCRUM-91 — Python Webhook Receiver cho Alertmanager

| Thông tin | Giá trị |
| --- | --- |
| Dự án | HKDN Monitoring — Nhóm 8 |
| Người thực hiện | Thanh Tuyền — N3-3A |
| Epic | [SCRUM-87](https://hkdn-monitoring.atlassian.net/browse/SCRUM-87) |
| Công việc | [SCRUM-91](https://hkdn-monitoring.atlassian.net/browse/SCRUM-91) |
| Nguồn thiết kế | [SCRUM-81 — Đặc tả RD-3](https://github.com/MayaThao/hkdn-monitoring/blob/d87f953/docs/design/rd2-rd3-specification.md#4-rd-3--dịch-vụ-tương-quan-cảnh-báo) |
| Phần tích hợp | [SCRUM-93 — Topology, PR #60](https://github.com/MayaThao/hkdn-monitoring/pull/60) |
| Nhánh làm việc | `feat/n3-3a-SCRUM-91-python-webhook-receiver` |
| Ngày kiểm chứng | 15/12/2026 |

## 1. Mục tiêu và kết quả bàn giao

Xây dựng Python Webhook Receiver trên VM1 để tiếp nhận payload webhook v4 của Alertmanager, kiểm tra cấu trúc, chuẩn hóa từng alert, xác định alert thuộc phạm vi tương quan và bảo toàn dữ liệu gốc. Receiver cung cấp ba endpoint `POST /webhook`, `GET /health` và `GET /metrics`.

Kết quả kiểm chứng gồm mã nguồn, test tự động, cách chạy lại trên Windows và VM1, kết quả thử HTTP với hai payload Alertmanager thật và mười ảnh minh chứng. Phần tra topology sử dụng module của Nguyệt theo hợp đồng dữ liệu thống nhất ngày 14/12/2026. [Hợp đồng tích hợp](../../monitoring/correlator/README-topology.md)

## 2. Cách thực hiện

| Bước | Thực hiện | Kết quả |
| --- | --- | --- |
| Đồng bộ Git | Cập nhật remote bằng `git fetch origin`; tạm cất `requirements.txt` cục bộ vì cùng đường dẫn với file của 3B; chạy `git merge --ff-only origin/main` trên nhánh SCRUM-91. | Nhánh đi từ `56f3d22` tới `d87f953`, nhận `topology.py`, `topology.yml`, test và tài liệu của PR #60. |
| Gộp dependency | Giữ `PyYAML>=6.0` của 3B; thêm Flask và `prometheus-client` của receiver vào cùng `requirements.txt`. Bộ test dùng `requirements-dev.txt`. | Có một danh sách dependency dùng chung cho receiver và topology. |
| Gắn topology khi tạo app | Khi cả hai callback chưa được truyền vào `create_app()`, load `topology.yml` theo đường dẫn cạnh `app.py`, sau đó gắn `topology.locate` và `topology.skip_reason` vào cấu hình Flask. | App chạy bình thường dùng topology thật. Test có thể truyền callback riêng để kiểm tra các nhánh xử lý. |
| Xử lý từng alert | Kiểm tra envelope JSON và `alerts[]`, duyệt từng phần tử rồi chuẩn hóa trước khi gọi topology. Kết quả trả về theo từng phần tử của batch. | Alert hợp lệ được phân loại; phần tử sai kiểu được đánh dấu `invalid` và các phần tử còn lại vẫn được xử lý. |
| Bổ sung metric | Chuẩn hóa metric của receiver với tiền tố `correlator_`. | `correlator_webhook_alerts_received_total` đếm mọi phần tử trong `alerts[]` của payload hợp lệ. `correlator_alerts_received_total{status=...}` đếm alert hợp lệ theo trạng thái `firing` hoặc `resolved`. |
| Kiểm thử và chạy thử | Chạy pytest trên Windows và VM1. Chạy thử receiver trên VM1 qua loopback với hai payload mẫu. | Lượt kiểm chứng ban đầu đạt 98 test trên mỗi môi trường. Windows đạt 99 test sau ca `host_mismatch` và 104 test sau khi xử lý các góp ý còn lại trên PR #64. |

### 2.1. Các file chính

| File | Trách nhiệm |
| --- | --- |
| `monitoring/correlator/app.py` | Tạo app, load topology khi khởi động, đăng ký các route và metric registry. |
| `monitoring/correlator/routes/webhook.py` | Nhận HTTP POST, xử lý từng alert, phân loại, ghi lý do bỏ qua và cập nhật bộ đếm. |
| `monitoring/correlator/services/validator.py` | Kiểm tra payload là JSON object, `version` là chuỗi `"4"` và `alerts` là danh sách. Từng phần tử trong danh sách được kiểm tra là JSON object. |
| `monitoring/correlator/services/payload_parser.py`, `normalizer.py` | Kiểm tra và chuẩn hóa từng alert trước khi tra topology. |
| `monitoring/correlator/models/alert.py` | Mô tả hợp đồng dữ liệu nội bộ của alert. |
| `monitoring/correlator/topology.py`, `topology.yml` | Module và dữ liệu topology của N3-3B. |
| `monitoring/correlator/routes/health.py`, `metrics.py` | Trả trạng thái hoạt động và số liệu định dạng Prometheus. |
| `monitoring/correlator/tests/` | Test receiver, validator, parser, normalizer, metrics và topology. |

## 3. Giao diện và luồng xử lý

| Endpoint | Đầu vào và đầu ra |
| --- | --- |
| `POST /webhook` | Nhận JSON với mảng `alerts`. Request hợp lệ trả HTTP 200 cùng `received`, `processed` và `results`. Từng kết quả có chỉ số phần tử và trạng thái xử lý. |
| `GET /health` | Trả HTTP 200 và JSON có `status: healthy` khi receiver đang chạy. |
| `GET /metrics` | Trả số liệu dạng văn bản Prometheus, gồm bộ đếm `correlator_alerts_received_total` theo trạng thái alert. |

1. Webhook kiểm tra Content-Type, giải mã JSON và yêu cầu `version` là chuỗi `"4"`. Content-Type sai trả HTTP 415. JSON hỏng, thiếu mảng `alerts`, thiếu version hoặc sai version trả HTTP 400.
2. Mỗi phần tử trong `alerts[]` được kiểm tra độc lập. Receiver đọc `status` và dữ liệu riêng của từng alert, giữ cả các phần tử `firing` và `resolved`.
3. Alert hợp lệ được chuẩn hóa rồi chuyển cho `topology.locate()`. Có kết quả thì trả `located` và trường `location`.
4. Nếu `locate()` trả `None`, receiver gọi `skip_reason()`, ghi lý do và trả lại object `raw` trong kết quả `skipped`. Bốn lý do do topology cung cấp là `missing_host`, `missing_scenario`, `out_of_scope` và `unknown_host`. Bốn lý do trên thuộc topology của PR #60. PR #65 bổ sung host_mismatch; SCRUM-91 đã kiểm thử cách receiver xử lý giá trị này bằng callback giả lập.
5. Receiver tăng bộ đếm theo trạng thái `firing` hoặc `resolved` của alert hợp lệ. Các giá trị `located` và `skipped` thuộc trường kết quả xử lý.

### 3.1. Hợp đồng 13 trường

| Nguồn | Các trường |
| --- | --- |
| Object alert | `fingerprint`, `status`, `startsAt`, `endsAt`, `labels`, `annotations` |
| `labels` của từng alert | `alertname`, `scenario`, `severity`, `host`, `site`, `rack` |
| Object gốc | `raw` giữ nguyên toàn bộ alert đầu vào |

Trường thiếu được biểu diễn bằng `None` trong Python và `null` trong JSON. Cảnh báo dùng tên host chuẩn `vm-monitoring`, `vm-web`, `vm-db`. Topology ánh xạ AS-04 tới host, AS-05 tới Web, AS-07 tới Database và AS-09 tới exporter.
Nếu `endsAt` bắt đầu bằng `0001-`, receiver chuẩn hóa giá trị thành `None` trong Python (`null` trong JSON). Timestamp kết thúc thực tế của alert `resolved` vẫn được giữ. Trường `raw` bảo toàn object alert gốc, gồm cả giá trị `endsAt` ban đầu.

Hai payload AS-09 đã thử không có nhãn `site` và `rack` ở alert gốc, nên hai trường đó trong `alert` trả `null`. Receiver tra riêng từ topology và trả `location.site: site-01` cùng `location.rack: rack-02` mà vẫn bảo toàn dữ liệu đầu vào.

## 4. Chạy và kiểm thử lại

### 4.1. Windows — chạy từ thư mục gốc repo

```powershell
Set-Location D:\hkdn-monitoring
# Nếu repo chưa có môi trường ảo, chạy: py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r monitoring/correlator/requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest monitoring/correlator/tests -q
.\.venv\Scripts\python.exe -m monitoring.correlator.app
```

Giữ cửa sổ chạy Flask. Mở PowerShell thứ hai ở thư mục gốc repo để gửi request:

```powershell
$fixtures = 'monitoring/evidence/07-12-2026/Scrum-68'
curl.exe -i -H 'Content-Type: application/json' --data-binary "@$fixtures/09-as09-prometheus-alert-firing.json" http://127.0.0.1:5001/webhook
curl.exe -i -H 'Content-Type: application/json' --data-binary "@$fixtures/10-as09-prometheus-alert-resolved.json" http://127.0.0.1:5001/webhook
curl.exe -i -H 'Content-Type: application/json' --data-binary '{' http://127.0.0.1:5001/webhook
curl.exe -i http://127.0.0.1:5001/health
curl.exe -fsS http://127.0.0.1:5001/metrics |
    Select-String '^correlator_alerts_received_total'
```

### 4.2. VM1 — kiểm chứng trên một bản làm việc riêng

Bản thử được tạo từ mã nguồn đang làm trên Windows, gồm thư mục `monitoring/correlator/` và hai fixture được dùng dưới đây. Gói được chuyển qua SCP, giải nén vào thư mục riêng trong home và dùng môi trường ảo riêng. VM1 dùng Python 3.14.4. Trong lần kiểm chứng, môi trường ảo được tạo lại sau khi bổ sung gói `python3.14-venv` cần cho `ensurepip`.

Từ thư mục gốc bản thử trên VM1:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r monitoring/correlator/requirements-dev.txt
.venv/bin/python -m pytest monitoring/correlator/tests -q
CORRELATOR_HOST=127.0.0.1 CORRELATOR_PORT=5001 \
    .venv/bin/python -m monitoring.correlator.app
```

Giữ phiên SSH thứ nhất chạy Flask foreground. Trong phiên SSH thứ hai, chuyển vào thư mục gốc bản thử rồi chạy:

```bash
hostname
ss -ltn '( sport = :5001 )'
curl -i http://127.0.0.1:5001/health

fixtures=monitoring/evidence/07-12-2026/Scrum-68
for file in 09-as09-prometheus-alert-firing.json 10-as09-prometheus-alert-resolved.json; do
    printf '\n%s\n' "$file"
    curl -fsS -w '\n%{http_code}\n' -H 'Content-Type: application/json' \
        --data-binary "@$fixtures/$file" http://127.0.0.1:5001/webhook |
        .venv/bin/python -c '
import json, sys
body, code = sys.stdin.read().strip().rsplit("\n", 1)
item = json.loads(body)["results"][0]
print("HTTP", code, item["status"], item["alert"]["status"],
      item["location"]["host"], item["location"]["rack"])
'
done

curl -i -H 'Content-Type: application/json' --data-binary '{' http://127.0.0.1:5001/webhook
curl -i http://127.0.0.1:5001/health
curl -fsS http://127.0.0.1:5001/metrics |
    grep '^correlator_alerts_received_total'
```

Mẫu `09` và `10` do N3-3C thu từ Alertmanager trong SCRUM-68. Lượt kiểm chứng gửi chúng trực tiếp tới receiver bằng `curl`. Kết quả VM1 ghi nhận chế độ Flask foreground tại loopback. [Nguồn fixture](../../docs/contributions/n3-3c-alertmanager-webhook-payload-analysis.md)

## 5. Kết quả kiểm chứng ngày 15–16/12/2026

| Ca kiểm tra | Kết quả quan sát |
| --- | --- |
| Pytest ban đầu trên Windows, Python 3.14.2 (ảnh 01) | **98 passed**. |
| Pytest ban đầu trên VM1, Python 3.14.4 (ảnh 05) | **98 passed**. |
| Pytest bổ sung trên Windows, Python 3.14.2 | **99 passed in 1.20s**, sau khi thêm ca `host_mismatch` ở commit `ae03fcc`. |
| Pytest sau khi xử lý góp ý PR #64 trên Windows, 16/12/2026 | **104 passed in 2.67s**. Bộ test kiểm tra chuẩn hóa `endsAt`, từ chối version sai và xác nhận tên metric mới. |
| AS-09 `firing` | HTTP 200; `located`; `firing`; `vm-web`; `rack-02`. |
| AS-09 `resolved` | HTTP 200; `located`; `resolved`; `vm-web`; `rack-02`. |
| AS-01 ngoài phạm vi qua test HTTP | Trả `skipped`, lý do `out_of_scope` và `raw` bằng object gốc. |
| JSON sai cú pháp | HTTP 400 và thông báo lỗi JSON object. |
| Health sau request lỗi | HTTP 200, `status: healthy`. |
| Địa chỉ lắng nghe trên VM1 | `127.0.0.1:5001`. |
| Metric VM1 sau một request mỗi trạng thái | `correlator_alerts_received_total{status="firing"} 1.0` và `correlator_alerts_received_total{status="resolved"} 1.0`. |

Các test trọng tâm gồm luồng HTTP định vị AS-09 qua topology thật, luồng AS-01 giữ nguyên `raw`, đếm cả hai trạng thái và ca JSON lỗi. Bộ test topology của N3-3B chạy cùng bộ test receiver.

### 5.1. Kiểm thử bổ sung `host_mismatch`

Theo góp ý review PR #60, bổ sung test HTTP
`test_webhook_preserves_raw_alert_on_host_mismatch` cho alert AS-05 có
`host=vm-db`. Test dùng callback giả lập để `locate()` trả `None` và
`skip_reason()` trả `host_mismatch`.

Receiver trả HTTP 200 với kết quả `skipped`, ghi nhận lý do `host_mismatch`
và giữ nguyên object `raw`. Sau khi bổ sung ca này, toàn bộ bộ test
correlator trên Windows đạt **99 passed in 1.20s**.

Phần kiểm tra host trong topology do N3-3B triển khai ở PR #65. Ca kiểm thử
trên xác nhận cách receiver xử lý kết quả mà topology trả về.

## 6. Minh chứng

| Mã ảnh | Môi trường | Nội dung và liên kết |
| --- | --- | --- |
| 01 | Windows | [Pytest toàn bộ correlator](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/01-local-pytest.png) |
| 02 | Windows | [Webhook firing và resolved](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/02-local-webhook-firing-resolved.png) |
| 03 | Windows | [JSON lỗi và health sau lỗi](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/03-local-invalid-json-and-health.png) |
| 04 | Windows | [Metrics theo trạng thái](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/04-local-metrics-by-status.png) |
| 05 | VM1 | [Pytest toàn bộ correlator](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/05-vm1-pytest.png) |
| 06 | VM1 | [Bind localhost và health](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/06-vm1-bind-health.png) |
| 07 | VM1 | [Webhook firing và resolved](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/07-vm1-webhook-firing-resolved.png) |
| 08 | VM1 | [Metrics theo trạng thái](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/08-vm1-metrics-by-status.png) |
| 09 | VM1 | [JSON lỗi và health sau lỗi](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/09-vm1-invalid-json-and-health.png) |
| 10 | Windows | [Test sau review PR #64: `endsAt`, version và metrics — 7 ca chọn lọc đạt ngày 16/12/2026](../../monitoring/evidence/2026-12-15/scrum-91-webhook-receiver/10-local-pr64-review-tests.png) |

## 7. Phạm vi xác nhận khi review

- [x] Receiver dùng topology của N3-3B và schema 13 trường đã thống nhất.
- [x] Đã xác nhận xử lý hai mẫu webhook v4 thật, phản hồi health và định dạng metrics.
- [x] Đã kiểm chứng chạy foreground trên VM1 và lưu minh chứng.
- [ ] Người review xác nhận hợp đồng dữ liệu, kiểm thử và tài liệu trên PR SCRUM-91.

Hai fixture Alertmanager v4 của N3-3C đã được xử lý thành công. Endpoint `/webhook` trả HTTP 400 khi JSON sai cú pháp, thiếu `version` hoặc `version` khác chuỗi `"4"`. Các ca thiếu version, chuỗi `"3"` và số `4` đã được kiểm tra bằng test HTTP.
