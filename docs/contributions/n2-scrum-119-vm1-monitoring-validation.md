
# SCRUM-119 – Rà soát và hoàn thiện môi trường Monitoring Server (VM1)

## 1. Thông tin nhiệm vụ

| Nội dung | Thông tin |
|---|---|
| Dự án | Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu |
| Chương trình | Học kỳ doanh nghiệp UTH – VNPT NET |
| Nhóm thực hiện | N2 – Hạ tầng và môi trường |
| Người thực hiện | Chung Tiểu Phi |
| Jira Issue | [SCRUM-119](https://hkdn-monitoring.atlassian.net/browse/SCRUM-119) |
| Nhiệm vụ | Rà soát và hoàn thiện môi trường Monitoring Server |
| Ngày thực hiện | 21/12/2026 |
| Repository baseline | fdfb03d |
| Trạng thái tài liệu | Draft |

## 2. Mục tiêu và phạm vi

### 2.1. Mục tiêu

- Rà soát và hoàn thiện môi trường VM1.
- Đảm bảo máy chủ giám sát hoạt động ổn định.
- Xác minh tài nguyên, cấu hình mạng và khả năng kết nối.
- Kiểm tra các dịch vụ Monitoring đang vận hành.
- Đối chiếu cấu hình Prometheus với repository.
- Kiểm tra khả năng thu thập metrics từ VM2 và VM3.
- Rà soát khả năng thu thập metrics Heartbeat từ VM2.
- Phát hiện, xử lý hoặc ghi nhận các thiếu sót thuộc phạm vi VM1.
- Tổng hợp kết quả kiểm tra và hình ảnh minh chứng.

### 2.2. Phạm vi thực hiện

Nhiệm vụ tập trung vào môi trường hạ tầng và khả năng
vận hành của Monitoring Server VM1.

Các thành phần được kiểm tra:

- Ubuntu Server.
- CPU, RAM và dung lượng lưu trữ.
- SSH và Tailscale.
- Firewall và các cổng dịch vụ.
- Prometheus.
- Grafana.
- Alertmanager.
- Node Exporter.
- Blackbox Exporter.
- File Service Discovery.
- Alert Rules.
- Metrics Heartbeat từ VM2.

Không thực hiện kiểm thử gây lỗi chủ động, thay đổi
dashboard, định tuyến Alertmanager hoặc cấu hình
Heartbeat Runner trên VM2.

Các thiết bị vật lý và giao diện quản lý phần cứng
IPMI/BMC nằm ngoài phạm vi môi trường mô phỏng hiện tại.

## 3. Môi trường thực hiện

### 3.1. Thông tin các máy chủ

| Máy chủ | Vai trò | Địa chỉ Tailscale |
|---|---|---|
| VM1 | Monitoring Server | 100.88.182.70 |
| VM2 | Web Server | 100.96.202.53 |
| VM3 | Database Server | 100.75.248.109 |

### 3.2. Thông tin VM1

| Thành phần | Thông tin |
|---|---|
| Hostname | vm1-monitoring |
| Hệ điều hành | Ubuntu Server |
| Nền tảng ảo hóa | VirtualBox |
| CPU | 2 vCPU |
| RAM | Khoảng 3,3 GiB |
| Dung lượng filesystem | Khoảng 33 GB |
| Mức sử dụng ổ đĩa | Khoảng 32% |
| IP NAT | 10.0.2.15/24 |
| IP Host-only | 192.168.56.10/24 |
| IP Tailscale | 100.88.182.70 |

### 3.3. Điều kiện kiểm tra

Các phép kiểm tra được thực hiện khi VM1, VM2 và VM3
đang hoạt động và có khả năng kết nối qua Tailscale.

Phương pháp kiểm tra chủ yếu là đọc trạng thái dịch vụ,
truy vấn API, kiểm tra metrics và đối chiếu cấu hình.

Các phép kiểm tra được ghi nhận vào khoảng 12:00–13:04
ngày 21/12/2026, theo múi giờ UTC+7.

Theo lịch vận hành mới của nhóm từ ngày 21/12/2026,
khung giờ vận hành VM1 là 15:00–00:00 giờ Việt Nam
(UTC+7, Asia/Ho_Chi_Minh).

Khung giờ thực hiện các phiên đo và kiểm thử là 15:15–23:50.
Việc thực hiện ngoài khung giờ cần được phối hợp với
các thành viên liên quan theo quy định dự án.

Cần xác nhận việc phối hợp ngoài khung giờ khi rà soát
và nghiệm thu báo cáo.

**Cập nhật theo review PR #85 ngày 22/12/2026:**

- Kiểm tra lại mạng, SSH và Tailscale lúc 20:34.
- Xác nhận đúng unit Alertmanager lúc 20:31.
- Kiểm tra lại baseline cố định lúc 20:38.
- Các lần kiểm tra lại nằm trong khung 15:15–23:50.
- Không thay đổi cấu hình Monitoring hoặc Firewall.
- Giữ nguyên các nội dung cần xác nhận về UFW, ACL và
  việc phối hợp ngoài khung giờ của phiên kiểm tra ban đầu.

Ảnh 05 và 07 được thay thế bằng minh chứng ngày 22/12/2026
nhưng vẫn lưu trong thư mục SCRUM-119 ban đầu để quản lý
thống nhất toàn bộ minh chứng của nhiệm vụ.

## 4. Rà soát tài nguyên hệ thống VM1

### 4.1. Mục đích

Kiểm tra tài nguyên hiện tại của VM1 nhằm xác định
khả năng đáp ứng nhu cầu vận hành Monitoring Server.

### 4.2. Lệnh kiểm tra tham chiếu

```bash
hostname
cat /etc/os-release
nproc
free -h
df -h /
lsblk
uptime
```

### 4.3. Kết quả

| Nội dung | Kết quả thực tế | Đánh giá |
|---|---|---|
| Hostname | vm1-monitoring | PASS |
| CPU | 2 vCPU | PASS |
| RAM | Khoảng 3,3 GiB | PASS |
| Filesystem | Khoảng 33 GB | PASS |
| Mức sử dụng ổ đĩa | Khoảng 32% | PASS |

VM1 đã được mở rộng dung lượng lưu trữ trong các
giai đoạn trước nhằm xử lý tình trạng sử dụng ổ đĩa cao.

Tại thời điểm kiểm tra, dung lượng còn trống đáp ứng
nhu cầu vận hành hiện tại.

Không phát hiện tình trạng thiếu tài nguyên nghiêm trọng
trong phạm vi kiểm tra.

### 4.4. Minh chứng

![01 - VM1 system resource validation](../../infra/evidence/21-12-2026/SCRUM-119/01-vm1-system-resource-validation.png)

**Hình 01. Kết quả rà soát tài nguyên hệ thống VM1.**

## 5. Rà soát dịch vụ hệ thống và xử lý IPMI

### 5.1. Hiện trạng

Trong quá trình rà soát, phát hiện dịch vụ openipmi
ở trạng thái failed.

VM1 là máy ảo VirtualBox, không có thiết bị IPMI
được cung cấp cho hệ điều hành khách.

Kiểm tra cho thấy:

- Không có thiết bị `/dev/ipmi*`.
- Timer thu thập IPMI không đáp ứng điều kiện
  `ConditionDirectoryNotEmpty=/sys/class/ipmi`.
- IPMI/BMC không thuộc phạm vi giám sát hiện tại.
- Không có nhu cầu thu thập cảm biến phần cứng
  vật lý bằng IPMI trên VM1.

### 5.2. Lệnh kiểm tra tham chiếu

```bash
systemctl --failed

systemctl status openipmi.service --no-pager

systemctl status \
  prometheus-node-exporter-ipmitool-sensor.timer \
  --no-pager

ls -l /dev/ipmi*
```

Đã rà soát các tham chiếu IPMI trong repository:

```bash
git grep -n -i ipmi origin/main
```

### 5.3. Phương án xử lý

Lựa chọn vô hiệu hóa các thành phần IPMI không sử dụng
thay vì gỡ bỏ package.

Phương án này có khả năng đảo ngược và hạn chế
ảnh hưởng đến các thành phần Monitoring hiện có.

Các lệnh đã thực hiện:

```bash
sudo systemctl disable --now openipmi.service

sudo systemctl disable --now \
  prometheus-node-exporter-ipmitool-sensor.timer

sudo systemctl reset-failed openipmi.service
```

Không gỡ bỏ package openipmi, ipmitool hoặc Node Exporter.

### 5.4. Kết quả sau xử lý

| Thành phần | Trạng thái |
|---|---|
| openipmi.service | disabled, inactive |
| IPMI sensor timer | disabled, inactive |
| Prometheus | active |
| Grafana | active |
| Node Exporter | active |
| Failed systemd units | 0 |

Kết quả kiểm tra sau xử lý không ghi nhận dịch vụ
systemd nào ở trạng thái failed.

Các phép kiểm tra Monitoring tiếp theo xác nhận
khả năng thu thập metrics vẫn hoạt động.

### 5.5. Phương án khôi phục

Nếu môi trường được bổ sung thiết bị IPMI và có
yêu cầu sử dụng trong tương lai, có thể kích hoạt lại
các thành phần tương ứng sau khi được phê duyệt.

```bash
sudo systemctl enable --now openipmi.service

sudo systemctl enable --now \
  prometheus-node-exporter-ipmitool-sensor.timer
```

Các lệnh khôi phục chỉ được cung cấp để tham chiếu,
không thực hiện trong nhiệm vụ này.

### 5.6. Minh chứng

![02 - Service health validation](../../infra/evidence/21-12-2026/SCRUM-119/02-service-health-validation.png)

**Hình 02. Trạng thái dịch vụ sau khi xử lý IPMI.**

## 6. Kiểm tra khả năng hoạt động của hệ thống Monitoring

### 6.1. Kiểm tra Prometheus

```bash
curl -fsS http://localhost:9090/-/healthy

curl -fsS http://localhost:9090/-/ready
```

Kết quả:

```text
Prometheus Server is Healthy.
Prometheus Server is Ready.
```

Prometheus phản hồi thành công tại các endpoint
kiểm tra health và readiness.

### 6.2. Kiểm tra Grafana

```bash
curl -fsS http://localhost:3000/api/health
```

Kết quả ghi nhận:

- Database: ok.
- Grafana version: 13.3.1.

Grafana API phản hồi thành công và cơ sở dữ liệu
được báo cáo ở trạng thái bình thường.

Phép kiểm tra này không thay thế kiểm thử toàn bộ
dashboard và datasource trên giao diện Grafana.

### 6.3. Kiểm tra Node Exporter

```bash
curl -fsS http://localhost:9100/metrics |
  grep -E '^node_load1 |^node_memory_MemTotal_bytes '
```

Kết quả:

```text
node_load1 0.53
node_memory_MemTotal_bytes 3.563814912e+09
```

Node Exporter cung cấp metrics tài nguyên hệ thống.

### 6.4. Kiểm tra Prometheus Targets

Endpoint sử dụng:

```bash
curl -fsS http://localhost:9090/api/v1/targets
```

Kết quả tổng hợp:

| Job | Target | Trạng thái |
|---|---|---|
| prometheus | localhost:9090 | UP |
| alertmanager | localhost:9093 | UP |
| blackbox | localhost:9115 | UP |
| node | localhost:9100 | UP |
| node | 100.96.202.53:9100 | UP |
| node | 100.75.248.109:9100 | UP |
| mysql | 100.75.248.109:9104 | UP |
| blackbox-icmp | 100.96.202.53 | UP |
| blackbox-icmp | 100.75.248.109 | UP |
| blackbox-http | 100.96.202.53 | UP |
| blackbox-tcp | 100.75.248.109:3306 | UP |

Tổng số target hoạt động: **11/11 UP**.

Kết quả xác nhận Prometheus có khả năng scrape
các target hiện hành tại thời điểm kiểm tra.

### 6.5. Minh chứng

![03 - Monitoring health validation](../../infra/evidence/21-12-2026/SCRUM-119/03-monitoring-health-validation.png)

**Hình 03. Kết quả kiểm tra Monitoring và Prometheus Targets.**

## 7. Kiểm tra Blackbox Probe và MySQL

### 7.1. Mục đích

Xác minh khả năng giám sát kết nối mạng, dịch vụ HTTP,
TCP và trạng thái MySQL từ Monitoring Server.

### 7.2. Truy vấn kiểm tra

```promql
probe_success
```

```promql
mysql_up
```

### 7.3. Kết quả Blackbox Probe

| Job | Đối tượng | Giá trị | Đánh giá |
|---|---|---|---|
| blackbox-icmp | VM2 | 1 | PASS |
| blackbox-icmp | VM3 | 1 | PASS |
| blackbox-http | VM2 | 1 | PASS |
| blackbox-tcp | VM3:3306 | 1 | PASS |

Tổng kết: **4/4 Blackbox Probe thành công**.

### 7.4. Kết quả MySQL

| Metric | Target | Giá trị | Đánh giá |
|---|---|---|---|
| mysql_up | 100.75.248.109:9104 | 1 | PASS |

MySQL Exporter báo cáo kết nối MySQL thành công
tại thời điểm kiểm tra.

Kết quả xác nhận khả năng giám sát MySQL,
không thay thế kiểm thử nghiệp vụ cơ sở dữ liệu.

### 7.5. Minh chứng

![04 - Probe and MySQL validation](../../infra/evidence/21-12-2026/SCRUM-119/04-probe-and-mysql-validation.png)

**Hình 04. Kết quả Blackbox Probe và MySQL.**

## 8. Kiểm tra mạng, SSH và Tailscale

### 8.1. Lệnh kiểm tra tham chiếu

```bash
hostname
ip -br address
ip route

systemctl is-active ssh
systemctl is-active tailscaled

tailscale ip -4

tailscale status | awk '
BEGIN {
    printf "%-18s %-20s %s\n", "IP", "HOSTNAME", "STATUS"
}
($1 == "100.88.182.70" && $2 == "vm1-monitoring") ||
($1 == "100.96.202.53" && $2 == "vm2-webserver") ||
($1 == "100.75.248.109" && $2 == "vm3-database") {
    status = $5
    if (status == "active;" || status == "active") {
        status = "active"
        if ($6 == "direct" || $6 == "relay") {
            status = status " (" $6 ")"
        }
    }
    printf "%-18s %-20s %s\n", $1, $2, status
}'

ping -c 3 -W 3 100.96.202.53
ping -c 3 -W 3 100.75.248.109
```

Kết quả Tailscale được lọc để chỉ hiển thị địa chỉ IP,
hostname và trạng thái kết nối của ba VM thuộc dự án.

Không đưa thông tin tài khoản, thiết bị cá nhân hoặc
endpoint kết nối trực tiếp vào minh chứng công khai.

### 8.2. Cấu hình mạng VM1

| Interface | Địa chỉ IP | Vai trò |
|---|---|---|
| enp0s3 | 10.0.2.15/24 | NAT |
| enp0s8 | 192.168.56.10/24 | Host-only |
| tailscale0 | 100.88.182.70/32 | Tailscale |

Default gateway:

```text
10.0.2.2
```

Các interface và địa chỉ IP phù hợp với môi trường
VM1 đang vận hành.

### 8.3. SSH và Tailscale

| Thành phần | Kết quả |
|---|---|
| SSH service | active |
| Tailscale service | active |
| Tailscale IP | 100.88.182.70 |
| Kết nối SSH thực tế | Thành công |

Các thao tác kiểm tra được thực hiện thông qua
phiên SSH từ máy Windows đến VM1.

### 8.4. Kiểm tra kết nối VM2 và VM3

| Nội dung | VM2 | VM3 |
|---|---|---|
| Gói tin gửi | 3 | 3 |
| Gói tin nhận | 3 | 3 |
| Packet loss | 0% | 0% |
| RTT trung bình | 79,641 ms | 10,949 ms |
| Kiểu kết nối Tailscale | Relay | Direct |
| Đánh giá | PASS | PASS |

VM2 sử dụng kết nối relay qua Singapore tại thời điểm
kiểm tra, trong khi VM3 sử dụng kết nối trực tiếp.

Độ trễ VM2 cao hơn VM3 nhưng không ghi nhận mất gói
trong phép kiểm tra này.

Chưa có đủ dữ liệu để đánh giá độ ổn định dài hạn
hoặc kết luận về chất lượng kết nối trong mọi điều kiện.

**Kết quả kiểm tra lại ngày 22/12/2026 lúc 20:34:37 (UTC+7):**

| Nội dung | VM2 | VM3 |
|---|---|---|
| Gói tin gửi | 3 | 3 |
| Gói tin nhận | 3 | 3 |
| Packet loss | 0% | 0% |
| RTT trung bình | 16,590 ms | 6,476 ms |
| Kiểu kết nối Tailscale | Direct | Direct |
| Đánh giá | PASS | PASS |

SSH và Tailscale trên VM1 đều ở trạng thái active.

VM2 sử dụng kết nối Direct tại thời điểm kiểm tra lại.
Đây là kết quả tại thời điểm đo, không thay thế kết quả
lịch sử ngày 21/12/2026 và không chứng minh độ ổn định dài hạn.

Minh chứng mới chỉ hiển thị thông tin ba VM thuộc dự án,
không hiển thị tài khoản hoặc thiết bị cá nhân khác.

### 8.5. Minh chứng

![05 - Network connectivity validation](../../infra/evidence/21-12-2026/SCRUM-119/05-network-connectivity-validation.png)

**Hình 05. Kết quả kiểm tra lại mạng, SSH và Tailscale ngày 22/12/2026; thông tin thiết bị cá nhân đã được loại bỏ.**

## 9. Kiểm tra Firewall và các cổng dịch vụ

### 9.1. Lệnh kiểm tra tham chiếu

```bash
sudo ufw status verbose
sudo ss -lntp

sudo iptables -S INPUT
sudo iptables -S ts-input

sudo grep '^ENABLED=' /etc/ufw/ufw.conf
```

### 9.2. Hiện trạng Firewall

Kết quả ghi nhận:

```text
Status: inactive
```

Cấu hình UFW:

```text
ENABLED=no
```

Chính sách INPUT được kiểm tra:

```text
-P INPUT ACCEPT
-A INPUT -j ts-input
```

VM1 có các quy tắc mạng do Tailscale quản lý.
Tuy nhiên, trong phạm vi các quy tắc INPUT đã kiểm tra,
chưa xác nhận được cơ chế giới hạn truy cập riêng
cho từng cổng Monitoring.

Chính sách Tailscale ACL chưa được xác minh đầy đủ
trong nhiệm vụ này.

Do đó, không kết luận Firewall đã đáp ứng toàn bộ
yêu cầu bảo mật của dự án.

### 9.3. Kiểm tra cổng dịch vụ trên VM1

| Cổng TCP | Dịch vụ | Trạng thái |
|---|---|---|
| 22 | SSH | LISTEN |
| 3000 | Grafana | LISTEN |
| 9090 | Prometheus | LISTEN |
| 9093 | Alertmanager | LISTEN |
| 9100 | Node Exporter | LISTEN |
| 9115 | Blackbox Exporter | LISTEN |

Tổng kết: **6/6 cổng dịch vụ đang lắng nghe**.

Trạng thái LISTEN xác nhận dịch vụ mở cổng cục bộ,
không đồng nghĩa tất cả cổng đều có thể truy cập
từ mọi mạng hoặc mọi máy chủ.

### 9.4. Kiểm tra kết nối đến VM2

```bash
nc -zv -w 5 100.96.202.53 80
nc -zv -w 5 100.96.202.53 9100
```

| Cổng | Dịch vụ | Kết quả |
|---|---|---|
| 80 | Nginx | PASS |
| 9100 | Node Exporter | PASS |

### 9.5. Kiểm tra kết nối đến VM3

```bash
nc -zv -w 5 100.75.248.109 3306
nc -zv -w 5 100.75.248.109 9100
nc -zv -w 5 100.75.248.109 9104
```

| Cổng | Dịch vụ | Kết quả |
|---|---|---|
| 3306 | MySQL | PASS |
| 9100 | Node Exporter | PASS |
| 9104 | MySQL Exporter | PASS |

Tổng kết kết nối từ VM1 đến VM2 và VM3:

**5/5 cổng TCP kết nối thành công**.

### 9.6. Phương án xử lý Firewall

Không tự ý kích hoạt UFW trong phiên kiểm tra nhằm
tránh làm gián đoạn SSH, Tailscale, Grafana,
Prometheus hoặc các kết nối liên nhóm.

Đề xuất:

- Xác định các nguồn truy cập hợp lệ vào VM1.
- Rà soát yêu cầu truy cập theo từng cổng dịch vụ.
- Kiểm tra chính sách Tailscale ACL.
- Thống nhất chính sách Firewall với trưởng nhóm.
- Sao lưu cấu hình trước khi áp dụng thay đổi.
- Kiểm tra hồi quy sau khi thay đổi Firewall.

Hiện trạng UFW được ghi nhận là nội dung cần
tiếp tục rà soát và thống nhất phương án xử lý.

### 9.7. Minh chứng

![06 - Firewall and port validation](../../infra/evidence/21-12-2026/SCRUM-119/06-firewall-and-port-validation.png)

**Hình 06. Kết quả kiểm tra Firewall và các cổng dịch vụ.**

## 10. Kiểm tra Prometheus và Alert Rules

### 10.1. Kiểm tra các dịch vụ Monitoring

```bash
for service in \
    prometheus.service \
    grafana-server.service \
    alertmanager.service \
    prometheus-node-exporter.service \
    prometheus-blackbox-exporter.service
do
    printf "%-45s " "$service"
    systemctl is-active "$service"
done

systemctl show alertmanager.service \
    -p Id \
    -p LoadState \
    -p ActiveState \
    -p SubState

systemctl is-active alertmanager.service

curl -fsS http://localhost:9093/-/healthy
echo

curl -fsS http://localhost:9093/-/ready
echo
```

Kết quả kiểm tra lại ngày 22/12/2026 lúc 20:31:18 (UTC+7):

| Dịch vụ | Kết quả |
|---|---|
| prometheus.service | active |
| grafana-server.service | active |
| alertmanager.service | active |
| prometheus-node-exporter.service | active |
| prometheus-blackbox-exporter.service | active |

Tổng kết: **5/5 dịch vụ Monitoring hoạt động**.

Thông tin xác nhận Alertmanager:

| Thuộc tính | Kết quả |
|---|---|
| Id | alertmanager.service |
| LoadState | loaded |
| ActiveState | active |
| SubState | running |
| systemctl is-active | active |
| Health endpoint | OK |
| Readiness endpoint | OK |

Tên systemd unit thực tế trên VM1 là `alertmanager.service`.

Ảnh minh chứng 07 ban đầu sử dụng nhầm tên
`prometheus-alertmanager.service`, dẫn đến kết quả
inactive đối với unit không được sử dụng trên VM1.

Ảnh 07 đã được thay thế bằng kết quả kiểm tra đúng unit
ngày 22/12/2026 theo góp ý review PR #85.

Không restart hoặc thay đổi cấu hình Alertmanager
trong quá trình kiểm tra lại.

### 10.2. Kiểm tra cấu hình Prometheus

```bash
sudo promtool check config \
  /etc/prometheus/prometheus.yml
```

Kết quả:

```text
SUCCESS: 1 rule files found
SUCCESS: /etc/prometheus/prometheus.yml is valid prometheus config file syntax

Checking /etc/prometheus/alert_rules.yml
SUCCESS: 17 rules found
```

### 10.3. Kiểm tra Alert Rules

```bash
sudo promtool check rules \
  /etc/prometheus/alert_rules.yml
```

Kết quả:

```text
SUCCESS: 17 rules found
```

### 10.4. Đánh giá

- Cấu hình Prometheus hợp lệ.
- File Alert Rules vượt qua kiểm tra promtool.
- Promtool xác nhận 17 Alert Rules.
- Không phát hiện lỗi cú pháp trong các file được kiểm tra.
- Không cần reload hoặc restart Prometheus.

Phép kiểm tra promtool không thay thế kiểm thử
hành vi firing, resolved hoặc gửi thông báo của
từng Alert Rule.

### 10.5. Minh chứng

![07 - Prometheus configuration validation](../../infra/evidence/21-12-2026/SCRUM-119/07-prometheus-configuration-validation.png)

**Hình 07. Kết quả kiểm tra lại ngày 22/12/2026, xác nhận đúng alertmanager.service, 5/5 dịch vụ active và 17 Alert Rules hợp lệ.**

## 11. Đối chiếu cấu hình với repository

### 11.1. Mục đích

Xác minh cấu hình đang vận hành trên VM1 phù hợp
với phiên bản repository tại thời điểm rà soát.

### 11.2. Repository baseline

```text
fdfb03d
Merge pull request #69 from MayaThao/verify/scrum-92-startup
```

Đã xác nhận PR #75 được merge:

```text
f363bd5
Merge pull request #75 from MayaThao/fix/n2-SCRUM-82-preserve-file-sd-targets
```

PR #75 liên quan đến bảo toàn File SD targets
trong quy trình triển khai cấu hình Prometheus.

### 11.3. Phương pháp đối chiếu

Sử dụng commit SHA cố định:

`fdfb03d7858f83c65e0983b4f345ef4a92bd5c08`

Không sử dụng origin/main làm nguồn đối chiếu trực tiếp
vì tham chiếu này có thể thay đổi sau các lần git fetch.

Không sử dụng nội dung working tree cục bộ trên VM1
làm nguồn đối chiếu vì working tree còn các thay đổi
từ những nhiệm vụ trước.

Đọc riêng nội dung repository và cấu hình đang vận hành
vào các file tạm. Chỉ thực hiện so sánh khi cả hai thao tác
đọc thành công và nội dung không rỗng.

```bash
(
    cd ~/hkdn-monitoring || exit 1

    BASELINE="fdfb03d7858f83c65e0983b4f345ef4a92bd5c08"

    if ! git cat-file -e "${BASELINE}^{commit}"; then
        echo "ERROR - Baseline commit not found"
        exit 1
    fi

    git log -1 --oneline "$BASELINE" || exit 1

    WORKDIR="$(mktemp -d)" || exit 1
    trap 'rm -rf -- "$WORKDIR"' EXIT

    passed=0
    total=0

    for file in \
        prometheus.yml \
        alert_rules.yml \
        file_sd/targets.yml
    do
        total=$((total + 1))

        repo_file="$WORKDIR/repository-$total"
        live_file="$WORKDIR/live-$total"

        echo "--- $file ---"

        if ! git show \
            "${BASELINE}:monitoring/prometheus/${file}" \
            > "$repo_file"; then
            echo "ERROR - Cannot read repository file"
            continue
        fi

        echo "Repository read: PASS"

        if ! sudo cat "/etc/prometheus/$file" > "$live_file"; then
            echo "ERROR - Cannot read live file"
            continue
        fi

        echo "Live file read: PASS"

        if [[ ! -s "$repo_file" || ! -s "$live_file" ]]; then
            echo "ERROR - Unexpected empty configuration file"
            continue
        fi

        diff -q "$repo_file" "$live_file"
        result=$?

        case "$result" in
            0)
                echo "MATCH - PASS"
                passed=$((passed + 1))
                ;;
            1)
                echo "DIFFERENT - FAIL"
                ;;
            *)
                echo "ERROR - Comparison failed"
                ;;
        esac
    done

    echo "TOTAL: $passed/$total MATCH"

    if [[ "$passed" -eq 3 && "$total" -eq 3 ]]; then
        echo "PASS - All configuration files match fixed baseline"
    else
        echo "FAIL - Configuration validation incomplete"
        exit 1
    fi
)
```

Quy ước đánh giá:

| Điều kiện | Kết quả |
|---|---|
| Hai nguồn đọc thành công và diff trả 0 | MATCH - PASS |
| diff trả 1 | DIFFERENT - FAIL |
| Không đọc được một trong hai nguồn | ERROR |
| File đầu vào rỗng ngoài dự kiến | ERROR |
| diff trả mã lỗi khác | ERROR |

Việc kiểm tra mã thoát của từng thao tác đọc giúp
tránh trường hợp so sánh hai đầu vào rỗng và ghi nhận
kết quả MATCH không chính xác.

Phương pháp chỉ đọc cấu hình, không ghi đè file nguồn.
Các file tạm được tự động dọn dẹp khi kết thúc.

### 11.4. Kết quả đối chiếu

| File | Kết quả | Đánh giá |
|---|---|---|
| prometheus.yml | MATCH | PASS |
| alert_rules.yml | MATCH | PASS |
| file_sd/targets.yml | MATCH | PASS |

Tổng kết: **3/3 file cấu hình trùng khớp**.

**Kết quả kiểm tra lại ngày 22/12/2026 lúc 20:38:35 (UTC+7):**

| File | Repository read | Live file read | So sánh |
|---|---|---|---|
| prometheus.yml | PASS | PASS | MATCH |
| alert_rules.yml | PASS | PASS | MATCH |
| file_sd/targets.yml | PASS | PASS | MATCH |

Tổng kết: **3/3 MATCH với commit baseline cố định**.

Cả hai nguồn của từng file đều được đọc thành công
trước khi thực hiện đối chiếu.

Kết quả kiểm tra lại được ghi nhận từ terminal.
Ảnh 08 ngày 21/12/2026 được giữ nguyên vì đã thể hiện
đúng commit baseline và kết quả đối chiếu ban đầu.

### 11.5. Kiểm tra File Service Discovery

Nội dung file targets.yml đang vận hành:

```yaml
[]
```

Nội dung file targets.yml trên repository baseline:

```yaml
[]
```

Tại thời điểm kiểm tra, file File SD không chứa
target động bổ sung.

Prometheus vẫn ghi nhận 11/11 target UP theo
cấu hình hiện hành.

Không ghi đè hoặc khởi tạo lại targets.yml.

Không thực hiện kiểm thử thêm hoặc xóa target động
trong SCRUM-119.

Kết quả đối chiếu xác nhận trạng thái hiện tại
trùng khớp với repository, không thay thế kiểm thử
chức năng File SD động đã thực hiện trong SCRUM-82.

### 11.6. Bảo toàn cấu hình

Do các file cấu hình đã trùng khớp và vượt qua
kiểm tra promtool, không cần triển khai lại cấu hình.

Không thực hiện:

- Ghi đè prometheus.yml.
- Ghi đè alert_rules.yml.
- Ghi đè hoặc xóa targets.yml.
- Chạy setup-monitoring.sh --deploy.
- Reload hoặc restart Prometheus.

### 11.7. Minh chứng

![08 - Repository configuration comparison](../../infra/evidence/21-12-2026/SCRUM-119/08-repository-configuration-comparison.png)

**Hình 08. Kết quả đối chiếu cấu hình với repository.**

## 12. Rà soát khả năng thu thập metrics Heartbeat

### 12.1. Mục đích

Xác nhận Prometheus trên VM1 có khả năng thu thập
metrics Heartbeat được cung cấp bởi Node Exporter
trên VM2.

Phạm vi kiểm tra không bao gồm thay đổi Heartbeat
Runner hoặc kiểm thử gửi thông báo Telegram thực tế.

### 12.2. Luồng thu thập metrics

```text
Heartbeat Runner (VM2)
        |
        v
Metrics Writer
        |
        v
Node Exporter Textfile Collector (VM2)
        |
        v
Prometheus (VM1)
```

### 12.3. Danh sách metrics

| Metric | Kiểu | Ý nghĩa |
|---|---|---|
| heartbeat_last_check_timestamp_seconds | Gauge | Timestamp lần kiểm tra gần nhất |
| heartbeat_status | Gauge | Trạng thái kiểm tra Heartbeat |
| heartbeat_alerting_enabled | Gauge | Trạng thái cho phép gửi cảnh báo |
| heartbeat_telegram_up | Gauge | Kết quả kiểm tra getMe gần nhất |
| heartbeat_telegram_failures_total | Counter | Số lần sendMessage thất bại |

Chu kỳ kiểm tra Heartbeat theo cấu hình tham chiếu
là 30 giây.

Chu kỳ kiểm tra Telegram Health là 600 giây.

Khung giờ gửi cảnh báo thông thường là 16:15–22:50,
có xét các ngoại lệ vận hành theo thiết kế Heartbeat.

### 12.4. Kiểm tra độ mới của timestamp

Truy vấn timestamp:

```promql
heartbeat_last_check_timestamp_seconds{host="vm-web"}
```

Truy vấn tuổi dữ liệu:

```promql
time() - heartbeat_last_check_timestamp_seconds{host="vm-web"}
```

Thực hiện lấy mẫu tại hai thời điểm cách nhau
60 giây.

Kết quả:

| Nội dung | Lần 1 | Lần 2 |
|---|---|---|
| Thời điểm | 12:59:21 | 13:00:21 |
| Timestamp | 1797832734.196301 | 1797832795.196503 |
| Tuổi dữ liệu | 27,06 giây | 26,39 giây |

Timestamp tăng: **61,00 giây**.

Khoảng thời gian chờ giữa hai lần kiểm tra: 60 giây.

Đánh giá:

- Timestamp lần sau lớn hơn lần trước.
- Tuổi dữ liệu tại cả hai lần lấy mẫu nhỏ hơn 60 giây.
- Prometheus nhận được dữ liệu Heartbeat mới.
- Kết quả phù hợp với chu kỳ cập nhật và scrape
  trong phạm vi hai lần lấy mẫu.

Kết quả: **PASS**.

### 12.5. Minh chứng kiểm tra timestamp

![09 - Heartbeat timestamp freshness](../../infra/evidence/21-12-2026/SCRUM-119/09-heartbeat-timestamp-freshness.png)

**Hình 09. Kết quả kiểm tra độ mới của timestamp Heartbeat.**

### 12.6. Kiểm tra metrics từ Node Exporter VM2

Thực hiện trên VM1:

```bash
curl -fsS --max-time 10 \
  http://100.96.202.53:9100/metrics |
  grep '^heartbeat_'
```

### 12.7. Kiểm tra metrics trên Prometheus

```promql
{__name__=~"heartbeat_.*",host="vm-web"}
```

Đối chiếu kết quả tại thời điểm 13:03:08
ngày 21/12/2026:

| Metric | Node Exporter VM2 | Prometheus VM1 |
|---|---|---|
| heartbeat_alerting_enabled | 0 | 0 |
| heartbeat_last_check_timestamp_seconds | 1797832977.584083 | 1797832977.584083 |
| heartbeat_status | 1 | 1 |
| heartbeat_telegram_failures_total | 0 | 0 |
| heartbeat_telegram_up | 1 | 1 |

Kết quả: **5/5 metrics được thu thập thành công**.

Giá trị timestamp ở Node Exporter được hiển thị
dưới dạng ký hiệu khoa học và có giá trị tương đương
với timestamp trên Prometheus.

### 12.8. Đánh giá metrics

- heartbeat_status = 1: Heartbeat báo cáo trạng thái OK.
- heartbeat_alerting_enabled = 0: phù hợp với thời điểm
  kiểm tra ngoài khung gửi cảnh báo thông thường.
- heartbeat_telegram_up = 1: lần kiểm tra getMe gần nhất
  thành công.
- heartbeat_telegram_failures_total = 0: bộ đếm lỗi gửi
  đang bằng 0 tại thời điểm lấy mẫu.
- Timestamp được cập nhật giữa hai lần kiểm tra.

Không sử dụng heartbeat_telegram_up = 1 để kết luận
sendMessage chắc chắn thành công.

Không sử dụng giá trị counter bằng 0 để kết luận
chưa từng xảy ra lỗi trong toàn bộ lịch sử vận hành.

Không thực hiện gửi Telegram thử nghiệm, kiểm thử
INCIDENT, REMINDER, RECOVERY hoặc SCHEDULE_END
trong nhiệm vụ này.

### 12.9. Kiểm tra labels

Các labels ghi nhận từ truy vấn Prometheus:

| Label | Giá trị |
|---|---|
| job | node |
| instance | 100.96.202.53:9100 |
| host | vm-web |
| site | site-01 |
| rack | rack-02 |
| environment | Server |
| role | webserver |

Metrics Heartbeat được thu thập thông qua target
Node Exporter của VM2 với các labels hiện hành.

Không bổ sung scrape job hoặc thay đổi labels
trong quá trình kiểm tra.

### 12.10. Minh chứng metrics Heartbeat

![09a - Heartbeat metrics validation](../../infra/evidence/21-12-2026/SCRUM-119/09a-heartbeat-metrics-validation.png)

**Hình 09a. Kết quả đối chiếu 5 metrics Heartbeat giữa VM2 và VM1.**

## 13. Bảo toàn cấu hình và dữ liệu vận hành

### 13.1. Nguyên tắc thực hiện

Trong quá trình rà soát:

- Ưu tiên các thao tác chỉ đọc.
- Không thay đổi kiến trúc hệ thống.
- Không ghi đè cấu hình Monitoring hiện có.
- Không xóa target động.
- Không thay đổi dashboard.
- Không chỉnh sửa Alert Rules.
- Không thay đổi Alertmanager routing hoặc inhibition.
- Không thay đổi cấu hình Telegram.
- Không chỉnh sửa Heartbeat Runner trên VM2.

### 13.2. Sao lưu cấu hình

Đã ghi nhận sự tồn tại của các bản sao lưu cấu hình
từ các giai đoạn triển khai trước trên VM1.

Không tạo bản sao lưu mới của các file cấu hình
Prometheus trong SCRUM-119 vì không thực hiện
thay đổi nội dung các file này.

Thay đổi thực tế thuộc phạm vi xử lý dịch vụ IPMI
bằng systemctl, không chỉnh sửa trực tiếp file
cấu hình Prometheus.

Phương án khôi phục trạng thái IPMI được ghi nhận
tại mục 5.5.

Nếu cần thay đổi Firewall hoặc cấu hình Monitoring
trong giai đoạn tiếp theo, phải thực hiện sao lưu
trước khi áp dụng.

### 13.3. Bảo toàn repository

Working tree trên VM1 còn các thay đổi cục bộ
từ những nhiệm vụ trước.

Không thực hiện git pull, git reset --hard hoặc
git clean trên repository VM1.

Sử dụng commit baseline cố định để đối chiếu nội dung cấu hình
mà không thay đổi working tree.

Trên máy Windows, các thay đổi chưa hoàn thành
của SCRUM-103 được lưu tạm bằng git stash trước
khi tạo branch riêng cho SCRUM-119.

Branch thực hiện:

```text
docs/n2-SCRUM-119-vm1-monitoring-validation
```

Branch được tạo từ origin/main tại commit fdfb03d.

## 14. Tổng hợp thiếu sót và phương án xử lý

| STT | Nội dung | Phương án | Trạng thái |
|---|---|---|---|
| 1 | openipmi.service failed | Vô hiệu hóa dịch vụ IPMI không sử dụng | Đã xử lý |
| 2 | IPMI sensor timer không đáp ứng điều kiện phần cứng | Vô hiệu hóa timer | Đã xử lý |
| 3 | UFW trên VM1 inactive | Rà soát chính sách truy cập và thống nhất với trưởng nhóm | Cần xác nhận |
| 4 | VM2 sử dụng kết nối Tailscale relay | Theo dõi độ trễ và phối hợp khi phát sinh vấn đề | Ghi nhận |
| 5 | Working tree VM1 còn thay đổi cục bộ | Không ghi đè; đối chiếu theo commit baseline cố định | Đã bảo toàn |
| 6 | Kiểm tra ngoài khung giờ vận hành thông thường | Xác nhận việc phối hợp với các thành viên liên quan | Cần xác nhận |

Không phát hiện lỗi cú pháp cấu hình Prometheus,
lỗi thu thập target hoặc lỗi Blackbox Probe tại
thời điểm kiểm tra.

Các nội dung cần xác nhận không được xem là đã
hoàn thành chỉ dựa trên kết quả kiểm tra kỹ thuật.

## 15. Đối chiếu tiêu chí hoàn thành SCRUM-119

| STT | Tiêu chí hoàn thành | Kết quả | Minh chứng |
|---|---|---|---|
| 1 | VM1 hoạt động bình thường và có tài nguyên đáp ứng vận hành | PASS tại thời điểm kiểm tra | 01 |
| 2 | Hostname, IP và cấu hình mạng được xác minh | PASS | 05 |
| 3 | SSH và Tailscale hoạt động bình thường | PASS | 05 |
| 4 | Các dịch vụ Monitoring hoạt động ổn định | PASS tại thời điểm kiểm tra | 02, 03, 07 |
| 5 | Cấu hình Prometheus và Alert Rules vượt qua promtool | PASS | 07 |
| 6 | VM1 kết nối được các cổng dịch vụ cần thiết trên VM2 và VM3 | PASS – 5/5 | 06 |
| 7 | Các target dự kiến hoạt động có trạng thái UP | PASS – 11/11 | 03 |
| 8 | Prometheus thu thập metrics theo cấu hình hiện hành | PASS | 03, 04, 09, 09a |
| 9 | Blackbox Probe trả về kết quả thành công | PASS – 4/4 | 04 |
| 10 | Thiếu sót được xử lý hoặc ghi nhận nguyên nhân và phương án | Đã xử lý IPMI; ghi nhận Firewall | 02, 06 |
| 11 | Không làm ảnh hưởng target động, dashboard, Alert Rules và thông báo hiện có | Không thay đổi các thành phần này; chưa kiểm thử hồi quy toàn bộ | 03, 07, 08, 09a |
| 12 | Có kết quả kiểm tra và hình ảnh minh chứng tương ứng | Đủ 10 ảnh | 01–09a |

Các nội dung rà soát bổ sung:

| Nội dung | Kết quả |
|---|---|
| Đối chiếu cấu hình với repository | PASS – 3/3 file |
| Rà soát Firewall | Đã kiểm tra; còn nội dung cần xác nhận |
| Thu thập metrics Heartbeat | PASS – 5/5 metrics |
| Độ mới timestamp Heartbeat | PASS |
| Sao lưu trước thay đổi cấu hình Prometheus | Không phát sinh thay đổi file cấu hình |
| Tổng hợp hình ảnh minh chứng | 10 ảnh |

Kết quả kỹ thuật đáp ứng các nội dung kiểm tra chính
của SCRUM-119 tại thời điểm thực hiện.

Việc xác nhận hoàn thành chính thức cần thông qua
review và xử lý hoặc thống nhất các nội dung còn mở.

## 16. Danh sách minh chứng

Thư mục lưu trữ:

```text
infra/evidence/21-12-2026/SCRUM-119/
```

| STT | Tên file | Nội dung |
|---|---|---|
| 01 | 01-vm1-system-resource-validation.png | Tài nguyên VM1 |
| 02 | 02-service-health-validation.png | Dịch vụ hệ thống và IPMI |
| 03 | 03-monitoring-health-validation.png | Monitoring và Targets |
| 04 | 04-probe-and-mysql-validation.png | Blackbox và MySQL |
| 05 | 05-network-connectivity-validation.png | Mạng, SSH và Tailscale |
| 06 | 06-firewall-and-port-validation.png | Firewall và cổng dịch vụ |
| 07 | 07-prometheus-configuration-validation.png | Promtool và Alert Rules |
| 08 | 08-repository-configuration-comparison.png | Đối chiếu repository |
| 09 | 09-heartbeat-timestamp-freshness.png | Độ mới timestamp Heartbeat |
| 09a | 09a-heartbeat-metrics-validation.png | Năm metrics Heartbeat |

Tổng số minh chứng: **10 ảnh PNG**.

## 17. Tổng kết

### 17.1. Kết quả đạt được

| Nội dung | Kết quả |
|---|---|
| Tài nguyên VM1 | Đáp ứng vận hành hiện tại |
| Failed systemd units | 0 |
| Dịch vụ Monitoring | 5/5 active |
| Cổng dịch vụ VM1 | 6/6 LISTEN |
| Kết nối TCP đến VM2 và VM3 | 5/5 thành công |
| Prometheus Targets | 11/11 UP |
| Blackbox Probe | 4/4 thành công |
| MySQL Exporter | mysql_up = 1 |
| Alert Rules | 17 rules vượt qua promtool |
| Đối chiếu cấu hình | 3/3 file MATCH |
| Heartbeat metrics | 5/5 metrics |
| Heartbeat timestamp | Tăng 61 giây |
| Tuổi timestamp Heartbeat | 27,06 và 26,39 giây |
| Minh chứng | 10 ảnh |

### 17.2. Nội dung cần tiếp tục theo dõi

- Chính sách Firewall và phạm vi truy cập VM1.
- Chính sách Tailscale ACL.
- Độ ổn định kết nối VM2 qua relay.
- Xác nhận phối hợp vận hành ngoài khung giờ.
- Review kết quả và minh chứng SCRUM-119.

### 17.3. Kết luận

Quá trình rà soát ngày 21/12/2026 xác nhận VM1
có khả năng vận hành các dịch vụ Monitoring,
kết nối đến VM2 và VM3, thu thập metrics và thực hiện
các Blackbox Probe theo cấu hình hiện hành.

Cấu hình Prometheus và Alert Rules hợp lệ,
đồng thời trùng khớp với repository baseline
tại thời điểm kiểm tra.

Khả năng thu thập metrics Heartbeat từ VM2
được xác nhận thông qua đầy đủ năm metrics
và sự cập nhật của timestamp.

Các thành phần IPMI không phù hợp với môi trường
máy ảo đã được vô hiệu hóa mà không gỡ bỏ package.

Hiện trạng Firewall được ghi nhận để tiếp tục
thống nhất phương án xử lý, không tự ý thay đổi
chính sách truy cập trong phiên kiểm tra.

Không thực hiện triển khai lại cấu hình Prometheus
do không phát hiện sai lệch cần xử lý.

Kết quả và minh chứng được tổng hợp để phục vụ
review, nghiệm thu và bàn giao môi trường Monitoring
Server trong các giai đoạn tiếp theo.

## 18. Tài liệu tham chiếu

### 18.1. Jira và Pull Request

- [SCRUM-119 – Rà soát và hoàn thiện môi trường Monitoring Server](https://hkdn-monitoring.atlassian.net/browse/SCRUM-119)
- [SCRUM-82 – PR #75: Bảo toàn File SD targets](https://github.com/MayaThao/hkdn-monitoring/pull/75)
- [SCRUM-102 – PR #74: Heartbeat Prometheus Integration](https://github.com/MayaThao/hkdn-monitoring/pull/74)
- [SCRUM-104 – PR #77: Heartbeat Deployment](https://github.com/MayaThao/hkdn-monitoring/pull/77)
- [Repository baseline fdfb03d](https://github.com/MayaThao/hkdn-monitoring/commit/fdfb03d7858f83c65e0983b4f345ef4a92bd5c08)

### 18.2. Tài liệu nội bộ repository

- [Quy định đóng góp và làm việc nhóm](../../CONTRIBUTING.md)
- [Thiết kế giám sát Cloud và Data Center](../design/rd1-cloud-datacenter-monitoring.md)
- [Test Plan Framework](test-plan-framework.md)
- [Kiểm tra kết nối VM1](n2-vm1-connectivity-check.md)
- [Cấu hình Monitoring VM1](n2-vm1-monitoring-configuration.md)
- [Thiết lập Database Server VM3](n2-vm3-database-setup.md)
- [Thiết kế logic Heartbeat](n2-heartbeat-logic-design.md)
- [Tích hợp Heartbeat với Prometheus](n2-heartbeat-prometheus-integration.md)
- [Prometheus Configuration](../../monitoring/prometheus/prometheus.yml)
- [Prometheus Alert Rules](../../monitoring/prometheus/alert_rules.yml)
- [File Service Discovery Targets](../../monitoring/prometheus/file_sd/targets.yml)

---

Người thực hiện: Chung Tiểu Phi – Nhóm N2.

Ngày thực hiện: 21/12/2026.
