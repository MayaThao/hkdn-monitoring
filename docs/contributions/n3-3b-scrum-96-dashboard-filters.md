# [N3-3B] Dashboard tổng quan có bộ lọc Môi trường, Site, Rack

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-96 (Epic SCRUM-87)  
**Thời gian thực hiện:** 14/12 – 15/12/2026  
**Quy ước nhãn:** `docs/requirements/baseline.md` mục 2.5 (QĐ-10)

## 1. Mục tiêu công việc

- Hoàn thiện phần "Tổng quan hệ thống" của dashboard **Linux Server Monitoring** trên Grafana VM1: trạng thái máy chủ, dịch vụ, cảnh báo đang bật.
- Thêm bộ lọc **Môi trường → Site → Rack → Máy chủ**, dùng đúng nhãn có sẵn trong Prometheus, không đổi tên job hay nhãn.
- Các panel thay đổi theo bộ lọc; xử lý trường hợp không có dữ liệu.

## 2. Các file

| File | Nội dung |
|---|---|
| `monitoring/grafana/dashboards/linux-server-monitoring.json` | Dashboard: 4 biến lọc, phần Tổng quan dạng Canvas, bảng mới "Máy chủ và dịch vụ theo bộ lọc" |
| `monitoring/evidence/2026-12-15/scrum-96-dashboard-filters/` | 6 ảnh minh chứng |

## 3. Quy ước nhãn dùng cho bộ lọc

Theo `baseline.md` mục 2.5: `environment` gắn theo **đối tượng mà số liệu mô tả**, không theo máy. Nhãn trên VM1 ngày 15/12/2026 khớp quy ước (kiểm tra bằng `count by (job, host, environment, site, rack) (up)`, 11 target).

| Job | `environment` | `site` | `rack` |
|---|---|---|---|
| `node` (3 VM), `blackbox-icmp`, `blackbox` | `Server` | `site-01` | `rack-01` (VM1), `rack-02` (VM2, VM3) |
| `mysql`, `blackbox-http`, `blackbox-tcp` | `Data Center Simulation` | `site-01` | `rack-02` |
| `prometheus`, `alertmanager` | Không gắn (hệ thống giám sát) | `site-01` | `rack-01` |

Vì vậy cùng máy `vm-db` có cả số liệu `Server` (Node Exporter, ping) và `Data Center Simulation` (MySQL, cổng 3306). Target động trong `file_sd` sau này mang `Cloud Simulation` và tự xuất hiện trong bộ lọc.

## 4. Bộ lọc

| Biến | Nhãn | Truy vấn | Ghi chú |
|---|---|---|---|
| `environment` | Môi trường | `label_values(up{environment!=""}, environment)` | Chọn nhiều, có All (`.*`) |
| `site` | Site | `label_values(up{environment=~"$environment"}, site)` | Chọn nhiều, có All |
| `rack` | Rack | `label_values(up{environment=~"$environment", site=~"$site"}, rack)` | Chọn nhiều, có All |
| `server` | Máy chủ | `label_values(up{environment=~"$environment", site=~"$site", rack=~"$rack"}, host)` | Một máy, dùng cho hàng "Chi tiết máy chủ" |

- Các biến **nối tiếp**: chọn biến trước thì danh sách biến sau chỉ còn giá trị phù hợp (ví dụ chọn `Data Center Simulation` thì Rack chỉ còn `rack-02`).
- All dùng regex `.*`, khớp cả target **không có** nhãn `environment`, nên `prometheus`, `alertmanager` chỉ hiện khi Môi trường = All (đúng quy ước).
- Ký hiệu dưới đây: `F` = `environment=~"$environment", site=~"$site", rack=~"$rack"`.

## 5. Phần "Tổng quan hệ thống"

Bố cục làm lại bằng panel **Canvas** (Grafana 13): nền tối, chữ màu, biểu tượng cho máy và logo cho dịch vụ.

| Panel | Hiển thị | Truy vấn chính |
|---|---|---|
| Số VM đang UP | Vòng cung, "UP / tổng" trong bộ lọc; vòng xanh khi đủ máy, đỏ khi có máy OFFLINE | `100 * count((max by (host) (up{job="node"}) == 1) and on (host) max by (host) (up{F})) + count(max by (host) (up{job="node"}) and on (host) max by (host) (up{F}))`, value mapping thành "u / t" |
| Trạng thái máy chủ | 3 ô vm-monitoring, vm-web, vm-db: ● ONLINE / ● OFFLINE | `(max by (host) (up{job="node"}) and on (host) max by (host) (up{F})) or (max by (host) (up{job="node"}) * 0 + 2)` |
| Trạng thái dịch vụ | 7 ô: Prometheus, Alertmanager, MySQL, Nginx, TCP 3306, Ping vm-db, Ping vm-web; ● UP / gạch đỏ DOWN | Mỗi dịch vụ: `((max (<metric>{job="<job>"}) and on () max (up{job="<job>", F})) or (max (up{job="<job>", F}) * 0) or (max (up{job="<job>"}) * 0 + 2)) or vector(0)` (xem mục 9) |
| Cảnh báo đang bật | Cảnh báo, Máy, Mức độ (bỏ cột Tình huống) | `ALERTS{alertstate="firing", alertname!="Watchdog", F}` |
| **Máy chủ và dịch vụ theo bộ lọc** (mới) | Bảng Máy, Dịch vụ (job), Môi trường, Site, Rack, Trạng thái | `up{F}` |

**Một máy thuộc bộ lọc** khi có ít nhất một target khớp bộ lọc (`max by (host) (up{F})`).

**Giá trị 2 = "Ngoài bộ lọc":** máy hoặc dịch vụ không thuộc bộ lọc được trả về giá trị 2 (vế `* 0 + 2`), hiển thị chữ xám "Ngoài bộ lọc" giữa ô, thay vì biến mất hoặc báo lỗi "Field not found" của Canvas. Vế `or vector(0)` giữ ô ở trạng thái DOWN khi job không còn số liệu.

**Logo dịch vụ:** Canvas không nhận ảnh nhúng dạng data URI (đã thử), nên logo Prometheus, MySQL, Nginx lấy từ `cdn.jsdelivr.net` (simple-icons, Material Design Icons). Trình duyệt người xem cần có Internet để hiện logo; không có Internet thì chữ trạng thái vẫn hiển thị bình thường.

## 6. Kết quả kiểm tra

Kiểm tra trên Grafana VM1 (`http://100.88.182.70:3000`), dữ liệu thật ngày 15/12/2026.

| Ảnh | Bộ lọc | Mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|
| `01-bo-loc-all.png` | Tất cả All | 3 / 3; đủ 7 dịch vụ; bảng có đủ target; Prometheus, Alertmanager ghi "(không gắn – hệ thống giám sát)" | Đúng | Đạt |
| `02-rack-01.png` | Rack = rack-01 | 1 / 1; chỉ vm-monitoring; chỉ Prometheus, Alertmanager có trạng thái; bảng 4 target của vm-monitoring | Đúng; ô Máy chủ tự chuyển sang vm-monitoring | Đạt |
| `03-moi-truong-dcs.png` | Môi trường = Data Center Simulation | 2 / 2; chỉ MySQL, Nginx, TCP 3306 có trạng thái; vm-monitoring ngoài bộ lọc | Đúng | Đạt |
| `04-moi-truong-server.png` | Môi trường = Server | 3 / 3; chỉ 2 ô Ping có trạng thái | Đúng | Đạt |
| `05-server-rack-02.png` | Môi trường = Server, Rack = rack-02 | 2 / 2; chỉ Ping vm-db, Ping vm-web; bảng 4 target `node`, `blackbox-icmp` | Đúng | Đạt |
| `06-bo-loc-noi-tiep-dcs.png` | Môi trường = Data Center Simulation, mở ô Rack | Rack chỉ còn rack-02 (bộ lọc nối tiếp); bảng 3 target DCS | Đúng | Đạt |

**Trường hợp không có dữ liệu:** nhờ bộ lọc nối tiếp, giao diện không cho chọn tổ hợp không có target (ví dụ Data Center Simulation + rack-01). Nếu vẫn xảy ra (sửa URL), Số VM hiện "– / 0", bảng hiện "Không có target nào khớp bộ lọc", các ô hiện "Ngoài bộ lọc".

## 7. Hướng dẫn import

- Grafana VM1 đang dùng datasource Prometheus có UID tự sinh `cg4w0aj168we8b`; JSON trong repo giữ UID `prometheus` theo file provisioning. Khi import thủ công lên VM1, thay UID trước khi import (Dashboards → Import → Upload JSON → Import (Overwrite)).
- Dashboard UID `adzpbhk`, tự làm mới 30 giây.

## 8. Vấn đề còn tồn tại

- Panel số liệu `correlator_*` (task ghi "khi N3-3A đã tích hợp") chưa làm: dịch vụ tương quan của N3-3A chưa chạy trên VM1.
- Logo dịch vụ phụ thuộc Internet phía trình duyệt (mục 5).
- Mapping "u / t" của Số VM hỗ trợ tối đa 12 máy trong bộ lọc; thêm máy vượt mức này cần mở rộng mapping.
- Job `blackbox` (Blackbox Exporter trên VM1) đang mang `environment="Server"`, chưa có trong bảng baseline mục 2.5; đề nghị Nhóm 1 bổ sung.

## 9. Sửa sau review PR #66 (16/12/2026)

Theo comment của Tuyền (15/12) và My (16/12) trên PR #66.

**Lỗi:** ô MySQL (và các ô Blackbox) xác định "thuộc bộ lọc" bằng chính metric trạng thái (`mysql_up`, `probe_success`). Khi `mysqld_exporter` hoặc Blackbox Exporter mất scrape, metric này biến mất nên truy vấn rơi xuống `vector(0)` và ô hiện DOWN, kể cả khi bộ lọc không chứa dịch vụ đó (ví dụ Môi trường = Server). Kỳ vọng: "Ngoài bộ lọc".

**Sửa:** xác định thuộc bộ lọc bằng nhãn của `up{job="<job>", F}` trước (series `up` luôn có khi Prometheus còn cấu hình target, kể cả lúc scrape lỗi), rồi mới lấy `mysql_up` hoặc `probe_success` để hiển thị trạng thái:

```promql
(max (mysql_up{job="mysql"}) and on () max (up{job="mysql", F}))   # thuộc bộ lọc, có số liệu → 1 / 0
or (max (up{job="mysql", F}) * 0)                                   # thuộc bộ lọc, mất scrape → 0 (DOWN)
or (max (up{job="mysql"}) * 0 + 2)                                  # không thuộc bộ lọc → 2 ("Ngoài bộ lọc")
or vector(0)                                                        # không có target nào → DOWN
```

Áp dụng cùng cách cho `blackbox-tcp`, `blackbox-http` và `blackbox-icmp` (theo `host`), vì các ô này cũng mất `probe_success` khi Blackbox Exporter dừng. Ô Prometheus, Alertmanager dùng chính `up` nên không đổi kết quả.

| Tình huống | Bộ lọc | Trước khi sửa | Sau khi sửa |
|---|---|---|---|
| `mysqld_exporter` mất scrape | Môi trường = Server | DOWN (sai) | Ngoài bộ lọc |
| `mysqld_exporter` mất scrape | All hoặc Data Center Simulation | DOWN | DOWN |
| Bình thường | Server | Ngoài bộ lọc | Ngoài bộ lọc |
| Bình thường | All | UP | UP |

**Kiểm chứng trên Prometheus VM1 (16/12/2026):** giả lập `mysql_up` biến mất bằng tên metric không tồn tại (`mysql_up_khong_co`), giữ nguyên phần xét `up{job="mysql"}`. Chỉ đọc, không dừng exporter.

| Ảnh (`monitoring/evidence/2026-12-16/scrum-96-fix-mysql-out-of-filter/`) | Bộ lọc giả lập | Mong đợi | Thực tế |
|---|---|---|---|
| `01-mat-scrape-loc-server-ngoai-bo-loc.png` | `environment=~"Server"` | 2 (Ngoài bộ lọc) | 2 |
| `02-mat-scrape-loc-all-down.png` | `environment=~".*"` (All) | 0 (DOWN) | 0 |

Ca AS-10 bị ẩn khi lọc `rack-01` do rule thiếu `site`, `rack` thuộc SCRUM-89 (Đức), không sửa ở dashboard.

## 10. Góp ý review PR #66: CPU và Disk khớp rule cảnh báo (16/12/2026)

Theo góp ý "cho lần sau" của My trên PR #66, để giá trị trên dashboard đối chiếu được với cảnh báo:

| Panel | Trước | Sau | Rule đối chiếu |
|---|---|---|---|
| CPU Usage, CPU Performance | `rate(node_cpu_seconds_total{mode="idle"}[5m])` | `[1m]` | AS-01 (`rate[1m]`) |
| Disk Usage | Chỉ `mountpoint="/"` | `mountpoint=~"/\|/mnt/testfs"`, `fstype!~"tmpfs\|overlay\|squashfs\|rootfs"`, mỗi mountpoint một giá trị, tên hiển thị là mountpoint | AS-03 (PR #61) |

- Máy không có `/mnt/testfs` chỉ hiện `/`; khi chạy thử AS-03 trên VM2 thấy được ổ `/mnt/testfs` đầy.
- CPU với `[1m]` dao động nhiều hơn `[5m]` nhưng khớp giá trị lúc AS-01 bắn.
- Panel Network vẫn dùng `[5m]` vì không có rule cảnh báo tương ứng.
- Minh chứng `monitoring/evidence/2026-12-16/scrum-96-fix-mysql-out-of-filter/03-disk-mountpoint-cpu-rate-1m.png` (Máy chủ = vm-web, 17/12): Disk hiện tên mountpoint `/` (57.0 %; VM2 lúc chụp chưa gắn `/mnt/testfs`), CPU Usage và CPU Performance dùng `rate[1m]`.

## 11. Ghi chú khi mở rộng target (review PR #73, 17/12/2026)

Theo góp ý của Tuyền (N3-3A) và yêu cầu của My trên PR #73: hai điểm dưới đây **chưa gây sai** với cấu hình hiện tại (mỗi job một target cho mỗi dịch vụ, mỗi máy một device cho mỗi mountpoint), nhưng phải xử lý khi thêm target, ví dụ nhiều máy MySQL ở nhiều rack hoặc target `file_sd`.

| # | Vấn đề | Truy vấn hiện tại | Cách xử lý khi thêm target |
|---|---|---|---|
| 1 | Lấy `max` của metric trạng thái trên **toàn bộ** target rồi mới so với bộ lọc: một target UP ở rack khác che mất target DOWN trong rack đang chọn | `max (mysql_up{job="mysql"}) and on () max (up{job="mysql", F})` | Lọc metric trạng thái theo đúng target thuộc bộ lọc **trước** khi `max`: `max (mysql_up{job="mysql"} and on (instance) up{job="mysql", F})`. Áp dụng tương tự cho `probe_success` của `blackbox-tcp`, `blackbox-http`, `blackbox-icmp` |
| 2 | Disk tính `max` của avail và size theo mountpoint rồi mới chia: nếu một mountpoint có nhiều device, tỷ lệ lệch với cách AS-03 tính | `1 - max by (host, mountpoint) (avail) / max by (host, mountpoint) (size)` | Tính tỷ lệ trên **từng device** trước rồi mới gộp theo mountpoint: `100 * max by (host, mountpoint) (1 - avail / size)`, giữ đúng cách tính của rule AS-03 |

Hai ca này N3-3A đã tái hiện bằng dữ liệu giả lập mở rộng. Khi có target mới (Cloud Simulation qua `file_sd`, PR #58), mở PR SCRUM-96 sửa truy vấn theo bảng trên kèm ảnh kiểm chứng.
