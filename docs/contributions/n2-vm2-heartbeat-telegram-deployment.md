# HƯỚNG DẪN TRIỂN KHAI HEARTBEAT VÀ TÍCH HỢP TELEGRAM TRÊN VM2

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu\
**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET\
**Nhóm thực hiện:** Nhóm 2\
**Thành viên:** Mai Trần Thu Sương\
**Máy ảo phụ trách:** VM2 – Web Server\
**Tham chiếu:** RD-2 – Heartbeat\
**Giai đoạn:** Tuần 7 – Task 1


## I. MỤC ĐÍCH VÀ PHẠM VI

Triển khai Heartbeat trên VM2 nhằm giám sát khả năng hoạt động của hệ thống giám sát tập trung trên VM1, đồng thời gửi thông báo trực tiếp qua Telegram Bot API khi phát hiện sự cố hoặc khôi phục.

Phạm vi triển khai:

- Tích hợp Telegram Notifier với logic xử lý Heartbeat.
- Quản lý Bot Token và Chat ID an toàn, độc lập với mã nguồn.
- Xuất metrics Heartbeat thông qua Node Exporter Textfile Collector.
- Triển khai chương trình dưới dạng systemd service.
- Hỗ trợ tự khởi động cùng hệ thống và tự phục hồi khi tiến trình gặp lỗi.
- Cung cấp hướng dẫn kiểm tra, vận hành và rollback.

## II. KIẾN TRÚC VÀ CẤU TRÚC MÃ NGUỒN

### 1. Kiến trúc tích hợp

```text
VM1 - Alertmanager (Watchdog API)
                |
                v
VM2 - Heartbeat Runner
                |
                v
        Heartbeat Engine
                |
                +--> Heartbeat Notification
                |           |
                |           v
                |    Telegram Notifier
                |           |
                |           v
                |    Telegram Bot API
                |
                +--> Metrics Writer
                            |
                            v
                      heartbeat.prom
                            |
                            v
                      Node Exporter
                            |
                            v
                      VM1 - Prometheus
```

Heartbeat hoạt động độc lập với tiến trình Alertmanager trên VM1. Khi phát hiện sự cố hoặc khôi phục, chương trình gửi thông báo trực tiếp qua Telegram Bot API mà không phụ thuộc vào cơ chế gửi thông báo của Alertmanager.

### 2. Cấu trúc mã nguồn

```text
monitoring/heartbeat/
├── .gitignore
├── heartbeat.env.example
├── heartbeat-runner.service
├── heartbeat_runner.py
├── telegram_notifier.py
├── metrics_writer.py
├── test_heartbeat_runner.py
├── test_telegram_notifier.py
└── test_metrics_writer.py
```

| Thành phần | Chức năng |
|---|---|
| `telegram_notifier.py` | Gửi thông báo trực tiếp qua Telegram API. |
| `metrics_writer.py` | Kiểm tra và ghi metrics theo định dạng Prometheus. |
| `heartbeat_runner.py` | Điều phối logic Heartbeat, gửi thông báo và cập nhật metrics. |
| `heartbeat-runner.service` | Cấu hình triển khai bằng systemd. |
| `heartbeat.env.example` | Mẫu cấu hình biến môi trường. |
| `.gitignore` | Loại trừ file chứa secret và file Python phát sinh. |
| `test_*.py` | Kiểm thử các thành phần thuộc phạm vi triển khai VM2. |

Heartbeat Runner sử dụng các thành phần logic được tích hợp từ Nhóm 2:

- `heartbeat_core.py`
- `heartbeat_engine.py`
- `heartbeat_notification.py`
- `heartbeat_schedule.py`
- `heartbeat_overrides.py`
- `config.json`

Bộ mã nguồn Heartbeat triển khai trên VM2 sử dụng phiên bản RD-2 v0.7 từ commit `88bfe55` thuộc PR #67.

Bộ mã nguồn Heartbeat đã được kiểm thử hồi quy trên Windows và Ubuntu với kết quả 167/167 PASS trên mỗi môi trường.

### 3. Giao diện tích hợp Telegram

```python
send_telegram(message: str) -> bool
```

- `message`: Nội dung thông báo do logic Heartbeat cung cấp.
- `True`: Telegram API xác nhận gửi thành công.
- `False`: Gửi thất bại hoặc cấu hình không hợp lệ.

Telegram Notifier chỉ đảm nhiệm chức năng gửi thông báo. Việc xác định sự cố, khôi phục, xây dựng nội dung thông báo và retry được xử lý bởi các thành phần logic Heartbeat.

## III. YÊU CẦU MÔI TRƯỜNG

### 1. Thông tin hệ thống

| Thành phần | Thông tin |
|---|---|
| Máy chủ triển khai | VM2 – Web Server |
| Hostname | `vm2-webserver` |
| Tailscale IP VM2 | `100.96.202.53` |
| Tailscale IP VM1 | `100.88.182.70` |
| Python trên VM2 | Python 3.14.4 |
| Node Exporter | Phiên bản 1.10.2, port 9100 |
| Prometheus | Port 9090 |
| Alertmanager | Port 9093 |
| Telegram API | `https://api.telegram.org` |
| Systemd service | `heartbeat-runner.service` |

### 2. Kiểm tra môi trường

```bash
python3 --version

systemctl is-active tailscaled

systemctl is-active prometheus-node-exporter

curl -fsS http://100.88.182.70:9093/-/ready

getent hosts api.telegram.org

curl -I --max-time 10 https://api.telegram.org
```

VM2 cần có khả năng kết nối đến Alertmanager trên VM1 thông qua Tailscale và truy cập Telegram API qua HTTPS.

Việc kiểm tra kết nối VM1 cần thực hiện trong khung giờ hoạt động của hệ thống.

## IV. CẤU HÌNH TELEGRAM VÀ BẢO MẬT

### 1. Tạo thư mục và file cấu hình

```bash
sudo install -d -o root -g root -m 700 /etc/heartbeat
```

Từ thư mục gốc repository, tạo file cấu hình nếu chưa tồn tại:

```bash
sudo test -f /etc/heartbeat/heartbeat.env || \
sudo install -o root -g root -m 600 \
    monitoring/heartbeat/heartbeat.env.example \
    /etc/heartbeat/heartbeat.env
```

Chỉnh sửa cấu hình:

```bash
sudo nano /etc/heartbeat/heartbeat.env
```

Nội dung cấu hình:

```ini
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

Bot Token và Chat ID thực tế được cung cấp thông qua kênh trao đổi riêng với thành viên phụ trách Telegram.

### 2. Thiết lập quyền truy cập

```bash
sudo chown root:root /etc/heartbeat/heartbeat.env

sudo chmod 600 /etc/heartbeat/heartbeat.env

sudo stat -c '%n | Owner=%U:%G | Mode=%a' \
    /etc/heartbeat \
    /etc/heartbeat/heartbeat.env
```

| Đối tượng | Owner | Permission |
|---|---|---|
| `/etc/heartbeat` | root:root | 700 |
| `heartbeat.env` | root:root | 600 |

Systemd sử dụng `EnvironmentFile` để truyền biến môi trường cho tiến trình Heartbeat mà không cần cấp quyền đọc trực tiếp file chứa secret cho tài khoản chạy service.

### 3. Bảo vệ thông tin bí mật trên Git

File `monitoring/heartbeat/.gitignore`:

```gitignore
# Local secret configuration
.env
.env.*
*.env

# Allow configuration template
!heartbeat.env.example

# Python generated files
__pycache__/
*.pyc
```

Kiểm tra:

```bash
git check-ignore monitoring/heartbeat/heartbeat.env

git check-ignore monitoring/heartbeat/heartbeat.env.example
```

File `heartbeat.env` phải được Git bỏ qua, trong khi file cấu hình mẫu `heartbeat.env.example` được phép lưu trong repository.

### 4. Nguyên tắc bảo mật

- Không hardcode Bot Token và Chat ID trong mã nguồn.
- Không commit file cấu hình chứa thông tin xác thực thực tế.
- Không hiển thị Bot Token trong log, tài liệu hoặc ảnh minh chứng.
- Không tự ý thay đổi Bot Token dùng chung khi chưa thống nhất với thành viên phụ trách Telegram.
- Rà soát mã nguồn, tài liệu và hình ảnh trước khi đưa lên GitHub.
- Nếu token từng bị lộ, phối hợp với người quản lý bot để thu hồi và cấp lại; không đưa token vào report.

## V. CẤU HÌNH METRICS WRITER VÀ NODE EXPORTER

### 1. Danh sách metrics

| Metric | Ý nghĩa |
|---|---|
| `heartbeat_last_check_timestamp_seconds` | Thời điểm kiểm tra Heartbeat gần nhất. |
| `heartbeat_status` | Trạng thái kiểm tra: 1 là OK, 0 là STALE hoặc UNREACHABLE. |
| `heartbeat_alerting_enabled` | Trạng thái cho phép gửi cảnh báo: 1 là bật, 0 là tắt. |
| `heartbeat_telegram_up` | Kết quả kiểm tra Telegram bằng `getMe`: 1 là thành công, 0 là thất bại. |
| `heartbeat_telegram_failures_total` | Tổng số lần gửi Telegram thất bại kể từ khi tiến trình Heartbeat khởi động. |

Metrics Writer kiểm tra tính hợp lệ của dữ liệu trước khi ghi file. Quá trình ghi sử dụng file tạm và thao tác thay thế atomic nhằm tránh việc Node Exporter đọc dữ liệu chưa hoàn chỉnh.

### 2. Tạo thư mục lưu trữ

```bash
if ! id heartbeat >/dev/null 2>&1; then
    sudo useradd --system \
        --user-group \
        --no-create-home \
        --home-dir /nonexistent \
        --shell /usr/sbin/nologin \
        heartbeat
fi

id heartbeat

sudo apt install -y acl

sudo install -d -o root -g prometheus -m 750 \
    /var/lib/heartbeat

sudo setfacl -m u:heartbeat:--x /var/lib/heartbeat

sudo install -d -o heartbeat -g prometheus -m 750 \
    /var/lib/heartbeat/metrics

sudo install -d -o heartbeat -g heartbeat -m 750 \
    /var/lib/heartbeat/overrides
```

| Đường dẫn | Chức năng |
|---|---|
| `/var/lib/heartbeat/metrics` | Lưu file metrics Heartbeat. |
| `/var/lib/heartbeat/overrides` | Lưu cấu hình điều khiển lịch hoạt động. |
| `/var/lib/heartbeat/metrics/heartbeat.prom` | File metrics được Node Exporter thu thập. |

Tài khoản chạy Heartbeat có quyền ghi metrics, trong khi Node Exporter có quyền truy cập và đọc file metrics.

**Xử lý quyền truy cập thư mục overrides trên VM2**

Ngày 22/12/2026, khi thư mục `overrides` còn thuộc tài khoản `suong`, Heartbeat Runner gặp lỗi `Permission denied` khi kiểm tra các file ngoại lệ. Biện pháp xử lý ban đầu là bổ sung quyền đi qua thư mục cho tài khoản `heartbeat` theo PR #92.

```bash
sudo setfacl -m u:heartbeat:--x /var/lib/heartbeat/overrides
```

Sau khi chuẩn hóa tài khoản chạy service, thư mục `overrides` được chuyển sang chủ sở hữu `heartbeat:heartbeat`, quyền `0750`. ACL riêng cho tài khoản `heartbeat` trên thư mục này được loại bỏ do tài khoản đã là chủ sở hữu.

Kiểm tra quyền sau khi điều chỉnh:

```bash
sudo stat -c '%U:%G %a' /var/lib/heartbeat/overrides
sudo -u heartbeat ls /var/lib/heartbeat/overrides
```

Kết quả ghi nhận:

- Chủ sở hữu thư mục là `heartbeat:heartbeat`, quyền `0750`.
- Tài khoản `heartbeat` truy cập và liệt kê được nội dung thư mục.
- Ngày 23/12/2026, tạo file `pause-until` với chủ sở hữu `root:root`, quyền `0644`.
- Journal ghi nhận `Override activated` lúc 14:44:01 (UTC+7).
- File thử nghiệm được xóa lúc 14:46:58. Heartbeat Runner vẫn hoạt động.

**Minh chứng:** Hình 56–59.

### 3. Cấu hình Node Exporter Textfile Collector

Sao lưu cấu hình hiện tại:

```bash
sudo cp -a /etc/default/prometheus-node-exporter \
    /etc/default/prometheus-node-exporter.bak-heartbeat-$(date +%Y%m%d_%H%M%S)
```

Chỉnh sửa file cấu hình:

```bash
sudo nano /etc/default/prometheus-node-exporter
```

Cấu hình sử dụng trên VM2:

```ini
ARGS="--collector.textfile.directory=/var/lib/prometheus/node-exporter --collector.textfile.directory=/var/lib/heartbeat/metrics --collector.filesystem.mount-points-exclude=^/(dev|proc|run|sys|media|var/lib/docker/.+|var/lib/containers/storage/.+)($|/)"
```

Cần giữ nguyên các tham số thu thập metrics hiện có, bao gồm cấu hình hỗ trợ filesystem `/mnt/testfs` phục vụ kiểm thử AS-03.

### 4. Khởi động lại và kiểm tra

Chỉ thực hiện khi có thay đổi cấu hình Node Exporter, trong thời gian bảo trì đã thống nhất:

```bash
sudo systemctl restart prometheus-node-exporter

systemctl is-active prometheus-node-exporter

curl -fsS http://localhost:9100/metrics | \
    grep '^node_textfile_scrape_error '
```

Kết quả mong đợi:

```text
active
node_textfile_scrape_error 0
```

Textfile Collector đã được cấu hình và hoạt động ổn định trên VM2. Không cần khởi động lại Node Exporter khi chỉ cập nhật mã nguồn Heartbeat mà không thay đổi cấu hình collector.

Nội dung triển khai và kiểm thử chi tiết về Heartbeat Metrics được trình bày trong tài liệu Task 2.

## VI. TRIỂN KHAI HEARTBEAT BẰNG SYSTEMD

### 1. Đường dẫn triển khai

| Thành phần | Đường dẫn |
|---|---|
| Môi trường tích hợp cũ | `/home/suong/heartbeat-integration-test` |
| Mã nguồn triển khai | `monitoring/heartbeat` trên nhánh `main` |
| Đường dẫn triển khai thực tế | `/opt/hkdn-monitoring` |
| Backup nguồn và service cũ | `/home/suong/heartbeat-deployment-backup-20261217_004226` |
| Systemd service | `/etc/systemd/system/heartbeat-runner.service` |
| File cấu hình Telegram | `/etc/heartbeat/heartbeat.env` |
| Thư mục metrics | `/var/lib/heartbeat/metrics` |
| Thư mục overrides | `/var/lib/heartbeat/overrides` |

Heartbeat được triển khai tại đường dẫn chuẩn `/opt/hkdn-monitoring` sau khi hoàn thành kiểm thử hồi quy và xác minh bản sao lưu.

Quá trình triển khai giữ nguyên thông tin xác thực Telegram, cấu hình Prometheus trên VM1 và logic Heartbeat đã được tích hợp.

### 2. Chuẩn bị mã nguồn

Sử dụng mã nguồn tại `monitoring/heartbeat` trên nhánh `main` của repository `hkdn-monitoring`.

Thực hiện tại thư mục gốc của repository trên VM2. Cập nhật thông tin nhánh từ remote và trích xuất mã nguồn theo commit đã xác định để bảo đảm phiên bản kiểm thử và phiên bản triển khai đồng nhất.

```bash
set -o pipefail
git fetch origin main &&
REV=$(git rev-parse origin/main) &&
SRC=$(mktemp -d) &&
git archive "$REV" monitoring/heartbeat | tar -x -C "$SRC" &&
echo "Source commit: $REV" &&
ls -la "$SRC/monitoring/heartbeat"
```

Chỉ tiếp tục khi quá trình trích xuất mã nguồn thành công.

Kiểm thử hồi quy trước khi triển khai, không khởi chạy thêm Heartbeat Runner:

```bash
(
    set -e
    cd "$SRC"
    python3 -B -W error::ResourceWarning -m unittest discover \
        -s monitoring/heartbeat -p 'test_*.py' -v
)
```

Chỉ triển khai khi toàn bộ kiểm thử hồi quy thành công. Ghi nhận commit và kết quả kiểm thử thực tế tại thời điểm triển khai.

Quy trình sao chép mã nguồn khi triển khai lần đầu:

```bash
(
    set -e
    DEPLOY=/opt/hkdn-monitoring

    test -n "$SRC"
    test -f "$SRC/monitoring/heartbeat/heartbeat_runner.py"

    if sudo test -e "$DEPLOY"; then
        echo "STOP: Deployment directory already exists"
        exit 1
    fi

    sudo install -d -o root -g root -m 755 \
        "$DEPLOY/monitoring/heartbeat"

    sudo cp -a "$SRC/monitoring/heartbeat/." \
        "$DEPLOY/monitoring/heartbeat/"

    sudo chown -R root:root "$DEPLOY"
    sudo find "$DEPLOY" -type d -exec chmod 755 {} +
    sudo find "$DEPLOY" -type f -exec chmod 644 {} +

    sudo diff -qr "$SRC/monitoring/heartbeat" \
        "$DEPLOY/monitoring/heartbeat"
)
```

Quy trình trên áp dụng cho triển khai lần đầu. Khi cập nhật hệ thống đang hoạt động, cần sao lưu mã nguồn hiện tại trước khi thay thế.

Tiêu chí xác minh:

- Mã nguồn được lấy từ `monitoring/heartbeat` trên nhánh `main`.
- Mã nguồn triển khai khớp với phiên bản đã kiểm thử.
- Thư mục thuộc `root:root`, quyền truy cập `755`.
- File mã nguồn thuộc `root:root`, quyền truy cập `644`.
- Tài khoản `heartbeat` có quyền đọc mã nguồn nhưng không có quyền chỉnh sửa.
- Quyền ghi metrics và truy cập thư mục overrides được duy trì.
- File secret, backup và log kiểm thử được lưu riêng khỏi thư mục triển khai.

Kiểm tra khả năng import mã nguồn bằng tài khoản chạy service:

```bash
cd /opt/hkdn-monitoring

sudo -u heartbeat env PYTHONPATH=/opt/hkdn-monitoring \
    python3 -B -c 'import monitoring.heartbeat.heartbeat_runner as r; print(r.__file__)'
```

Kết quả mong đợi: module Heartbeat Runner được import từ `/opt/hkdn-monitoring/monitoring/heartbeat/heartbeat_runner.py`.

Unit systemd được cấu hình và kiểm tra theo mục VI.3.

### 3. Cấu hình systemd service

File `monitoring/heartbeat/heartbeat-runner.service`:

```ini
[Unit]
Description=HKDN RD-2 Heartbeat Monitoring Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=heartbeat
Group=heartbeat

WorkingDirectory=/opt/hkdn-monitoring

EnvironmentFile=/etc/heartbeat/heartbeat.env
Environment=PYTHONPATH=/opt/hkdn-monitoring
Environment=PYTHONDONTWRITEBYTECODE=1

ExecStart=/usr/bin/python3 -B -m monitoring.heartbeat.heartbeat_runner

Restart=on-failure
RestartSec=10

NoNewPrivileges=true
PrivateTmp=true

StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Cấu hình đảm bảo Heartbeat chạy bằng tài khoản không có quyền root, sử dụng thông tin xác thực từ file bên ngoài mã nguồn và tự khởi động lại khi tiến trình kết thúc bất thường.

### 4. Cài đặt và khởi động service

Chỉ thực hiện sau khi phối hợp với các thành viên đang kiểm thử VM1 và VM2, xác nhận kết nối ổn định, trạng thái Heartbeat OK và backup hợp lệ.

```bash
sudo install -o root -g root -m 644 \
    /opt/hkdn-monitoring/monitoring/heartbeat/heartbeat-runner.service \
    /etc/systemd/system/heartbeat-runner.service
sudo systemctl daemon-reload
sudo systemctl restart heartbeat-runner
systemctl is-enabled heartbeat-runner
```

Service trước đó đã enabled nên không cần enable lại. Nếu cài đặt lần đầu thì sử dụng `sudo systemctl enable heartbeat-runner`.

| Thời điểm (17/12/2026, UTC+7) | Kết quả thực tế |
|---|---|
| 19:19:55 | Tiến trình cũ PID 1045 nhận SIGTERM, dừng graceful. |
| 19:19:57 | Systemd khởi động PID 3175 từ /opt/hkdn-monitoring. |
| 19:19:58 | Chu kỳ đầu tiên OK, Alerting enabled: True. |
| Sau khi kích hoạt | Service active, enabled, NRestarts=0; Node Exporter vẫn active. |

### 5. Kiểm tra trạng thái service

```bash
systemctl show heartbeat-runner \
    -p MainPID -p WorkingDirectory -p User -p Group \
    -p ActiveState -p SubState -p NRestarts
PID=$(systemctl show heartbeat-runner -p MainPID --value)
sudo readlink -f "/proc/$PID/cwd"
systemctl is-enabled heartbeat-runner
systemctl is-active prometheus-node-exporter
sudo journalctl -u heartbeat-runner --since "2026-12-17 19:19:57" --no-pager
```

Kết quả xác minh ngày 21/12/2026: WorkingDirectory là `/opt/hkdn-monitoring`, User/Group là `heartbeat:heartbeat`, service active/running, enabled, NRestarts=0 sau reboot.

Trong 5 lần quan sát metrics sau triển khai, heartbeat_status=1, heartbeat_alerting_enabled=1, node_textfile_scrape_error=0; timestamp tăng giữa các lần lấy mẫu. Journal ghi nhận 9 chu kỳ OK liên tiếp sau khi kích hoạt, khoảng 30 giây mỗi chu kỳ cộng thời gian xử lý. Một khoảng lấy mẫu timestamp khoảng 60 giây do bỏ qua một chu kỳ giữa các lần đọc, không ghi nhận lỗi tại chu kỳ đó. Đây là kiểm tra ngắn hạn, không thay thế soak test.

## VII. KIỂM TRA HOẠT ĐỘNG VÀ UNIT TEST

### 1. Kiểm tra file metrics

```bash
cat /var/lib/heartbeat/metrics/heartbeat.prom
```

Với RD-2 v0.7, file phải chứa đầy đủ năm metrics Heartbeat tại Mục V.1.

### 2. Kiểm tra Node Exporter

```bash
curl -fsS http://localhost:9100/metrics | \
    grep -E '^heartbeat_|^node_textfile_scrape_error '
```

Xác nhận Node Exporter thu thập được metrics Heartbeat và không có lỗi Textfile Collector.

### 3. Kiểm tra Prometheus VM1

Thực hiện các truy vấn PromQL:

```promql
heartbeat_last_check_timestamp_seconds{instance="100.96.202.53:9100"}
```

```promql
heartbeat_status{instance="100.96.202.53:9100"}
```

```promql
heartbeat_alerting_enabled{instance="100.96.202.53:9100"}
```

```promql
heartbeat_telegram_up{instance="100.96.202.53:9100"}
```

```promql
heartbeat_telegram_failures_total{instance="100.96.202.53:9100"}
```

Kiểm tra tuổi của metric:

```promql
time() - heartbeat_last_check_timestamp_seconds{instance="100.96.202.53:9100"}
```

Tiêu chí kiểm tra:

- Với RD-2 v0.7, Prometheus thu thập đầy đủ năm metrics Heartbeat.
- Timestamp được cập nhật định kỳ.
- Heartbeat Status bằng 1 khi trạng thái kiểm tra là OK.
- Heartbeat Alerting Enabled phản ánh đúng lịch hoạt động hoặc override.
- Tuổi của metric nhỏ trong điều kiện hoạt động bình thường; ngưỡng kiểm tra thực tế 90 giây dùng để xác minh freshness, không phải ngưỡng rule HeartbeatStale.

### 4. Kiểm tra Telegram API

Sau khi cấu hình thông tin xác thực và thống nhất với thành viên phụ trách Telegram, có thể thực hiện kiểm thử gửi thông báo trực tiếp bằng một tiến trình systemd tạm thời.

```bash
sudo systemd-run \
    --unit=heartbeat-telegram-test \
    --wait --collect --pipe \
    -p User=heartbeat \
    -p WorkingDirectory=/opt/hkdn-monitoring \
    -p EnvironmentFile=/etc/heartbeat/heartbeat.env \
    -p Environment=PYTHONPATH=/opt/hkdn-monitoring \
    /usr/bin/python3 -B -c '
from monitoring.heartbeat.telegram_notifier import send_telegram
result = send_telegram("[TEST ONLY] VM2 Heartbeat Telegram verification")
print("Telegram delivery:", "PASS" if result else "FAIL")
raise SystemExit(0 if result else 1)
'
```

Sử dụng đường dẫn mã nguồn tương ứng với môi trường đang triển khai. Thông báo kiểm thử cần được phân biệt với cảnh báo sự cố thực tế.

### 5. Kiểm thử mã nguồn

Kiểm thử các module thuộc phạm vi VM2:

```bash
python3 -B -W error::ResourceWarning -m unittest \
    monitoring.heartbeat.test_telegram_notifier \
    monitoring.heartbeat.test_metrics_writer \
    monitoring.heartbeat.test_heartbeat_runner -v
```

Kiểm thử toàn bộ mã nguồn sau khi tích hợp:

```bash
PYTHONPATH=. python3 -B -W error::ResourceWarning \
    -m unittest discover \
    -s monitoring/heartbeat \
    -p 'test_*.py' -v
```

Tiêu chí xác nhận:

- Toàn bộ unit test thực hiện thành công.
- Exit code bằng 0.
- Không xuất hiện ResourceWarning hoặc Exception ignored.
- Không ảnh hưởng đến service đang vận hành khi kiểm thử trong môi trường độc lập.

### 6. Kết quả kiểm thử Telegram và hồi quy

- Telegram Notifier: 12/12 PASS; Metrics Writer: 14/14 PASS; Runner: 3/3 PASS.
- Đã gửi thông báo thử qua Telegram API thực tế và nhận được tin nhắn.
- Trong môi trường tích hợp cũ, kiểm thử chuỗi trạng thái INCIDENT/RECOVERY giả lập và gửi hai thông báo qua Telegram API thực; kiểm thử retry/chống trùng bằng mock. Không gây sự cố Alertmanager thực trong các ca này.
- Bộ mã nguồn kết hợp ban đầu: 133/133 PASS; Ubuntu từng phát sinh cảnh báo ResourceWarning khi xử lý HTTPError. Bản sửa thử nghiệm và lần kiểm thử lại dùng để hỗ trợ xác nhận lỗi.
- Sau khi đồng bộ mã nguồn chính thức tại commit `88bfe55` thuộc PR #67, kết quả kiểm thử hồi quy trên Windows và Ubuntu đạt 167/167 PASS.
- Phối hợp Phi kiểm tra metrics sau HB-5. Kết quả kiểm tra VM2 và VM1 được lưu riêng tại ảnh 25–26. Kiểm thử rule HeartbeatStale do Phi thực hiện không được tính là ca Incident/Recovery của Runner mới.
- Đã kiểm thử lại trên bản triển khai `/opt/hkdn-monitoring` ngày 21/12/2026. Service tự phục hồi sau SIGKILL trong 10,408 giây và tự khởi động sau reboot VM2 trong 16,224 giây.

### 7. Xác minh Prometheus sau triển khai

Sau triển khai, truy vấn HTTP API Prometheus VM1 với selector `{job="node",instance="100.96.202.53:9100"}` cho kết quả 9/9 PASS:

| Chỉ số | Giá trị |
|---|---:|
| up | 1 |
| heartbeat_status | 1 |
| heartbeat_alerting_enabled | 1 |
| Tuổi heartbeat timestamp (giây) | 29.742 |
| node_textfile_scrape_error | 0 |
| TESTFS size (bytes) | 1020702720 |
| TESTFS available (bytes) | 949944320 |
| TESTFS readonly | 0 |
| TESTFS device error | 0 |

Kết quả đối chiếu giữa Node Exporter trên VM2 và Prometheus trên VM1 xác nhận:

- Giá trị timestamp Heartbeat được thu thập nhất quán.
- `heartbeat_status = 1`.
- `heartbeat_alerting_enabled = 1` tại thời điểm kiểm tra trong khung giờ gửi cảnh báo.
- `node_textfile_scrape_error = 0`.
- Heartbeat Runner và Node Exporter đều hoạt động bình thường.

### 8. Xác minh sau cập nhật RD-2 v0.7 trên VM2

Ngày 19/12/2026, bộ mã Heartbeat từ commit `88bfe55` của PR #67 được kiểm thử trong thư mục riêng trên Ubuntu VM2 trước khi triển khai. Kết quả đạt **167/167 PASS**.

Thư mục mã Heartbeat đang chạy được sao lưu tại `/var/backups/heartbeat-v07.A7uVuS/heartbeat`. Sau khi cập nhật các module Python tại `/opt/hkdn-monitoring` và khởi động lại `heartbeat-runner.service`, service ở trạng thái `active`. Đợt cập nhật sử dụng unit systemd, file cấu hình Telegram và Node Exporter hiện có.

Lúc **16:57:18 ngày 19/12/2026 (UTC+7)**, `heartbeat.prom` được cập nhật và endpoint Node Exporter trên VM2 xuất đủ **5 metrics Heartbeat**. Tại thời điểm kiểm tra:

| Chỉ số | Kết quả |
|---|---:|
| `heartbeat_status` | 1 |
| `heartbeat_alerting_enabled` | 1 |
| `heartbeat_telegram_up` | 1 |
| `heartbeat_telegram_failures_total` | 0 |
| `node_textfile_scrape_error` | 0 |

`heartbeat_telegram_up = 1` xác nhận kiểm tra `getMe` thành công. Kết quả VM1 thu thập đủ 5 metrics và ảnh minh chứng tương ứng được theo dõi trong Task 2.

## VIII. VẬN HÀNH VÀ XỬ LÝ LỖI

### 1. Các lệnh vận hành

| Chức năng | Lệnh |
|---|---|
| Kiểm tra trạng thái | `systemctl status heartbeat-runner` |
| Khởi động | `sudo systemctl start heartbeat-runner` |
| Dừng | `sudo systemctl stop heartbeat-runner` |
| Khởi động lại | `sudo systemctl restart heartbeat-runner` |
| Theo dõi log | `sudo journalctl -u heartbeat-runner -f` |
| Kiểm tra tự khởi động | `systemctl is-enabled heartbeat-runner` |

Việc dừng hoặc khởi động lại service cần được phối hợp với thành viên phụ trách VM1 để tránh phát sinh cảnh báo ngoài dự kiến hoặc làm mất trạng thái thông báo đang chờ xử lý.

### 2. Tham số hoạt động

| Tham số | Giá trị cấu hình |
|---|---|
| Múi giờ | Asia/Ho_Chi_Minh |
| Khung giờ hoạt động VM1 | 16:00–23:00 |
| Start grace | 15 phút |
| End grace | 10 phút |
| Khung giờ gửi cảnh báo mặc định | 16:15–22:50 |
| Khoảng chờ giữa các lần kiểm tra | 30 giây |
| API timeout | 5 giây |
| Ngưỡng Watchdog stale | 150 giây |
| Số lần lỗi liên tiếp | 3 |
| Khoảng thời gian nhắc lại | 30 phút |
| Khoảng thời gian retry | 30 giây |

Các tham số được quản lý bởi cấu hình và logic Heartbeat. Cần đối chiếu với đặc tả RD-2 được phê duyệt khi nghiệm thu.

Heartbeat chạy liên tục và tiếp tục kiểm tra, cập nhật metrics ngoài khung giờ gửi cảnh báo. Logic của Phi xử lý các file ngoại lệ `pause-until` và `active-until`. Trạng thái sự cố và retry được giữ trong bộ nhớ tiến trình, cần lưu ý khi restart.

### 3. Xử lý lỗi thường gặp

| Hiện tượng | Hướng xử lý |
|---|---|
| Service không khởi động | Kiểm tra đường dẫn mã nguồn, module phụ thuộc và journal. |
| Telegram HTTP 401/404 | Kiểm tra thông tin xác thực và cấu hình API. |
| Telegram HTTP 429 | Kiểm tra giới hạn gửi và cơ chế retry. |
| Telegram timeout | Kiểm tra DNS và kết nối HTTPS. |
| Metrics không xuất hiện | Kiểm tra file metrics, phân quyền và Textfile Collector. |
| Metrics không cập nhật | Kiểm tra trạng thái Heartbeat Runner và journal. |
| Prometheus không nhận metrics | Kiểm tra Node Exporter, Tailscale và target VM2. |
| Không phát sinh thông báo | Kiểm tra lịch hoạt động, overrides và logic Heartbeat. |

Không hiển thị thông tin xác thực thực tế trong quá trình xử lý lỗi.

### 4. Phối hợp kiểm thử AS-03 và lưu ý filesystem

Trong phiên kiểm thử sau triển khai, /mnt/testfs không được mount. Kiểm tra cho thấy image /var/tmp/testfs.img vẫn tồn tại, UUID ext4 không đổi và /etc/fstab chưa có mục mount tự động. Không có bằng chứng việc chuyển Heartbeat gây mất mount; không quy kết nguyên nhân cho Heartbeat.

Sau khi phối hợp với Nhóm 4, xác nhận image không được sử dụng, kiểm tra chỉ đọc bằng `e2fsck -fn` (exit 0, có lưu ý chưa replay journal), sao lưu image và xác minh bằng cmp, rồi mount lại image hiện có ở chế độ rw.

- Backup image: `/var/tmp/testfs.img.bak-20261217_192743`.
- Mountpoint: /mnt/testfs, thiết bị /dev/loop5, ext4, rw.
- Dung lượng 974 MiB, khả dụng 906 MiB; dữ liệu cũ và thư mục as03-test còn tồn tại.
- Kiểm thử tạo, đọc và xóa file tạm dưới as03-test: PASS.
- Node Exporter readonly=0 và device_error=0; VM1 nhận được metrics filesystem.
- Heartbeat và Node Exporter vẫn active sau thao tác.

Trước mọi kiểm thử AS-03, Nhóm 4 cần xác minh bằng `findmnt --mountpoint /mnt/testfs` và `df -hT /mnt/testfs`. Nếu chưa mount, dừng kiểm thử tạo dữ liệu để tránh làm đầy ổ root; phối hợp phục hồi mount. Chưa thay đổi fstab. Không tự format, xóa image hoặc thay đổi mountpoint.

## IX. QUY TRÌNH ROLLBACK

Rollback được sử dụng để khôi phục phiên bản mã nguồn Heartbeat trước đó khi phát hiện lỗi sau triển khai hoặc cập nhật.

Quy trình giữ nguyên unit systemd hiện tại sử dụng tài khoản `heartbeat`, cấu hình Telegram và cấu hình thu thập metrics.

### 1. Chuẩn bị rollback

- Thông báo cho thành viên phụ trách VM1 và nhóm kiểm thử.
- Xác định phiên bản mã nguồn cần khôi phục.
- Kiểm tra bản sao lưu trước khi dừng service.
- Thống nhất phương án xử lý cảnh báo HeartbeatStale trong thời gian bảo trì.

Thông tin sử dụng cho quy trình rollback:

| Thành phần | Giá trị |
|---|---|
| Thư mục backup | `/var/backups/heartbeat-v07.A7uVuS` |
| Mã nguồn backup | `/var/backups/heartbeat-v07.A7uVuS/heartbeat` |
| WorkingDirectory | `/opt/hkdn-monitoring` |
| Thư mục mã nguồn đích | `/opt/hkdn-monitoring/monitoring/heartbeat` |
| Systemd unit hiện tại | `/etc/systemd/system/heartbeat-runner.service` |
| User/Group | `heartbeat:heartbeat` |
| File cấu hình | `/etc/heartbeat/heartbeat.env` |

Kiểm tra mã nguồn backup, unit hiện tại và quyền ghi metrics:

```bash
sudo ls -la /var/backups/heartbeat-v07.A7uVuS/heartbeat

sudo test -f \
    /var/backups/heartbeat-v07.A7uVuS/heartbeat/heartbeat_runner.py \
    && echo "PASS: Backup runner exists"

sudo systemd-analyze verify \
    /etc/systemd/system/heartbeat-runner.service

sudo systemctl show heartbeat-runner \
    -p User -p Group -p WorkingDirectory -p ExecStart

sudo -u heartbeat test -w /var/lib/heartbeat/metrics \
    && echo "PASS: Heartbeat can write metrics"
```

Chỉ tiếp tục sau khi xác nhận bản sao lưu đầy đủ, unit hiện tại sử dụng `User=heartbeat`, `Group=heartbeat`, WorkingDirectory trỏ tới `/opt/hkdn-monitoring` và tài khoản chạy service có quyền ghi metrics.

Không sử dụng unit backup ngày 17/12/2026 vì unit này sử dụng tài khoản `suong`, không phù hợp với cấu hình phân quyền metrics dành cho tài khoản `heartbeat`.

### 2. Dừng Heartbeat

Thực hiện trong thời gian bảo trì đã thống nhất:

```bash
sudo systemctl stop heartbeat-runner

systemctl show heartbeat-runner \
    -p ActiveState -p SubState
```

Xác nhận service đã dừng trước khi thay thế mã nguồn.

### 3. Khôi phục mã nguồn

Khôi phục thư mục `heartbeat` từ bản sao lưu vào `/opt/hkdn-monitoring/monitoring/heartbeat`.

Giữ lại phiên bản hiện tại để có thể phục hồi nếu quá trình rollback gặp lỗi.

```bash
(
    set -e

    BACKUP=/var/backups/heartbeat-v07.A7uVuS/heartbeat
    BASE=/opt/hkdn-monitoring/monitoring
    DEST="$BASE/heartbeat"
    PREVIOUS="$BASE/heartbeat.pre-rollback-$(date +%Y%m%d_%H%M%S)"

    test "$(systemctl show heartbeat-runner \
        -p ActiveState --value)" = "inactive"

    sudo test -d "$BACKUP"
    sudo test -f "$BACKUP/heartbeat_runner.py"
    sudo test -d "$DEST"
    sudo test ! -e "$PREVIOUS"

    STAGE=$(sudo mktemp -d "$BASE/.heartbeat-restore.XXXXXX")

    sudo cp -a "$BACKUP/." "$STAGE/"

    sudo chown -R root:root "$STAGE"
    sudo find "$STAGE" -type d -exec chmod 755 {} +
    sudo find "$STAGE" -type f -exec chmod 644 {} +

    sudo diff -qr "$BACKUP" "$STAGE"

    sudo mv "$DEST" "$PREVIOUS"

    if ! sudo mv "$STAGE" "$DEST"; then
        sudo mv "$PREVIOUS" "$DEST"
        exit 1
    fi

    sudo diff -qr "$BACKUP" "$DEST"

    echo "Previous source: $PREVIOUS"
    echo "PASS: Heartbeat source restored"
)
```

Xác nhận mã nguồn đã khôi phục khớp với bản sao lưu trước khi khởi động service. Nếu phát sinh lỗi, dừng quy trình và kiểm tra thư mục mã nguồn trước rollback.

Không thay đổi file `heartbeat.env`, thư mục metrics, thư mục overrides hoặc cấu hình Node Exporter trong quá trình khôi phục mã nguồn.

### 4. Giữ nguyên unit systemd và khởi động lại Heartbeat

Tiếp tục sử dụng unit systemd hiện tại với các thông số:

| Thuộc tính | Giá trị |
|---|---|
| User | `heartbeat` |
| Group | `heartbeat` |
| WorkingDirectory | `/opt/hkdn-monitoring` |
| EnvironmentFile | `/etc/heartbeat/heartbeat.env` |

Kiểm tra khả năng import mã nguồn đã khôi phục:

```bash
cd /opt/hkdn-monitoring

sudo -u heartbeat env PYTHONPATH=/opt/hkdn-monitoring \
    python3 -B -c 'import monitoring.heartbeat.heartbeat_runner as r; print(r.__file__)'
```

Sau khi xác nhận import thành công và đúng đường dẫn, khởi động lại service đã dừng:

```bash
sudo systemctl start heartbeat-runner

sudo systemctl show heartbeat-runner \
    -p User -p Group -p WorkingDirectory \
    -p ActiveState -p SubState -p MainPID

sudo journalctl -u heartbeat-runner \
    -n 30 --no-pager
```

Kết quả mong đợi:

- `User=heartbeat`.
- `Group=heartbeat`.
- `WorkingDirectory=/opt/hkdn-monitoring`.
- `ActiveState=active`.
- `SubState=running`.
- Không phát sinh lỗi import hoặc lỗi phân quyền khi ghi metrics.

Không ghi đè unit hiện tại bằng unit backup ngày 17/12/2026. Không cần thực hiện daemon-reload khi chỉ thay thế mã nguồn và không thay đổi unit systemd.

### 5. Khôi phục Node Exporter khi cần

Không cần khôi phục Node Exporter nếu chỉ rollback mã nguồn Heartbeat và cấu hình Textfile Collector vẫn tương thích.

Nếu cần khôi phục cấu hình:

```bash
sudo ls -lt /etc/default/prometheus-node-exporter.bak-heartbeat-*

read -r -p "Nhap duong dan exporter backup: " EXPORTER_BACKUP

sudo diff -u "$EXPORTER_BACKUP" \
    /etc/default/prometheus-node-exporter
```

Sau khi xác nhận bản sao lưu phù hợp và không làm mất các cấu hình giám sát khác:

```bash
sudo cp -a /etc/default/prometheus-node-exporter \
    /etc/default/prometheus-node-exporter.pre-rollback-$(date +%Y%m%d_%H%M%S)

sudo cp -a "$EXPORTER_BACKUP" \
    /etc/default/prometheus-node-exporter

sudo systemctl restart prometheus-node-exporter
```

### 6. Gỡ bỏ Heartbeat khi cần

Nếu cần gỡ bỏ hoàn toàn Heartbeat, phải thống nhất trước với thành viên phụ trách các rule giám sát trên VM1.

```bash
sudo systemctl disable --now heartbeat-runner
```

Chỉ loại bỏ file metrics sau khi xác nhận không còn sử dụng:

```bash
sudo rm -f /var/lib/heartbeat/metrics/heartbeat.prom
```

Không tự ý xóa file cấu hình Telegram hoặc thay đổi Bot Token dùng chung.

### 7. Xác nhận sau rollback

Kiểm tra trạng thái các dịch vụ:

```bash
systemctl is-active nginx
systemctl is-active prometheus-node-exporter
systemctl is-active heartbeat-runner

sudo systemctl show heartbeat-runner \
    -p User -p Group -p WorkingDirectory \
    -p MainPID -p NRestarts

curl -fsS http://localhost:9100/metrics | \
    grep '^node_textfile_scrape_error '
```

Kiểm tra quyền truy cập và khả năng cập nhật metrics:

```bash
sudo -u heartbeat test -w /var/lib/heartbeat/metrics \
    && echo "PASS: Heartbeat can write metrics"

sudo -u prometheus test -r \
    /var/lib/heartbeat/metrics/heartbeat.prom \
    && echo "PASS: Prometheus can read metrics"

sudo grep '^heartbeat_last_check_timestamp_seconds ' \
    /var/lib/heartbeat/metrics/heartbeat.prom

sleep 40

sudo grep '^heartbeat_last_check_timestamp_seconds ' \
    /var/lib/heartbeat/metrics/heartbeat.prom
```

Tiêu chí xác nhận:

- Heartbeat Runner hoạt động với tài khoản `heartbeat`.
- WorkingDirectory trỏ đúng `/opt/hkdn-monitoring`.
- Timestamp của Heartbeat tăng qua hai lần kiểm tra.
- Node Exporter trả về `node_textfile_scrape_error 0`.
- Prometheus tiếp tục thu thập metrics VM2.
- Web Server và các dịch vụ giám sát khác không bị ảnh hưởng.
- Metrics filesystem `/mnt/testfs` vẫn được thu thập nếu filesystem đang được mount.

Nếu service không hoạt động hoặc metrics không tiếp tục cập nhật, kiểm tra journal và phiên bản mã nguồn đã lưu trước rollback. Chỉ xác nhận rollback thành công sau khi hoàn thành các bước kiểm tra.

### 8. Kết quả xác minh khả năng rollback

Minh chứng Hình 38 ghi nhận việc kiểm tra bản sao lưu và khả năng phục hồi tại thời điểm triển khai trước khi chuyển sang tài khoản hệ thống `heartbeat`.

Quy trình rollback hiện tại đã được cập nhật theo cấu hình sử dụng tài khoản `heartbeat`:

- Nguồn khôi phục dự kiến: `/var/backups/heartbeat-v07.A7uVuS/heartbeat`.
- Thư mục triển khai: `/opt/hkdn-monitoring/monitoring/heartbeat`.
- Giữ nguyên unit systemd hiện tại với `User=heartbeat`.
- Giữ nguyên cấu hình Telegram, metrics và Node Exporter.
- Không sử dụng lại unit backup ngày 17/12/2026.

**Trạng thái: Đã cập nhật quy trình rollback trong tài liệu, chưa thực hiện rollback thực tế theo quy trình mới.**

Việc kiểm thử rollback toàn bộ cần được phối hợp trong thời gian bảo trì phù hợp để tránh ảnh hưởng đến hoạt động giám sát và các phiên kiểm thử tích hợp.

## X. TỔNG HỢP KẾT QUẢ KIỂM THỬ

| STT | Nội dung kiểm thử | Kết quả |
|---|---|---|
| 1 | Telegram Notifier unit test | 12/12 PASS |
| 2 | Metrics Writer unit test | 14/14 PASS |
| 3 | Heartbeat Runner unit test | 3/3 PASS |
| 4 | Kiểm thử tổng hợp mã nguồn trên Windows | 133/133 PASS |
| 5 | Kiểm thử hồi quy trên Ubuntu sau bản sửa thử nghiệm HTTPError | 133/133 PASS |
| 6 | Phân quyền và quản lý thông tin xác thực | PASS |
| 7 | Node Exporter Textfile Collector | PASS |
| 8 | Prometheus thu thập metrics Heartbeat | PASS |
| 9 | Gửi thông báo trực tiếp qua Telegram API | PASS trên môi trường tích hợp cũ |
| 10 | Kiểm thử INCIDENT và RECOVERY với trạng thái giả lập | PASS trên môi trường tích hợp cũ |
| 11 | Kiểm thử retry và chống gửi trùng trong kịch bản giả lập | PASS (mock) |
| 12 | Systemd tự phục hồi khi tiến trình gặp lỗi | PASS trên môi trường tích hợp cũ |
| 13 | Cấu hình tự khởi động cùng hệ thống | Enabled |
| 14 | Phối hợp HB-5 và kiểm tra metrics sau kiểm thử | PASS |
| 15 | Hồi quy Heartbeat RD-2 v0.7 tại commit `88bfe55` trên Windows và Ubuntu | 167/167 PASS mỗi môi trường |
| 16 | Hồi quy trước triển khai | 149/149 PASS; không ResourceWarning |
| 17 | Kiểm tra backup, nguồn tại /opt, quyền truy cập, import và unit | PASS |
| 18 | Chuyển service từ môi trường tích hợp sang /opt | PASS |
| 19 | Ổn định sau triển khai | 5/5 mẫu; 9 chu kỳ OK; NRestarts=0 |
| 20 | Phục hồi TESTFS; kiểm tra ghi/đọc và metrics | PASS |
| 21 | VM1 Prometheus sau triển khai | 9/9 PASS |
| 22 | Kiểm tra khả năng rollback | PASS (không rollback thật) |
| 23 | Xác nhận tự khởi động sau reboot trên bản /opt | PASS – 16,224 giây |
| 24 | Kiểm thử rollback toàn bộ trên bản /opt | Chưa thực hiện |
| 25 | Incident/Recovery thực tế qua runner mới tại /opt | Chưa kiểm thử lại |
| 26 | Soak test liên tục 24–48 giờ | Chưa thực hiện |

Các kiểm thử INCIDENT và RECOVERY sử dụng trạng thái giả lập kết hợp Telegram API thực tế, không thay thế cho kiểm thử sự cố VM1 hoặc Alertmanager trong kế hoạch nghiệm thu RD-2.

Kết quả kiểm thử xác nhận Heartbeat hoạt động tại đường dẫn triển khai chuẩn `/opt/hkdn-monitoring` và Prometheus có thể thu thập các metrics từ VM2.

Các kiểm thử ổn định ngắn hạn chưa thay thế cho soak test và kiểm thử nghiệm thu đầy đủ các tình huống Incident/Recovery thực tế.

Mã nguồn triển khai VM2 có phụ thuộc vào logic Heartbeat thuộc PR #67. Cần bảo đảm đầy đủ các thành phần phụ thuộc và thực hiện kiểm thử hồi quy trước khi merge vào nhánh main.


## XI. HÌNH ẢNH MINH CHỨNG

Toàn bộ 38 ảnh minh chứng được lưu tại thư mục `infra/evidence/week7-vm2-heartbeat-telegram/`.

Kết quả kiểm tra trên Windows: 38 ảnh PNG, không có file rỗng, không có nhóm ảnh trùng SHA256.

| STT | Tên hình ảnh | Nội dung minh chứng |
|---|---|---|
| 01 | `01-vm2-heartbeat-environment-check.png` | Kiểm tra môi trường VM2, phiên bản Python và kết nối phục vụ Heartbeat. |
| 02 | `02-vm2-telegram-notifier-unit-tests.png` | Kết quả unit test Telegram Notifier (12/12 PASS). |
| 03 | `03-vm2-heartbeat-secret-permissions.png` | Kiểm tra owner và quyền truy cập thư mục, file cấu hình secret. |
| 04 | `04-heartbeat-git-secret-protection.png` | Xác minh cơ chế Git bỏ qua file chứa thông tin xác thực và cho phép lưu file mẫu. |
| 05 | `05-vm2-heartbeat-systemd-environment-test.png` | Kiểm tra khả năng truyền biến môi trường từ systemd tới tiến trình Heartbeat. |
| 06 | `06-vm2-heartbeat-metrics-writer-unit-tests.png` | Kết quả unit test Metrics Writer (14/14 PASS). |
| 07 | `07-vm2-heartbeat-metrics-file-validation.png` | Xác minh định dạng và nội dung file metrics Heartbeat. |
| 08 | `08-vm2-heartbeat-metrics-directory-permissions.png` | Kiểm tra owner, group và quyền của thư mục lưu metrics. |
| 09 | `09-vm2-heartbeat-metrics-write-read-access.png` | Xác minh tài khoản Heartbeat có quyền ghi, Node Exporter có quyền đọc metrics. |
| 10 | `10-vm2-heartbeat-node-exporter-collector-config.png` | Cấu hình hai thư mục Textfile Collector của Node Exporter. |
| 11 | `11-vm2-heartbeat-textfile-prometheus-verification.png` | Đối chiếu ba metrics Heartbeat tại Node Exporter VM2 và Prometheus VM1; scrape_error = 0, hai service active. |
| 12 | `12-vm2-heartbeat-test-metric-cleanup.png` | Kiểm tra dọn file metrics dùng riêng cho kiểm thử. |
| 13 | `13-vm2-heartbeat-periodic-metrics-update.png` | Xác minh timestamp Heartbeat được cập nhật định kỳ. |
| 14 | `14-vm2-heartbeat-telegram-delivery-test.png` | Kết quả kiểm thử gửi thông báo qua Telegram Bot API thực tế. |
| 15 | `15-telegram-heartbeat-test-message.png` | Tin nhắn kiểm thử được Telegram tiếp nhận. |
| 16 | `16-vm2-heartbeat-service-after-restart.png` | Trạng thái systemd Heartbeat sau khi restart trong môi trường tích hợp cũ. |
| 17 | `17-vm1-prometheus-heartbeat-metrics-after-restart.png` | Xác minh Prometheus VM1 vẫn thu thập metrics Heartbeat sau restart môi trường cũ. |
| 18 | `18-vm2-heartbeat-incident-recovery-integration-test.png` | Kiểm thử tích hợp logic Incident và Recovery qua trạng thái giả lập. |
| 19 | `19-vm2-heartbeat-real-telegram-integration-test.png` | Kiểm thử gửi thông báo Incident/Recovery bằng Telegram API thực với trạng thái giả lập. |
| 20 | `20-telegram-heartbeat-incident-recovery-messages.png` | Tin nhắn Incident và Recovery trên Telegram tương ứng với kịch bản kiểm thử. |
| 21 | `21-vm2-heartbeat-telegram-retry-test.png` | Kết quả kiểm thử retry và chống gửi trùng thông báo bằng mock. |
| 22 | `22-vm2-heartbeat-systemd-auto-restart-test.png` | Kiểm thử khả năng systemd tự khởi động lại tiến trình bị lỗi trong môi trường cũ. |
| 23 | `23-heartbeat-standardized-unit-tests.png` | Kết quả kiểm thử bộ module đã chuẩn hóa. |
| 24 | `24-heartbeat-combined-source-unit-tests.png` | Kiểm thử bộ mã nguồn kết hợp ban đầu. |
| 25 | `25-vm2-heartbeat-post-hb5-verification.png` | Xác minh service và metrics Heartbeat trên VM2 sau kiểm thử HB-5. |
| 26 | `26-vm1-prometheus-post-hb5-verification.png` | Xác minh Prometheus VM1 thu thập metrics Heartbeat sau kiểm thử HB-5. |
| 27 | `27-vm2-heartbeat-regression-tests-resource-cleanup.png` | Hồi quy trên Ubuntu sau bản sửa thử nghiệm giải phóng tài nguyên HTTPError. |
| 28 | `28-heartbeat-official-99d066d-windows-regression-tests.png` | Kiểm thử hồi quy snapshot tích hợp commit 99d066d trên Windows: 149/149 PASS. |
| 29 | `29-vm2-heartbeat-official-99d066d-regression-tests.png` | Kiểm thử hồi quy snapshot tích hợp commit 99d066d trên Ubuntu: 149/149 PASS. |
| 30 | `30-vm2-heartbeat-predeployment-regression-test.png` | Kiểm thử hồi quy trước triển khai: 149/149 PASS, không ResourceWarning. |
| 31 | `31-vm2-heartbeat-deployment-source-verification.png` | Xác minh mã nguồn 21 file tại /opt khớp snapshot, thư mục và file thuộc root. |
| 32 | `32-vm2-heartbeat-deployment-readiness-verification.png` | Kiểm tra quyền truy cập, import module và cú pháp unit systemd trước triển khai. |
| 33 | `33-vm2-heartbeat-predeployment-final-verification.png` | Xác minh cấu hình service, trạng thái hiện tại và metrics trước kích hoạt. |
| 34 | `34-vm2-heartbeat-production-service-activation.png` | Kích hoạt service tại /opt/hkdn-monitoring; PID mới 3175, active, enabled. |
| 35 | `35-vm2-heartbeat-postdeployment-stability-verification.png` | Xác minh hoạt động sau triển khai qua 5 mẫu metrics và journal, NRestarts = 0. |
| 36 | `36-vm2-testfs-postdeployment-restoration-verification.png` | Xác minh TESTFS đã mount rw, đọc/ghi thành công và readonly/device_error = 0. |
| 37 | `37-vm1-heartbeat-testfs-postdeployment-verification.png` | Kiểm tra Prometheus VM1 sau triển khai: 9/9 PASS, gồm Heartbeat và TESTFS. |
| 38 | `38-vm2-heartbeat-rollback-readiness-verification.png` | Xác minh backup nguồn, unit file và khả năng rollback; chưa rollback thật. |

## KẾT LUẬN

Đã triển khai thành công Heartbeat trên VM2 tại đường dẫn chuẩn `/opt/hkdn-monitoring`, tích hợp gửi thông báo trực tiếp qua Telegram Bot API và quản lý tiến trình bằng systemd.

Bộ mã nguồn Heartbeat RD-2 v0.7 tại commit `88bfe55` đạt 167/167 PASS. Kết quả xác minh Prometheus sau triển khai đạt 9/9 PASS, cho thấy hệ thống tiếp tục thu thập metrics Heartbeat và filesystem.

Thông tin xác thực Telegram được quản lý riêng khỏi mã nguồn. Các bản sao lưu và quy trình rollback đã được chuẩn bị, xác minh để hỗ trợ phục hồi khi cần thiết.

Đã hoàn thành kiểm thử tự phục hồi sau SIGKILL và tự khởi động sau reboot VM2. Kiểm thử rollback thực tế và Incident/Recovery trên phiên bản triển khai mới cần được phối hợp thực hiện trong quá trình nghiệm thu hệ thống.

## TÀI LIỆU BỔ SUNG SAU REVIEW

Chi tiết các nội dung chỉnh sửa, kết quả kiểm thử và 10 hình ảnh minh chứng bổ sung được trình bày tại [Báo cáo bổ sung sau review PR #77](n2-vm2-heartbeat-pr77-review.md).