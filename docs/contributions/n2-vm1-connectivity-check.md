# BÁO CÁO CÔNG VIỆC TUẦN 4
# VM1 – MÁY CHỦ GIÁM SÁT (MONITORING SERVER)

## 1. Thông tin chung

- **Tên dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu.
- **Nhóm:** Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm.
- **Thành viên thực hiện:** Chung Tiểu Phi.
- **Máy chủ phụ trách:** VM1 – Monitoring Server.
- **Thời gian thực hiện:** Tuần 4 (22/11/2026 – 28/11/2026).

## 2. Mục tiêu công việc

Trong tuần 4, nhiệm vụ trọng tâm là kiểm tra khả năng kết nối và trao đổi dữ liệu giữa VM1 (Monitoring Server) và VM2 (Web Server) thông qua mạng Tailscale.

Bên cạnh đó, tiến hành kiểm tra khả năng truy cập các dịch vụ đang hoạt động trên VM2, bao gồm Nginx và Node Exporter. Qua đó, xác nhận khả năng kết nối giữa hai máy chủ và đảm bảo VM1 có thể truy cập dữ liệu phục vụ hệ thống giám sát tập trung.

## 3. Thông tin cấu hình máy chủ

| Thông tin | VM1 | VM2 |
|---|---|---|
| Tên máy | vm1-monitoring | vm2-webserver |
| Vai trò | Máy chủ giám sát | Máy chủ Web |
| Hệ điều hành | Ubuntu Server | Ubuntu Server |
| IP Tailscale | 100.88.182.70 | 100.96.202.53 |

## 4. Nội dung công việc thực hiện

### 4.1. Kiểm tra trạng thái kết nối Tailscale

**Lệnh thực hiện:**

```bash
tailscale status
```

**Mục đích:**
- Kiểm tra trạng thái hoạt động của Tailscale trên VM1.
- Xác định VM2 có xuất hiện trong danh sách thiết bị thuộc cùng mạng Tailscale hay không.
- Kiểm tra thông tin thiết bị và địa chỉ IP phục vụ quá trình kết nối giữa hai máy chủ.

**Kết quả:** Đã kiểm tra trạng thái Tailscale trên VM1 và xác định địa chỉ Tailscale của VM2 là `100.96.202.53`, làm cơ sở thực hiện các bước kiểm tra kết nối và truy cập dịch vụ.

### 4.2. Kiểm tra kết nối mạng giữa VM1 và VM2

**Lệnh thực hiện:**

```bash
ping -c 4 100.96.202.53
```

**Mục đích:**
- Kiểm tra khả năng gửi và nhận gói tin từ VM1 đến VM2.
- Đánh giá tình trạng kết nối mạng giữa hai máy chủ thông qua Tailscale.

**Kết quả:** Lệnh ping thực hiện thành công, VM1 gửi 4 gói tin và nhận lại đủ 4 gói tin từ VM2, tỷ lệ mất gói là 0%.

Kết quả xác nhận:
- VM1 có thể giao tiếp với VM2 thông qua địa chỉ IP Tailscale.
- Kết nối mạng giữa hai máy chủ hoạt động ổn định tại thời điểm kiểm tra.

### 4.3. Kiểm tra dịch vụ Nginx trên VM2

**Lệnh thực hiện trên VM1:**

```bash
curl http://100.96.202.53
```

**Mục đích:**
- Kiểm tra khả năng truy cập dịch vụ Web trên VM2.
- Xác nhận Nginx có phản hồi yêu cầu HTTP từ VM1 hay không.

**Kết quả:** VM1 truy cập thành công địa chỉ `100.96.202.53` và nhận được nội dung trang mặc định `Welcome to Nginx`.

Kết quả kiểm tra cho thấy:
- Dịch vụ Nginx trên VM2 đang hoạt động và phản hồi yêu cầu HTTP.
- VM1 truy cập thành công máy chủ Web VM2 thông qua địa chỉ IP Tailscale.
- Dịch vụ Web có thể được truy cập thông qua cổng 80.

### 4.4. Kiểm tra dịch vụ Node Exporter trên VM2

**Lệnh thực hiện:**

```bash
curl -s http://100.96.202.53:9100/metrics | head -n 20
```

**Mục đích:**
- Kiểm tra khả năng truy cập Node Exporter từ VM1.
- Kiểm tra dữ liệu chỉ số hệ thống được cung cấp từ VM2.
- Đánh giá khả năng cung cấp dữ liệu phục vụ hoạt động giám sát.

**Kết quả:** Lệnh thực hiện thành công và trả về dữ liệu metrics từ địa chỉ `100.96.202.53:9100`.

Kết quả xác nhận:
- VM1 có thể truy cập Node Exporter trên VM2 thông qua mạng Tailscale.
- Node Exporter trên VM2 đang cung cấp các chỉ số tài nguyên hệ thống.
- Dữ liệu metrics có thể được truy cập từ VM1 để phục vụ hoạt động giám sát.

### 4.5. Kiểm tra các cổng dịch vụ

**Các lệnh thực hiện:**

Kiểm tra cổng 80 của Nginx:

```bash
nc -zv 100.96.202.53 80
```

Kiểm tra cổng 9100 của Node Exporter:

```bash
nc -zv 100.96.202.53 9100
```

**Mục đích:**
- Kiểm tra khả năng truy cập cổng 80 của dịch vụ Nginx.
- Kiểm tra khả năng truy cập cổng 9100 của dịch vụ Node Exporter.
- Xác nhận khả năng giao tiếp từ VM1 đến các dịch vụ trên VM2.

**Kết quả:** Cả hai lệnh kiểm tra đều trả về trạng thái `succeeded`.

Kết quả xác nhận:
- Cổng 80 trên VM2 cho phép VM1 kết nối đến dịch vụ Nginx.
- Cổng 9100 trên VM2 cho phép VM1 kết nối đến dịch vụ Node Exporter.
- Các dịch vụ có thể được truy cập từ VM1 thông qua mạng Tailscale.

## 5. Hình ảnh minh chứng

Các hình ảnh minh chứng cho quá trình triển khai và kiểm tra được lưu trong thư mục evidence của dự án:

| STT | Tên hình ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm1-tailscale-status-1.png` | Kiểm tra trạng thái Tailscale trên VM1 |
| 02 | `02-vm1-tailscale-status-2.png` | Hiển thị địa chỉ IPv4 Tailscale của VM1 |
| 03 | `03-vm1-vm2-connectivity.png` | Kiểm tra kết nối mạng giữa VM1 và VM2 |
| 04 | `04-vm1-nginx-access.png` | Kiểm tra truy cập Nginx trên VM2 |
| 05 | `05-vm1-node-exporter-metrics.png` | Kiểm tra dữ liệu metrics từ Node Exporter |
| 06 | `06-vm1-service-port-check.png` | Kiểm tra khả năng kết nối các cổng dịch vụ 80 và 9100 |

## 6. Kết quả đạt được

Sau quá trình thực hiện và kiểm tra trong tuần 4, VM1 đã hoàn thành các nội dung công việc được giao:

- Kiểm tra trạng thái hoạt động của Tailscale và xác định địa chỉ kết nối của VM2.
- Kiểm tra kết nối mạng giữa VM1 và VM2 thành công, với 0% packet loss.
- Truy cập thành công trang mặc định `Welcome to Nginx` trên VM2 thông qua cổng 80.
- Truy cập thành công Node Exporter trên VM2 và nhận được dữ liệu metrics thông qua cổng 9100.
- Kiểm tra thành công khả năng kết nối đến cả hai cổng dịch vụ 80 và 9100 bằng công cụ `nc`.

Như vậy, VM1 đã xác nhận được khả năng kết nối đến máy chủ Web VM2 và truy cập các dịch vụ phục vụ hoạt động giám sát.

## 7. Kết luận

Trong tuần 4, các nội dung kiểm tra kết nối giữa VM1 và VM2 thông qua mạng Tailscale đã được thực hiện thành công.

VM1 không chỉ kết nối được với VM2 mà còn truy cập được dịch vụ Nginx và Node Exporter. Các kết quả kiểm tra bằng `ping`, `curl` và `nc` xác nhận khả năng giao tiếp giữa hai máy chủ cũng như khả năng truy cập các dịch vụ trên VM2.

Đây là cơ sở để tiếp tục tích hợp VM2 vào hệ thống giám sát tập trung, phục vụ quá trình thu thập và theo dõi các chỉ số hệ thống bằng Prometheus và Grafana.