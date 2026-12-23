# [N2] SCRUM-121 – Hoàn thiện tài liệu hạ tầng và bảng địa chỉ IP

## 1. Thông tin công việc

| Nội dung | Thông tin |
|---|---|
| Dự án | HKDN Monitoring – N4.7 |
| Nhóm phụ trách | Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm |
| Thành viên thực hiện | Chung Tiểu Phi |
| Thành viên phối hợp | Mai Trần Thu Sương |
| Sprint | Tuần 8 |
| Jira | SCRUM-121 |
| Ngày thực hiện | 21/12/2026 – 22/12/2026 |
| Phạm vi trực tiếp | VM1 và VM3 |
| Phạm vi phối hợp | Tổng hợp thông tin VM2 từ SCRUM-127 |
| Repository baseline | fdfb03d |
| Trạng thái | Đã tổng hợp tài liệu và thống nhất bảng IP chung, chờ review và merge sau PR #94 |

## 2. Mục tiêu và phạm vi

### 2.1. Mục tiêu

- Chuẩn hóa thông tin hạ tầng của các máy chủ trong hệ thống giám sát.
- Hoàn thiện tài liệu cấu hình VM1 và VM3 do Phi phụ trách.
- Tổng hợp bảng địa chỉ IP chung của VM1, VM2 và VM3.
- Đối chiếu địa chỉ mạng, cổng dịch vụ và cấu hình Prometheus.
- Ghi nhận các vấn đề tồn tại phục vụ nghiệm thu, bàn giao, vận hành và bảo trì.

### 2.2. Phân công thực hiện

| Công việc | Người phụ trách | Jira |
|---|---|---|
| Rà soát Monitoring Server VM1 | Chung Tiểu Phi | SCRUM-119 |
| Rà soát Database Server VM3 | Chung Tiểu Phi | SCRUM-120 |
| Tổng hợp tài liệu VM1, VM3 và bảng IP chung | Chung Tiểu Phi | SCRUM-121 |
| Rà soát và cung cấp thông tin VM2 | Mai Trần Thu Sương | SCRUM-127 |

SCRUM-121 không trực tiếp thay đổi cấu hình VM2.

Thông tin VM2 được tiếp nhận từ kết quả kiểm tra thực tế của Sương ngày 22/12/2026 và được đối chiếu với cấu hình giám sát trên VM1.

Không thực hiện triển khai mới, sửa Firewall hoặc thay đổi cấu hình Prometheus trong phạm vi công việc này.

## 3. Cấu hình hạ tầng máy ảo

### 3.1. Bảng tổng hợp tài nguyên

| Thông số | VM1 | VM2 | VM3 |
|---|---|---|---|
| Tên máy chủ | Monitoring Server | Web Server | Database Server |
| Hostname | vm1-monitoring | vm2-webserver | vm3-database |
| Người phụ trách | Chung Tiểu Phi | Mai Trần Thu Sương | Chung Tiểu Phi |
| Nền tảng | VirtualBox | VirtualBox | VirtualBox |
| Hệ điều hành thực tế | Ubuntu 26.04.1 LTS | Ubuntu 26.04.1 LTS | Ubuntu 26.04.1 LTS |
| CPU | 2 vCPU | 2 vCPU | 2 vCPU |
| RAM cấp phát | 4096 MB | 4096 MB | 4096 MB |
| RAM hệ điều hành ghi nhận | 3,3 GiB | 3,3 GiB | 3,3 GiB |
| Dung lượng filesystem gốc `/` | 33 GiB | 14 GiB | 14 GiB |
| Swap | 2,0 GiB | Chưa cung cấp | 2,6 GiB |
| NAT | Có | Có | Có |
| Host-only | Có | Có | Không |
| Tailscale | Có | Có | Có |
| Trạng thái | Đang hoạt động | Đang hoạt động | Đang hoạt động |

Dung lượng filesystem gốc không đồng nghĩa với dung lượng toàn bộ ổ đĩa ảo.

VM2 có ổ đĩa ảo `/dev/sda` dung lượng 30 GiB, filesystem gốc 14 GiB sử dụng LVM và ext4, phân vùng `/boot` 2 GiB.

Dung lượng toàn bộ ổ đĩa ảo VM1 và VM3 không được xác minh lại trong phiên kiểm kê này.

### 3.2. Đối chiếu VirtualBox

Kiểm tra VM1 và VM3 trên máy Windows bằng VBoxManage.

Kết quả:

- VM1 và VM3 đều được cấp 2 vCPU và 4096 MB RAM.
- VM1 sử dụng Adapter 1 NAT và Adapter 2 Host-only.
- VM3 chỉ sử dụng Adapter 1 NAT.
- Hai máy ảo đều ở trạng thái running tại thời điểm kiểm tra.

VirtualBox đang ghi nhận loại hệ điều hành Ubuntu 25.04 đối với VM1 và VM3. Tuy nhiên, kết quả kiểm tra `/etc/os-release` bên trong hai máy ảo xác nhận hệ điều hành thực tế là Ubuntu 26.04.1 LTS.

Thông tin hệ điều hành trong bảng kiểm kê sử dụng kết quả thực tế từ Ubuntu, không sử dụng giá trị phân loại của VirtualBox.

![Cấu hình tài nguyên và mạng VirtualBox](../../infra/evidence/21-12-2026/SCRUM-121/01-virtualbox-resource-and-network-configuration.png)

## 4. Bảng địa chỉ IP chung

### 4.1. Địa chỉ IPv4

| Máy chủ | NAT – enp0s3 | Host-only – enp0s8 | Tailscale – tailscale0 | Default Gateway |
|---|---|---|---|---|
| VM1 | 10.0.2.15/24 | 192.168.56.10/24 | 100.88.182.70/32 | 10.0.2.2 |
| VM2 | 10.0.2.15/24 | 192.168.56.20/24 | 100.96.202.53/32 | 10.0.2.2 |
| VM3 | 10.0.2.15/24 | Không cấu hình | 100.75.248.109/32 | 10.0.2.2 |

### 4.2. Địa chỉ Tailscale IPv6

| Máy chủ | Hostname | Tailscale IPv6 |
|---|---|---|
| VM1 | vm1-monitoring | fd7a:115c:a1e0::b32b:b647/128 |
| VM2 | vm2-webserver | fd7a:115c:a1e0::122b:ca37/128 |
| VM3 | vm3-database | fd7a:115c:a1e0::342b:f86e/128 |

### 4.3. Mục đích sử dụng các mạng

| Loại mạng | Mục đích |
|---|---|
| NAT | Cung cấp kết nối mạng ra bên ngoài cho máy ảo |
| Host-only | Kết nối máy ảo với máy vật lý trong mạng VirtualBox cục bộ |
| Tailscale IPv4 | Kết nối giám sát và quản trị giữa các máy chủ |
| Tailscale IPv6 | Địa chỉ kết nối IPv6 trong mạng Tailscale |

Địa chỉ Tailscale IPv4 được sử dụng trong cấu hình Prometheus hiện hành để giám sát từ VM1 đến VM2 và VM3.

Việc kiểm kê IPv6 không đồng nghĩa với việc Prometheus đã chuyển sang giám sát qua IPv6.

### 4.4. Rà soát xung đột địa chỉ IP

Ba máy ảo cùng sử dụng địa chỉ NAT 10.0.2.15/24.

Với chế độ NAT riêng của VirtualBox, mỗi máy ảo có môi trường NAT độc lập. Vì vậy, việc trùng địa chỉ NAT không tự nó tạo ra xung đột giữa các máy ảo.

Đối với Host-only:

- VM1: 192.168.56.10/24.
- VM2: 192.168.56.20/24.
- VM3: không cấu hình Host-only.

Không phát hiện địa chỉ Host-only trùng nhau trong bảng kiểm kê. Tuy nhiên, mạng Host-only trên các máy vật lý khác nhau không mặc nhiên là cùng một mạng lớp 2.

Các địa chỉ Tailscale IPv4 và IPv6 của ba máy chủ đều khác nhau.

Kết luận: không phát hiện trùng địa chỉ trong các phạm vi mạng đã tổng hợp. Kết luận này không thay thế việc kiểm tra toàn bộ thiết bị khác trong mạng Tailscale.

## 5. Kiểm kê Monitoring Server VM1

### 5.1. Tài nguyên và cấu hình mạng

Kết quả kiểm tra ngày 21/12/2026:

- Hostname: vm1-monitoring.
- Hệ điều hành: Ubuntu 26.04.1 LTS.
- CPU: 2 vCPU, kiến trúc x86_64.
- RAM khả dụng theo hệ điều hành: khoảng 3,3 GiB.
- Swap: 2,0 GiB.
- Filesystem gốc: 33 GiB.
- Dung lượng sử dụng: 9,8 GiB.
- Dung lượng còn khả dụng: 22 GiB.
- Tỷ lệ sử dụng filesystem gốc: 32%.
- SSH và Tailscale hoạt động bình thường.

![Kiểm kê tài nguyên và mạng VM1](../../infra/evidence/21-12-2026/SCRUM-121/02-vm1-system-and-network-inventory.png)

### 5.2. Danh sách dịch vụ và cổng

| Dịch vụ | Systemd unit | Cổng | Giao thức | Mục đích |
|---|---|---|---|---|
| SSH | ssh | 22 | TCP | Quản trị từ xa |
| Grafana | grafana-server | 3000 | TCP | Hiển thị dashboard |
| Prometheus | prometheus | 9090 | TCP | Thu thập và truy vấn metrics |
| Alertmanager | alertmanager | 9093 | TCP | Tiếp nhận và xử lý cảnh báo |
| Node Exporter | prometheus-node-exporter | 9100 | TCP | Xuất metrics tài nguyên máy chủ |
| Blackbox Exporter | prometheus-blackbox-exporter | 9115 | TCP | Kiểm tra khả năng kết nối và dịch vụ |
| Tailscale | tailscaled | 41641 | UDP | Kết nối mạng Tailscale |

Cổng UDP 41641 được ghi nhận theo cấu hình Tailscale và kết quả rà soát trước đó, không phải kết quả xác minh socket UDP trong ảnh kiểm kê TCP.

Kết quả:

- 7/7 dịch vụ được kiểm tra ở trạng thái active.
- Các cổng TCP chính đang lắng nghe.
- Không có systemd unit ở trạng thái failed.

### 5.3. Chính sách truy cập hiện hành

- UFW: inactive.
- Chính sách IPv4 INPUT mặc định: ACCEPT.
- INPUT chuyển lưu lượng qua chuỗi ts-input của Tailscale.
- Các dịch vụ Monitoring đang lắng nghe trên địa chỉ wildcard hoặc các giao diện tương ứng.

Không kết luận các dịch vụ đã được giới hạn nguồn truy cập đầy đủ chỉ dựa trên trạng thái active hoặc cấu hình Tailscale.

Việc hoàn thiện chính sách bảo mật VM1 được theo dõi trong SCRUM-119 và các công việc liên quan.

![Kiểm kê dịch vụ và cổng VM1](../../infra/evidence/21-12-2026/SCRUM-121/03-vm1-service-and-port-inventory.png)

## 6. Kiểm kê Web Server VM2

### 6.1. Nguồn thông tin

Thông tin VM2 do Mai Trần Thu Sương cung cấp sau khi kiểm tra thực tế ngày 22/12/2026 trong SCRUM-127.

Phi không trực tiếp thực hiện các thao tác quản trị hoặc thay đổi cấu hình VM2.

### 6.2. Tài nguyên

- Hostname: vm2-webserver.
- Hệ điều hành: Ubuntu 26.04.1 LTS.
- CPU: 2 vCPU.
- RAM cấp phát: 4096 MB.
- RAM hệ điều hành ghi nhận: khoảng 3,3 GiB.
- Ổ đĩa ảo: 30 GiB.
- Filesystem gốc: 14 GiB, LVM và ext4.
- Phân vùng `/boot`: 2 GiB.
- NAT, Host-only và Tailscale đã được cấu hình.

### 6.3. Danh sách dịch vụ và cổng

| Dịch vụ | Cổng | Giao thức | Mục đích |
|---|---|---|---|
| SSH | 22 | TCP | Quản trị từ xa |
| Nginx | 80 | TCP | Cung cấp dịch vụ Web |
| Node Exporter | 9100 | TCP | Xuất metrics tài nguyên VM2 |
| Tailscale | 41641 | UDP | Kết nối mạng Tailscale |
| Heartbeat Runner | Không có cổng lắng nghe riêng | Kết nối TCP đi ra | Kiểm tra Alertmanager VM1 qua cổng 9093 |

Heartbeat Runner không yêu cầu mở cổng 9093 trên VM2. Cổng 9093 là cổng dịch vụ Alertmanager trên VM1.

### 6.4. Chính sách truy cập hiện hành

Theo kết quả Sương cung cấp:

- UFW đang inactive.
- Chính sách INPUT mặc định của IPv4 và IPv6 đều là ACCEPT.
- Có sử dụng chuỗi ts-input của Tailscale.
- Nginx lắng nghe TCP 80.
- Node Exporter lắng nghe TCP 9100.
- Chưa phát hiện luật Firewall riêng giới hạn nguồn truy cập hai cổng này.
- Chưa xác minh đầy đủ ACL của Tailscale.

Trong SCRUM-120, kiểm tra từ một máy Windows thuộc mạng Tailscale ngày 21/12/2026 cho thấy cổng 9100 của VM2 có thể được kết nối từ nguồn không phải VM1.

Việc hoàn thiện chính sách truy cập VM2 thuộc phạm vi của thành viên phụ trách VM2 và cần phối hợp với trưởng nhóm.

### 6.5. Tài liệu và minh chứng

Tài liệu hạ tầng VM2 được Sương hoàn thiện trong SCRUM-127
và cập nhật tại PR #94.

- [Báo cáo hạ tầng VM2 tuần 8](https://github.com/MayaThao/hkdn-monitoring/blob/829b7e574b91cd712cc25503e52301c62ac76d57/docs/contributions/n2-vm2-week8-infrastructure.md).
- [Thư mục 15 ảnh minh chứng VM2](https://github.com/MayaThao/hkdn-monitoring/tree/829b7e574b91cd712cc25503e52301c62ac76d57/infra/evidence/week8-vm2-infrastructure).
- [PR #94 - SCRUM-127](https://github.com/MayaThao/hkdn-monitoring/pull/94).
- [Jira SCRUM-127](https://hkdn-monitoring.atlassian.net/browse/SCRUM-127).

Thông tin VM2 đã được Phi và Sương đối chiếu, xác nhận
thống nhất với bảng địa chỉ IP chung của SCRUM-121.

Kết quả phối hợp được ghi nhận tại mục III của PR #94
và phần đối chiếu bảng IP chung trong báo cáo SCRUM-127.

Tại thời điểm cập nhật ngày 22/12/2026, PR #94
đang chờ review và merge.

Theo yêu cầu của trưởng nhóm, PR #93 sẽ được merge
sau khi PR #94 được merge.

## 7. Kiểm kê Database Server VM3

### 7.1. Tài nguyên và cấu hình mạng

Kết quả kiểm tra lại ngày 22/12/2026, lúc 20:06:

- Hostname: vm3-database.
- Hệ điều hành: Ubuntu 26.04.1 LTS.
- CPU: 2 vCPU, kiến trúc x86_64.
- RAM hệ điều hành ghi nhận: khoảng 3,3 GiB.
- Swap: 2,6 GiB.
- Filesystem gốc: 14 GiB.
- Dung lượng sử dụng: 7,2 GiB.
- Dung lượng còn khả dụng: 5,9 GiB.
- Tỷ lệ sử dụng filesystem gốc: 55%.
- SSH và Tailscale ở trạng thái active.

Ảnh minh chứng tài nguyên VM3 được chụp lại ngày 22/12/2026 để thay thế ảnh bị lưu trùng với minh chứng VM1.

![Kiểm kê tài nguyên và mạng VM3](../../infra/evidence/22-12-2026/SCRUM-121/04-vm3-system-and-network-inventory.png)

### 7.2. Danh sách dịch vụ và cổng

| Dịch vụ | Systemd unit | Cổng | Giao thức | Mục đích |
|---|---|---|---|---|
| SSH | ssh | 22 | TCP | Quản trị từ xa |
| MySQL | mysql | 3306 | TCP | Dịch vụ cơ sở dữ liệu |
| MySQL X Protocol | mysql | 33060 | TCP | Giao thức MySQL X |
| Node Exporter | node_exporter | 9100 | TCP | Metrics tài nguyên VM3 |
| MySQL Exporter | mysqld_exporter | 9104 | TCP | Metrics MySQL |
| Tailscale | tailscaled | 41641 | UDP | Kết nối mạng Tailscale |

Cổng UDP 41641 được ghi nhận theo cấu hình Tailscale và luật Firewall, không phải kết quả xác minh socket UDP trong ảnh kiểm kê TCP.

Kết quả kiểm tra ngày 21/12/2026:

- 5/5 dịch vụ được kiểm tra ở trạng thái active.
- MySQL TCP 3306 lắng nghe trên 0.0.0.0.
- MySQL X TCP 33060 chỉ lắng nghe trên 127.0.0.1.
- Node Exporter và MySQL Exporter đang lắng nghe.
- Không có systemd unit ở trạng thái failed.

### 7.3. Chính sách Firewall hiện hành

- UFW: active.
- Chính sách mặc định: deny incoming, allow outgoing.
- SSH được cho phép theo luật UFW hiện hành.
- UFW có các luật cho phép VM1 truy cập 3306, 9100 và 9104.
- Có một luật UFW bổ sung cho phép địa chỉ Tailscale của thành viên kiểm thử Du truy cập 3306.
- Service restrict-mysql-tailscale.service đang enabled tại thời điểm kiểm tra.
- IPv6 chưa có luật giới hạn riêng tương ứng trong chuỗi ts-input.

Các luật UFW không đủ để chứng minh luồng truy cập Tailscale đã được giới hạn đúng yêu cầu.

![Kiểm kê dịch vụ và Firewall VM3](../../infra/evidence/21-12-2026/SCRUM-121/05-vm3-service-and-port-inventory.png)

### 7.4. Phát hiện vấn đề thứ tự luật Firewall

Tại thời điểm 17:02 ngày 21/12/2026, thứ tự luật trong chuỗi ts-input của VM3 được ghi nhận như sau:

1. Luật cho phép lưu lượng loopback.
2. Luật ACCEPT chung cho giao diện tailscale0.
3. Luật ACCEPT TCP 3306 từ VM1.
4. Luật DROP TCP 3306 từ các nguồn Tailscale còn lại.

Luật ACCEPT chung đứng trước luật DROP dành riêng cho MySQL.

Vì vậy, lưu lượng phù hợp với luật ACCEPT chung có thể không đi đến các luật giới hạn MySQL đứng phía sau.

Bộ đếm tại thời điểm kiểm tra:

| Luật | Số gói |
|---|---:|
| ACCEPT chung tailscale0 | 12613 |
| ACCEPT TCP 3306 từ VM1 | 0 |
| DROP TCP 3306 từ nguồn khác | 0 |

Service restrict-mysql-tailscale có trạng thái active (exited) và kết quả thực thi thành công, nhưng trạng thái service không chứng minh thứ tự luật hiện hành là chính xác.

Nguyên nhân khiến thứ tự luật thay đổi chưa được xác định.

![Rà soát thứ tự luật Firewall VM3](../../infra/evidence/21-12-2026/SCRUM-121/05a-vm3-firewall-rule-order-review.png)

### 7.5. Kiểm tra kết nối MySQL từ nguồn ngoài VM1

Ngày 21/12/2026 lúc 17:06, kiểm tra kết nối TCP từ máy Windows thuộc mạng Tailscale tới VM3:

| Nội dung | Kết quả |
|---|---|
| Đích kiểm tra | 100.75.248.109:3306 |
| Nguồn | Máy Windows không phải VM1 |
| Kết nối TCP | ACCESSIBLE |
| Kết quả theo yêu cầu giới hạn nguồn | FAIL |

Kết quả xác nhận nguồn ngoài VM1 có thể thiết lập kết nối TCP tới MySQL tại thời điểm kiểm tra.

Kết quả này không chứng minh người kiểm tra có quyền xác thực hoặc truy cập dữ liệu MySQL.

Phiên kiểm tra được ghi nhận từ kết quả terminal, không có ảnh minh chứng riêng.

Vấn đề được chuyển tiếp sang SCRUM-120 để xử lý. SCRUM-121 không thay đổi hoặc áp dụng luật Firewall mới.

## 8. Đối chiếu cấu hình giám sát Prometheus

### 8.1. Quy ước định danh

| Máy chủ | Hostname thực tế | Nhãn host trong Prometheus | Site | Rack | Vai trò |
|---|---|---|---|---|---|
| VM1 | vm1-monitoring | vm-monitoring | site-01 | rack-01 | monitoring |
| VM2 | vm2-webserver | vm-web | site-01 | rack-02 | webserver |
| VM3 | vm3-database | vm-db | site-01 | rack-02 | database |

Hostname của hệ điều hành và nhãn host của Prometheus là hai thông tin khác nhau. Không thay thế hoặc đồng nhất hai giá trị này khi lập bảng kiểm kê.

### 8.2. Danh sách target giám sát

| STT | Job | Máy chủ | Instance |
|---:|---|---|---|
| 1 | prometheus | VM1 | localhost:9090 |
| 2 | alertmanager | VM1 | localhost:9093 |
| 3 | blackbox | VM1 | localhost:9115 |
| 4 | node | VM1 | localhost:9100 |
| 5 | node | VM2 | 100.96.202.53:9100 |
| 6 | node | VM3 | 100.75.248.109:9100 |
| 7 | mysql | VM3 | 100.75.248.109:9104 |
| 8 | blackbox-icmp | VM2 | 100.96.202.53 |
| 9 | blackbox-icmp | VM3 | 100.75.248.109 |
| 10 | blackbox-http | VM2 | 100.96.202.53 |
| 11 | blackbox-tcp | VM3 | 100.75.248.109:3306 |

Địa chỉ instance và địa chỉ máy chủ trong bảng IP chung phù hợp với các target giám sát.

Đối với blackbox-http, địa chỉ được hiển thị theo nhãn instance. Đích HTTP sử dụng dịch vụ Web của VM2 theo cấu hình Prometheus.

### 8.3. Kiểm tra trạng thái target

Ngày 22/12/2026, thực hiện hai lần kiểm tra:

| Thời điểm | Kết quả | Ghi chú |
|---|---|---|
| 19:44:57 | 9/11 UP | Node Exporter và MySQL Exporter của VM3 DOWN |
| 19:53:54 | 11/11 UP | Hai target VM3 đã khôi phục |

Không thực hiện thay đổi cấu hình giữa hai lần kiểm tra trong phạm vi SCRUM-121.

Chưa xác định nguyên nhân khiến hai target VM3 tạm thời DOWN.

Kết quả lần kiểm tra lại:

- Prometheus: 1/1 UP.
- Alertmanager: 1/1 UP.
- Blackbox Exporter: 1/1 UP.
- Node Exporter: 3/3 UP.
- MySQL Exporter: 1/1 UP.
- Blackbox ICMP: 2/2 UP.
- Blackbox HTTP: 1/1 UP.
- Blackbox TCP: 1/1 UP.
- Tổng cộng: 11/11 UP.

![Kết quả kiểm kê 11 target Prometheus](../../infra/evidence/22-12-2026/SCRUM-121/06-prometheus-target-inventory.png)

Trạng thái up xác nhận Prometheus thu thập thành công từ target tại thời điểm kiểm tra.

Đối với Blackbox Exporter, cần kiểm tra thêm probe_success để xác nhận kết quả probe. Tương tự, mysql_up cần được kiểm tra để xác nhận kết nối từ MySQL Exporter tới MySQL.

SCRUM-121 không sử dụng riêng kết quả 11/11 UP để kết luận toàn bộ dịch vụ hoặc các kịch bản cảnh báo đã được nghiệm thu.

### 8.4. Đối chiếu repository và cấu hình thực tế

Thời điểm kiểm tra: 19:56:12 ngày 22/12/2026.

Repository baseline:

`fdfb03d`

| File | Kết quả so sánh |
|---|---|
| prometheus.yml | MATCH – PASS |
| file_sd/targets.yml | MATCH – PASS |

Kết quả promtool:

- Cấu hình Prometheus hợp lệ.
- Phát hiện một file Alert Rules được tham chiếu.
- 17 Alert Rules vượt qua kiểm tra cú pháp.

Việc kiểm tra promtool không thay thế kiểm thử chức năng của từng Alert Rule.

Trong phiên này, chỉ hai file prometheus.yml và file_sd/targets.yml được xác nhận trùng khớp với repository. File alert_rules.yml được kiểm tra cú pháp, không đưa vào kết quả so sánh 2/2.

![Đối chiếu cấu hình repository và VM1](../../infra/evidence/22-12-2026/SCRUM-121/07-repository-target-configuration-comparison.png)

## 9. Tổng hợp chính sách truy cập

| Máy chủ | Firewall hiện hành | Vấn đề còn tồn tại | Công việc liên quan |
|---|---|---|---|
| VM1 | UFW inactive, IPv4 INPUT ACCEPT | Chưa xác nhận giới hạn đầy đủ nguồn truy cập các dịch vụ Monitoring | SCRUM-119 |
| VM2 | UFW inactive, IPv4/IPv6 INPUT ACCEPT | Chưa có luật riêng giới hạn cổng 80 và 9100 được xác minh; ACL chưa kiểm tra đầy đủ | SCRUM-127 và phối hợp SCRUM-120 |
| VM3 | UFW active, INPUT DROP | ACCEPT chung của Tailscale đứng trước luật giới hạn MySQL; chưa hoàn thiện giới hạn exporter và IPv6 | SCRUM-120 |

Yêu cầu NFR-10 và AC24 chưa được xác nhận đạt đầy đủ đối với chính sách truy cập các dịch vụ cần giới hạn nguồn.

PR #87 đề xuất thay đổi Firewall VM3 để giới hạn TCP 3306, 9100 và 9104 theo nguồn VM1 trên cả IPv4 và IPv6.

Không ghi nhận phương án đề xuất là đã triển khai hoặc đã kiểm thử thành công.

## 10. Các vấn đề tồn tại và hướng xử lý

| Mã | Vấn đề | Hướng xử lý | Trạng thái |
|---|---|---|---|
| I-01 | Loại OS của VirtualBox khác hệ điều hành thực tế | Sử dụng thông tin từ Ubuntu khi lập tài liệu | Đã ghi nhận |
| I-02 | UFW VM1 inactive | Thống nhất chính sách truy cập với nhóm | Chờ xử lý |
| I-03 | Firewall VM2 chưa xác minh giới hạn nguồn đầy đủ | Phối hợp Sương và trưởng nhóm | Chờ xác nhận |
| I-04 | Thứ tự luật Firewall VM3 chưa đúng | Tiếp tục review và triển khai SCRUM-120 | Chờ xử lý |
| I-05 | Một lần kiểm tra Prometheus chỉ đạt 9/11 UP | Theo dõi và xác định nguyên nhân nếu tái diễn | Đã khôi phục, chưa rõ nguyên nhân |
| I-06 | Bổ sung liên kết tài liệu SCRUM-127 | Đã bổ sung báo cáo, minh chứng và [PR #94](https://github.com/MayaThao/hkdn-monitoring/pull/94) | Đã hoàn thành |
| I-07 | Xác nhận bảng IP chung giữa Phi và Sương | Đã đối chiếu và thống nhất theo mục III của [PR #94](https://github.com/MayaThao/hkdn-monitoring/pull/94) | Đã xác nhận |

### 10.1. Khung giờ vận hành và kiểm thử

Theo thông báo của trưởng nhóm ngày 21/12/2026:

| Nội dung | Khung giờ |
|---|---|
| Vận hành VM1 | 15:00 – 00:00 |
| Phiên đo kiểm thử | 15:15 – 23:50 |
| Gửi thông báo Heartbeat | 15:15 – 23:50 |
| Triển khai và thay đổi Firewall | 15:15 – 23:50 |

Múi giờ: Asia/Ho_Chi_Minh.

Các phiên đo, triển khai hoặc sửa Firewall cần thông báo trước, phối hợp thành viên liên quan và không trùng phiên đo Nhóm 4.

Các kết quả kiểm tra trực tiếp trong SCRUM-121 được ghi nhận trong khung thời gian quy định.

## 11. Danh sách minh chứng

| Ảnh | Ngày | Nội dung |
|---|---|---|
| 01 | 21/12/2026 | Cấu hình VirtualBox VM1 và VM3 |
| 02 | 21/12/2026 | Tài nguyên và mạng VM1 |
| 03 | 21/12/2026 | Dịch vụ và cổng VM1 |
| 04 | 22/12/2026 | Tài nguyên và mạng VM3 |
| 05 | 21/12/2026 | Dịch vụ, cổng và Firewall VM3 |
| 05a | 21/12/2026 | Thứ tự luật Firewall VM3 |
| 06 | 22/12/2026 | Prometheus Targets – lần kiểm tra lại |
| 07 | 22/12/2026 | So sánh cấu hình và kiểm tra promtool |

Tổng cộng: 8 ảnh minh chứng.

Minh chứng được phân loại theo ngày thực hiện và mã công việc SCRUM-121.

Các ảnh trên phản ánh phạm vi VM1 và VM3 do Phi trực tiếp thực hiện. Minh chứng riêng tại VM2 do Sương quản lý trong SCRUM-127.

## 12. Đánh giá tiêu chí hoàn thành

| STT | Tiêu chí | Kết quả |
|---:|---|---|
| 1 | Kiểm kê tài nguyên VM1 và VM3 | Đã hoàn thành |
| 2 | Kiểm kê hostname, vai trò và hệ điều hành | Đã hoàn thành |
| 3 | Tổng hợp NAT, Host-only, Tailscale IPv4/IPv6 | Đã hoàn thành |
| 4 | Rà soát địa chỉ trùng trong phạm vi kiểm kê | Đã hoàn thành |
| 5 | Tổng hợp dịch vụ và cổng VM1, VM3 | Đã hoàn thành |
| 6 | Ghi nhận chính sách Firewall hiện hành | Đã hoàn thành kiểm kê |
| 7 | Tiếp nhận thông tin VM2 từ Sương | Đã hoàn thành |
| 8 | Tổng hợp bảng IP chung VM1, VM2, VM3 | Đã tổng hợp |
| 9 | Đối chiếu với cấu hình Prometheus | PASS – 2/2 file |
| 10 | Kiểm tra trạng thái target | PASS tại lần kiểm tra lại – 11/11 UP |
| 11 | Ghi nhận vấn đề tồn tại | Đã hoàn thành |
| 12 | Tổng hợp minh chứng VM1 và VM3 | 8 ảnh |
| 13 | Bổ sung liên kết tài liệu SCRUM-127 | Đã hoàn thành - [PR #94](https://github.com/MayaThao/hkdn-monitoring/pull/94) |
| 14 | Xác nhận bảng IP chung giữa Phi và Sương | Đã xác nhận và thống nhất theo PR #94 |
| 15 | Pull Request và review | PR #93 đang review, merge sau PR #94 |

Việc hoàn thành kiểm kê và lập tài liệu không đồng nghĩa với việc toàn bộ yêu cầu bảo mật hoặc kiểm thử hệ thống đã đạt.

## 13. Kết luận

SCRUM-121 đã tổng hợp thông tin hạ tầng, địa chỉ IP, dịch vụ và cổng kết nối của ba máy chủ VM1, VM2 và VM3.

Thông tin VM1 và VM3 được lấy từ quá trình kiểm tra trực tiếp. Thông tin VM2 được cung cấp bởi thành viên phụ trách trong SCRUM-127.

Các địa chỉ Tailscale của ba máy chủ phù hợp với môi trường giám sát đã kiểm kê. Cấu hình Prometheus và File SD trùng khớp với repository tại baseline fdfb03d. Kết quả kiểm tra lại Prometheus đạt 11/11 target UP.

Các vấn đề Firewall chưa được giải quyết trong phạm vi công việc này và được theo dõi tại các task liên quan.

Bảng địa chỉ IP chung đã được Phi và Sương đối chiếu,
xác nhận thống nhất. Liên kết báo cáo và minh chứng VM2
đã được bổ sung thông qua PR #94 của SCRUM-127.

Báo cáo SCRUM-121 đã được cập nhật theo góp ý review
và tiếp tục chờ phê duyệt.

PR #93 sẽ được merge sau PR #94 theo yêu cầu của trưởng nhóm.

Việc hoàn thành bảng IP chung không đồng nghĩa với việc
toàn bộ các vấn đề Firewall và tiêu chí bảo mật
của hệ thống đã được giải quyết.

## 14. Tài liệu tham chiếu

### Tài liệu trong repository

- [Quy định đóng góp](../../CONTRIBUTING.md)
- [Kiểm tra kết nối VM1](n2-vm1-connectivity-check.md)
- [Cấu hình Monitoring Server VM1](n2-vm1-monitoring-configuration.md)
- [Thiết lập Database Server VM3](n2-vm3-database-setup.md)
- [Thiết lập Nginx và Node Exporter VM2](vm2-nginx-node-exporter-setup.md)
- [Baseline](../requirements/baseline.md)
- [Acceptance Criteria](../requirements/acceptance_criteria.md)
- [Cấu hình Prometheus](../../monitoring/prometheus/prometheus.yml)
- [Alert Rules](../../monitoring/prometheus/alert_rules.yml)
- [File SD Targets](../../monitoring/prometheus/file_sd/targets.yml)

### Jira và Pull Request liên quan

- [SCRUM-119](https://hkdn-monitoring.atlassian.net/browse/SCRUM-119)
- [SCRUM-120](https://hkdn-monitoring.atlassian.net/browse/SCRUM-120)
- [SCRUM-121](https://hkdn-monitoring.atlassian.net/browse/SCRUM-121)
- [SCRUM-127](https://hkdn-monitoring.atlassian.net/browse/SCRUM-127)
- [PR #85 – Rà soát VM1](https://github.com/MayaThao/hkdn-monitoring/pull/85)
- [PR #87 – Rà soát VM3 và Firewall](https://github.com/MayaThao/hkdn-monitoring/pull/87)
- [PR #94 - SCRUM-127: Tài liệu hạ tầng VM2](https://github.com/MayaThao/hkdn-monitoring/pull/94)
