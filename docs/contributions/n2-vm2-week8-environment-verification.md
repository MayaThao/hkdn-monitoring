# [N2-VM2] TUẦN 8 – TASK 1 – RÀ SOÁT VÀ HOÀN THIỆN MÔI TRƯỜNG WEB SERVER

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu\
**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET\
**Nhóm thực hiện:** Nhóm 2\
**Thành viên:** Mai Trần Thu Sương\
**Máy ảo phụ trách:** VM2 – Web Server\
**Giai đoạn:** Tuần 8 – Task 1\
**Thời gian thực hiện:** 20/12/2026 – 26/12/2026\
**Ngày rà soát:** 21/12/2026

## I. MỤC ĐÍCH VÀ PHẠM VI

VM2 cung cấp dịch vụ Web qua Nginx, xuất số liệu tài nguyên qua Node Exporter và chạy Heartbeat để theo dõi hệ thống giám sát trên VM1. Đợt rà soát ngày 21/12/2026 tập trung xác minh khả năng vận hành của ba dịch vụ này sau khi máy ảo khởi động lại.

Các nội dung kiểm tra bao gồm tài nguyên máy ảo, mạng, khả năng quản trị từ xa, quyền truy cập của Heartbeat và dữ liệu tại cổng 9100. Đối với các thành phần đã điều chỉnh trong tuần 7, đợt rà soát kiểm tra lại tài khoản vận hành, phiên bản mã nguồn và khả năng tự gắn filesystem thử nghiệm.

Các phép thử HTTP được thực hiện trực tiếp trên VM2. Kết quả kết nối đến VM1 trong báo cáo này giới hạn ở đường định tuyến và phản hồi Tailscale.

## II. MÔI TRƯỜNG TRIỂN KHAI VÀ PHƯƠNG PHÁP KIỂM TRA

### 1. Thành phần hệ thống thuộc phạm vi VM2

| Thành phần | Địa chỉ, cổng hoặc vị trí | Vai trò |
|---|---|---|
| VM2 – Web Server | `vm2-webserver`; Tailscale `100.96.202.53` | Cung cấp dịch vụ Web và metrics |
| VM1 – Monitoring Server | Tailscale `100.88.182.70` | Máy giám sát từ xa, được dùng làm đối tượng kiểm tra kết nối Tailscale |
| SSH | TCP 22 | Quản trị máy ảo |
| Nginx | TCP 80 | Cung cấp dịch vụ HTTP |
| Node Exporter | TCP 9100, đường dẫn `/metrics` | Cung cấp metrics tài nguyên và metrics từ Textfile Collector |
| Heartbeat Runner | `heartbeat-runner.service` | Chạy chương trình Heartbeat trên máy độc lập với VM1 |
| Mã nguồn triển khai | `/opt/hkdn-monitoring/monitoring/heartbeat/` | Module Python và file cấu hình RD-2 |
| File môi trường | `/etc/heartbeat/heartbeat.env` | Lưu thông tin xác thực ngoài repository |
| File metrics | `/var/lib/heartbeat/metrics/heartbeat.prom` | Metrics Heartbeat dạng Prometheus textfile |
| TESTFS | `/mnt/testfs` | Filesystem thử nghiệm phục vụ AS-03 |

### 2. Phương pháp thực hiện

Các kiểm tra được thực hiện trực tiếp trên Ubuntu VM2 bằng terminal với tài khoản quản trị `suong`; chỉ sử dụng `sudo` khi cần đọc trạng thái hệ thống hoặc xác minh quyền. Dữ liệu đối chiếu Git được lấy từ repository trên Windows bằng các lệnh đọc commit và Git blob hash.

Trình tự thực hiện:

1. Xác minh thông tin hệ điều hành, tài nguyên, mạng và thời gian.
2. Kiểm tra khả năng quản trị và kết nối Tailscale, các cổng đang lắng nghe.
3. Xác minh Nginx, Node Exporter và Heartbeat ở mức dịch vụ và endpoint cục bộ.
4. Đối chiếu cấu hình systemd, thời điểm khởi động và trạng thái hoạt động.
5. Thử quyền đọc, quyền ghi của tài khoản vận hành và kiểm tra Textfile Collector.
6. Xác minh filesystem TESTFS sau boot.
7. Đối chiếu mã nguồn và unit systemd với commit tham chiếu.
8. Ghi nhận kết quả, đánh giá trạng thái vận hành và tổng hợp minh chứng.

Mọi thông tin xác thực được giữ nguyên ngoài repository. Việc kiểm tra quyền đọc file môi trường chỉ chuyển dữ liệu tới `/dev/null`, không hiển thị token hoặc chat ID trong terminal. Các lệnh kiểm tra không triển khai lại dịch vụ hay chủ động thay đổi cấu hình. Các ảnh thể hiện hiện trạng tại từng thời điểm kiểm tra trong ngày 21/12/2026; mốc boot ghi nhận ở phần systemd/TESTFS là 16:08:12.

## III. KẾT QUẢ RÀ SOÁT MÔI TRƯỜNG VM2

### 1. Hệ điều hành và tài nguyên máy ảo

**Mục đích:** Xác định cấu hình thực tế của máy ảo, mức sử dụng tài nguyên và khả năng tiếp tục vận hành các dịch vụ hiện có. Đây là dữ liệu nền để phát hiện thiếu hụt CPU, RAM hoặc dung lượng lưu trữ trước khi tích hợp giám sát.

**Lệnh kiểm tra:**

```bash
date
hostname
cat /etc/os-release
uname -r
uptime
LC_ALL=C lscpu | grep -E '^CPU\(s\):|^Model name:|^Architecture:'
free -h
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
df -hT /
```

**Kết quả tại 15:49 ngày 21/12/2026:**

| Nội dung | Kết quả ghi nhận |
|---|---|
| Hostname | `vm2-webserver` |
| Hệ điều hành | Ubuntu 26.04.1 LTS |
| Kernel | `7.0.0-48-generic` |
| Kiến trúc | x86_64 |
| CPU | 2 vCPU |
| Model CPU | AMD Ryzen 7 6800H with Radeon Graphics |
| RAM hệ điều hành ghi nhận | 3,3 GiB |
| RAM khả dụng tại thời điểm đo | 2,8 GiB |
| RAM đang sử dụng | 529 MiB |
| Swap | 2,6 GiB; chưa sử dụng |
| Dung lượng đĩa ảo | 30 GiB |
| Phân vùng `/boot` | 2 GiB |
| Phân vùng `/` | LVM, ext4, 14 GiB |
| Mức sử dụng `/` | 57%; còn khả dụng 5,7 GiB |
| Load average ban đầu (1/5/15 phút) | 0,16 / 0,38 / 0,27 |

**Đánh giá:** Tại thời điểm kiểm tra ban đầu, chưa ghi nhận tình trạng cạn kiệt RAM hoặc dung lượng phân vùng gốc. Chưa có căn cứ yêu cầu mở rộng CPU, RAM hoặc phân vùng `/` trong đợt rà soát này. Kết quả không thay thế phép đo tải hoặc kiểm thử ổn định dài hạn.

*Minh chứng: ảnh 01.*

### 2. Hostname, cấu hình mạng và địa chỉ IP

**Mục đích:** Xác minh các giao diện mạng và đường định tuyến hiện hành của VM2; phân biệt dải mạng NAT, Host-only và Tailscale để tránh nhầm địa chỉ khi kết nối giữa các máy ảo.

**Lệnh kiểm tra:**

```bash
hostname
ip -br link
ip -br -4 address show
ip -4 route show
tailscale ip -4
ip -4 route get 100.88.182.70
```

**Kết quả tại 15:57:**

| Giao diện | Loại kết nối | Địa chỉ IPv4 | Trạng thái |
|---|---|---|---|
| `lo` | Loopback | `127.0.0.1/8` | Hoạt động |
| `enp0s3` | NAT | `10.0.2.15/24` | UP |
| `enp0s8` | Host-only | `192.168.56.20/24` | UP |
| `tailscale0` | Tailscale | `100.96.202.53/32` | Có địa chỉ, hoạt động |

Default gateway là `10.0.2.2`, qua `enp0s3`. Truy vấn định tuyến đến VM1 (`100.88.182.70`) xác nhận sử dụng `tailscale0`, routing table 52, nguồn `100.96.202.53`.

Hostname và các địa chỉ IP khớp với thông tin VM2 đã ghi nhận trước đó. Không thay đổi cấu hình mạng trong đợt kiểm tra. Các thông tin này là đầu vào cho bảng IP chung ở Task 3.

*Minh chứng: ảnh 02.*

### 3. Kiểm tra đồng bộ thời gian

Đồng bộ thời gian hỗ trợ đối chiếu nhật ký, timestamp metrics và thời gian phát sinh sự cố giữa các VM.

```bash
date -Is
timedatectl status
timedatectl show -p Timezone -p NTP -p NTPSynchronized -p LocalRTC
```

**Kết quả tại 15:58:**

| Nội dung | Kết quả |
|---|---|
| Múi giờ | `Asia/Ho_Chi_Minh` (UTC+7) |
| NTP service | Active |
| System clock synchronized | Yes |
| `NTPSynchronized` | Yes |
| `LocalRTC` | No |
| Thời gian UTC tại thời điểm kiểm tra | 08:58:30 ngày 21/12/2026 |
| Thời gian RTC tại thời điểm kiểm tra | 08:54:43 ngày 21/12/2026 |

Hệ điều hành báo đã đồng bộ thời gian. Đồng hồ RTC chậm hơn UTC khoảng 3 phút 47 giây tại thời điểm đối chiếu, được ghi nhận để theo dõi khi VM khởi động lại. Không thực hiện thay đổi đồng hồ RTC hoặc cấu hình đồng bộ thời gian trong đợt này.

*Minh chứng: ảnh 03.*

### 4. SSH và Tailscale

Kiểm tra trạng thái quản trị từ xa, khả năng tự khởi động của các dịch vụ kết nối và phản hồi ở lớp mạng Tailscale đến VM1.

```bash
systemctl show ssh.service ssh.socket \
  -p Id -p ActiveState -p SubState -p UnitFileState
sudo ss -ltnp '( sport = :22 )'
systemctl show tailscaled.service -p ActiveState -p SubState -p UnitFileState
tailscale ip -4
tailscale ping --c=3 --timeout=5s 100.88.182.70
```

**Kết quả tại 15:59:**

- `ssh.service` và `ssh.socket` đều ở trạng thái `active`, `enabled`.
- SSH lắng nghe TCP 22 trên IPv4 và IPv6.
- `tailscaled.service` ở trạng thái `active`, `enabled`.
- IP Tailscale của VM2 là `100.96.202.53`.
- `tailscale ping` từ VM2 đến VM1 (`100.88.182.70`) nhận đủ 3 phản hồi, với độ trễ 96 ms, 89 ms và 90 ms.

Kết nối được thực hiện qua DERP (`sin`); công cụ ghi nhận chưa thiết lập được kết nối trực tiếp. Phép kiểm tra ở mức kết nối Tailscale thành công. Khả năng truy cập từng dịch vụ từ VM1 sẽ được kiểm tra riêng tại Task 2.

*Minh chứng: ảnh 04.*

### 5. Kiểm tra các cổng dịch vụ

Kiểm tra các cổng đang lắng nghe trên VM2 để xác định tiến trình quản lý dịch vụ, đồng thời rà soát hiện trạng lọc lưu lượng:

```bash
sudo ufw status verbose
systemctl is-active nftables.service
systemctl is-enabled nftables.service
sudo nft list chain ip filter INPUT
sudo nft list chain ip6 filter INPUT
sudo ss -lntup
sudo ss -lntp | grep -E ':(22|80|9100)[[:space:]]'
```

**Kết quả tại 16:04:**

| Dịch vụ | Cổng / giao thức | Trạng thái |
|---|---|---|
| SSH | 22/TCP | LISTEN trên IPv4 và IPv6 |
| Nginx | 80/TCP | LISTEN trên IPv4 và IPv6 |
| Node Exporter | 9100/TCP | LISTEN trên địa chỉ wildcard |
| Tailscale | 41641/UDP | Hoạt động |

Kết quả cho thấy các cổng dịch vụ chính trên VM2 được thiết lập theo cấu hình vận hành hiện hành.

**Ghi chú:** Chính sách firewall riêng cho các dịch vụ trên VM2 chưa được triển khai (UFW chưa kích hoạt; các rule Tailscale hiện hành vẫn tồn tại). Nhóm 2 dự kiến triển khai trong tuần 10.

*Minh chứng: ảnh 05.*

### 6. Kiểm tra trạng thái Nginx, Node Exporter và Heartbeat

**Mục đích:** Kiểm tra dịch vụ đang chạy, cú pháp cấu hình Nginx và khả năng phản hồi HTTP ngay trên VM2. Kiểm tra endpoint metrics để xác nhận Node Exporter đang cung cấp dữ liệu chứ không chỉ dựa vào trạng thái tiến trình.

```bash
for service in nginx prometheus-node-exporter heartbeat-runner.service; do
    echo "$service:"
    systemctl is-active "$service"
done
sudo nginx -t
curl -fsS --max-time 5 -o /dev/null \
  -w 'Nginx HTTP status: %{http_code}\n' http://127.0.0.1/
curl -fsS --max-time 5 -o /dev/null \
  -w 'Node Exporter HTTP status: %{http_code}\n' http://127.0.0.1:9100/metrics
curl -fsS --max-time 5 http://127.0.0.1:9100/metrics \
  | grep -E '^(node_load1 |node_memory_MemAvailable_bytes |node_boot_time_seconds )'
```

**Kết quả tại 16:08:51 ngày 21/12/2026:**

| Phép kiểm tra | Kết quả |
|---|---|
| Nginx Service | Active |
| Node Exporter Service | Active |
| Heartbeat Runner Service | Active |
| Kiểm tra cú pháp bằng `nginx -t` | Thành công |
| HTTP tại `http://127.0.0.1/` | 200 |
| HTTP tại `http://127.0.0.1:9100/metrics` | 200 |
| `node_boot_time_seconds` | `1.797844092e+09` |
| `node_load1` | 2,53 tại thời điểm lấy mẫu |
| `node_memory_MemAvailable_bytes` | 3.029.794.816 byte |

Nginx và Node Exporter phản hồi thành công tại VM2; mẫu metrics hệ thống được cung cấp. Mức load là số đo tức thời sau khởi động, không đủ để kết luận tải dài hạn. Kiểm tra các dịch vụ từ VM1 và khả năng Prometheus thu thập metrics được thực hiện ở Task 2.

*Minh chứng: ảnh 06.*

### 7. Kiểm tra cấu hình systemd và trạng thái sau khởi động

Kiểm tra trạng thái `active` để xác minh dịch vụ đang chạy, `enabled` để xác minh chế độ khởi động cùng hệ thống và các tham số của unit Heartbeat để đối chiếu với bản triển khai sau review PR #77.

```bash
uptime -s
for service in nginx.service prometheus-node-exporter.service heartbeat-runner.service; do
    echo "$service"
    systemctl is-active "$service"
    systemctl is-enabled "$service"
    systemctl show "$service" -p ActiveEnterTimestamp --value
done
systemctl show heartbeat-runner.service \
  -p User -p Group -p MainPID -p WorkingDirectory -p EnvironmentFiles \
  -p Restart -p RestartUSec -p NRestarts -p FragmentPath
```

**Kết quả tại 16:09:48:** Thời điểm boot được ghi nhận ở ảnh 07 là 16:08:12 ngày 21/12/2026.

| Dịch vụ | Active | Enabled | Thời điểm active | Chênh lệch so với mốc boot (xấp xỉ) |
|---|---|---|---|---|
| `nginx.service` | Có | Có | 16:08:28 | 16 giây |
| `prometheus-node-exporter.service` | Có | Có | 16:08:26 | 14 giây |
| `heartbeat-runner.service` | Có | Có | 16:08:26 | 14 giây |

Thời gian chênh lệch được tính từ mốc giờ hiển thị theo giây, không phải phép đo monotonic chính xác hoặc thời gian dịch vụ sẵn sàng phục vụ mọi yêu cầu.

Cấu hình Heartbeat đang sử dụng:

| Thuộc tính | Giá trị |
|---|---|
| FragmentPath | `/etc/systemd/system/heartbeat-runner.service` |
| User / Group | `heartbeat:heartbeat` |
| WorkingDirectory | `/opt/hkdn-monitoring` |
| EnvironmentFiles | `/etc/heartbeat/heartbeat.env` |
| Restart | `on-failure` |
| RestartUSec | `10s` |
| MainPID tại thời điểm kiểm tra | 1043 |
| NRestarts | 0 |

Các dịch vụ đã ở trạng thái `active`, `enabled` sau mốc boot được ghi nhận. Không thực hiện lại phép thử SIGKILL hoặc chủ động reboot để đo thời gian phục hồi trong bước này; kết quả kiểm thử chuyên biệt trước đó được lưu tại tài liệu review PR #77.

*Minh chứng: ảnh 07.*

### 8. Kiểm tra tài khoản hệ thống, quyền truy cập và Textfile Collector

#### a. Kiểm tra tài khoản vận hành và quyền truy cập

Việc sử dụng tài khoản hệ thống riêng đã được thực hiện trong đợt sửa PR #77. Task 1 tuần 8 kiểm tra lại quyền thực tế để xác nhận Runner có đủ quyền đọc cấu hình, mã nguồn và ghi metrics mà không cần sử dụng tài khoản cá nhân.

```bash
getent passwd heartbeat
sudo -u heartbeat sh -c '
cat /etc/heartbeat/heartbeat.env >/dev/null &&
echo "PASS: Environment file readable" || echo "FAIL: Environment file"
[ ! -w /etc/heartbeat/heartbeat.env ] &&
echo "PASS: Environment file read-only" || echo "FAIL: Environment file writable"
cat /opt/hkdn-monitoring/monitoring/heartbeat/heartbeat_runner.py >/dev/null &&
echo "PASS: Source code readable" || echo "FAIL: Source code"
f=$(mktemp /var/lib/heartbeat/metrics/.permission-test.XXXXXX) && rm "$f" &&
echo "PASS: Metrics directory writable" || echo "FAIL: Metrics directory"
'
sudo -u prometheus sh -c '
cat /var/lib/heartbeat/metrics/heartbeat.prom >/dev/null &&
echo "PASS: Prometheus can read metrics" || echo "FAIL: Metrics read"
'
```

**Kết quả tại 16:10:55:** Tài khoản `heartbeat` có UID 999, GID 983, home `/nonexistent`, shell `/usr/sbin/nologin`.

| Phép kiểm tra quyền | Kết quả |
|---|---|
| Heartbeat đọc được `/etc/heartbeat/heartbeat.env` | PASS |
| Heartbeat không ghi được file môi trường | PASS |
| Heartbeat đọc được mã nguồn Runner | PASS |
| Heartbeat tạo và xóa được tệp thử nghiệm tạm trong thư mục metrics | PASS |
| Tài khoản `prometheus` đọc được `heartbeat.prom` | PASS |

Tổng cộng 5/5 phép kiểm tra quyền truy cập đạt. Tệp thử nghiệm tạm không có đuôi `.prom` và đã được xóa. Không hiển thị nội dung file môi trường, token hoặc chat ID trong quá trình kiểm tra.

#### b. Kiểm tra cấu hình Textfile Collector đang có hiệu lực

Đọc danh sách tham số của tiến trình Node Exporter đang chạy để xác định đường dẫn collector thực tế, thay vì chỉ dựa vào file cấu hình lưu trên đĩa.

```bash
PID=$(systemctl show prometheus-node-exporter -p MainPID --value)
sudo cat "/proc/$PID/cmdline" | tr '\0' '\n' | grep -A1 -- '--collector.textfile.directory'
```

Tiến trình Node Exporter được xác nhận sử dụng hai thư mục Textfile Collector:

- `/var/lib/prometheus/node-exporter`
- `/var/lib/heartbeat/metrics`

#### c. Kiểm tra metrics Heartbeat tại VM2

```bash
curl -fsS --max-time 5 http://localhost:9100/metrics \
  | grep -E '^heartbeat_|^node_textfile_scrape_error'
```

Kết quả tại endpoint metrics của Node Exporter lúc 16:10:55:

| Metric | Giá trị |
|---|---|
| `heartbeat_last_check_timestamp_seconds` | `1.797844232753938e+09` |
| `heartbeat_status` | `1` |
| `heartbeat_alerting_enabled` | `0` |
| `heartbeat_telegram_up` | `1` |
| `heartbeat_telegram_failures_total` | `0` |
| `node_textfile_scrape_error` | `0` |

Đủ 5/5 metrics Heartbeat, không có lỗi scrape của Textfile Collector tại thời điểm kiểm tra. `heartbeat_alerting_enabled = 0` cho thấy chế độ gửi cảnh báo sự cố đang tắt tại thời điểm lấy mẫu. Các giá trị này chưa chứng minh thông báo Incident/Recovery thực tế hoặc timestamp liên tục cập nhật qua nhiều chu kỳ; cần xác minh phối hợp trong Task 2. Không tự thay đổi chế độ cảnh báo trong Task 1.

*Minh chứng: ảnh 08.*

### 9. Kiểm tra filesystem thử nghiệm TESTFS

Filesystem `/mnt/testfs` phục vụ Nhóm 4 kiểm thử AS-03 mà không cần làm đầy phân vùng gốc của VM2. Hạng mục được kiểm tra bổ sung trong tuần 8 để xác minh môi trường sẵn sàng sau khi VM khởi động lại; không tạo filesystem mới hoặc thay đổi nội dung `/etc/fstab` trong bước này.

```bash
uptime -s
findmnt --mountpoint /mnt/testfs
df -hT /mnt/testfs
sudo losetup -j /var/tmp/testfs.img
grep -F '/mnt/testfs' /etc/fstab
systemctl show mnt-testfs.mount \
  -p ActiveState -p SubState -p SourcePath -p ActiveEnterTimestamp
curl -fsS --max-time 5 http://localhost:9100/metrics \
  | grep -E '^node_filesystem_(size_bytes|avail_bytes|device_error|readonly)\{' \
  | grep 'mountpoint="/mnt/testfs"'
```

**Kết quả tại 16:11:41:**

| Nội dung | Kết quả |
|---|---|
| Tệp ảnh filesystem | `/var/tmp/testfs.img` |
| Thiết bị loop tại thời điểm kiểm tra | `/dev/loop0` |
| Loại filesystem | ext4 |
| Điểm mount | `/mnt/testfs` |
| Dung lượng theo `df` | 974 MiB |
| Đã sử dụng / còn khả dụng | 288 KiB / 906 MiB |
| Mức sử dụng theo `df` | 1% |
| Trạng thái systemd mount | `active`, `mounted` |
| Nguồn cấu hình mount | `/etc/fstab` |
| Mốc boot | 16:08:12 |
| Mốc mount active | 16:08:22 |

Cấu hình mount bền vững được ghi nhận:

```fstab
/var/tmp/testfs.img /mnt/testfs ext4 loop,nofail 0 0
```

Filesystem tự mount khoảng 10 giây sau mốc boot. Node Exporter xuất các metrics `node_filesystem_size_bytes = 1.02070272e+09`, `node_filesystem_avail_bytes = 9.4994432e+08`, `node_filesystem_device_error = 0`, `node_filesystem_readonly = 0` cho mountpoint `/mnt/testfs`.

Kết quả xác nhận cấu hình mount tự động và khả năng cung cấp metrics tại VM2. Không tạo tải làm đầy filesystem hoặc thực hiện ca cảnh báo AS-03 trong Task 1.

*Minh chứng: ảnh 09.*

## IV. ĐỐI CHIẾU MÃ NGUỒN VÀ CẤU HÌNH HEARTBEAT VỚI REPOSITORY

### 1. Xác định mốc tham chiếu

Để đảm bảo độ tin cậy của môi trường triển khai, mã nguồn vận hành tại `/opt/hkdn-monitoring/monitoring/heartbeat/` được đối chiếu với bản RD-2 v0.7 đã thống nhất từ PR #67 (`88bfe55`). Unit `heartbeat-runner.service` trên VM2 được đối chiếu với bản sửa review PR #77 (`bc65e8f`).

Tại thời điểm lấy thông tin Git trên Windows, `origin/main` trỏ đến commit `fdfb03d`. Đợt kiểm tra sử dụng các mốc phiên bản triển khai cụ thể, không thay thế bằng những commit khác trên nhánh chính khi chưa có quyết định cập nhật bản chạy.

### 2. Lấy mã hash của file đang triển khai trên VM2

Thực hiện tại thư mục mã nguồn vận hành:

```bash
cd /opt/hkdn-monitoring/monitoring/heartbeat
for file in *.py config.json; do
    case "$file" in
        test_*) continue ;;
    esac
    printf "%s  %s\n" "$(git hash-object --no-filters "$file")" "$file"
done
git hash-object --no-filters /etc/systemd/system/heartbeat-runner.service
```

Lệnh đọc file trực tiếp, không yêu cầu thư mục triển khai là một Git worktree và không chỉnh sửa nội dung. Phạm vi bao gồm 9 module Python vận hành cùng 1 file JSON; các file `test_*.py` không nằm trong phép đối chiếu này.

*Minh chứng: ảnh 10.*

### 3. Lấy hash gốc trong repository

Thực hiện trong PowerShell trên Windows:

```powershell
cd "E:\HKDN\hkdn-monitoring"
git fetch origin
git log -1 --oneline origin/main
git ls-tree -r 88bfe55 -- monitoring/heartbeat/ |
Where-Object { $_ -match '\.(py|json)$' -and $_ -notmatch '/test_' }
git ls-tree bc65e8f -- monitoring/heartbeat/heartbeat-runner.service
```

Khi so sánh trực tiếp mã hash byte của các file Python và JSON, 10 file có hash khác với commit tham chiếu. File systemd có hash trùng ngay từ lần đối chiếu đầu tiên. Cần xác minh nguyên nhân khác biệt của các file mã nguồn trước khi kết luận có sai lệch nội dung hoặc thay đổi bản triển khai.

### 4. Xác định nguyên nhân và đối chiếu sau chuẩn hóa CRLF/LF

File văn bản được lưu hoặc chuyển qua môi trường có kiểu xuống dòng khác nhau có thể có mã hash khác nhau dù nội dung các dòng giống nhau. Để xác minh trường hợp này, đã sử dụng Python trên VM2 đọc byte của từng file, chuẩn hóa chuỗi `CRLF` thành `LF` trong bộ nhớ, sau đó tính Git blob hash tương ứng và so sánh với hash gốc thu được từ `git ls-tree`.

Lệnh kiểm tra đã sử dụng:

```bash
python3 - <<'PY'
from pathlib import Path
import hashlib

root = Path("/opt/hkdn-monitoring/monitoring/heartbeat")
expected = {
    "heartbeat_core.py": "ba2962dcf88fcd000312e5a7b95970bc9bea2176",
    "heartbeat_engine.py": "9db89a63f8bba9b8123c8a7fec7242f9ef8de52f",
    "heartbeat_notification.py": "8248337f2249d9e57c827dfd595b4ccd0863be50",
    "heartbeat_overrides.py": "191e0bf27e10faa343ca8ab71f419a275f7c0431",
    "heartbeat_runner.py": "25bc13f604ad8ba84ada5c872940441d94f5d0d6",
    "heartbeat_schedule.py": "11296265e70ff539be8b3ba9e89de8d28b842428",
    "metrics_writer.py": "c18fc5eac09a8adde475311f5146ad0391addced",
    "telegram_health.py": "c3bab1654a21bd2052f9d0efb79d4f60242fa21e",
    "telegram_notifier.py": "a43acb0c141bab3c3267f73538e3a0e364c6c3bd",
    "config.json": "d70bbdd68280aa6e183cf3b4a11157911772a6af",
}

def git_hash(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

matched = 0
for name, expected_hash in expected.items():
    data = (root / name).read_bytes()
    normalized = data.replace(b"\r\n", b"\n")
    if git_hash(data) == expected_hash:
        result = "PASS - Exact match"
        matched += 1
    elif git_hash(normalized) == expected_hash:
        result = "PASS - CRLF/LF difference only"
        matched += 1
    else:
        result = "CHECK - Content differs"
    print(f"{name}: {result}")
print(f"Matched: {matched}/{len(expected)}")
PY
```

### 5. Kết quả đối chiếu mã nguồn

| STT | File | Kết quả trên VM2 |
|---|---|---|
| 1 | `heartbeat_core.py` | PASS – CRLF/LF difference only |
| 2 | `heartbeat_engine.py` | PASS – CRLF/LF difference only |
| 3 | `heartbeat_notification.py` | PASS – CRLF/LF difference only |
| 4 | `heartbeat_overrides.py` | PASS – CRLF/LF difference only |
| 5 | `heartbeat_runner.py` | PASS – CRLF/LF difference only |
| 6 | `heartbeat_schedule.py` | PASS – CRLF/LF difference only |
| 7 | `metrics_writer.py` | PASS – CRLF/LF difference only |
| 8 | `telegram_health.py` | PASS – CRLF/LF difference only |
| 9 | `telegram_notifier.py` | PASS – CRLF/LF difference only |
| 10 | `config.json` | PASS – CRLF/LF difference only |

Kết quả cuối cùng: `Matched: 10/10`. Toàn bộ 10 file có nội dung trùng với commit `88bfe55` sau chuẩn hóa xuống dòng. Phép thử chỉ đọc byte và xử lý trong bộ nhớ; không chuyển đổi file thực tế trên VM2.

Hash unit systemd ở cả hai phía là `4addb5261fd353f0c0b5a41dd2283907268b5689`:

| Đối tượng | Vị trí | Kết quả |
|---|---|---|
| Unit thực tế VM2 | `/etc/systemd/system/heartbeat-runner.service` | Trùng hash |
| Unit tham chiếu repository | `monitoring/heartbeat/heartbeat-runner.service` tại `bc65e8f` | Trùng hash |

Kết quả đối chiếu xác nhận tính nhất quán của bộ mã nguồn và unit systemd theo các mốc triển khai đã thống nhất. Không phát sinh nhu cầu sao chép lại file, thay đổi mã nguồn hoặc restart service chỉ để giải quyết khác định dạng xuống dòng.

*Minh chứng: ảnh 10 và 11.*

## V. XỬ LÝ CÁC THIẾU SÓT VÀ BẢO TOÀN HIỆN TRẠNG

### 1. Các nội dung được xác minh từ những tuần trước

| Nội dung | Kết quả rà soát tuần 8 | Hướng xử lý |
|---|---|---|
| Sử dụng tài khoản hệ thống riêng cho Heartbeat | Unit ở trạng thái active, User/Group `heartbeat:heartbeat`, 5/5 phép kiểm tra quyền đạt | Giữ nguyên cấu hình phân quyền đã cập nhật tại PR #77 |
| Đường dẫn triển khai Heartbeat | WorkingDirectory `/opt/hkdn-monitoring` | Giữ nguyên đường dẫn chuẩn đã triển khai |
| Cơ chế khởi động dịch vụ | 3/3 dịch vụ active và enabled sau mốc boot được ghi nhận | Không cần thay đổi unit hoặc thiết lập lại chế độ tự khởi động |
| Textfile Collector | Đọc được file Heartbeat, 5/5 metrics; lỗi scrape bằng 0 | Giữ nguyên cấu hình Node Exporter hiện hành |
| TESTFS sau khởi động | Active, mounted; Node Exporter đọc được metrics | Giữ nguyên mục cấu hình `/etc/fstab` đã bổ sung trước đợt rà soát |
| Sai khác hash mã nguồn | Xác định chỉ khác CRLF/LF, nội dung 10/10 file tương đương | Không cần triển khai lại mã nguồn |

### 2. Nội dung cần theo dõi và phối hợp

| Nội dung | Ghi nhận | Phương án |
|---|---|---|
| Đồng hồ RTC | Chậm khoảng 3 phút 47 giây so với UTC tại một lần đo; đồng hồ hệ điều hành đã đồng bộ | Theo dõi khi máy khởi động lại; rà soát nếu thời gian hệ điều hành bị lệch hoặc gây ảnh hưởng phép đo |
| Đường truyền Tailscale | VM1 phản hồi 3/3 lần qua DERP, chưa thiết lập kết nối trực tiếp | Theo dõi độ trễ và độ ổn định khi thực hiện phép thử liên máy ở Task 2 |
| Chế độ cảnh báo Heartbeat | `heartbeat_alerting_enabled = 0` tại thời điểm rà soát; cả 5 metrics vẫn được cung cấp | Phối hợp thành viên phụ trách và Nhóm 4 xác minh theo cấu hình, kịch bản RD-2 đã thống nhất tại Task 2 |

### 3. Sao lưu cấu hình và bảo toàn dịch vụ

Yêu cầu sao lưu được áp dụng trước khi thực hiện các thay đổi cần thiết trên VM2. Các bước kiểm tra trên VM2 chỉ đọc thông tin hoặc xác minh quyền thao tác. Tệp thử nghiệm quyền ghi trong thư mục metrics được tạo và xóa trong cùng phép kiểm tra. Không phát sinh chỉnh sửa cấu hình, mã nguồn hoặc unit systemd cần tạo bản sao lưu mới; không cài đặt lại dịch vụ hay chủ động thực hiện SIGKILL/restart trong quy trình rà soát này.

Nếu cần thay đổi cấu hình trong các đợt công việc tiếp theo, phải ghi nhận hiện trạng, sao lưu file liên quan, thống nhất thời điểm áp dụng, kiểm tra lại dịch vụ sau thay đổi và chuẩn bị phương án khôi phục. Thông tin xác thực Heartbeat tiếp tục được lưu ngoài repository như cấu hình đã triển khai.

## VI. TỔNG HỢP KẾT QUẢ KIỂM TRA

| Hạng mục | Kết quả ghi nhận trên VM2 | Ảnh |
|---|---|---|
| Tài nguyên | 2 vCPU, RAM khả dụng 2,8 GiB, phân vùng gốc còn 5,7 GiB tại lần đo đầu | 01 |
| Mạng và thời gian | Xác định đủ ba địa chỉ IPv4, định tuyến đến VM1 qua Tailscale, đồng hồ hệ điều hành đã đồng bộ | 02–03 |
| Quản trị và kết nối | SSH lắng nghe trên cổng 22, VM1 phản hồi 3/3 lần qua DERP | 04–05 |
| Dịch vụ Web và thu thập dữ liệu | Cấu hình Nginx hợp lệ, trang Web và endpoint metrics cùng trả HTTP 200 | 06 |
| Khởi động cùng hệ thống | Cả ba dịch vụ đều active và enabled | 07 |
| Quyền truy cập và Textfile Collector | Đạt 5/5 phép kiểm tra quyền, xuất đủ 5 metrics Heartbeat, không ghi nhận lỗi đọc textfile | 08 |
| Filesystem thử nghiệm | TESTFS tự gắn sau khoảng 10 giây, có dữ liệu dung lượng và trạng thái đọc/ghi | 09 |
| Phiên bản Heartbeat | 10/10 file khớp sau chuẩn hóa xuống dòng, unit systemd khớp từng byte với bản tham chiếu | 10–11 |

## VII. DANH MỤC HÌNH ẢNH MINH CHỨNG

Thư mục minh chứng: `infra/evidence/week8-vm2-environment-verification/`.

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 01 | `01-vm2-system-resource-verification.png` | Hệ điều hành, CPU, RAM và ổ đĩa VM2. |
| 02 | `02-vm2-network-ip-verification.png` | Giao diện mạng, IP, gateway và định tuyến đến VM1. |
| 03 | `03-vm2-time-synchronization-verification.png` | Múi giờ, NTP và trạng thái đồng bộ thời gian. |
| 04 | `04-vm2-ssh-tailscale-verification.png` | SSH, Tailscale và phản hồi kết nối đến VM1. |
| 05 | `05-vm2-firewall-service-ports-verification.png` | Rà soát hiện trạng và xác minh các cổng dịch vụ trên VM2. |
| 06 | `06-vm2-service-health-verification.png` | Trạng thái 3 dịch vụ, kiểm tra Nginx và HTTP 200. |
| 07 | `07-vm2-systemd-startup-verification.png` | Trạng thái active/enabled, mốc tự khởi động và unit Heartbeat. |
| 08 | `08-vm2-heartbeat-permission-textfile-verification.png` | Quyền tài khoản hệ thống, Textfile Collector và 5 metrics Heartbeat. |
| 09 | `09-vm2-testfs-persistence-verification.png` | TESTFS, fstab, mốc mount sau boot và metrics filesystem. |
| 10 | `10-vm2-deployed-heartbeat-source-verification.png` | Hash mã nguồn và file systemd đang sử dụng trên VM2. |
| 11 | `11-vm2-heartbeat-repository-content-comparison.png` | Đối chiếu nội dung 10/10 file Heartbeat với commit `88bfe55`. |

Các hình ảnh được lưu theo thứ tự thực hiện để phục vụ đối chiếu kết quả kiểm tra. Thông tin xác thực không được đưa vào tài liệu hoặc minh chứng.

## VIII. KẾT LUẬN

Sau lần khởi động lúc 16:08:12 ngày 21/12/2026, VM2 tự gắn TESTFS và khởi động cả ba dịch vụ trong khoảng 16 giây tính từ mốc boot. Đến 16:08:51, Nginx và Node Exporter đều phản hồi HTTP 200 tại máy chủ. Heartbeat chạy bằng tài khoản hệ thống riêng và cung cấp đủ năm metrics qua Textfile Collector.

Các file Heartbeat trên VM2 và bản RD-2 v0.7 chỉ khác nhau ở ký tự xuống dòng. Vì vậy, đợt rà soát giữ nguyên mã nguồn và cấu hình dịch vụ đang hoạt động.

Bước tiếp theo là xác minh từ VM1 khả năng truy cập dịch vụ Web và thu thập dữ liệu của VM2. Khi phối hợp kiểm thử thông báo sự cố và khôi phục, nhóm cần kiểm tra lại chế độ cảnh báo vì mẫu đo lúc 16:10:55 ghi nhận `heartbeat_alerting_enabled = 0`.