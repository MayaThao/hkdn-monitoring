# [N2-VM2] TUẦN 8 – TASK 3 – HOÀN THIỆN THÔNG TIN ĐỊA CHỈ IP VÀ TÀI LIỆU HẠ TẦNG

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Nhóm thực hiện:** Nhóm 2 – Hạ tầng

**Thành viên thực hiện:** Mai Trần Thu Sương

**Phụ trách:** VM2 – Web Server

**Tuần thực hiện:** Tuần 8 (20/12/2026 – 26/12/2026)

**Ngày tổng hợp:** 22/12/2026 (UTC+7)

**Phối hợp:** Phi – VM1 (Monitoring Server)

**Jira:** [SCRUM-127](https://hkdn-monitoring.atlassian.net/browse/SCRUM-127)

---

## I. MỤC ĐÍCH VÀ PHẠM VI

Tài liệu dùng để bàn giao cấu hình VM2, chọn đúng địa chỉ khi quản trị hoặc giám sát và kiểm tra dịch vụ sau khi khởi động lại. Sương kiểm tra trực tiếp VM2 từ 19:43 đến 19:55 ngày 22/12/2026, sau đó đối chiếu với `origin/main` tại commit `fdfb03d` lúc 19:56:34. Từ 20:02 đến 20:06, Sương kiểm tra thêm IPv6, chính sách truy cập và tài nguyên VirtualBox theo đề nghị của Phi. Các mốc giờ sử dụng UTC+7. Kết quả kiểm thử từ VM1 trong Task 2 được ghi riêng.

## II. CẤU HÌNH MÁY CHỦ

| Thuộc tính | Giá trị ghi nhận |
|---|---|
| Tên máy chủ | VM2 – Web Server |
| Hostname Ubuntu | `vm2-webserver` |
| Nhãn host trong Prometheus | `vm-web` |
| Vai trò | Phục vụ HTTP, cung cấp metrics hệ thống và chạy Heartbeat RD-2 |
| Phụ trách | Mai Trần Thu Sương |
| Nền tảng | VirtualBox 7.2.22r175245, máy ảo `VM2-Webserver` đang chạy |
| Hệ điều hành thực tế | Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic` |
| CPU | 2 vCPU, AMD Ryzen 7 6800H with Radeon Graphics |
| RAM cấp phát | 4096 MB theo `VBoxManage` (4 GiB) |
| RAM trong máy khách | Ubuntu ghi nhận khoảng 3,3 GiB. Prometheus ghi nhận 3.563.814.912 byte ngày 22/12 |
| Swap | 2,6 GiB, chưa sử dụng |
| Ổ đĩa ảo | `/dev/sda` 30 GiB, trong đó `/dev/sda3` là phân vùng LVM 28 GiB |
| Phân vùng | `/boot` 2 GiB, `/` sử dụng LVM và ext4, khoảng 14 GiB |
| Filesystem thử nghiệm | `/mnt/testfs` dùng ảnh đĩa `/var/tmp/testfs.img` cho AS-03. Đã mount ext4, đọc/ghi, còn 906 MiB trên tổng 974 MiB |
| Trạng thái | Đã triển khai. Lúc 18:24:38 ngày 22/12, cả 3 target VM2 đều UP |

**Lưu ý khi bàn giao.** Trường Guest OS trong VirtualBox hiển thị Ubuntu 25.04 (64-bit). Phiên bản cài đặt theo `/etc/os-release` là Ubuntu 26.04.1 LTS. Ghi 4 GiB vào cột RAM cấp phát và 3,3 GiB vào cột RAM hệ điều hành ghi nhận. Dữ liệu hiện có chưa xác định nguyên nhân chênh lệch.

Lúc 19:45:58, VM2 còn 2,8 GiB RAM khả dụng. Phân vùng `/` sử dụng 57%, còn 5,7 GiB. Phân vùng `/boot` sử dụng 10%. Khi theo dõi dung lượng khả dụng, dùng `df -hT /`. Trước phiên AS-03, xác nhận `findmnt --mountpoint /mnt/testfs` trả về đúng filesystem thử nghiệm.

## III. ĐỊA CHỈ IP VÀ ĐỊNH TUYẾN

| Giao diện | Mạng | IPv4/CIDR | Mục đích |
|---|---|---|---|
| `enp0s3` | NAT | `10.0.2.15/24` | Truy cập mạng ngoài qua gateway `10.0.2.2` |
| `enp0s8` | Host-only | `192.168.56.20/24` | Quản trị từ máy host trong mạng VirtualBox |
| `tailscale0` | Tailscale | `100.96.202.53/32` | Kết nối VM1, SSH và giám sát giữa các máy |

Dùng `100.96.202.53` trong bảng target của VM1. Địa chỉ NAT có thể trùng giữa các máy ảo sử dụng mạng NAT riêng. Trên VM2, tuyến đến `100.88.182.70` đi qua `tailscale0` với nguồn `100.96.202.53`. Tuyến đến VM3 (`100.75.248.109`) cũng sử dụng bảng định tuyến 52 qua `tailscale0`. Lệnh `ip route get` xác định đường đi được chọn, chưa kiểm tra phản hồi từ máy đích.

**Tailscale IPv6** trên `tailscale0` là `fd7a:115c:a1e0::122b:ca37/128`, xác minh bằng `tailscale ip -6` và `ip -br addr show tailscale0` lúc 20:02:22. Bảng chung dùng địa chỉ này cho IPv6 Tailscale. Các target Prometheus đã đối chiếu sử dụng IPv4.

### Đối chiếu bảng IP chung với Phi

Phi tổng hợp bảng sau trong [SCRUM-121](https://hkdn-monitoring.atlassian.net/browse/SCRUM-121). Sương đối chiếu ba địa chỉ của VM2 với ảnh 03 và 12. Thông tin VM1 và VM3 theo bảng do Phi cung cấp.

| Máy chủ | NAT | Host-only | Tailscale IPv4 |
|---|---|---|---|
| VM1 | 10.0.2.15 | 192.168.56.10 | 100.88.182.70 |
| VM2 | 10.0.2.15 | 192.168.56.20 | 100.96.202.53 |
| VM3 | 10.0.2.15 | Không có | 100.75.248.109 |

Ba địa chỉ VM2 đều khớp. Nhóm dùng địa chỉ Tailscale để phân biệt các máy khi giám sát liên máy.

## IV. DỊCH VỤ VÀ CỔNG KẾT NỐI

| Dịch vụ | Chiều kết nối | Cổng hoặc giao thức | Mục đích |
|---|---|---|---|
| SSH | Máy quản trị → VM2 | TCP 22 | Đăng nhập quản trị bằng tài khoản được cấp |
| Nginx | VM1 → VM2 | TCP 80 | HTTP và Blackbox HTTP probe |
| Node Exporter | VM1 → VM2 | TCP 9100 | Prometheus đọc `/metrics`, gồm dữ liệu hệ thống và Heartbeat |
| Tailscale | VM2 ↔ các peer | UDP 41641 tại lần đo 22/12 | Lưu lượng Tailscale. Xác nhận lại cổng thực tế bằng `ss` |
| Blackbox ICMP | VM1 → VM2 | ICMP, không có cổng TCP/UDP | Kiểm tra phản hồi mạng |
| Heartbeat Runner | VM2 → VM1 | TCP 9093 | Truy cập Alertmanager API |
| Prometheus API | VM2 → VM1 | TCP 9090 | Truy vấn phục vụ kiểm tra và nghiệm thu |
| Telegram | VM2 → Telegram Bot API | HTTPS TCP 443 | Gửi thông báo khi cấu hình và điều kiện RD-2 cho phép. Chưa kiểm thử gửi đầu cuối trong Task 2 |

### Các cổng phụ trợ ghi nhận lúc 19:48:38

| Tiến trình | Cổng | Phạm vi |
|---|---|---|
| systemd-resolved | TCP và UDP 53 | Phân giải DNS trên loopback |
| chronyd | UDP 323 | Truy vấn và điều khiển chronyd trên loopback |
| tailscaled | TCP 59861 và 60120 | Socket trên giao diện Tailscale tại lúc đo. Không dùng làm cổng cố định trong bảng IP chung |

Heartbeat Runner ghi file `/var/lib/heartbeat/metrics/heartbeat.prom`. Node Exporter đọc qua Textfile Collector và cung cấp dữ liệu trên cổng 9100. VM2 không cần mở cổng riêng cho các metric này. Cổng 9090 và 9093 thuộc VM1.

## V. HƯỚNG DẪN VẬN HÀNH

### 1. Mạng, SSH, Tailscale và firewall

Từ máy quản trị đã được cấp quyền Tailscale, dùng `ssh suong@100.96.202.53`. Từ host VirtualBox, có thể thử `ssh suong@192.168.56.20` nếu đường mạng Host-only và chính sách truy cập cho phép. Khi gặp lỗi, kiểm tra theo thứ tự giao diện, tuyến đến VM1, SSH và firewall.

```bash
hostname
ip -br -4 addr show
ip route show default
ip route get 100.88.182.70
tailscale ip -4
systemctl is-active ssh.socket ssh.service tailscaled
sudo ss -lntup | grep -E ':(22|80|9100|41641)[[:space:]]|tailscaled'
sudo ufw status verbose
```

Lúc 19:50:24, `ssh.service` và `ssh.socket` đều active, enabled. SSH lắng nghe trên IPv4 và IPv6. `sudo sshd -t` kiểm tra cú pháp thành công. Các giá trị dưới đây lấy từ `sudo sshd -T`.

| Tham số | Giá trị |
|---|---|
| Port | 22 |
| PermitRootLogin | prohibit-password |
| PubkeyAuthentication | yes |
| PasswordAuthentication | yes |
| PermitEmptyPasswords | no |
| MaxAuthTries | 6 |

Tailscale 1.104.7 báo `Running` và `Online: True` lúc 19:51:12. Dịch vụ `tailscaled` active, enabled. Đối chiếu IP bằng `tailscale ip -4`.

Lúc 19:52:02, unit `ufw.service` active, enabled nhưng `ufw status verbose` báo inactive. Với iptables 1.8.11 (nf_tables), ba chính sách mặc định IPv4 INPUT, FORWARD, OUTPUT đều là ACCEPT. INPUT chuyển đến `ts-input` và FORWARD chuyển đến `ts-forward`. Danh sách bảng nftables và chính sách mặc định chưa đủ để kết luận khả năng truy cập từng cổng từ bên ngoài. Đối chiếu socket SSH và kết quả truy cập thực tế trước khi kết luận. Mọi thay đổi firewall cần được phối hợp để duy trì đường quản trị.

**Phạm vi truy cập TCP 80 và 9100.** Lúc 20:04:14, UFW vẫn inactive. INPUT IPv4 và IPv6 đều có chính sách mặc định ACCEPT và chuyển đến `ts-input`. Nginx lắng nghe tại `0.0.0.0:80` và `[::]:80`. Node Exporter lắng nghe tại `*:9100`. Chưa thấy quy tắc riêng giới hạn nguồn truy cập hai cổng trong kết quả đã lọc. Lệnh liệt kê nftables có cảnh báo `XT target MASQUERADE not found`. Chưa kiểm tra đầy đủ các chuỗi con và chính sách truy cập của tailnet. Task 2 xác nhận VM1 truy cập thành công. Chưa đủ bằng chứng để kết luận chỉ VM1 được phép truy cập hoặc hai cổng có thể truy cập từ Internet.

### 2. Nginx và Node Exporter

- **Nginx 1.28.3** chạy với `/etc/nginx/nginx.conf`. Liên kết `/etc/nginx/sites-enabled/default` trỏ đến `/etc/nginx/sites-available/default`. Lúc 19:53:52, `nginx -t` thành công. VM2 nhận HTTP 200 tại localhost và địa chỉ Tailscale của chính máy.
- **Node Exporter 1.10.2** chạy bằng user `prometheus`. Unit nằm tại `/usr/lib/systemd/system/prometheus-node-exporter.service`. File `/etc/default/prometheus-node-exporter` khai báo hai thư mục `/var/lib/prometheus/node-exporter` và `/var/lib/heartbeat/metrics`. Lúc 19:54:43, endpoint trả HTTP 200, collector báo 0 lỗi và cung cấp 5 metric Heartbeat.
- Cả hai dịch vụ đều active và enabled.

```bash
systemctl is-enabled nginx prometheus-node-exporter
systemctl is-active nginx prometheus-node-exporter
sudo nginx -t
curl -sS --max-time 10 -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1/
curl -fsS --max-time 10 http://127.0.0.1:9100/metrics | grep -E '^(node_textfile_scrape_error|heartbeat_)'
```

Kỳ vọng HTTP 200, dịch vụ active và `node_textfile_scrape_error 0`. Nếu kiểm tra tại VM2 thành công nhưng VM1 thất bại, kiểm tra lại địa chỉ lắng nghe, kết nối Tailscale và chính sách truy cập. Từ VM1, kiểm tra lại `http://100.96.202.53/` và `http://100.96.202.53:9100/metrics`.

### 3. Heartbeat Runner

```bash
systemctl show heartbeat-runner -p ActiveState -p SubState -p User -p MainPID -p NRestarts
sudo -u prometheus test -r /var/lib/heartbeat/metrics/heartbeat.prom && echo 'Readable'
sudo journalctl -u heartbeat-runner --since '5 minutes ago' --no-pager | grep 'Heartbeat cycle completed' | tail -5
curl -sS --max-time 10 -o /dev/null -w 'Alertmanager HTTP %{http_code}\n' http://100.88.182.70:9093/api/v2/status
```

Unit `/etc/systemd/system/heartbeat-runner.service` sử dụng `Restart=on-failure`, thời gian chờ 10 giây. Lúc 19:55:44, dịch vụ active, enabled, PID 1048, `NRestarts=0`. User `prometheus` đọc được file metrics. Ba chu kỳ lúc 19:54:18, 19:54:49 và 19:55:19 đều OK. `heartbeat_status=1`, `heartbeat_telegram_up=1` và `heartbeat_telegram_failures_total=0`.

Runner chạy bằng user `heartbeat` tại `/opt/hkdn-monitoring`. Khi gặp `UNREACHABLE`, kiểm tra tuyến và API Alertmanager rồi đối chiếu hai lần đọc `heartbeat_last_check_timestamp_seconds` cách nhau khoảng 40 giây. Nếu có lỗi quyền, kiểm tra ACL tại thư mục tương ứng. Cấu hình bí mật nằm trong `/etc/heartbeat/heartbeat.env`. Không in nội dung file hoặc đưa token, chat ID và dữ liệu xác thực vào minh chứng.

## VI. ĐỐI CHIẾU KẾT QUẢ VÀ VẤN ĐỀ CẦN THEO DÕI

### 1. Đối chiếu repository tại commit `fdfb03d`

| Tệp và dòng | Kết quả đối chiếu |
|---|---|
| [Tài liệu VM2 tuần 4](vm2-nginx-node-exporter-setup.md), 48–50, 83–89 | Cả ba IP và giao diện NAT, Host-only khớp với ảnh 03. |
| [Cấu hình Prometheus](../../monitoring/prometheus/prometheus.yml), 49, 89, 121 | Target Node Exporter là `100.96.202.53:9100`. Hai mục target khác dùng `100.96.202.53`, khớp với kết quả Blackbox của Task 2. |
| [Dữ liệu kiểm thử Heartbeat](../../tests/prometheus/heartbeat_stale_test.yml), 89, 98 | Instance `100.96.202.53:9100` và nhãn `vm-web` khớp. Đây là dữ liệu kiểm thử. |

### 2. Kết quả tích hợp và theo dõi vận hành

| Hạng mục | Kết quả và hướng xử lý |
|---|---|
| IP giám sát | Ngày 22/12, job `node` dùng `100.96.202.53:9100`. Hai job `blackbox-icmp` và `blackbox-http` dùng `100.96.202.53`. Cả ba có nhãn `host=vm-web`. IP trùng với cấu hình Git tại `fdfb03d`. |
| Dịch vụ | VM1 nhận HTTP 200 từ cổng 80 và 9100. Cả hai phép đo Blackbox có `probe_success=1`. Prometheus thu thập 9 metric hệ thống và 5 metric Heartbeat. |
| Mất kết nối VM1 | Runner tự phục hồi và ghi 7 chu kỳ OK liên tiếp từ 18:04:21 đến 18:07:24 ngày 22/12. |
| ACL overrides | Đã cấp quyền đi qua thư mục cho user heartbeat. Khi tạo file override, kiểm tra quyền đọc của từng file. |
| Chế độ cảnh báo | Tại thời điểm kiểm tra, Heartbeat trên VM2 vẫn sử dụng `config.json` theo khung hoạt động VM1 cũ 16:00–23:00, với khoảng gửi cảnh báo từ 16:15 đến trước 22:50. Do đó, `heartbeat_alerting_enabled` bằng 0 khi đo trước 16:15 ngày 21/12 và bằng 1 khi đo trong khoảng gửi cảnh báo ngày 22/12. Cần cập nhật `config.json` theo khung hoạt động VM1 mới 15:00–00:00, với khoảng gửi cảnh báo từ 15:15 đến trước 23:50 theo RD-2 v0.8 và kiểm tra lại trước phiên nghiệm thu. |
| Firewall | UFW vẫn inactive. Thống nhất phạm vi truy cập với Phi trước khi áp dụng chính sách mới. |
| Trạng thái Prometheus | Lúc 18:24:38 ngày 22/12, Task 2 ghi nhận 9/11 target UP. Hai target VM3 cổng 9100 và 9104 DOWN. Trong lần kiểm tra tiếp theo, Phi báo 11/11 target UP. |

### 3. Kiểm tra sau khi khởi động lại

| Bước | Cách đối chiếu | Khi kết quả khác dự kiến |
|---|---|---|
| Mạng | Đối chiếu ba IP với mục III và kiểm tra tuyến đến VM1. | Kiểm tra từng adapter VirtualBox và trạng thái tailscaled trước khi thay đổi cấu hình. |
| Dịch vụ | Kiểm tra năm dịch vụ ở ảnh 05 và các endpoint ở mục V. | Xem nhật ký dịch vụ liên quan bằng `journalctl -u <tên-unit> -b`. Chỉ chia sẻ phần đã loại bỏ thông tin xác thực. |
| Giám sát | Kiểm tra cả ba target VM2 và giá trị `probe_success` của ICMP, HTTP trên VM1. | Nếu target DOWN, đối chiếu Last Error. Nếu target UP nhưng probe thất bại, kiểm tra riêng đường mạng và dịch vụ đích. |
| Heartbeat | Đối chiếu timestamp, trạng thái Runner và quyền đọc file metrics. | Nếu timestamp không tăng, kiểm tra nhật ký Runner, quyền ghi thư mục metrics và lỗi Textfile Collector. |

## VII. TÀI LIỆU THAM CHIẾU

- [Task 1 – SCRUM-125](https://hkdn-monitoring.atlassian.net/browse/SCRUM-125), báo cáo `docs/contributions/n2-vm2-week8-environment-verification.md`.
- [Task 2 – SCRUM-126](https://hkdn-monitoring.atlassian.net/browse/SCRUM-126), [báo cáo tích hợp tại commit 7993307](https://github.com/MayaThao/hkdn-monitoring/blob/7993307/docs/contributions/n2-vm2-week8-monitoring-integration.md).
- [Heartbeat RD-2, PR #67](https://github.com/MayaThao/hkdn-monitoring/pull/67) và [unit systemd, PR #77](https://github.com/MayaThao/hkdn-monitoring/pull/77).
- [File SD – báo cáo tuần 6](week6-vm2-report.md). Ba script quản lý target động chạy trên VM1 theo tài liệu triển khai.

## VIII. DANH MỤC HÌNH ẢNH MINH CHỨNG

**Thư mục lưu ảnh:** `infra/evidence/week8-vm2-infrastructure/`

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 01 | `01-vm2-system-hostname-cpu-information.png` | Hostname, hệ điều hành, kernel và 2 vCPU. |
| 02 | `02-vm2-memory-disk-filesystem-information.png` | RAM, swap, đĩa ảo, phân vùng gốc và TESTFS. |
| 03 | `03-vm2-network-ip-address-verification.png` | Địa chỉ IPv4 của ba giao diện mạng. |
| 04 | `04-vm2-network-routing-gateway-verification.png` | Gateway và đường đi đến VM1, VM3. |
| 05 | `05-vm2-service-listening-ports-verification.png` | Socket TCP, UDP và trạng thái năm dịch vụ. |
| 06 | `06-vm2-ssh-configuration-verification.png` | Cổng SSH, kiểm tra cú pháp và cấu hình hiệu lực. |
| 07 | `07-vm2-tailscale-configuration-verification.png` | Phiên bản, trạng thái online và IP Tailscale. |
| 08 | `08-vm2-firewall-configuration-verification.png` | UFW, chính sách iptables và các bảng nftables. |
| 09 | `09-vm2-nginx-configuration-verification.png` | Cấu hình Nginx và kết quả HTTP trên VM2. |
| 10 | `10-vm2-node-exporter-configuration-verification.png` | Cấu hình collector và endpoint metrics. |
| 11 | `11-vm2-heartbeat-runner-configuration-verification.png` | Unit, quyền đọc metrics và ba chu kỳ OK. |
| 12 | `12-vm2-github-ip-configuration-verification.png` | Đối chiếu IP với tài liệu, cấu hình và dữ liệu kiểm thử trên origin/main. |
| 13 | `13-vm2-tailscale-ipv6-verification.png` | Đối chiếu IPv6 Tailscale với giao diện tailscale0. |
| 14 | `14-vm2-firewall-service-access-verification.png` | Trạng thái UFW, INPUT IPv4/IPv6 và cổng 80, 9100. |
| 15 | `15-vm2-virtualbox-memory-allocation.png` | RAM cấp phát, vCPU và cấu hình máy ảo VirtualBox. |

## IX. KẾT LUẬN VÀ BÀN GIAO

Ba địa chỉ IPv4 trên VM2 khớp với tài liệu tại commit `fdfb03d`. Địa chỉ giám sát dùng chung là `100.96.202.53`, với `100.96.202.53:9100` dành cho Node Exporter. Năm dịch vụ chính đều active lúc kiểm tra. UFW chưa kích hoạt. Đợt rà soát này không thay đổi cấu hình dịch vụ hay firewall.

Phi xác nhận đã cập nhật thông tin VM2 trong SCRUM-121, gồm IPv6 Tailscale, tài nguyên, dịch vụ, cổng và hiện trạng firewall. Kết quả đối chiếu thống nhất với bảng IP chung ở mục III. Liên kết PR SCRUM-127 sẽ được bổ sung vào SCRUM-121 sau khi tạo PR.

**Tài liệu:** `docs/contributions/n2-vm2-week8-infrastructure.md`