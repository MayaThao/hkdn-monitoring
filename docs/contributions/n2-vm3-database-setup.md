# BÁO CÁO CÔNG VIỆC TUẦN 5
# TRIỂN KHAI VÀ CẤU HÌNH VM3 – DATABASE SERVER

- **Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu
- **Nhóm:** Nhóm 2
- **Thời gian thực hiện:** 29/11/2026 – 05/12/2026
- **Máy chủ phụ trách:** VM1 – Monitoring Server và VM3 – Database Server
- **Thành viên phối hợp:** Phi và Sương

---

## 1. Mục tiêu công việc

Trong tuần 5, nhóm triển khai VM3 với vai trò Database Server nhằm bổ sung máy chủ cơ sở dữ liệu vào hệ thống giám sát tập trung.

Các mục tiêu chính:

- Dựng và cấu hình môi trường VM3 – Database Server.
- Cài đặt và kiểm tra hoạt động của MySQL Server.
- Cài đặt Node Exporter để thu thập các thông số hệ thống trên VM3.
- Cài đặt MySQL Exporter để thu thập các chỉ số hoạt động của MySQL Server.
- Kiểm tra khả năng truy cập các dịch vụ Exporter từ VM1 thông qua mạng Tailscale.
- Bổ sung VM3 vào cấu hình Prometheus trên VM1.
- Kiểm tra trạng thái các Prometheus Targets và xác nhận chỉ số `mysql_up`.

## 2. Thông tin cấu hình VM3

VM3 được triển khai với vai trò Database Server, sử dụng Ubuntu Server và kết nối với các máy chủ trong hệ thống thông qua Tailscale.

| Thành phần | Thông tin |
|---|---|
| Tên máy ảo | VM3 – Database Server |
| Hostname | `vm3-database` |
| Hệ điều hành | Ubuntu Server 26.04.1 LTS |
| Tài khoản đăng nhập | `vboxuser` |
| Địa chỉ Tailscale | `100.75.248.109` |
| MySQL Server | TCP port `3306` |
| Node Exporter | TCP port `9100` |
| MySQL Exporter | TCP port `9104` |

**Hình 01:** Thông tin hệ thống và cấu hình cơ bản của VM3 (`01-vm3-server-information.png`).

## 3. Cài đặt và kiểm tra MySQL Server

### 3.1. Cài đặt MySQL Server

MySQL Server được cài đặt trên VM3 để cung cấp dịch vụ cơ sở dữ liệu cho hệ thống.

Cập nhật danh sách gói:

```bash
sudo apt update
```

Cài đặt MySQL Server:

```bash
sudo apt install mysql-server -y
```

### 3.2. Kiểm tra hoạt động

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status mysql
```

Kiểm tra trạng thái hoạt động:

```bash
sudo systemctl is-active mysql
```

Kiểm tra phiên bản MySQL:

```bash
mysql --version
```

**Kết quả:** MySQL Server được cài đặt và hoạt động trên VM3.

**Hình 02:** Trạng thái hoạt động của MySQL Server (`02-mysql-server-status.png`).

## 4. Cài đặt và cấu hình Node Exporter trên VM3

### 4.1. Mục đích

Node Exporter được triển khai trên VM3 để thu thập các chỉ số tài nguyên hệ thống như CPU, RAM, dung lượng ổ đĩa, mạng và các thông số hoạt động khác.

Node Exporter cung cấp dữ liệu metrics tại cổng `9100` để Prometheus trên VM1 thu thập.

### 4.2. Tải và cài đặt Node Exporter

Sử dụng Node Exporter phiên bản 1.9.1.

Khai báo phiên bản và chuyển đến thư mục tạm:

```bash
NODE_EXPORTER_VERSION="1.9.1"
cd /tmp
```

Tải gói cài đặt:

```bash
wget "https://github.com/prometheus/node_exporter/releases/download/v${NODE_EXPORTER_VERSION}/node_exporter-${NODE_EXPORTER_VERSION}.linux-amd64.tar.gz"
```

Giải nén:

```bash
tar xvf "node_exporter-${NODE_EXPORTER_VERSION}.linux-amd64.tar.gz"
```

Sao chép chương trình thực thi vào thư mục hệ thống:

```bash
sudo cp "node_exporter-${NODE_EXPORTER_VERSION}.linux-amd64/node_exporter" /usr/local/bin/
```

Tạo tài khoản hệ thống dành riêng cho Node Exporter:

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin node_exporter
```

### 4.3. Cấu hình systemd

Tạo file dịch vụ:

```bash
sudo nano /etc/systemd/system/node_exporter.service
```

Nội dung cấu hình:

```ini
[Unit]
Description=Prometheus Node Exporter
After=network.target

[Service]
User=node_exporter
Group=node_exporter
Type=simple
ExecStart=/usr/local/bin/node_exporter
Restart=always

[Install]
WantedBy=multi-user.target
```

Lưu file, sau đó nạp lại systemd và khởi động dịch vụ:

```bash
sudo systemctl daemon-reload
sudo systemctl enable node_exporter
sudo systemctl start node_exporter
```

### 4.4. Kiểm tra trạng thái Node Exporter

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status node_exporter
```

Kiểm tra dữ liệu metrics tại máy chủ:

```bash
curl -s http://localhost:9100/metrics | head -n 20
```

**Kết quả:** Node Exporter hoạt động trên VM3 và cung cấp dữ liệu metrics tại cổng `9100`.

**Hình 03:** Trạng thái hoạt động của Node Exporter trên VM3 (`03-vm3-node-exporter-status.png`).

## 5. Cài đặt và cấu hình MySQL Exporter trên VM3

### 5.1. Mục đích

MySQL Exporter được triển khai để thu thập các chỉ số liên quan đến MySQL Server, hỗ trợ Prometheus giám sát tình trạng hoạt động của cơ sở dữ liệu.

MySQL Exporter cung cấp dữ liệu metrics tại cổng `9104`.

### 5.2. Tải và cài đặt MySQL Exporter

Sử dụng MySQL Exporter phiên bản 0.21.0.

Khai báo phiên bản và chuyển đến thư mục tạm:

```bash
MYSQL_EXPORTER_VERSION="0.21.0"
cd /tmp
```

Tải gói cài đặt:

```bash
wget "https://github.com/prometheus/mysqld_exporter/releases/download/v${MYSQL_EXPORTER_VERSION}/mysqld_exporter-${MYSQL_EXPORTER_VERSION}.linux-amd64.tar.gz"
```

Giải nén:

```bash
tar xvf "mysqld_exporter-${MYSQL_EXPORTER_VERSION}.linux-amd64.tar.gz"
```

Sao chép chương trình thực thi vào thư mục hệ thống:

```bash
sudo cp "mysqld_exporter-${MYSQL_EXPORTER_VERSION}.linux-amd64/mysqld_exporter" /usr/local/bin/
```

Tạo tài khoản hệ thống dành riêng cho MySQL Exporter:

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin mysqld_exporter
```

### 5.3. Tạo tài khoản MySQL dành cho Exporter

Đăng nhập MySQL:

```bash
sudo mysql
```

Tạo tài khoản riêng cho MySQL Exporter:

```sql
CREATE USER 'exporter'@'localhost' IDENTIFIED BY 'YOUR_EXPORTER_PASSWORD';
```

Cấp các quyền cần thiết để Exporter thu thập dữ liệu:

```sql
GRANT SELECT, PROCESS, REPLICATION CLIENT ON *.* TO 'exporter'@'localhost';
```

Áp dụng thay đổi:

```sql
FLUSH PRIVILEGES;
```

Thoát MySQL:

```sql
EXIT;
```

**Lưu ý:** `YOUR_EXPORTER_PASSWORD` là giá trị thay thế. Khi triển khai thực tế, sử dụng mật khẩu đã thiết lập trên VM3 và không đưa mật khẩu thật vào tài liệu Git.

### 5.4. Kiểm tra tài khoản và quyền truy cập

Kiểm tra tài khoản Exporter:

```bash
sudo mysql -e "SELECT User, Host FROM mysql.user WHERE User='exporter';"
```

Kiểm tra quyền đã cấp:

```bash
sudo mysql -e "SHOW GRANTS FOR 'exporter'@'localhost';"
```

**Kết quả:** Tài khoản `exporter` được tạo trên MySQL với các quyền cần thiết để phục vụ việc thu thập metrics.

### 5.5. Cấu hình thông tin kết nối

Tạo file cấu hình:

```bash
sudo nano /etc/.mysqld_exporter.cnf
```

Nội dung:

```ini
[client]
user=exporter
password=YOUR_EXPORTER_PASSWORD
```

Phân quyền bảo vệ file cấu hình:

```bash
sudo chown mysqld_exporter:mysqld_exporter /etc/.mysqld_exporter.cnf
sudo chmod 600 /etc/.mysqld_exporter.cnf
```

Kiểm tra quyền truy cập:

```bash
sudo stat -c '%U:%G %a %n' /etc/.mysqld_exporter.cnf
```

File cấu hình được giới hạn quyền truy cập ở mức `600` và thuộc sở hữu của tài khoản hệ thống `mysqld_exporter`.

### 5.6. Cấu hình dịch vụ MySQL Exporter

Tạo hoặc chỉnh sửa file systemd:

```bash
sudo nano /etc/systemd/system/mysqld_exporter.service
```

Nội dung cấu hình:

```ini
[Unit]
Description=Prometheus MySQL Exporter
After=network.target mysql.service
Requires=mysql.service

[Service]
User=mysqld_exporter
Group=mysqld_exporter
Type=simple
ExecStart=/usr/local/bin/mysqld_exporter --config.my-cnf=/etc/.mysqld_exporter.cnf
Restart=always

[Install]
WantedBy=multi-user.target
```

Nạp lại systemd và khởi động dịch vụ:

```bash
sudo systemctl daemon-reload
sudo systemctl enable mysqld_exporter
sudo systemctl restart mysqld_exporter
```

### 5.7. Kiểm tra trạng thái MySQL Exporter

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status mysqld_exporter
```

Kiểm tra metrics:

```bash
curl -s http://localhost:9104/metrics | grep mysql_up
```

**Kết quả:** MySQL Exporter hoạt động trên VM3, sử dụng tài khoản hệ thống riêng và đọc thông tin kết nối từ file cấu hình đã được phân quyền bảo vệ.

**Hình 04:** Trạng thái hoạt động của MySQL Exporter trên VM3 (`04-vm3-mysql-exporter-status.png`).

**Hình 05:** Dữ liệu metrics do MySQL Exporter cung cấp (`05-vm3-mysql-exporter-metrics.png`).

## 6. Kiểm tra Node Exporter trên VM1

Bên cạnh việc triển khai Exporter trên VM3, nhóm kiểm tra trạng thái Node Exporter trên VM1 – Monitoring Server để bảo đảm máy chủ giám sát vẫn hoạt động bình thường.

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status node_exporter
```

Kiểm tra dữ liệu metrics:

```bash
curl -s http://localhost:9100/metrics | head -n 20
```

**Kết quả:** Node Exporter trên VM1 hoạt động và cung cấp dữ liệu metrics phục vụ Prometheus.

**Hình 06:** Trạng thái hoạt động của Node Exporter trên VM1 (`06-vm1-node-exporter-status.png`).

**Hình 07:** Dữ liệu metrics của Node Exporter trên VM1 (`07-vm1-node-exporter-metrics.png`).

## 7. Kiểm tra kết nối từ VM1 đến các máy chủ

### 7.1. Kiểm tra VM1 truy cập Node Exporter trên VM2

Từ VM1, sử dụng địa chỉ Tailscale của VM2 để kiểm tra khả năng truy cập Node Exporter:

```bash
curl -s http://100.96.202.53:9100/metrics | head -n 20
```

**Kết quả:** VM1 truy cập được dữ liệu metrics của Node Exporter trên VM2 thông qua mạng Tailscale.

**Hình 08:** Kiểm tra VM1 truy cập Node Exporter trên VM2 (`08-vm1-access-vm2-node-exporter.png`).

### 7.2. Kiểm tra VM1 truy cập MySQL Exporter trên VM3

Từ VM1, thực hiện kiểm tra endpoint MySQL Exporter trên VM3:

```bash
curl --max-time 5 -s http://100.75.248.109:9104/metrics | grep mysql_up
```

Kết quả kiểm tra:

```text
# HELP mysql_up Whether the MySQL server is up.
# TYPE mysql_up gauge
mysql_up 1
```

Trong đó, `mysql_up 1` cho biết MySQL Exporter kết nối được đến MySQL Server và cơ sở dữ liệu đang hoạt động.

**Kết quả:** VM1 truy cập được MySQL Exporter trên VM3 và nhận được chỉ số `mysql_up` có giá trị `1`.

**Hình 09:** Kiểm tra VM1 truy cập MySQL Exporter trên VM3 (`09-vm1-access-vm3-mysql-exporter.png`).

### 7.3. Kiểm tra VM1 truy cập Node Exporter trên VM3

Tiếp tục kiểm tra khả năng truy cập Node Exporter trên VM3 từ VM1:

```bash
curl --max-time 5 -s http://100.75.248.109:9100/metrics | head -n 20
```

**Kết quả:** VM1 truy cập được endpoint Node Exporter trên VM3 và nhận được dữ liệu metrics hệ thống.

**Hình 10:** Kiểm tra VM1 truy cập Node Exporter trên VM3 (`10-vm1-access-vm3-node-exporter.png`).

### 8.1. Bổ sung VM3 vào cấu hình Prometheus

Trên VM1 – Monitoring Server, cập nhật file cấu hình Prometheus:

```bash
sudo nano /etc/prometheus/prometheus.yml
```

Trong phần `scrape_configs` hiện có, bổ sung VM3 vào Job `node` đã được cấu hình để giám sát VM1 và VM2. Không tạo thêm Job `node` mới.

Cụ thể, thêm target VM3 (`100.75.248.109:9100`) vào danh sách `targets` của Job `node`, đồng thời giữ nguyên các target và nhãn hiện có của VM1, VM2.

Đối với target VM3 trong Job `node`, sử dụng nhãn:

```yaml
        labels:
          host: vm-db
          environment: Server
```

Tiếp theo, tạo thêm Job `mysql` để thu thập metrics từ MySQL Exporter trên VM3:

```yaml
  - job_name: 'mysql'
    static_configs:
      - targets: ['100.75.248.109:9104']
        labels:
          host: vm-db
          environment: Data Center Simulation
```

**Lưu ý:** Các cấu hình trên được đặt bên trong phần `scrape_configs` hiện có. Không tạo thêm khóa `scrape_configs:` mới và không xóa các target VM1, VM2 đã được cấu hình trước đó.

Kiểm tra tính hợp lệ của cấu hình Prometheus:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Nếu cấu hình hợp lệ, khởi động lại Prometheus:

```bash
sudo systemctl restart prometheus
```

Kiểm tra trạng thái dịch vụ:

```bash
sudo systemctl status prometheus
```

Sau khi cập nhật:
- Job `node` tiếp tục thu thập metrics hệ thống từ VM1, VM2 và VM3 thông qua Node Exporter tại cổng `9100`.
- Job `mysql` thu thập metrics cơ sở dữ liệu từ MySQL Exporter trên VM3 tại cổng `9104`.
- Target VM3 sử dụng nhãn `host: vm-db` để nhận diện máy chủ trong hệ thống giám sát.
### 8.2. Kiểm tra trạng thái các Target trên Prometheus

Truy cập giao diện Prometheus trên VM1 thông qua địa chỉ:

```text
http://192.168.56.10:9090/targets
```

Kiểm tra trạng thái các Target sau khi bổ sung VM3 vào cấu hình Prometheus.

**Kết quả kiểm tra thực tế:**

- Job `node`: cả 3 Target tương ứng với VM1, VM2 và VM3 đều hiển thị trạng thái `UP` (3/3 UP).
- Job `mysql`: Target MySQL Exporter trên VM3 tại địa chỉ `100.75.248.109:9104` hiển thị trạng thái `UP` (1/1 UP).
- Job `prometheus`: Target Prometheus trên VM1 hiển thị trạng thái `UP` (1/1 UP).
- Các nhãn nhận diện của VM3 được ghi nhận chính xác, bao gồm `host="vm-db"` và nhãn `environment` tương ứng với từng Job.

**Kết luận:** Prometheus trên VM1 đã thu thập dữ liệu thành công từ Node Exporter của cả ba máy chủ VM1, VM2, VM3 và MySQL Exporter trên VM3. Các Target được kiểm tra đều hoạt động bình thường, xác nhận việc tích hợp VM3 vào hệ thống giám sát đã hoàn thành.

**Hình 11.** Kết quả kiểm tra trạng thái các Target VM3 trên giao diện Prometheus (`11-vm1-prometheus-targets-vm3.png`).
### 8.3. Kiểm tra chỉ số MySQL

Trên giao diện Prometheus, nhập truy vấn PromQL sau để kiểm tra khả năng kết nối giữa MySQL Exporter và MySQL Server trên VM3:

```promql
mysql_up{job="mysql", host="vm-db"}
```

**Kết quả kiểm tra thực tế:**

```text
mysql_up{environment="Data Center Simulation", host="vm-db", instance="100.75.248.109:9104", job="mysql"} 1
```

Trong đó:

- `job="mysql"`: Xác định Job thu thập metrics từ MySQL Exporter.
- `host="vm-db"`: Nhãn nhận diện máy chủ Database Server.
- `instance="100.75.248.109:9104"`: Địa chỉ IP và cổng của MySQL Exporter trên VM3.
- Giá trị `1`: Cho biết MySQL Exporter kết nối thành công đến MySQL Server.

**Kết luận:** Prometheus truy vấn thành công chỉ số `mysql_up` với giá trị `1`, xác nhận MySQL Exporter trên VM3 đang hoạt động và kết nối thành công đến MySQL Server.

**Hình 12.** Kết quả truy vấn `mysql_up{job="mysql", host="vm-db"}` trên giao diện Prometheus (`12-vm1-prometheus-mysql-up.png`).
## 9. Kiểm tra cấu hình Alert Rules

Trên VM1, kiểm tra tính hợp lệ của file cấu hình cảnh báo:

```bash
sudo promtool check rules /etc/prometheus/alert_rules.yml
```

**Kết quả:** Prometheus xác nhận tìm thấy 12 alert rules hợp lệ.

```text
SUCCESS: 12 rules found
```

Việc kiểm tra giúp bảo đảm các luật cảnh báo có thể được Prometheus đọc và sử dụng trong quá trình giám sát.

## 10. Công việc dự kiến trong tuần 6

Để phục vụ việc kiểm tra kết nối trực tiếp đến MySQL Server bằng Blackbox Exporter trong tuần 6, cần tiếp tục hoàn thiện cấu hình truy cập mạng trên VM3.

Các nội dung dự kiến:

- Điều chỉnh cấu hình MySQL để lắng nghe trên địa chỉ phù hợp, dự kiến `bind-address = 0.0.0.0`.
- Cấu hình UFW cho phép địa chỉ Tailscale của VM1 truy cập TCP port `3306`.
- Giới hạn quyền truy cập, không mở cổng MySQL công khai cho các nguồn không cần thiết.
- Kiểm tra kết nối từ VM1 đến MySQL Server trên VM3.

**Lưu ý:** Đây là nội dung dự kiến thực hiện trong tuần 6, không được xem là công việc đã hoàn thành trong phạm vi báo cáo tuần 5.

## 11. Kết quả đạt được

Sau quá trình triển khai và kiểm tra, nhóm đạt được các kết quả sau:

| STT | Nội dung | Kết quả |
|---|---|---|
| 1 | Dựng VM3 – Database Server | Hoàn thành |
| 2 | Cài đặt MySQL Server | Hoàn thành |
| 3 | Cài đặt Node Exporter trên VM3 | Hoàn thành |
| 4 | Cài đặt MySQL Exporter trên VM3 | Hoàn thành |
| 5 | Kiểm tra metrics Node Exporter trên VM3 | Hoàn thành |
| 6 | Kiểm tra metrics MySQL Exporter trên VM3 | Hoàn thành |
| 7 | Kiểm tra truy cập VM1 đến Node Exporter trên VM2 | Hoàn thành |
| 8 | Kiểm tra truy cập VM1 đến Node Exporter trên VM3 | Hoàn thành |
| 9 | Kiểm tra truy cập VM1 đến MySQL Exporter trên VM3 | Hoàn thành |
| 10 | Bổ sung VM3 vào cấu hình Prometheus | Hoàn thành |
| 11 | Kiểm tra Prometheus Targets và chỉ số `mysql_up` | Hoàn thành |
| 12 | Kiểm tra Alert Rules | Hoàn thành |

## 12. Kết luận

Trong tuần 5, nhóm đã triển khai VM3 với vai trò Database Server, cài đặt và cấu hình MySQL Server, Node Exporter và MySQL Exporter.

Các dịch vụ Exporter trên VM3 đã được kiểm tra từ VM1 thông qua mạng Tailscale. Đồng thời, VM3 đã được bổ sung vào cấu hình Prometheus trên VM1 nhằm thu thập và giám sát tập trung các chỉ số hệ thống cũng như cơ sở dữ liệu.

Kết quả triển khai góp phần hoàn thiện hệ thống giám sát nhiều máy chủ, tạo cơ sở để tiếp tục thực hiện các nội dung kiểm tra kết nối cơ sở dữ liệu và giám sát nâng cao trong tuần 6.

## 13. Danh mục hình ảnh minh chứng

Các hình ảnh minh chứng được lưu tại thư mục:

```text
infra/evidence/02-12-2026/vm3-database-setup/
```

| STT | Tên hình ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm3-server-information.png` | Thông tin hệ thống và cấu hình VM3 |
| 02 | `02-mysql-server-status.png` | Trạng thái hoạt động của MySQL Server |
| 03 | `03-vm3-node-exporter-status.png` | Trạng thái Node Exporter trên VM3 |
| 04 | `04-vm3-mysql-exporter-status.png` | Trạng thái MySQL Exporter trên VM3 |
| 05 | `05-vm3-mysql-exporter-metrics.png` | Dữ liệu metrics của MySQL Exporter |
| 06 | `06-vm1-node-exporter-status.png` | Trạng thái Node Exporter trên VM1 |
| 07 | `07-vm1-node-exporter-metrics.png` | Dữ liệu metrics của Node Exporter trên VM1 |
| 08 | `08-vm1-access-vm2-node-exporter.png` | Kiểm tra VM1 truy cập Node Exporter trên VM2 |
| 09 | `09-vm1-access-vm3-mysql-exporter.png` | Kiểm tra VM1 truy cập MySQL Exporter trên VM3 |
| 10 | `10-vm1-access-vm3-node-exporter.png` | Kiểm tra VM1 truy cập Node Exporter trên VM3 |
| 11 | `11-vm1-prometheus-targets-vm3.png` | Prometheus Targets liên quan đến VM3 |
| 12 | `12-vm1-prometheus-mysql-up.png` | Kết quả truy vấn chỉ số `mysql_up` trên Prometheus |

---

**Đường dẫn báo cáo:** `docs/contributions/vm3-database-setup.md`

**Thư mục hình ảnh:** `infra/evidence/02-12-2026/vm3-database-setup/`