# VM1 Migration – Alertmanager và Prometheus

**Phụ trách:** N3-3C  
**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Ngày thực hiện:** 04/12/2026  
**Trạng thái:** Đã triển khai và kiểm tra trên VM1

## 1. Mục đích

Triển khai và kiểm tra các thành phần Alertmanager trên VM1, bảo đảm:

- Alertmanager hoạt động trên VM1.
- Cấu hình Alertmanager được triển khai.
- Prometheus kết nối được với Alertmanager.
- Alert Rules và Alertmanager sẵn sàng hoạt động.
- Watchdog vẫn hoạt động nhưng không gửi thông báo Telegram.

## 2. Môi trường thực hiện

| Thành phần | Thông tin |
|---|---|
| Máy chủ | VM1 – vm1-monitoring |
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

### Bước 3: Kiểm tra cấu hình Alertmanager

File cấu hình:

`/etc/alertmanager/alertmanager.yml`

Các nội dung cần chú ý:

- Receiver Telegram được cấu hình để nhận cảnh báo.
- `send_resolved: true` để gửi thông báo khi cảnh báo được giải quyết.
- Watchdog được định tuyến riêng đến `null-receiver`.
- Các thiết lập grouping và inhibition được giữ theo cấu hình hiện tại.

**Kết quả:** Cấu hình Alertmanager được triển khai trên VM1.

### Bước 4: Kiểm tra Alert Rules và trạng thái sẵn sàng

File Alert Rules:

`/etc/prometheus/alert_rules.yml`

- Kiểm tra file Alert Rules trên VM1.
- Kiểm tra tính hợp lệ của rule bằng `promtool check rules`.
- Kiểm tra trạng thái sẵn sàng của Alertmanager.

**Kết quả:** Alert Rules và Alertmanager được kiểm tra, sẵn sàng phục vụ hệ thống giám sát.

### Bước 5: Kiểm tra kết nối Prometheus với Alertmanager

- Truy cập Prometheus.
- Kiểm tra mục Alertmanagers.
- Xác nhận Prometheus kết nối được với Alertmanager tại `http://localhost:9093`.

**Kết quả:** Prometheus nhận diện được Alertmanager.

### Bước 6: Kiểm tra Watchdog

- Kiểm tra trạng thái cảnh báo Watchdog trên Prometheus.
- Xác nhận Watchdog vẫn hoạt động.
- Kiểm tra cấu hình định tuyến để Watchdog đi đến `null-receiver`, không gửi thông báo Telegram.

**Kết quả:** Watchdog vẫn hoạt động để kiểm tra trạng thái hệ thống nhưng không gửi thông báo Telegram.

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
sudo systemctl status alertmanager

# Kiểm tra cấu hình Alertmanager
sudo amtool check-config /etc/alertmanager/alertmanager.yml

# Kiểm tra Alert Rules
sudo promtool check rules /etc/prometheus/alert_rules.yml

# Kiểm tra trạng thái dịch vụ
sudo systemctl status prometheus
```

## 5. Kết quả đạt được

Sau khi thực hiện kiểm tra:

- Xác nhận được môi trường VM1.
- Alertmanager hoạt động trên VM1.
- Cấu hình Alertmanager đã được triển khai.
- Alert Rules và Alertmanager đã được kiểm tra.
- Prometheus kết nối được với Alertmanager.
- Watchdog vẫn hoạt động nhưng không gửi Telegram.

**Lưu ý về phạm vi kiểm tra:**

- Bộ Evidence hiện tại chứng minh trạng thái môi trường, dịch vụ, cấu hình và kết nối trên VM1.
- Chưa dùng bộ Evidence migration này để khẳng định Telegram đã nhận cảnh báo theo template mới.
- Chưa dùng bộ Evidence này để khẳng định VM2 truy cập được API Alertmanager qua Tailscale.

## 6. Minh chứng (Evidence)

Thư mục:

`monitoring/evidence/04-12-2026/vm1-migration/`

| STT | Tên ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm1-environment.png` | Thông tin VM1, địa chỉ IP và môi trường hoạt động |
| 02 | `02-alertmanager-service.png` | Trạng thái dịch vụ Alertmanager trên VM1 |
| 03 | `03-alertmanager-config.png` | Cấu hình Alertmanager đã triển khai |
| 04 | `04-alert-rules-and-alertmanager-ready.png` | Kiểm tra Alert Rules và trạng thái sẵn sàng của Alertmanager |
| 05 | `05-prometheus-alertmanager-target.png` | Prometheus kết nối được với Alertmanager |
| 06 | `06-watchdog-no-telegram.png` | Watchdog hoạt động nhưng không gửi Telegram |

## 7. Kết luận

Đã triển khai và kiểm tra các thành phần Alertmanager trên VM1. Prometheus nhận diện được Alertmanager, Alert Rules được kiểm tra và Watchdog được định tuyến riêng để không gửi thông báo Telegram.

Bộ Evidence hiện có gồm 6 ảnh, phục vụ việc ghi nhận kết quả migration VM1.

