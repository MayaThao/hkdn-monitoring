# [N3-3B] Grafana trên VM1 – Dashboard CPU/RAM & nghiên cứu Multi-Site/Multi-Cluster

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-58  
**Thời gian thực hiện:** 05/12/2026

## 1. Mục tiêu công việc

- Chuyển Grafana sang VM1 (máy chủ Monitoring).
- Kết nối Grafana với Prometheus trên VM1.
- Xây dựng dashboard giám sát CPU và RAM cho VM1, VM2 và VM3.
- Tìm hiểu cách tổ chức dashboard trong hệ thống giám sát nhiều địa điểm (Multi-Site) và nhiều cụm máy chủ (Multi-Cluster).
- Tổng hợp kết quả nghiên cứu để gửi Nhóm 1 phục vụ công việc RD-1.

## 2. Triển khai Grafana trên VM1

### 2.1. Môi trường triển khai

| Thành phần | Thông tin |
|---|---|
| Máy chủ Monitoring | VM1 – vm-monitoring |
| Grafana | Cài đặt và chạy trên VM1 |
| Prometheus | Chạy trên VM1 |
| Giao tiếp | Tailscale |
| Grafana Web | http://100.88.182.70:3000 |
| Prometheus Web | http://100.88.182.70:9090 |

Grafana sử dụng Prometheus làm Data Source để truy vấn dữ liệu giám sát.

### 2.2. Kiểm tra hoạt động

Các nội dung đã kiểm tra:

- Truy cập được giao diện Grafana trên VM1.
- Dịch vụ Grafana hoạt động.
- Grafana kết nối với Prometheus.
- Prometheus hiển thị các target giám sát.
- Các máy chủ được giám sát có thể cung cấp dữ liệu thông qua Node Exporter.

## 3. Xây dựng dashboard CPU/RAM

### 3.1. Phạm vi giám sát

Dashboard có tên **Linux Server Monitoring**, sử dụng để theo dõi các máy chủ:

| Máy chủ | Vai trò |
|---|---|
| VM1 – vm-monitoring | Máy chủ Monitoring |
| VM2 – vm-web | Máy chủ Web |
| VM3 – vm-db | Máy chủ Database |

### 3.2. Tổ chức lựa chọn máy chủ

Dashboard sử dụng biến `$server` để lựa chọn máy chủ cần giám sát.

Các truy vấn sử dụng nhãn `host` để lọc dữ liệu theo máy chủ được chọn. Nhờ đó, người quản trị có thể theo dõi từng máy chủ trên cùng một dashboard mà không cần tạo dashboard riêng cho từng máy.

### 3.3. Các thông số giám sát

| Nhóm thông số | Nội dung |
|---|---|
| CPU Usage | Phần trăm sử dụng CPU |
| RAM Usage | Phần trăm sử dụng RAM |
| Disk Usage | Dung lượng ổ đĩa đã sử dụng |
| Network Usage | Lưu lượng mạng |
| CPU Performance | Biểu đồ hiệu năng CPU |
| Memory Performance | Biểu đồ hiệu năng bộ nhớ |
| Network Traffic | Lưu lượng nhận và gửi dữ liệu |
| System Status | Trạng thái máy chủ |
| Uptime | Thời gian hoạt động |

Dashboard sử dụng PromQL để truy vấn dữ liệu từ Prometheus. Đối với biểu đồ CPU, sử dụng `rate(...[5m])` nhằm làm mượt dữ liệu hiển thị.

### 3.4. Kết quả

- Đã xây dựng dashboard Linux Server Monitoring.
- Có thể lựa chọn máy chủ thông qua biến `$server`.
- Các panel sử dụng nhãn `host` để lọc dữ liệu.
- Đã kiểm tra dữ liệu CPU, RAM và các thông số liên quan trên các máy chủ.

## 4. Nghiên cứu tổ chức dashboard Multi-Site/Multi-Cluster

### 4.1. Khái niệm

**Multi-Site:** Mô hình giám sát nhiều địa điểm hoặc trung tâm dữ liệu khác nhau. Mỗi địa điểm có thể có nhiều máy chủ và dịch vụ riêng.

**Multi-Cluster:** Mô hình giám sát nhiều cụm máy chủ, chẳng hạn nhiều Kubernetes Cluster hoặc nhiều cụm hạ tầng độc lập.

Trong hệ thống thực tế, người quản trị cần có khả năng quan sát tổng quan toàn hệ thống, sau đó đi sâu vào từng địa điểm, cụm máy chủ và máy chủ cụ thể.

### 4.2. Mô hình tổ chức dashboard đề xuất

Đề xuất tổ chức theo ba cấp:

1. **Overview Dashboard:** Hiển thị tình trạng tổng thể của toàn hệ thống.
2. **Site/Cluster Dashboard:** Hiển thị thông tin theo từng địa điểm hoặc cụm máy chủ.
3. **Server Dashboard:** Hiển thị chi tiết CPU, RAM, Disk, Network và trạng thái từng máy chủ.

Sơ đồ phân cấp:

```text
Monitoring Overview
│
├── Site A
│   ├── Cluster A1
│   │   ├── Server 01
│   │   └── Server 02
│   └── Cluster A2
│       └── Server 03
│
└── Site B
    ├── Cluster B1
    │   ├── Server 04
    │   └── Server 05
    └── Cluster B2
        └── Server 06
```

### 4.3. Đề xuất áp dụng vào hệ thống hiện tại

Với hệ thống đang triển khai gồm VM1, VM2 và VM3, có thể áp dụng cách tổ chức nhãn dữ liệu thống nhất:

| Nhãn | Ý nghĩa | Ví dụ |
|---|---|---|
| `site` | Địa điểm triển khai | site-a |
| `cluster` | Cụm máy chủ | cluster-01 |
| `host` | Tên máy chủ | vm-monitoring |
| `environment` | Môi trường | Server |

Các nhãn này giúp phân loại dữ liệu và hỗ trợ tạo biến lựa chọn trong Grafana.

Trong giai đoạn hiện tại, dashboard tập trung vào việc lựa chọn từng máy chủ bằng nhãn `host`. Khi hệ thống mở rộng thêm địa điểm hoặc cụm máy chủ, có thể bổ sung biến `site` và `cluster` để lọc dữ liệu theo từng cấp.

**Lưu ý:** Đây là mô hình tổ chức được đề xuất từ kết quả tìm hiểu, chưa phải cấu hình triển khai Multi-Site/Multi-Cluster thực tế.

## 5. Lưu trữ cấu hình và minh chứng

Các tài nguyên được chuẩn bị để đưa vào repository:

| Nội dung | Đường dẫn |
|---|---|
| Dashboard JSON | `monitoring/grafana/dashboards/linux-server-monitoring.json` |
| Data Source provisioning | `monitoring/grafana/provisioning/datasources/prometheus.yml` |
| Ảnh minh chứng | `monitoring/evidence/12-05-2026/` |
| Báo cáo công việc | `docs/contributions/n3-3c-scrum-58-grafana.md` |

File dashboard JSON đã được sao chép vào repository và kiểm tra cú pháp bằng PowerShell `ConvertFrom-Json`, không phát hiện lỗi.

File Data Source provisioning có sẵn được giữ nguyên, không chỉnh sửa trong quá trình chuẩn bị tài liệu.

## 6. Kết luận

Đã thực hiện các nội dung chính của công việc SCRUM-58:

- Chuẩn bị dashboard Grafana trên VM1.
- Kết nối Grafana với Prometheus.
- Xây dựng dashboard giám sát CPU/RAM và các thông số hệ thống cho ba máy chủ.
- Chuẩn bị file JSON dashboard và ảnh minh chứng để lưu trữ trong repository.
- Nghiên cứu và đề xuất mô hình tổ chức dashboard theo hướng Multi-Site/Multi-Cluster.

Báo cáo được tổng hợp để gửi Nhóm 1 tham khảo và sử dụng làm cơ sở đầu vào cho công việc RD-1.