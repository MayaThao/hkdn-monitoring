# SCRUM-92 — Khử trùng, tương quan cảnh báo và quản lý vòng đời sự cố

| Thông tin | Giá trị |
| --- | --- |
| Hạng mục | [SCRUM-92](https://hkdn-monitoring.atlassian.net/browse/SCRUM-92), Task 2 của N3-3A, tuần 7 |
| Người thực hiện | Thanh Tuyền |
| Ngày kiểm chứng | 16/12/2026 |
| Phiên bản đã kiểm chứng | `e265922` là mốc của bộ ảnh và log Windows. `81e0008` là bản sửa sau review trên nhánh `verify/scrum-92-startup`. |
| Kết quả | Bản gốc: 208 test pass và smoke HTTP Windows thoát với mã 0. Bản sửa: **213 test pass trong 2,48 giây trên Windows**. |
| Phụ thuộc | Receiver Flask và webhook Alertmanager v4 từ [PR #64 / SCRUM-91](https://github.com/MayaThao/hkdn-monitoring/pull/64) tại `d39563e`. Topology và bộ giải nguyên nhân R1–R5 từ [PR #65 / SCRUM-95](https://github.com/MayaThao/hkdn-monitoring/pull/65) tại `88ab8d2`. |
| Đặc tả | [RD-3, mục 4.4–4.8](https://github.com/MayaThao/hkdn-monitoring/blob/5991e66/docs/design/rd2-rd3-specification.md) |

## 1. Mục tiêu và đầu ra

SCRUM-92 nhận các alert đã được webhook chuẩn hóa và định vị bằng topology, khử trùng các lần Alertmanager gửi lặp, gom alert liên quan thành incident và gọi R1–R5 khi cửa sổ gom đóng. Khi alert cuối cùng hồi phục, workflow đóng incident, phát thông báo khôi phục theo trạng thái gửi của thông báo sự cố và ghi một dòng JSONL cho incident.

Các đầu ra kiểm chứng được gồm trạng thái incident trong bộ nhớ, thông báo qua console, metric Prometheus tại `GET /metrics` và nhật ký JSONL. Định tuyến Alertmanager C3, gửi Telegram thật và nghiệm thu trên hạ tầng nằm ở các hạng mục phối hợp tiếp theo.

## 2. Quá trình thực hiện

| Giai đoạn | Thực hiện | File chính |
| --- | --- | --- |
| 1. Xây dựng trạng thái alert | Dùng `(fingerprint, startsAt)` làm khóa của một lần phát sinh. Bỏ qua firing hoặc resolved lặp, và tránh tạo incident cho resolved chưa từng có firing. | `alert_state.py`, `incident.py` |
| 2. Gom nhóm và quản lý vòng đời | Mở incident từ firing đầu tiên, đặt deadline 60 giây, gắn alert liên quan và theo dõi trạng thái từng alert đến khi tất cả resolved. | `incident_manager.py`, `incident_matching.py`, `correlation_service.py` |
| 3. Nối bộ giải nguyên nhân | Ghép receiver SCRUM-91 với topology và resolver SCRUM-95 trong worktree kiểm chứng. Chỉ chuyển kết quả `located` vào runtime. Giữ xử lý `skipped` cho trường hợp nhãn không khớp topology. | `routes/webhook.py`, `correlation_setup.py`, `correlation_runtime.py` |
| 4. Thông báo, log và metrics | Tạo nội dung sự cố và khôi phục, đếm kết quả gửi, xuất số incident mở và ghi JSONL khi đóng incident. Bổ sung quy tắc nhận diện firing được gửi lại sau khởi động. | `correlation_workflow.py`, `incident_messages.py`, `incident_notifier.py`, `incident_metrics.py`, `incident_log.py`, `incident_replay.py` |
| 5. Nối đường khởi động chính thức | Khởi tạo runtime trong `create_app()` khi dùng topology mặc định. Khi chạy module `monitoring.correlator.app`, poller kiểm tra deadline mỗi giây, kể cả khi webhook không có request mới. | `app.py`, `config.py`, `correlation_poller.py` |
| 6. Kiểm chứng và bàn giao | Áp dụng phần startup vào worktree có đủ hai phụ thuộc, chạy 208 test, lưu commit `e265922` rồi lặp lại trên worktree sạch. Khởi động tiến trình Flask thật để kiểm thử CR1 qua HTTP và đối chiếu metrics, console, JSONL. | `tests/test_correlation_app_startup.py`, `tests/test_scrum92_real_integration.py`, bộ test trong `monitoring/correlator/tests/` |

Commit triển khai `e265922` gồm 34 file thuộc Correlator. Trong lần kiểm thử HTTP đầu trên Windows, bước đọc service log gặp lỗi mã hóa tiếng Việt. Bản script kiểm chứng đã được sửa để tiến trình con ghi UTF-8. Lượt chạy lại đạt mã thoát 0 trên cùng commit Correlator.

## 3. Luồng xử lý và các quyết định

```mermaid
flowchart TD
    A["Webhook v4"] --> B["Chuẩn hóa và tra topology"]
    B -->|located| C["Khử trùng và gắn incident"]
    B -->|skipped hoặc invalid| D["Trả kết quả webhook"]
    C --> E["Poller kiểm tra deadline"]
    E --> F["R1–R5 và thông báo sự cố"]
    C --> G["Resolved cuối"]
    G --> H["Đóng, ghi JSONL và phát tin khôi phục nếu đã gửi tin sự cố"]
```

- **Khử trùng.** Cùng fingerprint với `startsAt` mới là lần phát sinh riêng. Khi incident đóng, các khóa rời trạng thái active và được giữ thêm 300 giây trong bộ nhớ tiến trình để chặn firing gửi lại. `resolved` gửi lặp sau khi đóng không tạo thêm thông báo.
- **Ghép incident.** Xét tất cả incident mở khớp theo host, cặp AS-04 cùng site/rack hoặc phụ thuộc dịch vụ. Nếu các incident khớp đều còn trong cửa sổ gom, giữ ID và deadline của incident mở sớm nhất. Nếu đã có incident phát tin, các incident khớp còn trong cửa sổ được nhập vào incident đã phát tin sớm nhất theo deadline. Những incident đã phát tin riêng giữ lịch sử riêng. Hai lỗi exporter khác host chỉ chung rack không đủ điều kiện gom.
- **Deadline và khôi phục.** Poller đánh giá root cause sau cửa sổ 60 giây. Workflow ghi nhận thời điểm thông báo đã gửi thành công. Khi toàn bộ alert resolved, thông báo khôi phục được gửi nếu incident đã có thông báo sự cố thành công. Incident đóng được ghi JSONL kể cả khi không có thông báo thành công.
- **Khởi động lại.** Trong 300 giây đầu sau khi khởi động, runtime coi firing có `startsAt` hợp lệ và sớm hơn thời điểm khởi động là dấu hiệu replay. Nếu incident nhận alert replay trước khi phát tin, nội dung tin ghi rõ sự cố được dựng lại. Cửa sổ chống gửi lặp sau khi đóng được tính riêng. Đây là suy luận từ timestamp vì payload v4 không cung cấp cờ replay.
- **Quan sát.** Nhật ký mặc định là `monitoring/correlator/incidents.jsonl`. Dùng biến môi trường `CORRELATOR_INCIDENT_LOG` để chọn vị trí khác. Nhật ký ghi ID incident, thời điểm mở, rule, root cause, trạng thái các alert, thời điểm thông báo và số thông báo đã gửi thành công.

| Metric tại `/metrics` | Ý nghĩa |
| --- | --- |
| `correlator_alerts_received_total{status=...}` | Tổng alert hợp lệ mà receiver nhận theo trạng thái. Counter đầu vào có thể tăng khi Alertmanager gửi lặp. |
| `correlator_incidents_total{rule=...}` | Số incident đã được phân loại theo quy tắc. |
| `correlator_open_incidents` | Số incident đang mở. |
| `correlator_notifications_sent_total` | Số lần bộ gửi báo thành công. Trong lượt kiểm chứng là console. |
| `correlator_notification_failures_total` | Số lần bộ gửi báo thất bại hoặc ném lỗi. |

## 4. Kết quả kiểm chứng trước và sau review

| Kiểm tra | Kết quả quan sát |
| --- | --- |
| Toàn bộ suite trên worktree tích hợp sau khi áp dụng startup | 208 test pass trong 2,91 giây. |
| Toàn bộ suite trên worktree sạch tạo từ commit `e265922` | 208 test pass trong 3,16 giây. Lượt chụp minh chứng chạy lại đạt 208 test pass trong 2,29 giây. |
| Khởi động Flask thật | `GET /health` trả HTTP 200. |
| Khử trùng và kiểm tra nhãn | Hai POST firing trùng khóa chỉ mở một incident. Alert dịch vụ gắn sai host được trả `skipped`. |
| CR1 qua HTTP, poller tự chạy | Alert AS-04 trên `vm-db` cho R2 và thông báo console đầu tiên sau 60,6 giây, trong thời gian chờ không gửi webhook mới. |
| Late alert và đóng incident | Alert AS-09 liên quan nhập cùng incident. Sau khi chỉ resolve alert đầu, incident còn mở. Sau khi resolve alert cuối và gửi lại resolved, số incident mở bằng 0. |
| Console và log | 2 thông báo console, 0 lỗi gửi và đúng 1 bản ghi JSONL với `rule=R2`, `root_cause=vm-db`, hai alert `resolved`. |
| Kết quả tiến trình kiểm thử HTTP | `Smoke exit code: 0`. Dữ liệu triệu chứng là payload tổng hợp cấp qua HTTP trên localhost. |
| Sau bản sửa `81e0008`, toàn bộ suite trên Windows | 213 test pass trong 2,48 giây, gồm 5 ca hồi quy bổ sung. |
| Bản sửa `81e0008`, smoke CR1 trong môi trường kiểm chứng Linux | R2 sau 61,3 giây. Sau resolved cuối có 0 incident mở, 2 thông báo console, 1 dòng JSONL và mã thoát 0. |

Kiểm thử đơn vị và tích hợp còn bao phủ khóa mới với cùng fingerprint, thứ tự ghép theo topology, R1–R5, nhận diện replay và kết quả gửi thành công/thất bại. Smoke test Windows đo riêng luồng CR1 qua Flask, metrics và log.

### Chạy lại từ worktree đã có đủ phụ thuộc

Mở PowerShell trong worktree sạch tạo từ commit triển khai và kích hoạt môi trường Python của repo.

```powershell
git log -1 --oneline
python -m pytest monitoring/correlator/tests -q -p no:cacheprovider
```

Script `verify_correlator_http_windows.py` trong gói bàn giao tự khởi động Correlator trên một cổng localhost, gửi payload v4 và dùng log JSONL tạm. Thay đường dẫn sau nếu bạn đã lưu script ở nơi khác.

```powershell
$smoke = 'D:\Application\SCRUM-92-handoff\verify_correlator_http_windows.py'
& python -X utf8 "$smoke" | Tee-Object -FilePath "$env:TEMP\SCRUM-92-http-windows.txt"
"Smoke exit code: $LASTEXITCODE"
```

## 5. Danh mục minh chứng

Sáu ảnh và [log HTTP Windows](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/SCRUM-92-http-windows.txt) ghi lại mốc `e265922` ngày 16/12/2026. Kết quả 213 test Windows của bản sửa `81e0008` được ghi riêng ở mục 4.

| Minh chứng | Nội dung đã kiểm tra | Cách tái hiện |
| --- | --- | --- |
| [01-clean-commit-and-full-suite.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/01-clean-commit-and-full-suite.png) | Commit `e265922`, lệnh pytest và dòng `208 passed`. | Chạy nhóm A. |
| [02-dedup-and-incident-lifecycle.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/02-dedup-and-incident-lifecycle.png) | 20 test pass, gồm firing lặp, khóa mới, ghép theo host/rack/phụ thuộc, deadline 60 giây, alert đến muộn và resolved cuối. | Chạy nhóm B. |
| [03-root-cause-cr1-cr4.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/03-root-cause-cr1-cr4.png) | 22 test pass cho R1–R5 và CR1–CR4. Bộ lọc bỏ qua 13 test ngoài nhóm này. | Chạy nhóm C. |
| [04-http-webhook-and-poller.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/04-http-webhook-and-poller.png) | `GET /health` 200, duplicate firing, host sai bị bỏ qua, R2 và thông báo đầu sau khoảng 60 giây. | Mở phần đầu log nhóm D. |
| [05-recovery-and-incident-json.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/05-recovery-and-incident-json.png) | `0 open, 2 console notifications, 1 JSONL record`. JSON hiển thị `R2`, `vm-db`, hai alert resolved. | Chạy nhóm E. |
| [06-replay-notifier-and-metrics.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/06-replay-notifier-and-metrics.png) | 16 test pass cho replay sau khởi động, kết quả thông báo và metric Prometheus. | Chạy nhóm F. |


### Nhóm A — commit và suite đầy đủ

Chạy các nhóm lệnh A–F từ thư mục gốc của worktree sạch, trong terminal đã kích hoạt `.venv`.

```powershell
$python = (Get-Command python).Source
git log -1 --oneline
& $python -m pytest monitoring/correlator/tests -q -p no:cacheprovider
```

### Nhóm B — dedup, ghép và vòng đời

```powershell
& $python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_alert_state.py `
    monitoring/correlator/tests/test_incident_matching.py `
    monitoring/correlator/tests/test_incident_manager.py
```

### Nhóm C — CR1–CR4 và thứ tự quy tắc

```powershell
& $python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_rules.py -k 'cr_scenarios or cr1 or cr2 or cr3 or cr4 or r1 or r2 or r3 or r4 or r5'
```

### Nhóm D — HTTP và poller

```powershell
Get-Content 'D:\Application\SCRUM-92-handoff\SCRUM-92-http-windows.txt' -TotalCount 4
```

### Nhóm E — JSON sau recovery

```powershell
$proofLog = 'D:\Application\SCRUM-92-handoff\SCRUM-92-http-windows.txt'
Get-Content $proofLog | Where-Object { $_ -match 'Late alert joined' }
$jsonLine = Get-Content $proofLog | Where-Object { $_ -match '^\{' } | Select-Object -Last 1
$jsonLine | ConvertFrom-Json | ConvertTo-Json -Depth 8
```

### Nhóm F — replay, thông báo và metrics

```powershell
& $python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_incident_replay.py `
    monitoring/correlator/tests/test_correlation_runtime.py `
    monitoring/correlator/tests/test_incident_notifier.py `
    monitoring/correlator/tests/test_incident_metrics.py
```

## 6. Đối chiếu PR liên quan trước khi bàn giao

| Phần việc | Kết quả đối chiếu |
| --- | --- |
| Nguyệt · topology và resolver | [PR #60](https://github.com/MayaThao/hkdn-monitoring/pull/60) đã merge. [PR #65](https://github.com/MayaThao/hkdn-monitoring/pull/65) còn mở tại `88ab8d2`, đúng phiên bản dùng trong worktree kiểm thử Windows. Kết quả kiểm thử bao phủ `host_mismatch`, R1–R5 và kịch bản CR1–CR4. [PR #66](https://github.com/MayaThao/hkdn-monitoring/pull/66) là dashboard Grafana và minh chứng bộ lọc. |
| Đức · nguồn alert và rule | [PR #44](https://github.com/MayaThao/hkdn-monitoring/pull/44) đã merge, cung cấp payload Alertmanager v4 firing/resolved dùng trong test tích hợp của 3B. [PR #61](https://github.com/MayaThao/hkdn-monitoring/pull/61) đã merge, định nghĩa cả `MySQLUnavailable` và `MySQLExporterCannotConnect` cùng nhãn `scenario=AS-07`. [PR #63](https://github.com/MayaThao/hkdn-monitoring/pull/63) bổ sung minh chứng. |
| My · đặc tả đề xuất | [PR #62](https://github.com/MayaThao/hkdn-monitoring/pull/62) còn mở. Bản đề xuất giữ `W_CORR=60s`, dùng khóa `(fingerprint, startsAt)` và yêu cầu loại `MySQLExporterCannotConnect` khỏi route C3. Nếu alert này vẫn đến webhook, đề xuất giữ payload nguyên dạng và bỏ qua tương quan R3. |

**Điểm còn mở với AS-07.** Trong lần đối chiếu trên bản dựng dùng đúng hai commit phụ thuộc, POST trực tiếp hai payload AS-07 riêng biệt, cùng host `vm-db`, đều trả HTTP 200 với trạng thái `located`. Gọi resolver cho từng alert đã chuẩn hóa đều cho R3 với nguyên nhân `db`, kể cả khi alert là `MySQLExporterCannotConnect` mức warning. Kết quả này chưa đáp ứng hành vi phòng vệ đề xuất của PR #62 nếu route cấu hình sai. Cần chốt phần lọc ở route C3 với Đức và phần xử lý khi payload lọt vào Correlator với Nguyệt/My trước khi nghiệm thu C3. Minh chứng CR1 và 208 test Windows ở trên tương ứng với phạm vi kiểm thử đã ghi.

## 7. Kết quả xử lý sau review PR #69

- **Ghép Web và Database.** Ba POST `AS-09 vm-web → MySQLUnavailable vm-db → AS-05 vm-web` trong cửa sổ 60 giây tạo một incident và một tin R3, phạm vi ảnh hưởng gồm Web. Incident hợp nhất giữ ID và deadline sớm nhất. Test thứ hai kiểm tra trường hợp incident Database đã gửi tin: alert liên quan và incident exporter còn trong cửa sổ được nhập vào đó, giữ tổng số tin sự cố là một.
- **Tin khôi phục và firing gửi lại.** Hành vi đề xuất để My review là chỉ phát tin khôi phục khi tin sự cố đã gửi thành công. Ca kết thúc trước 60 giây và ca gửi tin đầu thất bại đều đóng incident và ghi JSONL. Khóa đã đóng chặn firing gửi lại trong 300 giây của cùng tiến trình, trong khi một `startsAt` mới vẫn được nhận. Cửa sổ này độc lập với cửa sổ nhận diện replay sau khởi động.
- **AS-07 warning.** Chờ Nguyệt thêm `excluded_alert` trong `topology.skip_reason()` ở PR #65. Sau khi cập nhật nền, kiểm tra cả webhook và resolver với warning `MySQLExporterCannotConnect`: webhook trả `skipped` kèm payload gốc, resolver không khớp R3, không mở incident. `MySQLUnavailable` vẫn áp dụng R3. Route C3 và Telegram thuộc phạm vi tuần 10.

Chạy riêng 5 ca hồi quy của bản sửa từ gốc repo:

```powershell
python -m pytest monitoring/correlator/tests -q -p no:cacheprovider -k "web_alert_joins_database_and_exporter_incidents or closed_firing_is_ignored_until_retry_window_expires or recovery_requires_a_successfully_sent_initial_message"
```

### Kiểm chứng sau khi cập nhật RD-3 v0.4

- Windows: **217 test pass trong 3,81 giây**, gồm CR-6, CR-7 và các ca retry.
- CR-6: Sau khi Web đã phát R4, lỗi Database mở incident riêng và phát R3.
- CR-7: Alert resolved sau 30 giây. Đến deadline 60 giây, Correlator phát đúng một tin gộp, ghi thời gian gián đoạn 30 giây.
- Sau lần gửi lỗi đầu tiên, poller thử lại 3 lần với khoảng chờ 5, 15 và 45 giây tính từ lần lỗi trước. Nếu incident đóng khi tin sự cố chưa gửi thành công, workflow hủy lượt retry của tin cũ và chuyển sang tin gộp.
- Smoke CR-1 qua Flask trên Windows: HTTP 200, R2 cho `vm-db` sau 60,5 giây mà không cần webhook mới. Sau resolved cuối: 0 incident mở, 2 thông báo console và 1 dòng JSONL. Mã thoát 0. [Log smoke Windows v0.4](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/SCRUM-92-http-windows-v04.txt)
- AS-07 warning: Chờ bản `excluded_alert` từ PR #65 để kiểm chứng webhook và resolver trên cùng phiên bản tích hợp.

## 8. Bàn giao trước khi push

- Kiểm tra sáu liên kết ảnh và liên kết log trỏ đúng các file trong cùng commit tài liệu.
- Kiểm tra các file sẽ stage gồm tài liệu và thư mục minh chứng của SCRUM-92. Dùng `git diff --cached --check` và `git diff --cached --stat` để soát trước commit tài liệu.
- Giữ commit `e265922` là mốc kiểm chứng phần triển khai. Commit tài liệu và hình ảnh có thể đứng ngay sau commit này trên nhánh riêng. Người thực hiện tự push nhánh. Nhóm trưởng phụ trách merge vào `main`.
