# SCRUM-92 — Khử trùng cảnh báo và quản lý vòng đời sự cố

| Thông tin | Giá trị |
| --- | --- |
| Hạng mục | [SCRUM-92](https://hkdn-monitoring.atlassian.net/browse/SCRUM-92), N3-3A, tuần 7 |
| Người thực hiện | Thanh Tuyền |
| Pull request | [PR #69](https://github.com/MayaThao/hkdn-monitoring/pull/69), nhánh `verify/scrum-92-startup` |
| Đặc tả đối chiếu | [RD-3 v0.4, mục 4.4–4.11](https://github.com/MayaThao/hkdn-monitoring/blob/a98d1579445e5835f46a15e33b47a8ef9f6be0c0/docs/design/rd2-rd3-specification.md) |
| Kiểm chứng mới nhất | 17/12/2026, **229 test pass trong 3,05 giây** trên Windows sau khi áp dụng bản sửa review PR #69. Xem ảnh 11 ở mục 4. |

## 1. Mục tiêu và phạm vi

Correlator tiếp nhận Alertmanager webhook v4, chuẩn hóa cảnh báo, tra topology, khử trùng theo lần phát sinh và gom các cảnh báo liên quan thành incident. Resolver R1–R5 xác định nguyên nhân gốc. Workflow quyết định lúc gửi tin sự cố, tin khôi phục hoặc tin gộp, đồng thời ghi JSONL và xuất metrics qua HTTP.

Phần tuần 7 được kiểm chứng bằng test tự động và smoke test qua Flask trên Windows với bộ gửi console. Cấu hình Alertmanager C3 thuộc N3-3C tuần 10. Việc cảnh báo AS-07 warning đến Telegram trong trường hợp lọt vào Correlator cần được xác nhận riêng khi tích hợp đường gửi.

## 2. Quá trình triển khai

| Mốc | Thay đổi và kết quả |
| --- | --- |
| `e265922` | Nối webhook receiver, topology và resolver vào Flask app mặc định. Bổ sung vòng đời incident, poller, metrics và JSONL. Bản gốc đạt **208 test** trên worktree sạch. Smoke Windows CR-1 kết thúc với mã thoát 0. |
| `81e0008` | Sau review, gom nhiều incident có quan hệ và bổ sung cơ chế chặn firing cũ. Bản này đạt **213 test** trên Windows trong **2,48 giây**. |
| `eb6efd4` | Áp dụng RD-3 v0.4: ghép cùng rack trong cửa sổ, xét nguyên nhân đã báo khi ghép muộn, thêm CR-6/CR-7, retry 5/15/45 giây và giữ khóa đã đóng 600 giây. Bản này đạt **217 test** trên Windows trong lượt xác nhận **3,81 giây**. |
| Worktree tại `c549dc7` | Nhập commit `fc46e6e` từ PR #65. Nối `excluded_reason()` vào webhook và bổ sung test AS-07. Lượt chụp ảnh 07 đạt **223 test trong 2,31 giây** với hai file AS-07 đang sửa. |
| Sửa PR #69 | Giữ incident HostDown riêng khi alert Web đến muộn và khớp với incident Database đã báo. Chỉ xét AS-07 như lỗi Database khi `alertname=MySQLUnavailable`. Sau khi áp patch, toàn bộ suite Correlator đạt **229 test pass trong 3,05 giây** trên Windows. |

## 3. Luồng xử lý

```mermaid
flowchart TD
    A["Nhận webhook v4"] --> B["Chuẩn hóa và phân loại"]
    B -->|"excluded hoặc thiếu topology"| C["Trả kết quả skipped"]
    B -->|"located"| D["Khử trùng và ghép incident"]
    D --> E["Đánh giá nguyên nhân tại deadline"]
    E --> F["Gửi tin hoặc đặt lịch retry"]
    D -->|"resolved cuối"| G["Đóng incident"]
    G --> H["Gửi tin khôi phục hoặc tin gộp"]
    H --> I["Ghi JSONL"]
```

| Hành vi | Cách làm trong SCRUM-92 |
| --- | --- |
| Nhận và lọc | `process_webhook()` kiểm tra payload v4, chuẩn hóa từng alert, gọi `rules.excluded_reason()` rồi tra topology. Alert bị loại được trả `skipped` kèm lý do và `raw`. Runtime chỉ nhận kết quả `located`. |
| AS-07 | `MySQLUnavailable` vẫn đi vào luồng tương quan và cho R3 khi đủ điều kiện. `MySQLExporterCannotConnect` là lỗi kết nối exporter khi TCP 3306 vẫn thông, nên webhook trả `excluded_alert` và không mở incident. Resolver cũng dùng cùng bộ lọc. |
| Khóa lần phát sinh | Khóa là `(fingerprint, startsAt)`. Firing lặp bị chặn khi incident đang mở. Khi incident đóng, khóa rời trạng thái active nhưng còn được giữ **600 giây** trong bộ nhớ để chặn firing gửi lại. Cùng fingerprint với `startsAt` mới vẫn được nhận. |
| Ghép trong cửa sổ | Cửa sổ **60 giây** bắt đầu khi nhận firing đầu tiên. Xét tất cả incident khớp theo cùng host, cùng site/rack hoặc quan hệ phụ thuộc dịch vụ. Nếu ghép nhiều incident còn trong cửa sổ, giữ ID và deadline sớm nhất. |
| Ghép sau khi đã báo | Dựa trên nguyên nhân gốc và phạm vi ảnh hưởng đã báo. Alert được giải thích bởi nguyên nhân cũ có thể nhập vào incident đang mở. Lỗi độc lập mở incident mới. CR-6 xác nhận R4 đã báo cho Web và lỗi Database đến sau tạo incident R3 riêng. |
| Khôi phục | Đóng incident khi toàn bộ alert đã resolved. Nếu đã gửi được tin sự cố, phát tin khôi phục thường. Nếu sự cố tự khôi phục trước deadline, đợi đến deadline để gửi đúng một tin gộp, giữ thời điểm resolved thật để tính thời gian gián đoạn. |
| Gửi thất bại | Sau lần lỗi đầu, thử lại tối đa **3 lần**, cách lần lỗi trước **5, 15 và 45 giây**. Mỗi lần lỗi tăng counter thất bại. Nếu incident đóng khi tin sự cố còn chưa gửi được, hủy lịch tin cũ và dùng tin gộp có nguyên nhân, ảnh hưởng và thời gian gián đoạn. |
| Replay sau restart | Trong **300 giây đầu sau khi khởi động**, firing có `startsAt` trước lúc khởi động được nhận diện là dấu hiệu replay. Đây là cơ chế riêng với thời gian giữ khóa **600 giây sau khi đóng**. Danh sách khóa đã đóng nằm trong bộ nhớ tiến trình. |
| AS-07 | Webhook và resolver dùng chung `rules.excluded_reason()`. Chỉ AS-07 có `alertname=MySQLUnavailable` được xét như lỗi Database và có thể ra R3 nếu đủ điều kiện. Warning `MySQLExporterCannotConnect`, tên khác hoặc thiếu tên đều được loại khỏi tương quan. Webhook trả `skipped` với `excluded_alert` và giữ payload gốc. |
| Ghép trong cửa sổ | Cửa sổ **60 giây** bắt đầu khi nhận firing đầu tiên. Xét các incident liên quan theo host, site/rack hoặc phụ thuộc dịch vụ. Khi các incident khớp đều đang chờ đánh giá trong cửa sổ, gộp chúng và giữ ID, deadline sớm nhất. |
| Ghép sau khi đã báo | Gắn alert mới vào incident đã báo nếu nguyên nhân gốc và phạm vi ảnh hưởng giải thích được alert đó. Nếu alert cũng khớp incident khác đang chờ, incident đang chờ vẫn giữ deadline riêng. Ca hồi quy xác nhận Web đến sau tin R3 vẫn nhập vào incident Database, còn HostDown tiếp tục được đánh giá và phát R2. |

### File và điểm kiểm tra

| File trong `monitoring/correlator/` | Vai trò |
| --- | --- |
| `routes/webhook.py`, `rules.py` | Webhook chuẩn hóa và phân loại alert. Webhook và resolver dùng chung điều kiện loại AS-07 trước khi alert đi vào tương quan. |
| `incident_matching.py`, `incident_manager.py` | Tìm incident liên quan, gom trong cửa sổ và quyết định ghép muộn. |
| `correlation_service.py`, `alert_state.py` | Khử trùng, giữ khóa đã đóng, cập nhật số incident và gọi resolver. |
| `correlation_workflow.py`, `incident_messages.py`, `incident_notifier.py` | Lập lịch gửi, chọn mẫu tin, retry và đếm kết quả từng lần gửi. |
| `correlation_runtime.py`, `app.py` | Nối workflow vào Flask app, nhận alert và chạy poller dù không có POST mới. |
| `incident_log.py`, `incident_metrics.py` | Xuất JSONL và số liệu Prometheus. |

### Metrics và JSONL

| Metric tại `GET /metrics` | Ý nghĩa |
| --- | --- |
| `correlator_alerts_received_total{status=...}` | Số alert hợp lệ receiver nhận theo trạng thái. POST firing lặp có thể tăng counter đầu vào trong khi số incident giữ nguyên. |
| `correlator_incidents_total{rule=...}` | Số incident được phân loại theo rule, gồm ca tự khôi phục được phân loại ở deadline. |
| `correlator_open_incidents` | Số incident đang mở. CR-7 đưa gauge về 0 ngay khi resolved, dù tin gộp còn chờ deadline. |
| `correlator_notifications_sent_total` | Số lần bộ gửi xác nhận thành công. Minh chứng tuần 7 dùng console hoặc bộ gửi giả trong test. |
| `correlator_notification_failures_total` | Số lần gửi thất bại hoặc ném lỗi, tính theo từng lần thử. |

Một incident đóng được ghi một dòng JSONL gồm ID, thời điểm mở, rule, nguyên nhân gốc, alert đã resolved, thời điểm thông báo và số lần gửi thành công. Bản ghi được hoàn tất sau khi nhánh gửi khôi phục hoặc tin gộp thành công hoặc đã hết lượt thử. Đường dẫn mặc định là `monitoring/correlator/incidents.jsonl`, có thể đổi bằng `CORRELATOR_INCIDENT_LOG`.

## 4. Kết quả và minh chứng

### Mốc gốc và smoke HTTP

| Minh chứng | Nội dung |
| --- | --- |
| [01-clean-commit-and-full-suite.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/01-clean-commit-and-full-suite.png) | Worktree sạch tại `e265922`, **208 test pass**. |
| [02-dedup-and-incident-lifecycle.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/02-dedup-and-incident-lifecycle.png) | 20 test về khóa alert, ghép incident, deadline và resolved. |
| [03-root-cause-cr1-cr4.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/03-root-cause-cr1-cr4.png) | 22 test được lọc theo R1–R5 và CR1–CR4. |
| [04-http-webhook-and-poller.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/04-http-webhook-and-poller.png) | Health HTTP 200, firing trùng chỉ mở một incident, poller tự xác định R2 trên bản gốc. |
| [05-recovery-and-incident-json.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/05-recovery-and-incident-json.png) | JSONL chứa R2, `vm-db`, hai alert resolved và hai thông báo console. |
| [06-replay-notifier-and-metrics.png](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/06-replay-notifier-and-metrics.png) | 16 test replay, notifier và metrics trên bản gốc. |
| [SCRUM-92-http-windows.txt](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/SCRUM-92-http-windows.txt) | Smoke CR-1 bản gốc, R2 sau **60,6 giây**, mã thoát 0. |
| [SCRUM-92-http-windows-v04.txt](../../monitoring/evidence/2026-12-16/scrum-92-incident-correlation/SCRUM-92-http-windows-v04.txt) | Smoke CR-1 trên bản v0.4 trước phần nối AS-07. HTTP 200, R2 sau **60,5 giây** mà không cần webhook mới. Sau resolved cuối có **0 incident mở, 2 tin console, 1 dòng JSONL**, mã thoát 0. |

### Minh chứng sau tích hợp PR #65

| Minh chứng | Nội dung |
| --- | --- |
| [07-full-suite-after-pr65.png](../../monitoring/evidence/2026-12-17/scrum-92-incident-correlation/07-full-suite-after-pr65.png) | Worktree tại `c549dc7` với webhook và test tích hợp AS-07 đã chỉnh sửa. **223 test pass trong 2,31 giây**. |
| [08-cr6-cr7-incident-lifecycle.png](../../monitoring/evidence/2026-12-17/scrum-92-incident-correlation/08-cr6-cr7-incident-lifecycle.png) | **2 test pass trong 0,59 giây**. CR-6 giữ hai incident độc lập và cho R4 rồi R3. CR-7 resolved sau 30 giây, gửi đúng một tin gộp lúc hết cửa sổ 60 giây và ghi gián đoạn 30 giây. |
| [09-retry-and-closed-alert-dedup.png](../../monitoring/evidence/2026-12-17/scrum-92-incident-correlation/09-retry-and-closed-alert-dedup.png) | **5 test pass trong 0,85 giây**. Kiểm tra các mốc retry, dừng khi hết lượt, hủy tin cũ khi incident đóng, ghi JSONL một lần và hết hạn khóa sau 600 giây. |
| [10-as07-webhook-and-resolver.png](../../monitoring/evidence/2026-12-17/scrum-92-incident-correlation/10-as07-webhook-and-resolver.png) | **4 test pass trong 1,11 giây**. Warning giữ payload gốc, không mở incident và không ra R3. Critical vẫn ra R3. |
| [11-full-suite-after-pr69-fix.png](../../monitoring/evidence/2026-12-17/scrum-92-incident-correlation/11-full-suite-after-pr69-fix.png) | Chạy toàn bộ suite Correlator trên Windows sau khi áp bản sửa PR #69. Kết quả **229 test pass trong 3,05 giây**. |

## 5. Chạy lại kiểm thử

Chạy từ gốc repo sau khi kích hoạt môi trường Python và cài dependency của Correlator:

```powershell
python -m pip install -r monitoring/correlator/requirements-dev.txt
git --no-pager log -1 --oneline
git status --short -- monitoring/correlator
python -m pytest monitoring/correlator/tests -q -p no:cacheprovider
```

Chạy lại các nhóm minh chứng 08–10:

```powershell
python -m pytest monitoring/correlator/tests/test_scrum92_real_integration.py -v -p no:cacheprovider -k "cr6 or cr7"

python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_correlation_workflow.py `
    monitoring/correlator/tests/test_correlation_service.py `
    -k "incident_send_retries_with_backoff or recovery_replaces_unsent_incident_notification or failed_notification_is_counted_when_incident_closes or closed_firing_is_ignored_until_retry_window_expires"

python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_scrum92_real_integration.py `
    monitoring/correlator/tests/test_rules.py `
    -k "as07_exporter_warning_is_skipped_before_opening_incident or excluded_reason_shared_function or only_exporter_warning_gives_no_rule or exporter_warning_with_mysql_unavailable_uses_only_critical"
```
Chạy riêng các ca hồi quy sau review PR #69
```powershell
python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_scrum92_real_integration.py `
    monitoring/correlator/tests/test_rules.py `
    -k "late_web_alert_does_not_absorb_pending_host_down or as07_without_mysql_unavailable_name_is_passed_through or as07_exporter_warning_is_skipped_before_opening_incident"
```

Kiểm tra log đã lưu từ gốc repo:

```powershell
$log = 'monitoring/evidence/2026-12-16/scrum-92-incident-correlation/SCRUM-92-http-windows-v04.txt'
Get-Content $log
Get-Content $log |
    Where-Object { $_ -match '^\{' } |
    Select-Object -Last 1 |
    ConvertFrom-Json |
    ConvertTo-Json -Depth 8
```

Script smoke `verify_correlator_http_windows.py` được bàn giao riêng. Nếu có script, chạy `python -X utf8 <đường-dẫn-script>` từ gốc repo để khởi động Flask trên cổng localhost và lặp lại ca CR-1.

## 6. Đối chiếu với các phần của nhóm

| Phần việc | Kết quả đối chiếu |
| --- | --- |
| Nguyệt · topology và resolver | Topology từ [PR #60](https://github.com/MayaThao/hkdn-monitoring/pull/60), resolver từ [PR #65](https://github.com/MayaThao/hkdn-monitoring/pull/65). Sau review #69, điều kiện dùng chung ở webhook và resolver yêu cầu đúng `MySQLUnavailable` để xét AS-07 như lỗi Database. Các ca kiểm thử bao phủ warning, tên khác và thiếu tên. |
| My · RD-3 v0.4 | [PR #62](https://github.com/MayaThao/hkdn-monitoring/pull/62) là căn cứ cho CR-6, CR-7, thời gian giữ khóa và lịch retry. Ca hồi quy bổ sung kiểm tra mục 4.4 khi alert Web khớp cả incident Database đã báo và incident HostDown đang chờ. Hai incident vẫn được xử lý riêng để tin R2 được phát. |
| Đức · payload và Alert Rules | [PR #44](https://github.com/MayaThao/hkdn-monitoring/pull/44) cung cấp mẫu payload Alertmanager v4 firing/resolved. [PR #61](https://github.com/MayaThao/hkdn-monitoring/pull/61) phân biệt AS-07 critical khi TCP probe thất bại và warning khi TCP vẫn thông nhưng exporter không kết nối được. [PR #63](https://github.com/MayaThao/hkdn-monitoring/pull/63) bổ sung minh chứng rule. |


## 7. Phần cần xác nhận khi bàn giao

- Tích hợp Alertmanager C3 thuộc N3-3C tuần 10. Cần xác nhận `MySQLExporterCannotConnect` đi thẳng đến Telegram theo cấu hình route. Nếu warning vẫn lọt vào webhook, Correlator hiện trả `skipped` kèm `raw` và không mở incident. Đường chuyển tiếp từ Correlator sang Telegram trong trường hợp này vẫn cần xác nhận với My và Đức.
- Các ảnh và log trong tài liệu ghi nhận kiểm thử phát triển tuần 7. Nghiệm thu trên hạ tầng còn cần kiểm tra Telegram thật, CR-5 và các lượt đo theo AC27–AC29.
- Kiểm tra receiver [PR #64](https://github.com/MayaThao/hkdn-monitoring/pull/64) và resolver [PR #65](https://github.com/MayaThao/hkdn-monitoring/pull/65) đã vào `main` trước khi merge PR #69.
