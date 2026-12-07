# TUẦN 5 – KIỂM TRA VM2, TỔNG HỢP HỆ THỐNG TAILSCALE VÀ ĐỒNG BỘ THỜI GIAN 3 MÁY ẢO

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Nhóm thực hiện:** Nhóm 2

**Thành viên thực hiện:** Mai Trần Thu Sương

**Máy ảo phụ trách:** VM2 – Web Server

**Thời gian thực hiện:** 30/11/2026 – 05/12/2026

## 1. Giới thiệu

Trong tuần 5, công việc tập trung vào việc kiểm tra hoạt động của VM2 – Web Server sau khi hoàn thành triển khai Nginx và Prometheus Node Exporter ở tuần trước. Đồng thời, phối hợp với thành viên phụ trách VM1 để kiểm tra khả năng kết nối giữa các máy ảo thông qua Tailscale và xác nhận VM2 được Prometheus giám sát với trạng thái `UP`.

Bên cạnh đó, nhóm thực hiện kiểm tra và đồng bộ thời gian trên cả ba máy ảo VM1, VM2 và VM3. Nội dung kiểm tra bao gồm ngày giờ hệ thống, múi giờ, dịch vụ đồng bộ thời gian, trạng thái NTP, nguồn máy chủ NTP và trạng thái hoạt động của Chrony.

Ngoài các công việc kiểm tra kỹ thuật, nhóm tiến hành tổng hợp thông tin về Tailscale, địa chỉ IP và các endpoint giám sát đang sử dụng trong hệ thống. Đồng thời, tìm hiểu các thành phần cơ bản của Trung tâm dữ liệu (Data Center), các thông số cần giám sát và chuẩn bị tài liệu hình ảnh phục vụ nội dung nghiên cứu RD-1 của Nhóm 1.

## 2. Mục tiêu

- Kiểm tra và đảm bảo VM2 – Web Server hoạt động ổn định.
- Kiểm tra trạng thái hoạt động của dịch vụ Nginx trên VM2.
- Kiểm tra Node Exporter và xác nhận dịch vụ đang hoạt động tại cổng TCP 9100.
- Kiểm tra kết nối Tailscale giữa các máy ảo.
- Kiểm tra khả năng truy cập VM2 từ VM1 thông qua địa chỉ Tailscale.
- Phối hợp với thành viên phụ trách VM1 xác nhận VM2 xuất hiện trên Prometheus với trạng thái `UP`.
- Kiểm tra ngày giờ, múi giờ và trạng thái đồng bộ thời gian trên VM1, VM2 và VM3.
- Kiểm tra dịch vụ Chrony, thông tin đồng bộ NTP và các nguồn máy chủ NTP.
- Tổng hợp địa chỉ Tailscale và endpoint của các dịch vụ trong hệ thống.
- Nghiên cứu các thành phần hạ tầng Data Center và các thông số cần giám sát.
- Chuẩn bị hình ảnh, tài liệu và nguồn tham khảo phục vụ nội dung RD-1.

## 3. Môi trường triển khai

### 3.1. Tổng quan các máy ảo

Hệ thống gồm ba máy ảo được phân chia theo chức năng:

| Máy ảo | Vai trò | Các thành phần chính |
|---|---|---|
| VM1 | Monitoring Server | Prometheus, Grafana, Node Exporter, Alertmanager |
| VM2 | Web Server | Nginx, Prometheus Node Exporter |
| VM3 | Database Server | MySQL, Node Exporter, MySQL Exporter |

### 3.2. Thông tin địa chỉ IP Tailscale

Tailscale được sử dụng để tạo kết nối mạng riêng giữa các máy ảo, hỗ trợ truy cập dịch vụ khi các máy được triển khai trên những máy tính vật lý khác nhau.

| Máy ảo | Địa chỉ IP Tailscale |
|---|---|
| VM1 – Monitoring Server | `100.88.182.70` |
| VM2 – Web Server | `100.96.202.53` |
| VM3 – Database Server | `100.75.248.109` |

### 3.3. Các dịch vụ và cổng sử dụng

| Máy ảo | Dịch vụ | Cổng | Chức năng |
|---|---|---:|---|
| VM1 | Prometheus | 9090 | Thu thập và truy vấn Metrics |
| VM1 | Grafana | 3000 | Hiển thị Dashboard giám sát |
| VM1 | Node Exporter | 9100 | Cung cấp Metrics của VM1 |
| VM1 | Alertmanager | 9093 | Tiếp nhận và xử lý thông báo cảnh báo |
| VM2 | Nginx | 80 | Cung cấp dịch vụ Web |
| VM2 | Node Exporter | 9100 | Cung cấp Metrics của VM2 |
| VM3 | Node Exporter | 9100 | Cung cấp Metrics của VM3 |
| VM3 | MySQL Exporter | 9104 | Cung cấp Metrics của MySQL |

## 4. Kiểm tra hoạt động VM2 – Web Server 

### 4.1. Kiểm tra trạng thái hoạt động của VM2

Sau khi hoàn thành triển khai Nginx và Node Exporter ở tuần 4, tiến hành kiểm tra lại VM2 để đảm bảo máy chủ vẫn hoạt động bình thường.

Kiểm tra địa chỉ IP và các giao diện mạng bằng lệnh:

```bash
ip -br a
```

Lệnh này hiển thị các giao diện mạng, trạng thái hoạt động và địa chỉ IP hiện tại của VM2.


### 4.2. Kiểm tra trạng thái dịch vụ Nginx

Tiến hành kiểm tra dịch vụ Nginx bằng lệnh:

```bash
sudo systemctl status nginx
```

Kết quả kiểm tra thực tế :

```text
Active: active (running)
```

Trạng thái này cho biết dịch vụ Nginx đang hoạt động bình thường trên VM2.

### 4.3. Kiểm tra trạng thái Node Exporter

Node Exporter là thành phần thu thập các thông số tài nguyên hệ thống trên VM2 và cung cấp dữ liệu cho Prometheus.

Thực hiện kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status prometheus-node-exporter
```

Kết quả kiểm tra thực tế :

```text
Active: active (running)
```

Tiến hành kiểm tra cổng TCP 9100:

```bash
sudo ss -lntp | grep 9100
```

Kết quả kiểm tra thực tế ghi nhận Node Exporter đang lắng nghe trên cổng:

```text
*:9100
```

Điều này xác nhận tiến trình Node Exporter đang mở cổng 9100 để tiếp nhận yêu cầu truy cập dữ liệu Metrics.

### 4.4. Kiểm tra dữ liệu Metrics trên VM2

Sau khi xác nhận dịch vụ Node Exporter đang hoạt động, tiến hành kiểm tra endpoint Metrics ngay trên VM2.

Thực hiện lệnh:

```bash
curl http://localhost:9100/metrics | head
```

Lệnh này gửi yêu cầu HTTP đến endpoint `/metrics` tại cổng 9100 và hiển thị một số dòng dữ liệu đầu tiên.

Nếu hệ thống trả về các dòng Metrics, điều đó chứng minh Node Exporter đang cung cấp dữ liệu tài nguyên của máy chủ.

Các dữ liệu được cung cấp bao gồm thông tin CPU, RAM, ổ đĩa, mạng và các thông số hoạt động khác của hệ điều hành.

### 4.5. Kiểm tra kết nối Tailscale trên VM2

Tailscale được sử dụng để kết nối VM2 với các máy ảo còn lại thông qua mạng riêng.

Tiến hành kiểm tra trạng thái kết nối bằng lệnh:

```bash
tailscale status
```

Lệnh này hiển thị danh sách các thiết bị trong mạng Tailscale, địa chỉ IP và trạng thái kết nối của từng thiết bị.

Địa chỉ Tailscale của VM2:

```text
100.96.202.53
```

Tiến hành kiểm tra trạng thái dịch vụ Tailscale:

```bash
sudo systemctl status tailscaled
```

Kết quả kiểm tra giúp xác nhận dịch vụ Tailscale trên VM2 đang hoạt động.

### 4.6. Kiểm tra khả năng truy cập VM2 từ VM1

Sau khi kiểm tra Tailscale trên VM2, phối hợp với thành viên phụ trách VM1 để kiểm tra khả năng kết nối và truy cập dịch vụ Node Exporter từ Monitoring Server.

 Kiểm tra khả năng truy cập dữ liệu Metrics:

```bash
curl http://100.96.202.53:9100/metrics | head
```

Kết quả kiểm tra thực tế ghi nhận VM1 truy cập thành công
endpoint Node Exporter trên VM2 thông qua địa chỉ Tailscale
100.96.202.53:9100 và nhận được dữ liệu Metrics.

Điều này xác nhận kết nối giữa VM1 và VM2 hoạt động bình thường
và VM1 có thể truy cập dữ liệu giám sát do VM2 cung cấp.

### 4.7. Phối hợp kiểm tra Target VM2 trên Prometheus

Sau khi kiểm tra kết nối từ VM1 đến VM2, phối hợp với thành viên Phi phụ trách VM1 để kiểm tra trạng thái giám sát của VM2 trên giao diện Prometheus.

Truy cập giao diện Prometheus trên VM1:

```text
http://100.88.182.70:9090
```

Chọn mục **Status → Targets** để kiểm tra danh sách các Target đang được Prometheus thu thập dữ liệu.

Tiến hành kiểm tra Target tương ứng với VM2.

Trạng thái cần xác nhận:

```text
UP
```

Ý nghĩa:

- `UP`: Prometheus có thể kết nối đến endpoint của Node Exporter và thu thập dữ liệu thành công.
- `DOWN`: Prometheus không thể truy cập endpoint hoặc không nhận được dữ liệu từ Target.

Kết quả phối hợp kiểm tra ghi nhận VM2 xuất hiện trên Prometheus với trạng thái `UP`.

Lưu ý: Hình ảnh minh chứng số 09 được chụp trước khi cập nhật
tên Job trong cấu hình Prometheus. 
Theo cấu hình Prometheus được cập nhật trong Pull Request liên quan đến nhiệm vụ SCRUM-40, Target VM2 sử dụng nhãn job="node" và host="vm-web". Cấu hình này giúp phân biệt Target VM2 trong hệ thống giám sát.

## 5. Kiểm tra và đồng bộ thời gian trên VM1, VM2 và VM3 

### 5.1. Mục đích

Trong hệ thống giám sát gồm nhiều máy ảo, việc đồng bộ thời gian có vai trò quan trọng trong quá trình ghi nhận và đối chiếu dữ liệu.

Nếu thời gian giữa các máy ảo không thống nhất, thông tin nhật ký hệ thống, thời điểm phát sinh cảnh báo và dữ liệu giám sát có thể khó đối chiếu chính xác.

Vì vậy, tiến hành kiểm tra thời gian trên cả ba máy ảo VM1, VM2 và VM3. Mỗi máy thực hiện sáu nội dung kiểm tra nhằm xác định trạng thái thời gian và hoạt động của dịch vụ Chrony.

### 5.2. Kiểm tra ngày giờ hệ thống

Thực hiện trên từng máy ảo:

```bash
date
```

Lệnh `date` hiển thị ngày, giờ hiện tại theo múi giờ đang được cấu hình trên hệ điều hành.

Mục đích:

- Kiểm tra ngày hiện tại của máy ảo.
- Kiểm tra giờ hệ thống.
- Đối chiếu thời gian giữa VM1, VM2 và VM3.

### 5.3. Kiểm tra múi giờ và trạng thái đồng bộ

Thực hiện lệnh:

```bash
timedatectl
```

Lệnh này hiển thị các thông tin liên quan đến thời gian và cấu hình đồng hồ hệ thống.

Các thông tin cần chú ý:

| Thông tin | Ý nghĩa |
|---|---|
| Local time | Thời gian địa phương |
| Universal time | Thời gian UTC |
| Time zone | Múi giờ đang sử dụng |
| System clock synchronized | Trạng thái đồng bộ đồng hồ hệ thống |
| NTP service | Trạng thái dịch vụ đồng bộ thời gian |

Đối với máy chủ đặt tại Việt Nam, múi giờ địa phương cần sử dụng là:

```text
Asia/Ho_Chi_Minh
```

Thời gian Việt Nam là UTC+7. Vì vậy, thời gian hiển thị ở mục `Universal time` sẽ chậm hơn thời gian địa phương 7 giờ.

Cần phân biệt thời gian UTC và thời gian địa phương để tránh nhầm lẫn khi kiểm tra kết quả.

### 5.4. Kiểm tra dịch vụ đồng bộ thời gian

Thực hiện lệnh:

```bash
systemctl list-units --type=service --all | grep -Ei 'chrony|ntp|timesync'
```

Lệnh này lọc danh sách các dịch vụ liên quan đến đồng bộ thời gian trên hệ thống.

Mục đích:

- Xác định dịch vụ đồng bộ thời gian đang được sử dụng.
- Kiểm tra dịch vụ Chrony hoặc các dịch vụ NTP liên quan.
- Xác định trạng thái hoạt động của dịch vụ.

Trong hệ thống, Chrony được sử dụng để hỗ trợ đồng bộ thời gian giữa máy chủ và nguồn NTP.

### 5.5. Kiểm tra thông tin đồng bộ NTP

Thực hiện lệnh:

```bash
chronyc tracking
```

Lệnh này hiển thị thông tin chi tiết về trạng thái đồng bộ thời gian của Chrony.

Các thông tin cần quan sát:

| Thông tin | Ý nghĩa |
|---|---|
| Reference ID | Nguồn thời gian đang được sử dụng |
| Stratum | Cấp độ của nguồn thời gian |
| Ref time | Thời điểm nhận mẫu tham chiếu gần nhất |
| System time | Độ sai lệch giữa đồng hồ hệ thống và nguồn tham chiếu |
| Last offset | Độ lệch trong lần đo gần nhất |
| Leap status | Trạng thái đồng bộ thời gian |

Leap status: Normal cho biết trạng thái leap second bình thường. Để đánh giá khả năng đồng bộ, cần kết hợp thông tin nguồn thời gian được lựa chọn, độ lệch thời gian và kết quả chronyc tracking.


### 5.6. Kiểm tra các nguồn máy chủ NTP

Thực hiện lệnh:

```bash
chronyc sources -v
```

Lệnh này hiển thị danh sách các nguồn thời gian mà Chrony đang sử dụng hoặc theo dõi.

Các ký hiệu thường gặp:

| Ký hiệu | Ý nghĩa |
|---|---|
| `^*` | Nguồn thời gian đang được lựa chọn |
| `^+` | Nguồn thời gian được kết hợp sử dụng |
| `^-` | Nguồn được theo dõi nhưng không được chọn |
| `^?` | Nguồn chưa thể sử dụng hoặc chưa có phản hồi hợp lệ |

Thông qua kết quả, có thể xác định nguồn NTP đang được lựa chọn và tình trạng kết nối đến máy chủ thời gian.

### 5.7. Kiểm tra trạng thái hoạt động Chrony

Thực hiện lệnh:

systemctl status chrony --no-pager

Lệnh này hiển thị trạng thái hoạt động của dịch vụ Chrony mà không cần mở giao diện phân trang.

Kết quả kiểm tra thực tế trên cả VM1, VM2 và VM3 đều ghi nhận dịch vụ Chrony có trạng thái:

Active: active (running)

Kết quả này xác nhận dịch vụ Chrony đang hoạt động trên cả ba máy ảo.

### 5.8. Tổng hợp kết quả đồng bộ thời gian

Kết quả đối chiếu từ `timedatectl`, `chronyc tracking` và `chronyc sources -v` trên ba máy ảo:

| Máy ảo | Múi giờ | Đồng bộ | Nguồn NTP | Độ lệch |
|---|---|---|---|---|
| VM1 | `Asia/Ho_Chi_Minh` | Yes | `ntp-nts-3.ps5.canonical.com` | Chậm 0,000195037 giây |
| VM2 | `Asia/Ho_Chi_Minh` | Yes | `ntp-nts-3.ps5.canonical.com` | Chậm 0,000179613 giây |
| VM3 | `Asia/Ho_Chi_Minh` | Yes | `ntp-nts-2.ps5.canonical.com` | Chậm 0,000000003 giây |

Cả ba máy ảo đều sử dụng múi giờ Việt Nam và có trạng thái đồng bộ `Yes`. Theo kết quả kiểm tra, VM1 và VM2 đang sử dụng nguồn NTP `ntp-nts-3.ps5.canonical.com`, trong khi VM3 sử dụng nguồn NTP `ntp-nts-2.ps5.canonical.com`. Độ lệch thời gian được ghi nhận trong kết quả `chronyc tracking` trên cả ba máy đều rất nhỏ, cho thấy hệ thống đã đồng bộ thời gian ổn định.

## 6. Tổng hợp Tailscale và các endpoint giám sát

### 6.1. Vai trò của Tailscale trong hệ thống

Tailscale được sử dụng để kết nối các máy ảo VM1, VM2 và VM3 thông qua mạng riêng.

Việc sử dụng Tailscale giúp các máy ảo có thể truy cập dịch vụ của nhau thông qua địa chỉ IP riêng, không phụ thuộc vào việc các máy có đang nằm trên cùng một mạng Host-only hay không.

Trong hệ thống:

- VM1 đảm nhiệm chức năng Monitoring Server.
- VM2 cung cấp dịch vụ Web và Node Exporter.
- VM3 cung cấp dịch vụ Database và các Exporter phục vụ giám sát.

Thông qua Tailscale, VM1 có thể truy cập các endpoint Metrics của VM2 và VM3 để phục vụ quá trình thu thập dữ liệu bằng Prometheus.

### 6.2. Tổng hợp endpoint của hệ thống

| Máy ảo | Dịch vụ | Endpoint |
|---|---|---|
| VM1 | Prometheus | `100.88.182.70:9090` |
| VM1 | Grafana | `100.88.182.70:3000` |
| VM1 | Node Exporter | `localhost:9100(truy cập nội bộ VM1)` |
| VM1 | Alertmanager | `100.88.182.70:9093` |
| VM2 | Nginx | `100.96.202.53:80` |
| VM2 | Node Exporter | `100.96.202.53:9100` |
| VM3 | Node Exporter | `100.75.248.109:9100` |
| VM3 | MySQL Exporter | `100.75.248.109:9104` |

Các endpoint trên được sử dụng để xác định địa chỉ truy cập các dịch vụ tương ứng trong hệ thống.

Đối với Node Exporter và MySQL Exporter, Prometheus sử dụng endpoint tương ứng để thu thập dữ liệu Metrics.

Đối với Prometheus và Grafana, người quản trị có thể truy cập giao diện thông qua địa chỉ IP Tailscale của VM1.

### 6.3. Nhận xét về khả năng hoạt động của hệ thống

Tailscale đóng vai trò kết nối các máy ảo, trong khi Prometheus đảm nhiệm việc thu thập dữ liệu và Grafana hỗ trợ trực quan hóa thông tin giám sát.

Nếu VM1 ngừng hoạt động, giao diện Prometheus và Grafana sẽ
không thể truy cập. Đồng thời, hoạt động thu thập dữ liệu,
đánh giá điều kiện cảnh báo và gửi thông báo cảnh báo thông qua
Alertmanager cũng bị gián đoạn.

Theo thiết kế tại tài liệu `docs/design/architecture-and-alert-flow.md` (Pull Request #36, liên quan đến Jira SCRUM-65 – Kiến trúc hệ thống và luồng cảnh báo), bộ Heartbeat độc lập chạy trên VM2 được thiết kế để phát hiện tình trạng VM1 mất kết nối và gửi thông báo trực tiếp đến Telegram. Cơ chế này giúp duy trì khả năng cảnh báo khi Monitoring Server VM1 ngừng hoạt động, không phụ thuộc hoàn toàn vào Alertmanager trên VM1.

Nếu VM2 ngừng hoạt động, dịch vụ Nginx và Node Exporter trên VM2 sẽ không thể truy cập. VM1 và VM3 vẫn có thể hoạt động độc lập.

Nếu VM3 ngừng hoạt động, dịch vụ Database và các Exporter trên VM3 sẽ không thể truy cập. VM1 và VM2 vẫn có thể tiếp tục hoạt động.

Việc phân chia vai trò giữa các máy ảo giúp xác định phạm vi ảnh hưởng khi xảy ra sự cố và hỗ trợ quá trình kiểm tra hệ thống.

## 7. Nghiên cứu các thành phần hạ tầng Data Center phục vụ RD-1

### 7.1. Khái niệm Data Center

Data Center (Trung tâm dữ liệu) là cơ sở hạ tầng chuyên dụng được xây dựng để lưu trữ, vận hành, quản lý và bảo vệ các hệ thống công nghệ thông tin.

Một Data Center thường bao gồm máy chủ, thiết bị lưu trữ, thiết bị mạng và các hệ thống hỗ trợ như nguồn điện, làm mát và giám sát môi trường.

Data Center đóng vai trò quan trọng trong việc vận hành các dịch vụ trực tuyến, hệ thống ngân hàng, thương mại điện tử, điện toán đám mây và nhiều ứng dụng khác.

### 7.2. Các thành phần chính trong Data Center

**a. Hệ thống điện**

Bao gồm UPS, PDU, máy phát điện dự phòng và hệ thống phân phối điện.

Chức năng chính là cung cấp nguồn điện ổn định và duy trì hoạt động của thiết bị khi xảy ra sự cố nguồn điện.

Các thông số có thể giám sát:

- Điện áp và dòng điện.
- Công suất tiêu thụ.
- Tải của PDU.
- Trạng thái pin UPS.
- Trạng thái hoạt động của máy phát điện.

**b. Hệ thống làm mát**

Bao gồm điều hòa chính xác, hệ thống thông gió và các cảm biến nhiệt độ, độ ẩm.

Hệ thống này giúp duy trì điều kiện môi trường phù hợp cho các thiết bị công nghệ thông tin.

Các thông số có thể giám sát:

- Nhiệt độ phòng máy.
- Nhiệt độ tại cửa hút gió của thiết bị.
- Độ ẩm môi trường.
- Trạng thái điều hòa.
- Tốc độ quạt làm mát.

**c. Hệ thống tủ Rack**

Tủ Rack được sử dụng để lắp đặt và tổ chức các thiết bị như máy chủ, Switch, Router và thiết bị lưu trữ.

Các thông số có thể giám sát:

- Nhiệt độ và độ ẩm trong khu vực Rack.
- Tải điện của tủ Rack.
- Trạng thái PDU.
- Trạng thái cửa tủ.
- Số lượng đơn vị Rack còn trống.

**d. Hệ thống mạng**

Bao gồm Router, Switch, Firewall và các thiết bị kết nối mạng.

Hệ thống mạng đảm bảo khả năng trao đổi dữ liệu giữa các máy chủ, thiết bị và người dùng.

Các thông số có thể giám sát:

- Trạng thái hoạt động của thiết bị.
- Trạng thái các cổng mạng.
- Lưu lượng dữ liệu vào và ra.
- Băng thông sử dụng.
- Độ trễ mạng.
- Tỷ lệ mất gói tin và lỗi giao diện mạng.

**e. Hệ thống máy chủ**

Máy chủ là thành phần xử lý và cung cấp tài nguyên cho các dịch vụ, ứng dụng và hệ thống lưu trữ.

Các thông số có thể giám sát:

- Mức sử dụng CPU.
- Dung lượng RAM.
- Dung lượng ổ đĩa.
- Hoạt động đọc/ghi dữ liệu.
- Lưu lượng mạng.
- Nhiệt độ và trạng thái phần cứng.

### 7.3. Tầm quan trọng của việc giám sát Data Center

Việc giám sát các thành phần trong Data Center giúp người quản trị phát hiện sớm những bất thường có thể ảnh hưởng đến hoạt động của hệ thống.

Một số tình huống cần giám sát:

- Nhiệt độ phòng máy tăng cao có thể ảnh hưởng đến thiết bị.
- UPS gặp sự cố có thể làm gián đoạn nguồn điện.
- Switch mất kết nối có thể ảnh hưởng đến hoạt động truyền dữ liệu.
- Máy chủ sử dụng CPU hoặc RAM quá cao có thể làm giảm hiệu năng.
- Dung lượng ổ đĩa gần đầy có thể ảnh hưởng đến việc lưu trữ dữ liệu.

Thông qua hệ thống giám sát, người quản trị có thể theo dõi trạng thái thiết bị, tài nguyên và môi trường hoạt động, từ đó phát hiện sự cố và xử lý kịp thời.

### 7.4. Chuẩn bị tài liệu phục vụ RD-1

Sau khi tìm hiểu các thành phần hạ tầng Data Center, tiến hành tổng hợp nội dung, hình ảnh minh họa và nguồn tham khảo để phục vụ phần nghiên cứu RD-1 của Nhóm 1.

Các nội dung hình ảnh được tập trung gồm:

- Hệ thống nguồn điện: UPS, PDU và máy phát điện dự phòng.
- Hệ thống làm mát và điều hòa chính xác.
- Tủ Rack và cách bố trí thiết bị.
- Thiết bị mạng: Router, Switch và Firewall.
- Máy chủ vật lý và các thành phần phần cứng.


## 8. Kết quả thực hiện

Sau quá trình thực hiện các nhiệm vụ trong tuần 5, ghi nhận các kết quả sau:

**Đối với VM2 – Web Server:**

- Đã kiểm tra tình trạng hoạt động của VM2.
- Đã kiểm tra trạng thái dịch vụ Nginx.
- Đã kiểm tra trạng thái hoạt động của Node Exporter.
- Đã xác nhận Node Exporter đang lắng nghe trên cổng TCP 9100.
- Đã kiểm tra dữ liệu Metrics do Node Exporter cung cấp.

**Đối với kết nối và hệ thống giám sát:**

- Đã kiểm tra trạng thái kết nối Tailscale.
- Đã kiểm tra khả năng truy cập VM2 từ VM1 thông qua địa chỉ Tailscale.
- Đã xác nhận VM1 có thể truy cập endpoint Node Exporter trên VM2.
- Đã phối hợp với thành viên Phi kiểm tra VM2 trên Prometheus và ghi nhận trạng thái Target `UP`.

**Đối với đồng bộ thời gian:**


- Đã thực hiện kiểm tra đồng bộ thời gian trên cả ba máy ảo VM1, VM2 và VM3.

- Đã kiểm tra ngày giờ hệ thống, múi giờ, trạng thái dịch vụ đồng bộ thời gian và dịch vụ Chrony trên từng máy ảo.

- Đã kiểm tra thông tin đồng bộ NTP, nguồn máy chủ thời gian và trạng thái hoạt động của Chrony.

- Cả ba máy ảo VM1, VM2 và VM3 đều đã đồng bộ thời gian thành công.

- Thời gian hệ thống và múi giờ trên cả ba máy ảo đã được cấu hình phù hợp với múi giờ Việt Nam (UTC+7).

**Đối với nghiên cứu Data Center:**

- Đã tìm hiểu khái niệm và chức năng của Data Center.
- Đã tổng hợp các thành phần hạ tầng chính.
- Đã xác định những thông số quan trọng cần giám sát.
- Đã chuẩn bị hình ảnh và nguồn tham khảo phục vụ nội dung RD-1 của Nhóm 1.

## 9. Danh mục hình ảnh minh chứng

### 9.1. Hình ảnh kiểm tra VM2 – Web Server (Hình 01–09)

**Thư mục lưu ảnh:** `infra/evidence/4-12-2026/vm2-week-05/`

| STT | Tên hình ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm2-check-ip-address.png` | Kiểm tra địa chỉ IP và trạng thái các giao diện mạng VM2 bằng lệnh `ip -br a` |
| 02 | `02-vm2-nginx-service-status.png` | Kiểm tra trạng thái hoạt động của dịch vụ Nginx |
| 03 | `03-vm2-node-exporter-service-status.png` | Kiểm tra trạng thái hoạt động của dịch vụ Node Exporter |
| 04 | `04-vm2-node-exporter-port-9100.png` | Kiểm tra Node Exporter đang lắng nghe trên cổng TCP 9100 |
| 05 | `05-vm1-check-vm2-metrics-9100.png` | VM1 kiểm tra dữ liệu Metrics của VM2 qua cổng 9100 |
| 06 | `06-vm2-tailscale-status.png` | Kiểm tra danh sách thiết bị và địa chỉ IP trong mạng Tailscale |
| 07 | `07-vm2-tailscaled-service-status.png` | Kiểm tra trạng thái hoạt động của dịch vụ Tailscale |
| 08 | `08-vm1-access-vm2-metrics.png` | Kiểm tra VM1 truy cập endpoint Metrics của VM2 thông qua Tailscale |
| 09 | `09-vm2-prometheus-target-up.png` | Kiểm tra Target VM2 hiển thị trạng thái UP trên giao diện Prometheus |

### 9.2. Hình ảnh kiểm tra thời gian VM1 (Hình 10-15)

**Thư mục lưu ảnh:** `infra/evidence/4-12-2026/vm2-week-05/`

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 10 | `10-vm1-date.png` | Kiểm tra ngày giờ hệ thống |
| 11 | `11-vm1-timedatectl.png` | Kiểm tra múi giờ và trạng thái đồng bộ |
| 12| `12-vm1-time-service.png` | Kiểm tra dịch vụ đồng bộ thời gian |
| 13 | `13-vm1-chrony-tracking.png` | Kiểm tra thông tin đồng bộ NTP |
| 14 | `14-vm1-chrony-sources.png` | Kiểm tra các nguồn máy chủ NTP |
| 15 | `15-vm1-chrony-status.png` | Kiểm tra trạng thái hoạt động Chrony |

### 9.3. Hình ảnh kiểm tra thời gian VM2 (Hình 16-21)

**Thư mục lưu ảnh:** `infra/evidence/4-12-2026/vm2-week-05/`

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 16 | `16-vm2-date.png` | Kiểm tra ngày giờ hệ thống |
| 17 | `17-vm2-timedatectl.png` | Kiểm tra múi giờ và trạng thái đồng bộ |
| 18 | `18-vm2-time-service.png` | Kiểm tra dịch vụ đồng bộ thời gian |
| 19 | `19-vm2-chrony-tracking.png` | Kiểm tra thông tin đồng bộ NTP |
| 20 | `20-vm2-chrony-sources.png` | Kiểm tra các nguồn máy chủ NTP |
| 21 | `21-vm2-chrony-status.png` | Kiểm tra trạng thái hoạt động Chrony |

### 9.4. Hình ảnh kiểm tra thời gian VM3 (Hình 22–27)

**Thư mục lưu ảnh:** `infra/evidence/4-12-2026/vm2-week-05/`

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 22 | `22-vm3-date.png` | Kiểm tra ngày giờ hệ thống |
| 23 | `23-vm3-timedatectl.png` | Kiểm tra múi giờ và trạng thái đồng bộ |
| 24 | `24-vm3-time-service.png` | Kiểm tra dịch vụ đồng bộ thời gian |
| 25 | `25-vm3-chrony-tracking.png` | Kiểm tra thông tin đồng bộ NTP |
| 26 | `26-vm3-chrony-sources.png` | Kiểm tra các nguồn máy chủ NTP |
| 27 | `27-vm3-chrony-status.png` | Kiểm tra trạng thái hoạt động Chrony |


## 10. Kết luận

Trong tuần 5, công việc tập trung vào kiểm tra hoạt động của VM2 – Web Server, kết nối giữa các máy ảo và khả năng giám sát VM2 trên Prometheus.

Các dịch vụ Nginx và Node Exporter trên VM2 hoạt động bình thường. Kết nối truy cập Node Exporter từ VM1 thông qua Tailscale được xác nhận và VM2 hiển thị trạng thái `UP` trên Prometheus.

Bên cạnh đó, đã hoàn thành kiểm tra và đồng bộ thời gian trên cả ba máy ảo VM1, VM2 và VM3. Các máy đều sử dụng múi giờ Việt Nam (UTC+7) và đồng bộ thành công với nguồn NTP. 

Ngoài ra, đã tổng hợp thông tin về Tailscale, các endpoint và nghiên cứu những thành phần hạ tầng Data Center nhằm hỗ trợ nội dung RD-1 của Nhóm 1.

Nhìn chung, các công việc đã góp phần kiểm tra hoạt động của VM2, khả năng kết nối và giám sát hệ thống, đồng thời hoàn thiện tài liệu kỹ thuật cho dự án.