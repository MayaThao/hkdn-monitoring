# Phân tích Alertmanager Webhook Payload

## 1. Mục đích

Thu thập và phân tích dữ liệu JSON được gửi từ Prometheus Alertmanager thông qua Webhook.

Công việc nhằm:

- Kiểm tra khả năng gửi thông báo từ Alertmanager đến Webhook Receiver.
- Thu thập dữ liệu ở hai trạng thái `firing` và `resolved`.
- Xác định cấu trúc và ý nghĩa các trường dữ liệu trong Webhook Payload.
- Xác định những trường dữ liệu cần thiết để nhận diện máy chủ, tình huống, mức độ cảnh báo và vòng đời cảnh báo.
- Chuẩn bị dữ liệu tham khảo cho việc thiết kế dịch vụ tương quan cảnh báo (Alert Correlation Service) trong giai đoạn tiếp theo.

## 2. Môi trường thực hiện

| Thành phần | Thông tin |
|---|---|
| Máy chủ | VM1 – vm1-monitoring |
| Hệ điều hành | Ubuntu 26.04.1 LTS |
| Prometheus | 2.53.5+ds1 |
| Alertmanager | 0.35.1 |
| Prometheus Web UI | http://100.88.182.70:9090 |
| Alertmanager Web UI | http://100.88.182.70:9093 |
| Webhook Receiver | Python HTTP Server (phục vụ kiểm thử) |
| Webhook Receiver URL | `http://127.0.0.1:5001/webhook` (sử dụng trong kiểm thử) |
| Health Check | `http://127.0.0.1:5001/health` (sử dụng trong kiểm thử) |
| Thư mục lưu payload trên VM1 | /tmp/hkdn-webhook-samples/ |

### 2.1. Cấu hình Webhook

Trong giai đoạn kiểm thử ngày 07/12/2026, Webhook được bổ sung vào receiver `telegram-group` trong file:

`/etc/alertmanager/alertmanager.yml`

Cấu hình sử dụng:

```yaml
webhook_configs:
  - url: http://127.0.0.1:5001/webhook
    send_resolved: true
```

Trong quá trình kiểm thử, một route và receiver riêng `scrum68-webhook-test` được tạo để nhận thông báo thử nghiệm mà không gửi thông báo kiểm thử đến Telegram.

Sau khi hoàn thành kiểm thử, route và receiver `scrum68-webhook-test` đã được gỡ bỏ. Cấu hình `webhook_configs` trong receiver `telegram-group` cũng đã được gỡ khỏi VM1.

Cấu hình Alertmanager hiện tại chỉ giữ `telegram_configs` trong receiver `telegram-group`. Cấu hình này đã được kiểm tra bằng `amtool check-config` và xác nhận hợp lệ.

Webhook sẽ được tích hợp trở lại theo đặc tả RD-3, cấu hình C3 trong PR #48.

### 2.2. Cấu hình gom nhóm hiện tại

```yaml
group_by: ['alertname', 'host', 'severity']
group_wait: 30s
group_interval: 1m
repeat_interval: 4h
```

Các trường `alertname`, `host` và `severity` được sử dụng để gom nhóm cảnh báo.

## 3. Các bước thực hiện

### Bước 1. Tạo Webhook Receiver

Tạo chương trình Python HTTP Server để tiếp nhận dữ liệu JSON từ Alertmanager.

Receiver có các chức năng:

- Lắng nghe yêu cầu HTTP tại `127.0.0.1:5001`.
- Tiếp nhận yêu cầu GET tại `/health`.
- Tiếp nhận yêu cầu POST tại `/webhook`.
- Đọc và phân tích nội dung JSON.
- Lưu từng payload thành một file JSON riêng.
- Ghi nhận hoạt động tiếp nhận vào file log.

Các file sử dụng:

| File | Chức năng |
|---|---|
| `/tmp/hkdn_webhook_receiver.py` | Chương trình Webhook Receiver |
| `/tmp/hkdn_webhook_receiver.log` | Log hoạt động |
| `/tmp/hkdn-webhook-samples/` | Thư mục lưu payload |

### Bước 2. Kiểm tra Webhook Receiver

Kiểm tra endpoint:

```bash
curl -i http://127.0.0.1:5001/health
```

Kết quả thực tế:

- HTTP Status: `200 OK`
- Webhook Receiver hoạt động bình thường.

### Bước 3. Kiểm tra tích hợp Alertmanager

Thêm `webhook_configs` vào cấu hình Alertmanager và tạo route kiểm thử riêng.

Kiểm tra cấu hình:

```bash
sudo amtool check-config /etc/alertmanager/alertmanager.yml
```

Kết quả: `SUCCESS`.

Khởi động lại dịch vụ:

```bash
sudo systemctl restart alertmanager
sudo systemctl status alertmanager --no-pager
```

Kết quả: Alertmanager hoạt động với trạng thái `active (running)`.

### Bước 4. Gửi cảnh báo kiểm thử

Sử dụng Alertmanager API để gửi một cảnh báo kiểm thử với các nhãn:

| Label | Giá trị |
|---|---|
| alertname | SCRUM68WebhookTest |
| environment | Server |
| host | vm-web |
| scenario | SCRUM-68 |
| severity | warning |

Thông tin cảnh báo:

- Summary: `SCRUM-68 Webhook integration test`
- Description: `Testing Alertmanager webhook payload collection.`
- StartsAt: `2026-12-07T05:30:14Z`

Cảnh báo được gửi đến Alertmanager API và được chuyển tiếp đến Webhook Receiver thông qua route kiểm thử.

Lưu ý: Đây là cảnh báo được chủ động gửi qua Alertmanager API để kiểm tra tích hợp, không phải cảnh báo tự phát sinh từ một Prometheus Alert Rule.

### Bước 5. Thu thập dữ liệu

Hai payload kiểm thử thủ công do Alertmanager gửi đến Webhook Receiver đã được thu thập:

| File | Trạng thái | Notification reason |
|---|---|---|
| `06-webhook-payload-firing.json` | firing | first notification |
| `07-webhook-payload-resolved.json` | resolved | all alerts resolved |

Cả hai file được sao chép về máy cá nhân để lưu trữ và phân tích.

### Bước 6. Kiểm thử cảnh báo thực tế từ Prometheus – AS-09

Sử dụng Alert Rule `ScrapeTargetFailure` để kiểm tra luồng cảnh báo thực tế từ Prometheus đến Alertmanager và Webhook Receiver.

Quy trình:
1. Dừng Node Exporter trên VM2.
2. Kiểm tra target `100.96.202.53:9100` có trạng thái `up = 0`.
3. Chờ điều kiện cảnh báo duy trì đủ 2 phút (`for: 2m`).
4. Xác nhận cảnh báo `ScrapeTargetFailure` chuyển sang firing.
5. Kiểm tra Webhook Receiver tiếp nhận payload firing.
6. Khởi động lại Node Exporter trên VM2.
7. Xác nhận target trở lại `up = 1`.
8. Kiểm tra cảnh báo chuyển sang resolved và Webhook Receiver tiếp nhận payload resolved.

Hai payload thực tế được lưu:
- `09-as09-prometheus-alert-firing.json`
- `10-as09-prometheus-alert-resolved.json`

## 4. Phân tích cấu trúc Webhook Payload

### 4.1. Các trường cấp notification

| Trường | Giá trị mẫu | Ý nghĩa |
|---|---|---|
| `receiver` | scrum68-webhook-test / telegram-group | Receiver nhận notification |
| `status` | firing / resolved | Trạng thái chung của notification |
| `alerts` | Array | Danh sách alert trong notification |
| `notification_reason` | first notification / all alerts resolved | Trường được ghi nhận trong payload thu thập, thể hiện lý do gửi notification |
| `groupLabels` | Object chứa alertname, host, severity | Các nhãn được sử dụng để gom nhóm |
| `commonLabels` | Object chứa các nhãn chung | Các nhãn có cùng giá trị giữa các alert trong notification |
| `commonAnnotations` | Object chứa summary, description | Các annotation chung |
| `routeLabels` | `{}` | Object nhãn route được ghi nhận trong payload; hiện rỗng ở các mẫu đã thu thập |
| `externalURL` | http://vm1-monitoring:9093 | Địa chỉ truy cập Alertmanager |
| `version` | 4 | Phiên bản định dạng Webhook |
| `groupKey` | Chuỗi định danh nhóm | Nhận diện nhóm notification |
| `truncatedAlerts` | 0 | Số cảnh báo bị lược bỏ khỏi notification |

### 4.2. Các trường bên trong alerts[]

| Trường | Giá trị mẫu | Ý nghĩa |
|---|---|---|
| `status` | firing / resolved | Trạng thái của cảnh báo |
| `labels.alertname` | SCRUM68WebhookTest | Tên cảnh báo |
| `labels.environment` | Server | Môi trường |
| `labels.host` | vm-web | Máy chủ liên quan |
| `labels.scenario` | SCRUM-68 | Mã tình huống |
| `labels.severity` | warning | Mức độ cảnh báo |
| `annotations.summary` | SCRUM-68 Webhook integration test | Tóm tắt cảnh báo |
| `annotations.description` | Testing Alertmanager webhook payload collection. | Mô tả cảnh báo |
| `startsAt` | 2026-12-07T05:30:14Z | Thời điểm bắt đầu |
| `endsAt` | Thời gian hoặc giá trị mặc định | Thời điểm kết thúc |
| `generatorURL` | http://localhost:9090/graph | Địa chỉ nguồn sinh cảnh báo |
| `fingerprint` | 7ba70835ebbdc4b1 | Định danh cảnh báo |

### 4.3. Phân tích payload thực tế từ Prometheus

Payload AS-09 thực tế ghi nhận:

| Trường | Giá trị |
|---|---|
| receiver | telegram-group |
| alertname | ScrapeTargetFailure |
| host | vm-web |
| instance | 100.96.202.53:9100 |
| job | node |
| scenario | AS-09 |
| severity | warning |
| startsAt | 2026-12-07T07:35:11.676Z |
| fingerprint | 85566fd87a12c3ec |

Hai payload firing và resolved có cùng fingerprint, cho thấy đây là cùng một cảnh báo ở hai trạng thái khác nhau.

Payload thực tế có generatorURL trỏ đến truy vấn Prometheus, khác với generatorURL localhost trong payload kiểm thử thủ công.

## 5. So sánh hai trạng thái firing và resolved

### 5.1. Payload firing

File: `06-webhook-payload-firing.json`

Các thông tin chính:

```json
{
  "receiver": "scrum68-webhook-test",
  "status": "firing",
  "notification_reason": "first notification",
  "alerts": [
    {
      "status": "firing",
      "labels": {
        "alertname": "SCRUM68WebhookTest",
        "environment": "Server",
        "host": "vm-web",
        "scenario": "SCRUM-68",
        "severity": "warning"
      },
      "startsAt": "2026-12-07T05:30:14Z",
      "endsAt": "0001-01-01T00:00:00Z",
      "fingerprint": "7ba70835ebbdc4b1"
    }
  ]
}
```

Nhận xét:

- Cảnh báo đang ở trạng thái `firing`.
- `startsAt` ghi nhận thời điểm bắt đầu cảnh báo.
- `endsAt` có giá trị mặc định năm 0001, chưa thể hiện thời điểm kết thúc thực tế.
- `fingerprint` được sử dụng để nhận diện cảnh báo.

### 5.2. Payload resolved

File: `07-webhook-payload-resolved.json`

Các thông tin chính:

```json
{
  "receiver": "scrum68-webhook-test",
  "status": "resolved",
  "notification_reason": "all alerts resolved",
  "alerts": [
    {
      "status": "resolved",
      "labels": {
        "alertname": "SCRUM68WebhookTest",
        "environment": "Server",
        "host": "vm-web",
        "scenario": "SCRUM-68",
        "severity": "warning"
      },
      "startsAt": "2026-12-07T05:30:14Z",
      "endsAt": "2026-12-07T05:39:51Z",
      "fingerprint": "7ba70835ebbdc4b1"
    }
  ]
}
```

Nhận xét:

- Cảnh báo đã chuyển sang trạng thái `resolved`.
- `startsAt` giữ nguyên thời điểm bắt đầu.
- `endsAt` ghi nhận thời điểm kết thúc.
- `fingerprint` giống với payload firing.

### 5.3. Bảng so sánh

| Nội dung | Firing | Resolved |
|---|---|---|
| Notification status | firing | resolved |
| Alert status | firing | resolved |
| Notification reason | first notification | all alerts resolved |
| startsAt | 05:30:14 UTC | 05:30:14 UTC |
| endsAt | Giá trị mặc định năm 0001 | 05:39:51 UTC |
| fingerprint | 7ba70835ebbdc4b1 | 7ba70835ebbdc4b1 |
| host | vm-web | vm-web |
| scenario | SCRUM-68 | SCRUM-68 |
| severity | warning | warning |

Thời gian từ lúc bắt đầu đến lúc kết thúc cảnh báo trong mẫu thử nghiệm là 9 phút 37 giây.

Hai payload có cùng `fingerprint`, cho thấy có thể sử dụng trường này kết hợp với thời gian và trạng thái để theo dõi vòng đời của cùng một cảnh báo.

### 5.4. So sánh payload thực tế từ Prometheus – AS-09

| Nội dung | Firing | Resolved |
|---|---|---|
| receiver | telegram-group | telegram-group |
| status | firing | resolved |
| alertname | ScrapeTargetFailure | ScrapeTargetFailure |
| host | vm-web | vm-web |
| scenario | AS-09 | AS-09 |
| severity | warning | warning |
| startsAt | 07:35:11.676 UTC | 07:35:11.676 UTC |
| endsAt | Giá trị mặc định | 07:59:41.676 UTC |
| fingerprint | 85566fd87a12c3ec | 85566fd87a12c3ec |

Nhận xét:
- Hai payload có cùng fingerprint.
- startsAt giữ nguyên giữa hai trạng thái.
- Trường `endsAt` vẫn xuất hiện trong cả hai payload. Khi cảnh báo ở trạng thái firing, trường này mang giá trị mặc định `0001-01-01T00:00:00Z`; khi resolved, trường này ghi nhận thời điểm kết thúc thực tế.
- Thời gian từ startsAt đến endsAt là 24 phút 30 giây.

## 6. Phân tích dữ liệu phục vụ dịch vụ tương quan

Từ dữ liệu thực tế đã thu thập, xác định các nhóm trường có thể sử dụng làm đầu vào cho dịch vụ tương quan cảnh báo.

### 6.1. Nhóm dữ liệu nhận diện

| Trường | Mục đích |
|---|---|
| `alertname` | Xác định loại cảnh báo |
| `host` | Xác định máy chủ phát sinh |
| `scenario` | Xác định tình huống giám sát |
| `environment` | Phân biệt môi trường |
| `severity` | Xác định mức độ nghiêm trọng |

Các trường này hỗ trợ phân loại và xác định nguồn gốc cảnh báo.

### 6.2. Nhóm dữ liệu theo dõi vòng đời

| Trường | Mục đích |
|---|---|
| `status` | Phân biệt firing và resolved |
| `startsAt` | Xác định thời điểm bắt đầu |
| `endsAt` | Xác định thời điểm kết thúc |
| `fingerprint` | Nhận diện một cảnh báo |

Các trường này có thể hỗ trợ dịch vụ tương quan theo dõi trạng thái và thời gian tồn tại của cảnh báo.

### 6.3. Nhóm dữ liệu gom nhóm

| Trường | Mục đích |
|---|---|
| `groupLabels` | Xác định các nhãn dùng để gom nhóm |
| `commonLabels` | Lấy các nhãn chung của notification |
| `groupKey` | Nhận diện nhóm notification |
| `commonAnnotations` | Lấy nội dung mô tả chung |

Mỗi HTTP POST từ Alertmanager tương ứng với một notification group theo cấu hình group_by. Một notification có thể chứa một hoặc nhiều alert trong alerts[].

Với cấu hình hiện tại:

group_by: ['alertname', 'host', 'severity']

Một máy chủ có thể phát sinh nhiều loại cảnh báo hoặc nhiều mức severity khác nhau. Khi đó, Alertmanager có thể tạo nhiều notification group và gửi nhiều HTTP POST riêng biệt.

Cần phân biệt:
- fingerprint: định danh một alert cụ thể.
- groupKey: định danh một notification group.
Vì vậy, dịch vụ tương quan cần tổng hợp nhiều notification theo host, scenario và cửa sổ thời gian, thay vì chỉ xử lý từng POST độc lập.

### 6.4. Đề xuất các trường đầu vào ban đầu

| Nhóm | Trường | Mức độ đề xuất |
|---|---|---|
| Nhận diện | `alerts[].labels.alertname` | Bắt buộc |
| Nhận diện máy chủ | `alerts[].labels.host` | Bắt buộc |
| Nhận diện tình huống | `alerts[].labels.scenario` | Bắt buộc |
| Phân loại | `alerts[].labels.severity` | Bắt buộc |
| Trạng thái | `alerts[].status` | Bắt buộc |
| Thời gian | `alerts[].startsAt`, `alerts[].endsAt` | Bắt buộc |
| Định danh | `alerts[].fingerprint` | Bắt buộc |
| Nội dung | `alerts[].annotations.summary`, `alerts[].annotations.description` | Nên có |
| Gom nhóm | `groupLabels`, `groupKey` | Nên có |
| Môi trường | `alerts[].labels.environment` | Nên có |

Đây là đề xuất ban đầu dựa trên payload thử nghiệm, chưa phải schema chính thức của dịch vụ tương quan.

## 7. Các điểm cần lưu ý

### 7.1. Trường scenario chưa nằm trong groupLabels

Cấu hình gom nhóm hiện tại:

```yaml
group_by: ['alertname', 'host', 'severity']
```

Do đó:

- `groupLabels` chứa `alertname`, `host`, `severity`.
- Trong payload AS-09 đã thu thập, `commonLabels` có thêm `scenario` và `environment`.
- `commonLabels` chỉ chứa các nhãn chung của những alert trong cùng notification; giá trị có thể thay đổi tùy notification.

Điều này cho thấy `scenario` chưa được sử dụng làm tiêu chí gom nhóm trong cấu hình hiện tại.

Cần ghi nhận để nhóm xem xét khi thiết kế dịch vụ tương quan. Không tự ý thay đổi `group_by` trong phạm vi công việc thu thập dữ liệu này.

### 7.2. Không mặc định mọi cảnh báo đều có commonLabels giống nhau

`commonLabels` chỉ chứa những nhãn chung của các cảnh báo trong cùng notification.

Khi một notification có nhiều cảnh báo với các giá trị nhãn khác nhau, cần đọc dữ liệu cụ thể trong từng phần tử của `alerts[]`.

### 7.3. Không sử dụng fingerprint làm tiêu chí tương quan duy nhất

`fingerprint` giúp nhận diện một cảnh báo cụ thể.

Để xác định mối liên hệ giữa nhiều cảnh báo, cần kết hợp thêm:

- Host.
- Scenario.
- Alertname.
- Severity.
- Thời gian phát sinh.
- Trạng thái cảnh báo.

### 7.4. Địa chỉ generatorURL

Payload thử nghiệm sử dụng:

`http://localhost:9090/graph`

Địa chỉ này chỉ phù hợp trong ngữ cảnh máy chủ tạo cảnh báo. Nếu dịch vụ tương quan chạy trên một máy khác, URL localhost có thể không truy cập được.

Payload thủ công sử dụng URL localhost mẫu.

Payload AS-09 thực tế có generatorURL trỏ đến truy vấn Prometheus.

### 7.5. Receiver trong payload thử nghiệm

Hai payload kiểm thử thủ công ghi nhận:

`receiver: scrum68-webhook-test`

Đây là receiver riêng được tạo trong giai đoạn kiểm thử và đã được gỡ bỏ sau khi hoàn thành.

Payload AS-09 thực tế ghi nhận:

`receiver: telegram-group`

Tại thời điểm thu thập payload AS-09 ngày 07/12/2026, receiver `telegram-group` có cả cấu hình Telegram và Webhook.

Sau khi hoàn thành kiểm thử, `webhook_configs` đã được gỡ khỏi `telegram-group` trên VM1. Cấu hình hiện tại chỉ giữ Telegram.

Webhook sẽ được tích hợp trở lại theo đặc tả RD-3 trong PR #48.

### 7.6. Quy ước scenario

Payload kiểm thử thủ công sử dụng `scenario: SCRUM-68`. Đây chỉ là nhãn phục vụ kiểm thử tích hợp Webhook.

Payload thực tế từ Prometheus Alert Rule sử dụng `scenario: AS-09`,
theo quy ước mã tình huống giám sát.

## 8. Kết quả thực hiện

Đã hoàn thành các nội dung:

1. Tạo và chạy Python Webhook Receiver trên VM1.
2. Kiểm tra endpoint health check thành công.
3. Tích hợp Alertmanager với Webhook Receiver.
4. Kiểm tra cấu hình Alertmanager bằng `amtool check-config`.
5. Thu thập thành công payload ở trạng thái `firing`.
6. Thu thập thành công payload ở trạng thái `resolved`.
7. Phân tích cấu trúc notification và alert.
8. So sánh các trường dữ liệu giữa hai trạng thái.
9. Xác định những trường dữ liệu cần thiết cho dịch vụ tương quan cảnh báo.
10. Gỡ route và receiver kiểm thử tạm thời sau khi hoàn thành thu thập dữ liệu.
11. Kiểm thử thành công cảnh báo thực tế từ Prometheus Alert Rule AS-09.
12. Thu thập payload firing và resolved từ Alertmanager.
13. Đối chiếu payload thực tế với payload kiểm thử thủ công.
14. Kiểm tra và đồng bộ cấu hình Alertmanager trên VM1 với repository, gỡ `webhook_configs` khỏi receiver `telegram-group`, giữ lại 2 receivers và xác nhận cấu hình hợp lệ bằng `amtool check-config`.
15. Xác minh phiên bản Prometheus và Alertmanager thực tế trên VM1.

### 8.1. Kết quả kiểm tra cấu hình sau khi dọn cấu hình thử nghiệm

Lệnh:

```bash
sudo amtool check-config /etc/alertmanager/alertmanager.yml
```

Kết quả:

```text
Checking '/etc/alertmanager/alertmanager.yml' SUCCESS
Found:
 - global config
 - route
 - 1 inhibit rules
 - 2 receivers
 - 0 templates
```

Alertmanager sau khi khởi động lại hoạt động với trạng thái:

`active (running)`.

Cấu hình sau khi kiểm tra:
- Receiver `telegram-group` chỉ còn `telegram_configs`.
- Không còn `webhook_configs` trong cấu hình Alertmanager trên VM1.
- Tổng số receivers: 2.
- Tổng số inhibit rules: 1.

Phiên bản phần mềm được xác minh trực tiếp trên VM1:

```text
prometheus, version 2.53.5+ds1
alertmanager, version 0.35.1
```
Cấu hình trên VM1 đã được đồng bộ với file `alertmanager.yml` trong repository. Cấu hình hiện tại không còn `webhook_configs` và chỉ giữ cấu hình Telegram trong receiver `telegram-group`.

## 9. Minh chứng

Các minh chứng được lưu tại:

`monitoring/evidence/07-12-2026/Scrum-68/`

| STT | Tên file | Nội dung |
|---|---|---|
| 01 | `01-alertmanager-config-validation.png` | Kiểm tra cấu hình và trạng thái Alertmanager |
| 02 | `02-alertmanager-webhook-route-receiver.png` | Cấu hình route và receiver Webhook kiểm thử |
| 03 | `03-webhook-receiver-post-logs.png` | Log tiếp nhận các yêu cầu POST |
| 04 | `04-webhook-payload-firing.png` | Payload trạng thái firing |
| 05 | `05-webhook-payload-resolved.png` | Payload trạng thái resolved |
| 06 | `06-webhook-payload-firing.json` | Dữ liệu JSON firing |
| 07 | `07-webhook-payload-resolved.json` | Dữ liệu JSON resolved |
| 08 | `08-alertmanager-config-cleanup.png` | Kiểm tra cấu hình sau khi gỡ receiver thử nghiệm, còn 2 receivers |
| 09 | `09-as09-prometheus-alert-firing.json` | Payload firing thực tế từ Prometheus AS-09 |
| 10 | `10-as09-prometheus-alert-resolved.json` | Payload resolved thực tế từ Prometheus AS-09 |

Các minh chứng bổ sung sau khi xử lý review ngày 09/12/2026 được lưu tại:

`monitoring/evidence/09-12-2026/`

| STT | Tên file | Nội dung |
|---|---|---|
| 11 | `11-alertmanager-webhook-removed.png` | Xác nhận đã gỡ cấu hình Webhook khỏi receiver `telegram-group` trên VM1 và kiểm tra cấu hình Alertmanager |
| 12 | `12-vm1-prometheus-alertmanager-versions.png` | Xác minh phiên bản Prometheus 2.53.5+ds1 và Alertmanager 0.35.1 trên VM1 |

Lưu ý: Ảnh số 02 và các payload số 06–07 ghi nhận cấu hình và dữ liệu trong giai đoạn kiểm thử trước khi dọn route/receiver tạm thời.

## 10. Hướng phát triển tiếp theo

Dựa trên kết quả thu thập, đề xuất các nội dung cho giai đoạn phát triển dịch vụ tương quan:

- Thống nhất schema dữ liệu đầu vào.
- Thống nhất quy ước nhãn `host`, `scenario`, `severity`.
- Xác định cách nhận diện cùng một cảnh báo qua `fingerprint`.
- Xác định cách theo dõi trạng thái firing/resolved.
- Xây dựng quy tắc nhận diện các cảnh báo có liên quan theo host, scenario và thời gian.
- Xem xét mối liên hệ giữa các cảnh báo Critical và Warning.
- Đánh giá cách sử dụng groupLabels và groupKey trong quá trình xử lý dữ liệu.
- Xem xét cơ chế tổng hợp nhiều notification từ cùng một host trong một khoảng thời gian.

Các nội dung trên là đề xuất chuẩn bị đầu vào, chưa thuộc phạm vi triển khai dịch vụ tương quan trong SCRUM-68.

---

**Người thực hiện:** N3-3C

**Task:** SCRUM-68 – Thu thập và phân tích dữ liệu Alertmanager Webhook

**Trạng thái:** Hoàn thành phần thu thập và phân tích payload kiểm thử thủ công và payload thực tế từ Prometheus Alert Rule AS-09.