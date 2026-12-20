# SCRUM-92 — Khử trùng cảnh báo và quản lý vòng đời sự cố

| Thông tin | Giá trị |
| --- | --- |
| Hạng mục | [SCRUM-92](https://hkdn-monitoring.atlassian.net/browse/SCRUM-92), N3-3A, tuần 7 |
| Người thực hiện | Thanh Tuyền |
| Pull request | [PR #69](https://github.com/MayaThao/hkdn-monitoring/pull/69), nhánh `verify/scrum-92-startup` |
| Đặc tả đối chiếu | [RD-3 v0.7, mục 4.4–4.11](https://github.com/MayaThao/hkdn-monitoring/blob/5cb39782f93dbf84696b7e3733e7cbee361f1513/docs/design/rd2-rd3-specification.md#L220-L358) |
| Kiểm chứng mới nhất | 19/12/2026, sau khi cập nhật RD-3 v0.7, **233 test pass trong 2,10 giây trên Windows** (ảnh 12) và **233 test pass trên Linux**. |

## 1. Mục tiêu và phạm vi

Correlator tiếp nhận Alertmanager webhook v4, chuẩn hóa cảnh báo, tra topology, khử trùng theo lần phát sinh và gom các cảnh báo liên quan thành incident. Resolver R1–R5 xác định nguyên nhân gốc. Workflow quyết định lúc gửi tin sự cố, tin khôi phục hoặc tin gộp, đồng thời ghi JSONL và xuất metrics qua HTTP.

Phạm vi bàn giao của N3-3A gồm mã quản lý incident, bộ kiểm thử, nhật ký và metrics. Correlator tích hợp receiver SCRUM-91 từ PR #64 và topology, resolver của N3-3B từ PR #60 và #65. Hai rule AS-07 của PR #61 được phân loại riêng ngay ở webhook.

Các kết quả dưới đây là kiểm thử kỹ thuật qua ứng dụng Flask, bộ gửi console hoặc Telegram API giả lập. Việc bật route C3 và nghiệm thu trên VM1 thuộc giai đoạn tích hợp của N3-3C và Nhóm 4.

## 2. Lịch sử triển khai và chỉnh sửa

| Mốc | Thay đổi | Kiểm chứng và minh chứng |
| --- | --- | --- |
| 16/12 · `e265922`, `1fdfbee` | Nối receiver, topology và resolver vào Flask. Bổ sung vòng đời incident, poller, metrics, JSONL và tài liệu bàn giao ban đầu. | **208 test** trên worktree sạch. Smoke HTTP CR-1 được ghi ở ảnh 04–05 và log gốc. |
| 16/12 · `738af53`, `81e0008` | Rà phụ thuộc và phân loại AS-07. Điều chỉnh việc gộp incident liên quan và chặn firing cũ gửi lại. | **213 test pass trong 2,48 giây** trên Windows. |
| 17/12 · `eb6efd4` | Cập nhật theo RD-3 v0.4, gồm cửa sổ gom 60 giây, giữ khóa 600 giây, CR-6, CR-7 và retry 5/15/45 giây. | **217 test pass trong 3,81 giây** trên Windows. Smoke HTTP v0.4 ghi nhận R2 sau **60,5 giây**. |
| 17/12 · `c549dc7`, `25149f9` | Tích hợp resolver `fc46e6e` của Nguyệt. Webhook dùng chung `excluded_reason()` để chặn AS-07 warning trước khi tạo incident. | **223 test pass trong 2,31 giây** trên worktree có thay đổi AS-07. Ảnh 07–10 lưu kết quả suite và các ca chọn lọc. |
| 17/12 · `89d0daa`, `d6ca830` | Lưu log smoke v0.4 dưới dạng UTF-8. Sửa lỗi alert Web đến muộn làm nhập nhầm incident HostDown. Siết điều kiện AS-07 theo đúng tên `MySQLUnavailable`. | **229 test pass trong 3,05 giây** trên Windows, ảnh 11. |
| 19/12 · Bản cập nhật RD-3 v0.7 | Xử lý review của Đức và Nguyệt: chốt nguyên nhân độc lập với kết quả gửi tin, giữ ảnh chụp mọi alert từng firing, chỉ đếm tin thất bại sau khi hết retry và thống nhất tiêu đề thông báo theo NFR-14. Nối chuyển tiếp payload gốc cho CR-9 qua bộ gửi đã cấu hình. | **233 test pass** trên Linux và **233 test pass trong 2,10 giây** trên Windows, ảnh 12. Các ca CR-9 và CR-10 dùng bộ gửi giả lập. |

## 3. Luồng xử lý

```mermaid
flowchart TD
    A["Nhận webhook v4"] --> B["Chuẩn hóa và phân loại"]
    B -->|"excluded hoặc thiếu topology"| C["Trả skipped và chuyển tiếp payload gốc"]
    B -->|"located"| D["Khử trùng và ghép incident"]
    D --> E["Đánh giá nguyên nhân tại deadline"]
    E --> F["Gửi tin hoặc đặt lịch retry"]
    D -->|"resolved cuối"| G["Đóng incident"]
    G --> H["Gửi tin khôi phục hoặc tin gộp"]
    H --> I["Ghi JSONL"]
```

| Hành vi | Cách làm trong SCRUM-92 |
| --- | --- |
| Nhận và lọc | Webhook kiểm tra payload v4, chuẩn hóa theo 13 trường, gọi bộ lọc dùng chung rồi tra topology. Kết quả `located` đưa vào tương quan. Kết quả `skipped` giữ lý do và `raw`. Alert firing hoặc resolved bị loại được chuyển tiếp riêng qua bộ gửi thông báo. |
| AS-07 | Chỉ `MySQLUnavailable` được xét như lỗi Database. `MySQLExporterCannotConnect` cùng AS-07 với tên sai hoặc thiếu tên trả `excluded_alert` và không mở incident. CR-9 kiểm tra payload gốc chuyển đến Telegram API giả lập. |
| Khóa lần phát sinh | Firing lặp cùng `(fingerprint, startsAt)` bị bỏ qua. Khi incident đóng, giữ khóa thêm **600 giây**. Cùng fingerprint với `startsAt` mới vẫn được nhận. |
| Ghép trong cửa sổ | Cửa sổ **60 giây** bắt đầu khi nhận firing đầu tiên. Gom theo host, site/rack hoặc phụ thuộc dịch vụ. Khi gộp các incident chưa hết cửa sổ, giữ ID và deadline sớm nhất. |
| Ghép sau khi chốt nguyên nhân | Ghép alert mà nguyên nhân đã chốt giải thích được, kể cả khi tin incident đang retry hoặc đã hết lượt. Incident độc lập giữ deadline riêng. CR-10(b) xác nhận AS-07 mở sự cố R3 riêng khi tin Web R4 đang retry. |
| Dữ liệu resolver | R1–R5 xét ảnh chụp mọi alert từng firing, gồm alert đã resolved trước deadline. JSONL ghi trạng thái cuối cùng của từng alert. |
| Khôi phục | Khi alert cuối cùng resolved, phát tin khôi phục nếu tin sự cố đã gửi. Nếu đóng sớm thì đợi hết cửa sổ để phát một tin gộp. Nếu tin sự cố chưa gửi được và đang chờ retry thì hủy retry, chỉ gửi tin gộp như CR-10(a). |
| Gửi thất bại | Lần đầu và tối đa ba lần retry sau **5, 15 và 45 giây**. Mỗi lần lỗi ghi nhật ký. Counter thất bại chỉ tăng một lần sau khi cả bốn lượt đều lỗi. |
| Replay sau restart | Trong **300 giây đầu sau khởi động**, firing có `startsAt` trước thời điểm khởi động được nhận diện là dấu hiệu replay. Các tin dựng lại ghi rõ trạng thái đó. |

### File và điểm kiểm tra

| File trong `monitoring/correlator/` | Vai trò |
| --- | --- |
| `routes/webhook.py`, `rules.py` | Webhook chuẩn hóa và phân loại alert. Webhook và resolver dùng chung điều kiện loại AS-07 trước khi alert đi vào tương quan. |
| `incident_matching.py`, `incident_manager.py` | Tìm incident liên quan, gom trong cửa sổ và quyết định ghép muộn. |
| `correlation_service.py`, `alert_state.py` | Khử trùng, giữ khóa đã đóng, cập nhật số incident và gọi resolver. |
| `correlation_workflow.py`, `incident_messages.py`, `incident_notifier.py` | Lập lịch gửi, chọn mẫu tin, retry và đếm tin gửi thành công hoặc bị mất. |
| `correlation_runtime.py`, `app.py` | Nối workflow vào Flask app, nhận alert và chạy poller dù không có POST mới. |
| `config.py`, `telegram.py` | Chọn bộ gửi console mặc định hoặc Telegram khi có đủ bot token và chat ID. CR-9 giả lập phản hồi Telegram API để kiểm tra payload được chuyển tiếp. |
| `incident_log.py`, `incident_metrics.py` | Xuất JSONL và số liệu Prometheus. |

### Metrics và JSONL

| Metric tại `GET /metrics` | Ý nghĩa |
| --- | --- |
| `correlator_alerts_received_total{status=...}` | Số alert hợp lệ receiver nhận theo trạng thái. POST firing lặp có thể tăng counter đầu vào trong khi số incident giữ nguyên. |
| `correlator_incidents_total{rule=...}` | Số incident được phân loại theo rule, gồm ca tự khôi phục được phân loại ở deadline. |
| `correlator_open_incidents` | Số incident đang mở. CR-7 đưa gauge về 0 ngay khi resolved, dù tin gộp còn chờ deadline. |
| `correlator_notifications_sent_total` | Số lần bộ gửi xác nhận thành công. Minh chứng tuần 7 dùng console hoặc bộ gửi giả trong test. |
| `correlator_notification_failures_total` | Số tin mất sau khi cả bốn lượt đều thất bại. Mỗi lần lỗi ghi nhật ký. |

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

### Minh chứng sau khi cập nhật RD-3 v0.7

| Minh chứng | Nội dung |
| --- | --- |
| [12-windows-full-suite-rd3-v07.png](../../monitoring/evidence/2026-12-19/scrum-92-incident-correlation/12-windows-full-suite-rd3-v07.png) | Chạy toàn bộ suite Correlator trên Windows bằng Python trong `.venv` sau khi áp patch v0.7. Kết quả **233 test pass trong 2,10 giây**. |

### Đối chiếu yêu cầu với test và minh chứng

| Yêu cầu hoặc ca kiểm thử | Kết quả cần quan sát | Nơi kiểm tra |
| --- | --- | --- |
| Webhook và khử trùng | Webhook nhận v4, giữ dữ liệu gốc của alert bị loại. Firing cùng khóa chỉ tạo một lần. Firing cùng fingerprint với `startsAt` mới là lần phát sinh khác. | [Test webhook](../../monitoring/correlator/tests/test_webhook.py), [test khóa alert](../../monitoring/correlator/tests/test_alert_state.py), ảnh 02 và 04. |
| CR-1–CR-4 · Resolver và vòng đời | Kiểm tra quy tắc R1–R5 bằng fixture. Smoke CR-1 kiểm tra poller tự ra R2, tin khôi phục và JSONL sau khi alert cuối đã resolved. | [Test quy tắc](../../monitoring/correlator/tests/test_rules.py), [test tích hợp](../../monitoring/correlator/tests/test_scrum92_real_integration.py), ảnh 03–05. |
| CR-6 và CR-7 | Lỗi Database đến sau Web đã báo vẫn mở incident riêng. Nếu Database tự khôi phục trong cửa sổ, phát một tin gộp tại deadline và dùng thời điểm resolved để ghi thời gian gián đoạn. | [Test tích hợp](../../monitoring/correlator/tests/test_scrum92_real_integration.py), ảnh 08 và 12. |
| CR-9 · AS-07 warning lọt vào webhook | Webhook trả `skipped` kèm `raw`. Bộ gửi giả lập nhận đúng payload và không phát sinh incident hay tăng counter theo rule. | [Test tích hợp](../../monitoring/correlator/tests/test_scrum92_real_integration.py), ảnh 12. |
| CR-10(a) và CR-10(b) · Retry và khôi phục | Khi incident đóng, tin firing đang chờ được hủy và thay bằng tin gộp. Lỗi Database mở incident riêng dù tin Web còn retry hoặc đã hết lượt gửi. Mỗi tin hết bốn lượt lỗi mới tăng counter một lần. | [Test workflow](../../monitoring/correlator/tests/test_correlation_workflow.py), [test tích hợp](../../monitoring/correlator/tests/test_scrum92_real_integration.py), ảnh 12. |
| Replay và giữ khóa đã đóng | Firing cũ trong cửa sổ nhận diện replay được đánh dấu khi khởi động lại. Sau khi incident đóng, khóa được giữ 600 giây để chặn firing cũ. | [Test runtime](../../monitoring/correlator/tests/test_correlation_runtime.py), [test giữ khóa](../../monitoring/correlator/tests/test_correlation_service.py), ảnh 06 và 09. |
| CR-8 và CR-9 trên C3 thật | Warning đi trực tiếp từ Alertmanager trong CR-8. Nếu lọt vào webhook như CR-9, Telegram nhận payload do Correlator chuyển tiếp. | Chờ phiên tích hợp C3. Ảnh 12 ghi kết quả suite kỹ thuật. |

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

Chạy riêng các ca hồi quy sau review PR #69.

```powershell
python -m pytest -v -p no:cacheprovider `
    monitoring/correlator/tests/test_scrum92_real_integration.py `
    monitoring/correlator/tests/test_rules.py `
    monitoring/correlator/tests/test_correlation_workflow.py `
    -k "cr9 or cr10 or recovery_replaces_unsent_incident_notification or failed_notification_is_counted_when_incident_closes or late_web_alert_does_not_absorb_pending_host_down or as07_without_mysql_unavailable_name_is_passed_through or as07_exporter_warning_is_skipped_before_opening_incident"
```

Kiểm tra nhanh HTTP khi chạy bản phát triển. Terminal thứ nhất chạy dịch vụ với bộ gửi console mặc định.

```powershell
python -m monitoring.correlator.app
```

Terminal thứ hai gọi health và metrics.

```powershell
curl.exe -fsS http://127.0.0.1:5001/health
curl.exe -fsS http://127.0.0.1:5001/metrics |
    Select-String '^correlator_'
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

### Smoke HTTP và cách tính thời gian gián đoạn

Script `verify_correlator_http_windows.py` bàn giao ban đầu dùng để tái hiện smoke CR-1 của bản cũ. Khi chạy kịch bản này trên RD-3 v0.7, Correlator chuyển tiếp thêm một cảnh báo `host_mismatch` qua bộ gửi đã cấu hình. Vì vậy, với bộ gửi console, counter `correlator_notifications_sent_total` lần lượt là 1 sau tin chuyển tiếp, 2 sau tin R2 và 3 sau tin khôi phục. JSONL của incident vẫn ghi `notifications_sent: 2`, gồm tin R2 và tin khôi phục. Sau khi alert cuối resolved, `correlator_open_incidents` về 0 và có đúng một dòng JSONL.

Thời gian gián đoạn trong tin khôi phục và tin gộp hiện được tính từ lúc Correlator nhận firing đầu tiên mở incident đến lúc nhận resolved cuối cùng đóng incident. Ví dụ, nếu `startsAt` và `endsAt` trong payload cách nhau 60 giây nhưng hai webhook đến cách nhau 30 giây, tin hiển thị gián đoạn 30 giây. Với ca tự khôi phục trong cửa sổ gom, giờ gửi tin có thể muộn hơn giờ đóng incident. Khoảng chờ gửi đó không cộng vào thời gian gián đoạn.

## 6. Đối chiếu với các PR liên quan

| PR | Kết quả đối chiếu |
| --- | --- |
| [#60](https://github.com/MayaThao/hkdn-monitoring/pull/60), [#64](https://github.com/MayaThao/hkdn-monitoring/pull/64), [#65](https://github.com/MayaThao/hkdn-monitoring/pull/65) | Giữ schema 13 trường, webhook v4, chuẩn hóa `endsAt`, lý do `host_mismatch` và resolver R1–R5. AS-07 thiếu tên vẫn bị loại và giữ raw. Các phụ thuộc đã vào `main`. |
| [#61](https://github.com/MayaThao/hkdn-monitoring/pull/61), [#63](https://github.com/MayaThao/hkdn-monitoring/pull/63), [#71](https://github.com/MayaThao/hkdn-monitoring/pull/71) | Giữ phân loại riêng hai rule AS-07. Nhãn AS-10, job Blackbox và minh chứng Prometheus thuộc cấu hình giám sát của 3C. |
| [#62](https://github.com/MayaThao/hkdn-monitoring/pull/62) | RD-3 v0.5–v0.7 chốt retry, counter tin mất, tiêu đề thông báo, lịch sử firing, mốc ghép sau cửa sổ và CR-8–CR-10. PR #69 bổ sung các thay đổi Correlator và ca kiểm thử tương ứng. |
| [#70](https://github.com/MayaThao/hkdn-monitoring/pull/70) | C2 đã dùng mẫu `[TRẠNG THÁI][MỨC ĐỘ] tên – host` và có IH-1/IH-2. Correlator dùng cùng quy ước tiêu đề. C3 sẽ kế thừa inhibition của C2. |
| [#66](https://github.com/MayaThao/hkdn-monitoring/pull/66), [#73](https://github.com/MayaThao/hkdn-monitoring/pull/73), [#79](https://github.com/MayaThao/hkdn-monitoring/pull/79) | Các thay đổi bộ lọc, panel và ghi chú mở rộng target thuộc dashboard Grafana. |
| [#72](https://github.com/MayaThao/hkdn-monitoring/pull/72), [#80](https://github.com/MayaThao/hkdn-monitoring/pull/80) | Dùng AC09 và AC27 để đối chiếu tiêu đề, CR-7 đến CR-10. Báo cáo kiểm thử cục bộ giữ riêng với nghiệm thu tích hợp và kết quả triển khai VM1. |

## 7. Phần cần xác nhận khi bàn giao

- N3-3C cấu hình route C3 tuần 10. CR-8 xác nhận `MySQLExporterCannotConnect` đi thẳng đến Telegram qua Alertmanager. CR-9 xác nhận Correlator chuyển tiếp nếu cảnh báo vẫn lọt vào webhook. Ca CR-9 trong PR dùng Telegram API giả lập.
- Mặc định Correlator gửi console. Phiên tích hợp Telegram dùng `CORRELATOR_TELEGRAM_BOT_TOKEN` và `CORRELATOR_TELEGRAM_CHAT_ID` từ môi trường dịch vụ. Cần xác nhận kênh nhận tin và chạy CR-5 cùng các lượt nghiệm thu theo AC27–AC29.
