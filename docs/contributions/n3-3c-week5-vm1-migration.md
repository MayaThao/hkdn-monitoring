# VM1 Migration – Alertmanager và Prometheus

**Phụ trách:** N3-3C
**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu
**Ngày thực hiện:** 04/12/2026 – 06/12/2026
**Trạng thái:** Đã triển khai, cập nhật cấu hình và kiểm tra trên VM1

## 1. Mục đích

Triển khai và kiểm tra các thành phần Alertmanager trên VM1, bảo đảm:

- Alertmanager hoạt động trên VM1.
- Cấu hình Alertmanager được triển khai và kiểm tra hợp lệ.
- Prometheus kết nối được với Alertmanager.
- Các thiết lập grouping và inhibition được áp dụng.
- Watchdog vẫn hoạt động nhưng được định tuyến đến `null-receiver`, không gửi thông báo Telegram.

## 2. Môi trường thực hiện

| Thành phần | Thông tin |
|---|---|
| Máy chủ | VM1 – `vm1-monitoring` |
| Hệ điều hành | Ubuntu |
| Tailscale IP | `100.88.182.70` |
| Prometheus | `http://100.88.182.70:9090` |
| Prometheus Alerts | `http://100.88.182.70:9090/alerts` |
| Alertmanager | `http://100.88.182.70:9093` |
| Prometheus config | `/etc/prometheus/prometheus.yml` |
| Alert Rules | `/etc/prometheus/alert_rules.yml` |
| Alertmanager config | `/etc/alertmanager/alertmanager.yml` |

## 3. Các bước thực hiện

### Bước 1: Kiểm tra môi trường VM1

- Kiểm tra thông tin máy chủ VM1.
- Xác nhận địa chỉ IP và môi trường đang hoạt động.
- Xác định các dịch vụ Prometheus và Alertmanager trên VM1.

**Kết quả:** Xác định được môi trường triển khai và các thành phần cần kiểm tra.

### Bước 2: Kiểm tra dịch vụ Alertmanager

- Kiểm tra trạng thái dịch vụ Alertmanager.
- Xác nhận dịch vụ đang hoạt động trên VM1.
- Kiểm tra khả năng truy cập giao diện Alertmanager qua cổng 9093.

**Kết quả:** Alertmanager hoạt động trên VM1.

### Bước 3: Cập nhật và kiểm tra cấu hình Alertmanager

File cấu hình:

`/etc/alertmanager/alertmanager.yml`

Các nội dung cấu hình được kiểm tra:

- Receiver Telegram được cấu hình để nhận các cảnh báo phù hợp.
- `send_resolved: true` để gửi thông báo khi cảnh báo được giải quyết.
- Watchdog được định tuyến riêng đến `null-receiver`.
- Grouping sử dụng các nhãn `alertname`, `host` và `severity`.
- Thời gian grouping:
  - `group_wait: 30s`
  - `group_interval: 1m`
  - `repeat_interval: 4h`
- Inhibition được cấu hình để cảnh báo Critical cùng `scenario` và `host` ức chế cảnh báo Warning tương ứng.

Sau khi cập nhật cấu hình:

- Sao lưu file cấu hình hiện tại.
- Kiểm tra cấu hình bằng `amtool check-config`.
- Khởi động lại dịch vụ Alertmanager để áp dụng cấu hình.
- Kiểm tra lại trạng thái dịch vụ.

**Kết quả:** Cấu hình Alertmanager trên VM1 được kiểm tra hợp lệ và dịch vụ hoạt động với cấu hình đã cập nhật.

### Bước 4: Kiểm tra Alert Rules và trạng thái sẵn sàng

File Alert Rules:

`/etc/prometheus/alert_rules.yml`

- Xác định file Alert Rules được sử dụng trên VM1.
- Sử dụng `promtool check rules` để kiểm tra tính hợp lệ của Alert Rules khi thực hiện kiểm tra rule.
- Kiểm tra trạng thái hoạt động của Alertmanager sau khi cập nhật cấu hình.

**Kết quả:** Ghi nhận file Alert Rules và trạng thái hoạt động của Alertmanager trên VM1. Việc kiểm tra cấu hình Alertmanager được minh chứng riêng bằng kết quả `amtool check-config`.

### Bước 5: Kiểm tra kết nối Prometheus với Alertmanager

- Truy cập Prometheus.
- Kiểm tra mục Alertmanagers.
- Xác nhận Prometheus kết nối được với Alertmanager tại `http://localhost:9093`.

**Kết quả:** Prometheus nhận diện được Alertmanager.

### Bước 6: Kiểm tra định tuyến Watchdog

- Kiểm tra trạng thái cảnh báo Watchdog trên hệ thống.
- Truy vấn Alertmanager API để xem thông tin cảnh báo Watchdog và receiver được chỉ định.
- Xác nhận receiver của Watchdog là `null-receiver`.

**Kết quả:** Alertmanager API ghi nhận Watchdog được định tuyến đến `null-receiver`, thay vì receiver Telegram. Watchdog vẫn được duy trì để kiểm tra trạng thái hoạt động của hệ thống.

## 4. Cấu hình và đường dẫn quan trọng

| Nội dung | Đường dẫn |
|---|---|
| Prometheus config | `/etc/prometheus/prometheus.yml` |
| Alert Rules | `/etc/prometheus/alert_rules.yml` |
| Alertmanager config | `/etc/alertmanager/alertmanager.yml` |
| Alertmanager service | `alertmanager.service` |

Một số lệnh kiểm tra thường dùng:

```bash
# Kiểm tra dịch vụ Alertmanager
sudo systemctl status alertmanager --no-pager

# Kiểm tra cấu hình Alertmanager
sudo amtool check-config /etc/alertmanager/alertmanager.yml

# Kiểm tra Alert Rules
sudo promtool check rules /etc/prometheus/alert_rules.yml

# Kiểm tra trạng thái dịch vụ Prometheus
sudo systemctl status prometheus --no-pager

# Kiểm tra receiver của Watchdog
curl -s http://localhost:9093/api/v2/alerts | \
jq '.[] | select(.labels.alertname == "Watchdog") |
{labels, receivers}'
```

## 5. Kết quả đạt được

Sau khi thực hiện triển khai và kiểm tra:

- Xác nhận được môi trường VM1.
- Alertmanager hoạt động trên VM1.
- Cấu hình Alertmanager được kiểm tra hợp lệ bằng `amtool check-config`.
- Các thiết lập grouping và inhibition được cập nhật trên cấu hình Alertmanager.
- Prometheus kết nối được với Alertmanager.
- Alertmanager API xác nhận Watchdog được định tuyến đến `null-receiver`.

**Lưu ý về phạm vi kiểm tra:**

- Bộ Evidence migration ghi nhận trạng thái môi trường, dịch vụ, cấu hình Alertmanager, kết nối Prometheus và định tuyến Watchdog trên VM1.
- Kết quả API cho thấy Watchdog được định tuyến đến `null-receiver` tại thời điểm kiểm tra. Đây là minh chứng cho cấu hình routing hiện tại, không khẳng định Watchdog chưa từng gửi Telegram trước khi cấu hình được cập nhật.
- Bộ Evidence này không dùng để khẳng định Telegram đã nhận cảnh báo theo template mới.
- Chưa dùng bộ Evidence này để khẳng định VM2 truy cập được API Alertmanager qua Tailscale.

## 6. Minh chứng (Evidence)

Thư mục:

`monitoring/evidence/04-12-2026/vm1-migration/`

| STT | Tên ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm1-environment.png` | Thông tin VM1, địa chỉ IP và môi trường hoạt động |
| 02 | `02-alertmanager-service.png` | Trạng thái dịch vụ Alertmanager trên VM1 |
| 03 | `03-alertmanager-config.png` | Cấu hình Alertmanager hiện tại trên VM1, bao gồm grouping, inhibition và route riêng cho Watchdog |
| 04 | `04-alertmanager-validation.png` | Kết quả kiểm tra cấu hình bằng `amtool check-config` và trạng thái dịch vụ Alertmanager |
| 05 | `05-prometheus-alertmanager-target.png` | Prometheus nhận diện và kết nối được với Alertmanager |
| 06 | `06-watchdog-no-telegram.png` | Alertmanager API xác nhận Watchdog được định tuyến đến `null-receiver` |

## 7. Kết luận

Đã triển khai, cập nhật và kiểm tra cấu hình Alertmanager trên VM1. Dịch vụ Alertmanager hoạt động, cấu hình được xác nhận hợp lệ, Prometheus nhận diện được Alertmanager và Watchdog được định tuyến đến `null-receiver`.

Bộ Evidence gồm 6 ảnh ghi nhận quá trình migration và trạng thái cấu hình trên VM1 tại thời điểm kiểm tra.