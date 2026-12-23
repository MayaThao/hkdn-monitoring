# [N2] SCRUM-120 – Rà soát và hoàn thiện môi trường Database Server VM3

## 1. Thông tin công việc

| Nội dung | Thông tin |
|---|---|
| Dự án | HKDN Monitoring – N4.7 |
| Nhóm phụ trách | Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm |
| Thành viên thực hiện | Chung Tiểu Phi |
| Sprint | Tuần 8 |
| Jira | SCRUM-120 |
| Máy chủ | VM3 – Database Server |
| Hostname | vm3-database |
| Ngày rà soát | 21/12/2026 |
| Ngày cập nhật theo review | 22/12/2026 |
| Trạng thái | Đang thực hiện – Chờ review và triển khai Firewall |

## 2. Mục tiêu

Rà soát hiện trạng môi trường Database Server VM3, xác nhận
tính ổn định của các dịch vụ và phát hiện những vấn đề còn tồn tại
trước giai đoạn kiểm thử tích hợp của dự án.

Các mục tiêu cụ thể:

- Kiểm tra hệ điều hành, CPU, bộ nhớ và dung lượng lưu trữ.
- Kiểm tra kết nối mạng, SSH và Tailscale.
- Kiểm tra MySQL, Node Exporter và MySQL Exporter.
- Rà soát cấu hình MySQL và chính sách Firewall.
- Đánh giá khả năng giới hạn truy cập theo NFR-10 và AC24.
- Chuẩn bị phương án khắc phục trên cả IPv4 và IPv6.
- Xây dựng script và systemd service quản lý luật Firewall.
- Chuẩn bị quy trình triển khai, kiểm thử và rollback.
- Đảm bảo việc khắc phục không làm gián đoạn hệ thống giám sát.

## 3. Phạm vi thực hiện

Phạm vi chính của SCRUM-120 là Database Server VM3.

| Thành phần | Phạm vi |
|---|---|
| VM3 | Rà soát và hoàn thiện môi trường Database Server |
| VM1 | Phối hợp kiểm tra khả năng thu thập metrics và probe |
| VM2 | Kiểm tra bổ sung khả năng truy cập exporter, chuyển kết quả cho người phụ trách |
| MySQL | Kiểm tra trạng thái, cấu hình mạng và quyền truy cập dịch vụ |
| Firewall | Khắc phục truy cập trái với chính sách giới hạn cổng |
| Prometheus | Kiểm tra ảnh hưởng sau triển khai, không thay đổi cấu hình |

VM2 thuộc phạm vi phụ trách của Sương. SCRUM-120 ghi nhận vấn đề
phát hiện trong quá trình kiểm tra nhưng không tự ý triển khai
thay đổi Firewall trên VM2.

## 4. Tài liệu tham chiếu

- [Quy định đóng góp](../../CONTRIBUTING.md)
- [Báo cáo thiết lập Database Server VM3](n2-vm3-database-setup.md)
- [Functional và Non-functional Requirements](../requirements/requirements-fr-nfr.md)
- [Acceptance Criteria](../requirements/acceptance_criteria.md)
- [Baseline](../requirements/baseline.md)
- [Architecture and Alert Flow](../design/architecture-and-alert-flow.md)
- [RD-2 và RD-3 Specification](../design/rd2-rd3-specification.md)
- [Test Plan Framework](test-plan-framework.md)
- [Test Cases – TC40](test-cases.md)

Các yêu cầu liên quan trực tiếp:

| Mã | Nội dung liên quan |
|---|---|
| NFR-10 | Bảo mật cơ bản, giới hạn truy cập exporter và đảm bảo quyền tối thiểu |
| AC24 | Cổng exporter và MySQL chỉ cho VM Monitoring truy cập từ xa |
| TC40 | Rà soát secrets, Firewall và quyền tài khoản exporter |
| BL-10 | Probe TCP MySQL từ VM1 và điều kiện kết nối cổng 3306 |

AC24 được xác định là tiêu chí bắt buộc trong bản Draft 0.4 đang
chờ review. Phương án khắc phục trong báo cáo thực hiện theo
chỉ đạo trực tiếp của trưởng nhóm đối với SCRUM-120.

Báo cáo không thay thế việc nghiệm thu đầy đủ TC40, bao gồm
kiểm tra secrets, mật khẩu Grafana và quyền tài khoản exporter.

## 5. Điều kiện và thời gian thực hiện

Theo thông báo cập nhật của trưởng nhóm ngày 21/12/2026:

| Hoạt động | Khung giờ |
|---|---|
| Vận hành VM1 | 15:00 – 00:00 |
| Phiên đo và kiểm thử | 15:15 – 23:50 |
| Gửi thông báo cảnh báo | 15:15 – 23:50 |
| Triển khai và sửa Firewall | 15:15 – 23:50 |

Các ảnh 01, 02, 03, 04, 05a và 05c phản ánh quá trình rà soát
hiện trạng và sao lưu ban đầu trước khung giờ mới.

Chúng được lưu làm thông tin hiện trạng, không được xem là
minh chứng hoàn thành phiên đo chính thức.

Kiểm thử truy cập IPv4 được thực hiện lại lúc 15:16:22.
Kiểm thử IPv6 và VM2 được xác minh lúc 15:23:39.
Cổng 3306 IPv4 được kiểm tra lại lúc 17:06:37 trong SCRUM-121.

Các hoạt động triển khai và kiểm thử gây ảnh hưởng dịch vụ
chỉ thực hiện sau khi PR được duyệt, trong khung giờ quy định
và không trùng phiên đo của Nhóm 4.

## 6. Rà soát tài nguyên hệ thống VM3

### 6.1. Môi trường hệ thống

Thời điểm rà soát: 13:35:08 ngày 21/12/2026.

| Thông số | Kết quả |
|---|---|
| Hệ điều hành | Ubuntu 26.04.1 LTS |
| Kiến trúc | x86_64 |
| CPU | 2 vCPU |
| Bộ nhớ RAM | 3.3 GiB |
| RAM đang sử dụng | 967 MiB |
| RAM khả dụng | 2.4 GiB |
| Swap | 2.6 GiB |
| Swap đang sử dụng | 0 B |
| Dung lượng phân vùng gốc | 14 GiB |
| Dung lượng đã sử dụng | 7.2 GiB |
| Dung lượng còn trống | 6.0 GiB |
| Tỷ lệ sử dụng ổ đĩa | 55% |
| Failed systemd units | 0 |

### 6.2. Đánh giá

Tại thời điểm rà soát, VM3 không có dấu hiệu thiếu bộ nhớ
hoặc dung lượng lưu trữ nghiêm trọng.

Không phát hiện systemd unit ở trạng thái failed.

Chưa phát sinh yêu cầu điều chỉnh tài nguyên trong phạm vi
rà soát ban đầu. Kết quả này không thay thế kiểm thử hiệu năng
hoặc kiểm thử tải kéo dài.

### 6.3. Minh chứng

![Ảnh 01 - Rà soát tài nguyên VM3](../../infra/evidence/21-12-2026/SCRUM-120/01-vm3-system-resource-validation.png)

## 7. Kiểm tra mạng và kết nối

Thời điểm rà soát: 13:37:57 ngày 21/12/2026.

### 7.1. Cấu hình mạng

| Interface | Địa chỉ | Trạng thái |
|---|---|---|
| lo | 127.0.0.1 | Loopback |
| enp0s3 | 10.0.2.15/24 | UP |
| tailscale0 | 100.75.248.109/32 | Hoạt động |

Default gateway:

`10.0.2.2`

Tailscale IPv6 của VM3:

`fd7a:115c:a1e0::342b:f86e`

### 7.2. Trạng thái truy cập

| Nội dung | Kết quả |
|---|---|
| SSH service | active |
| Tailscale service | active |
| Kết nối SSH từ máy Windows | Đang hoạt động |
| Tailscale peer VM1 | active |

Máy Windows được sử dụng để quản trị và kiểm tra kết nối
trong phạm vi công việc được giao.

Tên thiết bị và địa chỉ Tailscale của máy cá nhân
không được công bố trong báo cáo.

### 7.3. Minh chứng

![Ảnh 02 - Kiểm tra mạng và kết nối VM3](../../infra/evidence/21-12-2026/SCRUM-120/02-vm3-network-connectivity-validation.png)

## 8. Kiểm tra trạng thái dịch vụ

Thời điểm rà soát: 13:39:19 ngày 21/12/2026.

### 8.1. Các dịch vụ chính

| Dịch vụ | Trạng thái hoạt động | Khởi động cùng hệ thống |
|---|---|---|
| MySQL | active | enabled |
| Node Exporter | active | enabled |
| MySQL Exporter | active | enabled |

### 8.2. Phiên bản

| Thành phần | Phiên bản |
|---|---|
| MySQL | 8.4.13 |
| Node Exporter | 1.9.1 |
| MySQL Exporter | 0.21.0 |

Kết quả kiểm tra MySQL:

`mysqld is alive`

Node Exporter và MySQL Exporter trả về build information
tại thời điểm kiểm tra.

### 8.3. Đánh giá

Ba dịch vụ chính đều hoạt động và được cấu hình tự khởi động.

Không phát hiện failed systemd unit trong lần rà soát này.

Cần kiểm tra lại các dịch vụ và khả năng thu thập metrics
sau khi triển khai Firewall.

### 8.4. Minh chứng

![Ảnh 03 - Kiểm tra trạng thái dịch vụ VM3](../../infra/evidence/21-12-2026/SCRUM-120/03-vm3-service-health-validation.png)

## 9. Rà soát cấu hình MySQL

Thời điểm rà soát: 13:39:56 ngày 21/12/2026.

### 9.1. Cấu hình runtime

| Thông số | Giá trị |
|---|---|
| bind_address | 0.0.0.0 |
| port | 3306 |
| max_connections | 151 |
| skip_networking | OFF |
| mysqlx_bind_address | 127.0.0.1 |

### 9.2. Các cổng lắng nghe

| Cổng | Dịch vụ | Phạm vi lắng nghe |
|---|---|---|
| 3306 | MySQL | 0.0.0.0 |
| 33060 | MySQL X Protocol | 127.0.0.1 |
| 9100 | Node Exporter | Wildcard |
| 9104 | MySQL Exporter | Wildcard |

MySQL hiện lắng nghe trên IPv4 và không bind trực tiếp
vào địa chỉ Tailscale.

Chính sách giới hạn nguồn truy cập cổng 3306 được quản lý
bằng Firewall.

### 9.3. Service giới hạn MySQL hiện hành

Service `restrict-mysql-tailscale.service`:

| Thuộc tính | Giá trị |
|---|---|
| ActiveState | active |
| SubState | exited |
| Type | oneshot |
| RemainAfterExit | yes |
| Result | success |

Trạng thái active (exited) phù hợp với loại service oneshot.
Tuy nhiên, nó không tự chứng minh mọi luật Firewall đều đáp ứng
yêu cầu bảo mật.

### 9.4. Minh chứng

![Ảnh 04 - Rà soát cấu hình MySQL](../../infra/evidence/21-12-2026/SCRUM-120/04-vm3-mysql-configuration-validation.png)

## 10. Rà soát Firewall trước khi khắc phục

### 10.1. Hiện trạng UFW

Thời điểm rà soát ban đầu: 13:40 - 13:47 ngày 21/12/2026.

| Nội dung | Kết quả |
|---|---|
| Trạng thái UFW | active |
| Incoming policy | deny |
| Outgoing policy | allow |
| Logging | low |

Các rule hiện hành gồm:

- Cho phép OpenSSH.
- Cho phép VM1 truy cập TCP 3306.
- Cho phép VM1 truy cập TCP 9100.
- Cho phép VM1 truy cập TCP 9104.
- Có thêm rule TCP 3306 cho một thiết bị ngoài VM1.

Địa chỉ IP của thiết bị cá nhân không được công bố.

Rule bổ sung liên quan đến việc phối hợp kiểm thử AS-08
với thành viên Du.

Cần thống nhất phương án thực hiện AS-08 và loại bỏ
rule không còn phù hợp với chính sách AC24.

Chưa ghi nhận việc gỡ rule này trên VM3.

### 10.2. Hiện trạng iptables IPv4

Thứ tự xử lý tại INPUT chuyển qua chain ts-input
trước các chain xử lý UFW.

Trong lần rà soát ban đầu ngày 21/12/2026,
chain ts-input có các luật:

- ACCEPT TCP 3306 từ VM1.
- DROP TCP 3306 đối với nguồn Tailscale khác.
- ACCEPT chung đối với lưu lượng từ tailscale0.

Chính sách giới hạn riêng chưa được mở rộng
đến các cổng 9100 và 9104.

Tuy nhiên, tại thời điểm kiểm tra lại lúc 17:02
ngày 21/12/2026 trong SCRUM-121, thứ tự luật
được ghi nhận như sau:

| Vị trí | Luật |
|---|---|
| 1 | ACCEPT lưu lượng loopback |
| 2 | ACCEPT chung từ tailscale0 |
| 3 | ACCEPT TCP 3306 từ VM1 |
| 4 | DROP TCP 3306 từ nguồn Tailscale khác |

Luật ACCEPT chung đứng trước luật DROP cổng 3306.

Do đó, lưu lượng phù hợp với luật ACCEPT chung
có thể được chấp nhận trước khi đến luật giới hạn MySQL.

Service restrict-mysql-tailscale vẫn ở trạng thái
active (exited), nhưng thứ tự luật không còn phù hợp.

Kết quả này được ghi nhận tại ảnh 05a và mục liên quan
trong [PR #93 - SCRUM-121](https://github.com/MayaThao/hkdn-monitoring/pull/93).

Không thể chỉ dựa vào trạng thái service hoặc sự tồn tại
của luật DROP để xác nhận chính sách truy cập có hiệu lực.

Đây là căn cứ để chuyển cơ chế chặn lưu lượng Tailscale
không phải VM1 sang bảng raw, chain PREROUTING.

### 10.3. Hiện trạng ip6tables

Chain ts-input của IPv6 có rule ACCEPT chung đối với tailscale0.

Chưa ghi nhận rule riêng giới hạn ba cổng dịch vụ theo địa chỉ
IPv6 của VM1.

Cần bổ sung chính sách IPv6 tương ứng với IPv4.

### 10.4. Minh chứng

![Ảnh 05a - Chính sách Firewall trước khi sửa](../../infra/evidence/21-12-2026/SCRUM-120/05a-vm3-firewall-policy-before-review.png)

## 11. Kiểm thử truy cập trước khi khắc phục

### 11.1. Kiểm thử IPv4 VM3

Nguồn kiểm thử là máy Windows có kết nối Tailscale
và không phải VM1 Monitoring.

Thông tin định danh và địa chỉ IP máy cá nhân
không được đưa vào báo cáo công khai.

Địa chỉ đích: 100.75.248.109.

#### Kết quả lúc 15:16:22 ngày 21/12/2026

| Cổng | Kết quả thực tế | Đánh giá |
|---|---|---|
| 3306 | BLOCKED OR TIMEOUT | Không thiết lập được kết nối |
| 9100 | ACCESSIBLE | Chưa đạt AC24 |
| 9104 | ACCESSIBLE | Chưa đạt AC24 |

Kết quả xác nhận máy ngoài VM1 vẫn có thể truy cập
hai cổng exporter qua IPv4.

Việc không kết nối được cổng 3306 chỉ phản ánh
nguồn và thời điểm kiểm thử cụ thể.

![Ảnh 05b - Kiểm thử IPv4 trước khi sửa](../../infra/evidence/21-12-2026/SCRUM-120/05b-firewall-access-test-before-fix.png)

#### Kết quả bổ sung lúc 17:06:37 ngày 21/12/2026

Trong quá trình thực hiện SCRUM-121, tiến hành
kiểm tra lại cổng MySQL từ máy ngoài VM1.

| Nội dung | Kết quả |
|---|---|
| Địa chỉ đích | 100.75.248.109 |
| Cổng | 3306/TCP |
| Nguồn kiểm thử | Máy Windows ngoài VM1 |
| Kết quả | ACCESSIBLE |
| Đánh giá AC24 | FAIL |

Kết quả terminal ghi nhận:

> Port 3306: ACCESSIBLE
>
> FAIL - Non-VM1 source can establish TCP connection

Kết quả tham chiếu mục 7.5 của
[PR #93 - SCRUM-121](https://github.com/MayaThao/hkdn-monitoring/pull/93).

Cổng 9100 và 9104 không được kiểm thử lại
trong lần kiểm tra lúc 17:06.

Kết quả chỉ xác nhận khả năng thiết lập kết nối TCP
đến MySQL, không chứng minh đăng nhập hoặc truy cập
dữ liệu MySQL thành công.

Kết hợp với thứ tự luật được ghi nhận lúc 17:02,
cơ chế giới hạn hiện hành không bảo đảm chặn
ổn định nguồn truy cập ngoài VM1.

Giữ nguyên kết quả lịch sử lúc 15:16 và bổ sung
kết quả lúc 17:06 để phản ánh đúng diễn biến thực tế.

### 11.2. Kiểm thử IPv6 VM3

Thời gian xác minh lại: 15:23:39 ngày 21/12/2026.

Địa chỉ đích:

`fd7a:115c:a1e0::342b:f86e`

Kết quả ping IPv6:

| Thông số | Kết quả |
|---|---|
| Gói gửi | 3 |
| Gói nhận | 3 |
| Tỷ lệ mất gói | 0% |
| RTT trung bình | 48 ms |

Lần kiểm thử IPv6 ban đầu sử dụng socket chưa chỉ định rõ
address family và trả về CONNECTION FAILED.

Sau khi hiệu chỉnh phương pháp kiểm thử, kết quả xác minh:

| Cổng | Kết quả thực tế | Đánh giá |
|---|---|---|
| 3306 | Connection refused | Không kết nối được, chưa đủ căn cứ kết luận do Firewall |
| 9100 | ACCESSIBLE | Chưa đạt AC24 |
| 9104 | ACCESSIBLE | Chưa đạt AC24 |

MySQL hiện chỉ lắng nghe trên IPv4. Vì vậy, kết quả Connection
refused tại cổng 3306 IPv6 không được coi là minh chứng rằng
Firewall IPv6 đã chặn cổng này.

### 11.3. Kiểm thử bổ sung VM2

Theo yêu cầu phối hợp của trưởng nhóm, thực hiện kiểm tra
Node Exporter VM2 từ máy Windows.

| Thông tin | Kết quả |
|---|---|
| IP đích | 100.96.202.53 |
| Cổng | 9100/TCP |
| Kết quả | ACCESSIBLE |
| Đánh giá | Chưa đáp ứng yêu cầu giới hạn truy cập |

VM2 không thuộc phạm vi triển khai Firewall của SCRUM-120.
Kết quả được ghi nhận để phối hợp với Sương xử lý.

![Ảnh 05d - Kiểm thử IPv6 VM3 và IPv4 VM2](../../infra/evidence/21-12-2026/SCRUM-120/05d-firewall-ipv6-and-vm2-access-before-fix.png)

### 11.4. Kết luận hiện trạng

VM3 chưa đáp ứng yêu cầu giới hạn truy cập
của NFR-10 và AC24.

Các vấn đề đã ghi nhận:

- Cổng 9100 và 9104 truy cập được từ máy ngoài VM1
  qua IPv4 và IPv6.
- Cổng 3306 IPv4 truy cập được từ máy ngoài VM1
  trong lần kiểm tra lúc 17:06 ngày 21/12/2026.
- Luật ACCEPT chung của Tailscale đứng trước luật
  giới hạn MySQL trong lần rà soát lúc 17:02.
- Chính sách giới hạn IPv6 chưa đầy đủ.
- Trạng thái active của service Firewall cũ
  không bảo đảm thứ tự luật luôn chính xác.

Cần bổ sung cơ chế bảo vệ độc lập với thứ tự luật
trong chain ts-input.

Phương án mới chưa được triển khai tại thời điểm
cập nhật báo cáo ngày 22/12/2026.

## 12. Sao lưu cấu hình Firewall

Thời điểm sao lưu ban đầu: 13:51:15 ngày 21/12/2026.

Thư mục sao lưu:

`/var/backups/scrum-120-20261221-135115`

| Thành phần | Trạng thái |
|---|---|
| iptables.rules | Đã sao lưu |
| ip6tables.rules | Đã sao lưu |
| Cấu hình UFW | Đã sao lưu |
| Script Firewall cũ | Đã sao lưu |
| Service Firewall cũ | Đã sao lưu |

Sau khi sao lưu, các dịch vụ chính và service giới hạn MySQL
vẫn ở trạng thái active.

Đây là bản sao lưu hiện trạng ban đầu. Trước khi triển khai
Firewall mới, cần tạo bản sao lưu cập nhật và kiểm tra
khả năng sử dụng để rollback.

![Ảnh 05c - Sao lưu cấu hình Firewall](../../infra/evidence/21-12-2026/SCRUM-120/05c-vm3-firewall-configuration-backup.png)

## 13. Phương án khắc phục

Theo phản hồi của trưởng nhóm, phương án được xây dựng theo
hướng mở rộng script giới hạn MySQL thành script quản lý
các cổng dịch vụ giám sát trên VM3.

### 13.1. Chính sách truy cập

| Nguồn | TCP 3306 | TCP 9100 | TCP 9104 |
|---|---|---|---|
| VM1 qua Tailscale IPv4 | ALLOW | ALLOW | ALLOW |
| VM1 qua Tailscale IPv6 | ALLOW | ALLOW | ALLOW |
| Máy khác qua Tailscale | DROP | DROP | DROP |
| Nguồn từ giao diện mạng khác | DROP | DROP | DROP |
| Loopback VM3 | Giữ nguyên | Giữ nguyên | Giữ nguyên |

ALLOW trong bảng là hành động của luật Firewall, không đồng nghĩa
dịch vụ đã được cấu hình lắng nghe trên cả hai giao thức.

Không thay đổi bind-address MySQL để mở thêm listener IPv6.

### 13.2. Địa chỉ nguồn và đích

| Máy chủ | IPv4 Tailscale | IPv6 Tailscale |
|---|---|---|
| VM1 | 100.88.182.70 | fd7a:115c:a1e0::b32b:b647 |
| VM3 | 100.75.248.109 | fd7a:115c:a1e0::342b:f86e |

### 13.3. Nguyên tắc triển khai

- Thực hiện qua PR trước khi áp dụng trên VM3.
- Sử dụng bảng raw, chain PREROUTING cho IPv4 và IPv6.
- Sử dụng chain riêng HKDN-MONITOR-RAW để chặn
  lưu lượng từ tailscale0 có nguồn ngoài VM1.
- Giới hạn luật raw vào ba cổng TCP cần bảo vệ
  và các địa chỉ đích cục bộ của VM3.
- Giữ chain HKDN-MONITOR tại bảng filter, chain INPUT.
- Không chèn jump mới vào ts-input.
- Không flush toàn bộ cấu hình Firewall.
- Giữ nguyên các luật không liên quan.
- Giữ nguyên SSH và khả năng truy cập qua loopback.
- Kiểm tra bốn ruleset raw/filter của IPv4 và IPv6.
- Hạn chế tạo jump trùng lặp khi chạy lại.
- Có hướng dẫn chuyển đổi service cũ và rollback.
- Kiểm thử restart Tailscale, thay đổi mạng và reboot.

Phương án raw được lựa chọn thay cho systemd timer
để không phụ thuộc vào lần chạy định kỳ tiếp theo
khi Tailscale thay đổi thứ tự luật.

Khả năng duy trì thực tế vẫn phải được kiểm thử.

## 14. Xây dựng mã nguồn Firewall

### 14.1. Quản lý phiên bản

Branch triển khai:

`fix/n2-SCRUM-120-monitoring-firewall`

Baseline tại thời điểm tạo branch:

`fdfb03d`

Các thay đổi được thực hiện trên branch riêng, không sửa branch
SCRUM-119 và không đưa các stash của công việc khác vào phạm vi.

### 14.2. Script và service

Các file mới:

- [restrict-monitoring-ports-tailscale.sh](../../monitoring/firewall/restrict-monitoring-ports-tailscale.sh)
- [restrict-monitoring-ports-tailscale.service](../../monitoring/firewall/restrict-monitoring-ports-tailscale.service)
- [Hướng dẫn triển khai và rollback](../../monitoring/firewall/README.md)

| Bảng | Chain cha | Chain quản lý |
|---|---|---|
| raw | PREROUTING | HKDN-MONITOR-RAW |
| filter | INPUT | HKDN-MONITOR |

Các chức năng của script:

| Chức năng | Trạng thái mã nguồn |
|---|---|
| Kiểm tra hostname VM3 | Đã xây dựng |
| Kiểm tra địa chỉ Tailscale | Đã xây dựng |
| Kiểm tra interface tailscale0 | Đã xây dựng |
| Bảo vệ ba cổng qua raw PREROUTING | Đã cập nhật |
| Hỗ trợ IPv4 và IPv6 | Đã xây dựng |
| Kiểm tra raw/filter ruleset | Đã cập nhật |
| Chế độ --check | Đã xây dựng |
| Chế độ --apply | Đã xây dựng |
| Hạn chế jump trùng lặp | Đã xây dựng |
| Kiểm tra thứ tự jump tại raw PREROUTING | Đã xây dựng |

Phương án mới không cần chèn jump vào ts-input.

Các chức năng trên được ghi nhận ở mức mã nguồn.
Chưa xác nhận hành vi thực tế trên VM3.

### 14.3. Quản lý systemd

Service mới sử dụng:

- Type=oneshot.
- RemainAfterExit=yes.
- Wants=tailscaled.service.
- After=tailscaled.service ufw.service.
- PartOf=tailscaled.service.
- TimeoutStartSec=300.
- Restart=on-failure.
- RestartSec=30.

Theo góp ý bổ sung tại PR #87, service được cấu hình
thử chạy lại sau 30 giây nếu script thực thi thất bại.

Cơ chế này xử lý trường hợp Tailscale chưa sẵn sàng
khi service được kích hoạt lần đầu.

Việc tự thử lại chịu sự quản lý của systemd và không
bảo đảm Firewall đã có hiệu lực trong khoảng thời gian
trước lần áp dụng thành công.

Khả năng tự phục hồi cần được xác minh bằng kiểm thử
thực tế sau khi triển khai.

Script kiểm tra interface và địa chỉ Tailscale
trước khi tiếp tục xử lý ruleset.

Không sử dụng sự tồn tại hoặc thứ tự của ts-input
làm điều kiện duy nhất để bảo vệ các cổng dịch vụ.

PartOf hỗ trợ quản lý vòng đời service khi Tailscale
được restart thông qua systemd.

Tuy nhiên, PartOf không bảo đảm service được gọi lại
trong mọi trường hợp Tailscale tự điều chỉnh luật.

Luật raw được bổ sung để xử lý hạn chế này.

Chưa kết luận đạt tính duy trì cho đến khi hoàn thành
kiểm thử restart Tailscale, thay đổi mạng và reboot.

### 14.4. Kiểm tra mã nguồn

| Hạng mục | Kết quả |
|---|---|
| Branch | Đúng |
| Định dạng UTF-8 | Đã chuẩn bị |
| Line endings LF | Được yêu cầu cho script và service |
| Bash syntax | PASS |
| Git whitespace check | PASS |
| Ruleset raw/filter thực tế trên VM3 | PENDING |
| systemd-analyze verify trên VM3 | PENDING |
| Kiểm thử truy cập sau triển khai | PENDING |

Bash syntax được kiểm tra bằng Git Bash trên Windows
với tham số `-n`, không thực thi script Firewall.

Ảnh 06 ghi nhận lần kiểm tra mã nguồn ban đầu
lúc 15:40 ngày 21/12/2026.

Phiên bản mã nguồn bổ sung raw PREROUTING
được chuẩn bị và kiểm tra cú pháp thành công
ngày 22/12/2026 theo góp ý tại PR #87.

README được cập nhật các câu lệnh triển khai,
kiểm thử IPv4/IPv6 và rollback cụ thể.

Ảnh 06 là minh chứng lịch sử, không dùng để khẳng định
phiên bản Firewall mới đã được triển khai thành công.

![Ảnh 06 - Kiểm tra mã nguồn Firewall](../../infra/evidence/21-12-2026/SCRUM-120/06-firewall-source-validation.png)

## 15. Phối hợp với các thành viên

| Công việc | Phạm vi phối hợp |
|---|---|
| Xác nhận phương án sửa Firewall | Trưởng nhóm |
| Kiểm tra cổng 9100 VM2 | Sương |
| Xác nhận vị trí chạy script AS-08 | Du |
| Kiểm thử ảnh hưởng Prometheus | Nhóm liên quan đến hệ thống giám sát |
| Xác nhận lịch triển khai | Nhóm 4 và các thành viên liên quan |

Các vấn đề chưa xác nhận:

- Vị trí chạy script kiểm thử AS-08 của Du.
- Thời điểm gỡ rule UFW cổng 3306 liên quan đến Du.
- Phương án xử lý Firewall riêng trên VM2.
- Lịch triển khai không trùng phiên đo Nhóm 4.

Không ghi các nội dung phối hợp trên là đã hoàn thành
khi chưa có xác nhận của thành viên liên quan.

## 16. Quy trình triển khai và rollback

Tài liệu chi tiết:

[Firewall Deployment and Rollback Guide](../../monitoring/firewall/README.md)

### 16.1. Trình tự dự kiến

1. Tạo PR và nhận xác nhận từ trưởng nhóm.
2. Báo nhóm trước khi triển khai.
3. Xác nhận trạng thái hệ thống giám sát trước thay đổi.
4. Sao lưu lại Firewall và các service liên quan.
5. Chuyển mã nguồn được duyệt lên VM3.
6. Kiểm tra script và systemd service.
7. Áp dụng luật IPv4 và IPv6.
8. Kiểm tra kết nối và khả năng giám sát.
9. Enable service mới, disable service cũ.
10. Dọn các luật MySQL cũ theo quy trình chuyển đổi.
11. Kiểm thử lại sau triển khai.
12. Restart Tailscale và kiểm tra lại các cổng.
13. Tắt/bật mạng và kiểm tra tính duy trì.
14. Reboot VM3 và xác minh lại toàn bộ kết nối.

### 16.2. Điều kiện rollback

Thực hiện khôi phục khi:

- Một trong hai bộ luật IPv4 hoặc IPv6 áp dụng thất bại.
- VM1 mất kết nối tới các dịch vụ VM3.
- Prometheus mất target do thay đổi Firewall.
- SSH hoặc MySQL bị ảnh hưởng.
- Service Firewall mới không hoạt động đúng sau reboot.

Rollback cần khôi phục chính sách trước thay đổi, bao gồm
trạng thái enabled của service cũ nếu trước đó đã được bật.

Ưu tiên khôi phục có chọn lọc các luật do script mới quản lý.
Chỉ khôi phục toàn bộ ruleset khi cần thiết và đã xác minh
tính phù hợp của bản sao lưu.

## 17. Kế hoạch kiểm thử sau triển khai

Các mục dưới đây chưa thực hiện tại thời điểm lập báo cáo.

| Mã | Nội dung kiểm thử | Kết quả mong đợi | Trạng thái |
|---|---|---|---|
| FW-01 | Kiểm tra ruleset IPv4 và IPv6 | Hợp lệ | PENDING |
| FW-02 | Windows tới VM3 IPv4: 3306, 9100, 9104 | Không kết nối được | PENDING |
| FW-03 | Windows tới VM3 IPv6: 3306, 9100, 9104 | Bị giới hạn theo chính sách | PENDING |
| FW-04 | VM1 tới VM3 IPv4: 3306, 9100, 9104 | Kết nối thành công | PENDING |
| FW-05 | VM1 tới VM3 IPv6: 9100, 9104 | Kết nối thành công | PENDING |
| FW-06 | Đối chiếu listener và luật cổng 3306 IPv6 | Đúng chính sách | PENDING |
| FW-07 | Kiểm tra SSH VM3 | Hoạt động bình thường | PENDING |
| FW-08 | Kiểm tra MySQL và exporter | Các dịch vụ active | PENDING |
| FW-09 | Prometheus Targets | 11/11 UP | PENDING |
| FW-10 | Blackbox Probe | 4/4 PASS | PENDING |
| FW-11 | mysql_up | 1 | PENDING |
| FW-12 | Service Firewall mới | active và enabled | PENDING |
| FW-13 | Service Firewall cũ | inactive và disabled | PENDING |
| FW-14 | Chạy lại script | Không phát sinh jump trùng lặp | PENDING |
| FW-15 | Reboot VM3 | Luật Firewall được áp dụng lại | PENDING |
| FW-16 | Kiểm tra kết nối sau reboot | Đúng chính sách truy cập | PENDING |
| FW-17 | Prometheus sau reboot | 11/11 UP | PENDING |
| FW-18 | Phối hợp kiểm tra truy cập từ VM2 | Đúng phạm vi TC40 | PENDING |
| FW-19 | Restart tailscaled trên VM3 | Luật raw IPv4/IPv6 vẫn bảo vệ đúng chính sách | PENDING |
| FW-20 | Kiểm tra ba cổng từ Windows sau restart Tailscale | Không kết nối được qua IPv4/IPv6 | PENDING |
| FW-21 | Tắt/bật kết nối mạng VM3 | Chính sách Firewall vẫn được duy trì | PENDING |
| FW-22 | Kiểm tra ba cổng từ Windows sau kết nối lại mạng | Không kết nối được qua IPv4/IPv6 | PENDING |
| FW-23 | Kiểm tra kết nối từ VM1 sau restart và thay đổi mạng | Các dịch vụ hỗ trợ vẫn hoạt động | PENDING |
| FW-24 | Prometheus sau restart và thay đổi mạng | 11/11 UP sau khi ổn định | PENDING |
| FW-25 | Đối chiếu luật raw và bộ đếm DROP | Phù hợp với kết quả kiểm thử | PENDING |
| FW-26 | Kiểm thử tự phục hồi khi service thực thi thất bại | Thử chạy lại sau 30 giây và phục hồi khi Tailscale sẵn sàng | PENDING |

Đối với các cổng dự kiến bị chặn, cần xác minh tình trạng
kết nối mạng và dịch vụ, đồng thời đối chiếu luật và bộ đếm
Firewall để phân biệt timeout do Firewall với lỗi mạng.

## 18. Tổng hợp kết quả hiện tại

| Hạng mục | Kết quả |
|---|---|
| Rà soát CPU, RAM và ổ đĩa | Hoàn thành |
| Rà soát mạng, SSH và Tailscale | Hoàn thành |
| Trạng thái ba dịch vụ chính | 3/3 active tại thời điểm rà soát |
| Cấu hình khởi động dịch vụ | 3/3 enabled |
| Failed systemd units | 0 tại thời điểm rà soát |
| Kiểm tra cấu hình MySQL | Hoàn thành |
| Rà soát chính sách Firewall | Hoàn thành |
| Kiểm thử IPv4 trước khi sửa | Hoàn thành, xác nhận chưa đạt AC24 |
| Kiểm thử IPv6 trước khi sửa | Hoàn thành |
| Kiểm tra bổ sung VM2 | Hoàn thành, ghi nhận vấn đề |
| Sao lưu Firewall ban đầu | Hoàn thành |
| Xây dựng script và service | Hoàn thành phần mã nguồn |
| Kiểm tra cú pháp Bash | PASS |
| Review và phê duyệt PR | PENDING |
| Triển khai Firewall trên VM3 | PENDING |
| Kiểm thử sau triển khai | PENDING |
| Kiểm thử tính duy trì sau reboot | PENDING |
| Kiểm thử restart Tailscale | PENDING |
| Kiểm thử thay đổi trạng thái mạng | PENDING |
| AC24 tại hiện trạng trước khi sửa | FAIL |
| Xác nhận AC24 sau triển khai Firewall mới | PENDING |

## 19. Danh sách minh chứng

| Mã ảnh | Nội dung | Thời điểm |
|---|---|---|
| 01 | Rà soát tài nguyên hệ thống VM3 | 13:35 |
| 02 | Kiểm tra mạng và kết nối VM3 | 13:37 |
| 03 | Kiểm tra trạng thái dịch vụ | 13:39 |
| 04 | Rà soát cấu hình MySQL | 13:39 |
| 05a | Chính sách Firewall trước khi sửa | 13:47 |
| 05b | Kiểm thử IPv4 trước khi sửa | 15:16 |
| 05c | Sao lưu Firewall ban đầu | 13:51 |
| 05d | Kiểm thử IPv6 VM3 và IPv4 VM2 | 15:23 |
| 06 | Kiểm tra mã nguồn Firewall | 15:40 |

Tổng số ảnh minh chứng hiện tại: 9.

Thư mục lưu trữ:

[SCRUM-120 Evidence](../../infra/evidence/21-12-2026/SCRUM-120/)

Minh chứng sau triển khai và reboot sẽ được bổ sung
trong đợt cập nhật báo cáo tiếp theo.

## 20. Kết luận

Quá trình rà soát ban đầu cho thấy môi trường VM3 có đủ tài nguyên
để duy trì các dịch vụ hiện tại tại thời điểm kiểm tra.

MySQL, Node Exporter và MySQL Exporter đều hoạt động.
Không phát hiện failed systemd unit trong lần rà soát.

Tuy nhiên, kiểm thử truy cập từ Windows xác nhận cổng 9100
và 9104 của VM3 có thể được truy cập qua cả IPv4 và IPv6,
chưa đáp ứng yêu cầu giới hạn nguồn truy cập của AC24.

Lần kiểm tra bổ sung lúc 17:06 ngày 21/12/2026
cũng xác nhận cổng 3306 IPv4 truy cập được từ máy ngoài VM1.

Phương án khắc phục đã được cập nhật theo hướng sử dụng
raw PREROUTING độc lập với thứ tự luật ts-input.

Script và systemd service mới đã được xây dựng để khắc phục
vấn đề này. Mã nguồn đã vượt qua kiểm tra cú pháp Bash,
đồng thời có hướng dẫn triển khai và rollback.

Tại thời điểm lập báo cáo, Firewall mới chưa được triển khai
trên VM3. Chưa có căn cứ xác nhận yêu cầu giới hạn truy cập
AC24 đã đạt hoặc luật Firewall được duy trì sau reboot.

SCRUM-120 tiếp tục ở trạng thái đang thực hiện cho đến khi
PR được chấp thuận, triển khai thành công và hoàn thành
các kiểm thử liên quan.

## 21. Liên kết Jira

[SCRUM-120 – Rà soát và hoàn thiện môi trường Database Server](https://hkdn-monitoring.atlassian.net/browse/SCRUM-120)
