# SCRUM-120 – Giới hạn truy cập cổng dịch vụ VM3

## 1. Mục đích

Hoàn thiện chính sách Firewall của Database Server VM3 theo NFR-10
và AC24 trong bản Acceptance Criteria 0.4.

Khắc phục hiện trạng các cổng Node Exporter và MySQL Exporter
có thể được truy cập từ các máy Tailscale không phải VM1.

## 2. Phạm vi

- Máy triển khai: vm3-database.
- Chỉ cho phép VM1 truy cập từ xa vào các cổng 3306, 9100 và 9104.
- Hỗ trợ IPv4 và IPv6.
- Giữ nguyên chính sách truy cập qua loopback.
- Không thay đổi cấu hình MySQL, Prometheus hoặc Grafana.
- Không triển khai hoặc sửa Firewall trên VM2 thuộc phạm vi của Sương.

## 3. Thông tin kết nối

| Máy chủ | Tailscale IPv4 | Tailscale IPv6 |
|---|---|---|
| VM1 Monitoring | 100.88.182.70 | fd7a:115c:a1e0::b32b:b647 |
| VM3 Database | 100.75.248.109 | fd7a:115c:a1e0::342b:f86e |

| Cổng TCP | Dịch vụ |
|---|---|
| 3306 | MySQL |
| 9100 | Node Exporter |
| 9104 | MySQL Exporter |

## 4. Thành phần triển khai

| File | Chức năng |
|---|---|
| restrict-monitoring-ports-tailscale.sh | Kiểm tra và áp dụng luật Firewall IPv4/IPv6 |
| restrict-monitoring-ports-tailscale.service | Quản lý việc áp dụng luật khi khởi động |

### 4.1. Kiến trúc Firewall

Script sử dụng hai chain riêng:

| Bảng | Chain cha | Chain quản lý |
|---|---|---|
| raw | PREROUTING | HKDN-MONITOR-RAW |
| filter | INPUT | HKDN-MONITOR |

Chain HKDN-MONITOR-RAW chặn lưu lượng TCP đến các cổng
3306, 9100 và 9104 qua tailscale0 nếu địa chỉ nguồn
không phải địa chỉ Tailscale của VM1.

Luật raw được xử lý trước bảng filter và không phụ thuộc
vào thứ tự ACCEPT trong chain ts-input do Tailscale quản lý.

Điều kiện addrtype LOCAL giới hạn phạm vi kiểm tra
vào lưu lượng đến địa chỉ cục bộ của VM3.

Chain HKDN-MONITOR tiếp tục bảo vệ các cổng dịch vụ
tại INPUT và giữ nguyên khả năng truy cập qua loopback.

Script không chèn jump mới vào ts-input, không thay đổi
chế độ netfilter của Tailscale và không xóa toàn bộ
bảng Firewall.

### 4.2. Chế độ hoạt động

- `--check`: kiểm tra môi trường và ruleset, không áp dụng luật.
- `--apply`: kiểm tra và áp dụng luật Firewall.

Mặc định sử dụng chế độ `--check`.

Cả bốn ruleset raw/filter của IPv4 và IPv6 được kiểm tra
trước khi áp dụng. Việc áp dụng giữa các bảng và hai
họ địa chỉ không phải một giao dịch nguyên tử duy nhất.

Nếu một bước áp dụng thất bại, phải dừng triển khai,
kiểm tra trạng thái thực tế và thực hiện rollback.

### 4.3. Tính duy trì

Service sử dụng các thiết lập:

- Type=oneshot.
- RemainAfterExit=yes.
- PartOf=tailscaled.service.
- TimeoutStartSec=300.
- Restart=on-failure.
- RestartSec=30.

Nếu Tailscale chưa sẵn sàng hoặc script thực thi thất bại,
systemd sẽ thử khởi động lại service sau 30 giây,
trong phạm vi chính sách giới hạn restart của systemd.

Cơ chế này giúp service tự phục hồi khi lần áp dụng
luật Firewall ban đầu không thành công.

Việc thêm Restart=on-failure không đồng nghĩa với
bảo đảm các cổng luôn được bảo vệ trong thời gian
chờ lần áp dụng luật thành công tiếp theo.

Việc duy trì bảo vệ khi Tailscale tạo lại ts-input
dựa trên luật raw độc lập thay vì chỉ dựa vào PartOf.

Không sử dụng systemd timer để định kỳ sửa lại thứ tự luật.

Tính duy trì qua restart, thay đổi mạng và reboot
phải được kiểm thử thực tế trước khi kết luận đạt AC24.

## 5. Điều kiện trước khi triển khai

- PR đã được review và chấp thuận.
- Triển khai trong khung 15:15 – 23:50 theo quy định của trưởng nhóm.
- Thông báo các thành viên liên quan, không trùng phiên đo Nhóm 4.
- VM1, VM2 và VM3 đang hoạt động ổn định.
- Prometheus có đầy đủ 11/11 target UP trước triển khai.
- Có quyền truy cập console VirtualBox để phục hồi nếu SSH gặp sự cố.
- Xác nhận với Du về vị trí thực thi script kiểm thử AS-08.

## 6. Sao lưu trước triển khai

Thực hiện trên VM3 ngay trước khi triển khai.
Sử dụng console VirtualBox để bảo đảm khả năng phục hồi.

Kiểm tra hostname và trạng thái dịch vụ:

~~~bash
hostname

systemctl is-active mysql
systemctl is-active node_exporter
systemctl is-active mysqld_exporter

systemctl is-active restrict-mysql-tailscale
systemctl is-enabled restrict-mysql-tailscale
~~~

Quy trình dưới đây dành cho lần chuyển đổi đầu tiên
từ service cũ đang active và enabled.

Nếu service mới đã được cài đặt trước đó, phải
rà soát hiện trạng và điều chỉnh kế hoạch rollback.

Tạo bản sao lưu mới:

~~~bash
BACKUP="/var/backups/scrum-120-$(date +%Y%m%d-%H%M%S)"

sudo install -d -o root -g root -m 0700 "$BACKUP"

sudo bash -c 'iptables-save > "$1/iptables.rules"' \
    _ "$BACKUP"

sudo bash -c 'ip6tables-save > "$1/ip6tables.rules"' \
    _ "$BACKUP"

sudo cp -a /etc/ufw "$BACKUP/"

sudo cp -a \
    /usr/local/sbin/restrict-mysql-tailscale.sh \
    "$BACKUP/"

sudo cp -a \
    /etc/systemd/system/restrict-mysql-tailscale.service \
    "$BACKUP/"

sudo bash -c '
    for unit in \
        restrict-mysql-tailscale.service \
        restrict-monitoring-ports-tailscale.service \
        tailscaled.service \
        ufw.service
    do
        echo "=== $unit ==="
        systemctl is-enabled "$unit" || true
        systemctl is-active "$unit" || true
    done
' | sudo tee "$BACKUP/service-state.txt"

sudo ls -lah "$BACKUP"

sudo test -s "$BACKUP/iptables.rules"
sudo test -s "$BACKUP/ip6tables.rules"

echo "Backup directory: $BACKUP"
~~~

Ghi lại chính xác đường dẫn BACKUP để sử dụng khi rollback.

Chỉ tiếp tục khi tất cả thành phần sao lưu bắt buộc
đã được kiểm tra thành công.

Không sử dụng bản sao lưu cũ làm phương án phục hồi duy nhất
nếu cấu hình Firewall đã thay đổi kể từ thời điểm sao lưu.

## 7. Quy trình triển khai

Chỉ thực hiện trên VM3 sau khi PR được chấp thuận
và đã đáp ứng toàn bộ điều kiện tại mục 5.

Nếu một lệnh hoặc điểm kiểm tra thất bại, phải dừng,
không chạy tiếp các bước còn lại một cách tự động.

### 7.1. Lấy mã nguồn đã được duyệt

~~~bash
cd ~/hkdn-monitoring

git fetch origin

read -r -p "Approved commit SHA: " APPROVED_COMMIT

git cat-file -e "${APPROVED_COMMIT}^{commit}"

git log -1 --oneline "$APPROVED_COMMIT"
~~~

Đối chiếu commit với PR đã được review.
Không sử dụng một nhánh thay đổi liên tục làm phiên bản duy nhất.

~~~bash
WORKDIR="$(mktemp -d)"

git show "${APPROVED_COMMIT}:monitoring/firewall/restrict-monitoring-ports-tailscale.sh" \
    > "$WORKDIR/restrict-monitoring-ports-tailscale.sh"

git show "${APPROVED_COMMIT}:monitoring/firewall/restrict-monitoring-ports-tailscale.service" \
    > "$WORKDIR/restrict-monitoring-ports-tailscale.service"

test -s "$WORKDIR/restrict-monitoring-ports-tailscale.sh"
test -s "$WORKDIR/restrict-monitoring-ports-tailscale.service"

bash -n "$WORKDIR/restrict-monitoring-ports-tailscale.sh"
~~~

Chỉ tiếp tục nếu cả hai file đọc thành công,
không rỗng và cú pháp Bash hợp lệ.

### 7.2. Cài đặt script và service

Sau khi hoàn thành sao lưu tại mục 6:

~~~bash
sudo install -o root -g root -m 0750 \
    "$WORKDIR/restrict-monitoring-ports-tailscale.sh" \
    /usr/local/sbin/restrict-monitoring-ports-tailscale.sh

sudo install -o root -g root -m 0644 \
    "$WORKDIR/restrict-monitoring-ports-tailscale.service" \
    /etc/systemd/system/restrict-monitoring-ports-tailscale.service

sudo systemd-analyze verify \
    /etc/systemd/system/restrict-monitoring-ports-tailscale.service

sudo /usr/local/sbin/restrict-monitoring-ports-tailscale.sh --check
~~~

Chế độ --check phải thành công cho cả raw và filter,
trên cả IPv4 và IPv6, trước khi áp dụng.

### 7.3. Áp dụng Firewall mới

~~~bash
sudo systemctl daemon-reload

sudo systemctl start \
    restrict-monitoring-ports-tailscale.service

sudo systemctl status \
    restrict-monitoring-ports-tailscale.service --no-pager

sudo journalctl \
    -u restrict-monitoring-ports-tailscale.service \
    -n 50 --no-pager
~~~

Kiểm tra luật đã được áp dụng:

~~~bash
for ipt in iptables ip6tables; do
    echo "=== $ipt raw PREROUTING ==="
    sudo "$ipt" -t raw -S PREROUTING
    sudo "$ipt" -t raw -S HKDN-MONITOR-RAW

    echo "=== $ipt filter INPUT ==="
    sudo "$ipt" -S INPUT
    sudo "$ipt" -S HKDN-MONITOR
done
~~~

Thực hiện kiểm tra từ VM1 và máy Windows theo mục 8.
Chỉ chuyển sang bước tiếp theo khi các kết quả đạt yêu cầu.

### 7.4. Thay thế service cũ

~~~bash
sudo systemctl enable \
    restrict-monitoring-ports-tailscale.service

sudo systemctl disable --now \
    restrict-mysql-tailscale.service
~~~

Việc dừng service oneshot cũ không tự xóa luật
MySQL đã được thêm vào ts-input.

Sau khi xác nhận Firewall mới hoạt động,
xóa đúng hai loại luật IPv4 do script cũ tạo:

~~~bash
VM1="100.88.182.70"
VM3="100.75.248.109"

sudo iptables -S ts-input

while sudo iptables -C ts-input \
    -i tailscale0 -s "$VM1" -d "$VM3" \
    -p tcp --dport 3306 -j ACCEPT 2>/dev/null
do
    sudo iptables -D ts-input \
        -i tailscale0 -s "$VM1" -d "$VM3" \
        -p tcp --dport 3306 -j ACCEPT || break
done

while sudo iptables -C ts-input \
    -i tailscale0 -d "$VM3" \
    -p tcp --dport 3306 -j DROP 2>/dev/null
do
    sudo iptables -D ts-input \
        -i tailscale0 -d "$VM3" \
        -p tcp --dport 3306 -j DROP || break
done

sudo iptables -S ts-input

systemctl is-enabled restrict-monitoring-ports-tailscale
systemctl is-active restrict-monitoring-ports-tailscale

systemctl is-enabled restrict-mysql-tailscale
systemctl is-active restrict-mysql-tailscale
~~~

Service mới phải active và enabled.
Service cũ phải inactive và disabled.

Giữ lại script và unit cũ để phục vụ rollback.

Không xóa các luật khác thuộc Tailscale.

Không thay đổi UFW trong quy trình trên.
Việc gỡ rule UFW liên quan đến nguồn ngoài VM1
chỉ thực hiện sau khi thống nhất phương án AS-08
với thành viên liên quan.

Kiểm thử lại toàn bộ kết nối trước khi kết thúc triển khai.

## 8. Kiểm thử sau triển khai

| Hạng mục | Kết quả mong đợi |
|---|---|
| Windows tới VM3 IPv4: 3306, 9100, 9104 | Không kết nối được |
| Windows tới VM3 IPv6: 3306, 9100, 9104 | Không kết nối được |
| VM1 tới VM3 IPv4: 3306, 9100, 9104 | Kết nối thành công |
| VM1 tới VM3 IPv6: 9100, 9104 | Kết nối thành công |
| MySQL IPv6: 3306 | Đối chiếu listener và bộ đếm DROP |
| SSH VM3 | Hoạt động bình thường |
| Prometheus Targets | 11/11 UP |
| Blackbox Probe | 4/4 PASS |
| mysql_up | 1 |
| Service Firewall mới | active và enabled |
| Service Firewall cũ | inactive và disabled |

### 8.1. Kiểm tra từ máy ngoài VM1

Thực hiện trên Windows PowerShell:

~~~powershell
$addresses = @(
    "100.75.248.109",
    "fd7a:115c:a1e0::342b:f86e"
)

foreach ($address in $addresses) {
    $ip = [System.Net.IPAddress]::Parse($address)

    foreach ($port in @(3306, 9100, 9104)) {
        $client = [System.Net.Sockets.TcpClient]::new($ip.AddressFamily)

        try {
            $task = $client.ConnectAsync($ip, $port)

            if ($task.Wait(3000) -and $client.Connected) {
                Write-Host "$address Port ${port}: ACCESSIBLE - FAIL"
            } else {
                Write-Host "$address Port ${port}: TIMEOUT"
            }
        } catch {
            Write-Host "$address Port ${port}: CONNECTION FAILED"
            Write-Host $_.Exception.GetBaseException().Message
        } finally {
            $client.Dispose()
        }
    }
}
~~~

TIMEOUT hoặc CONNECTION FAILED chưa đủ để chứng minh
Firewall là nguyên nhân chặn kết nối.

Phải xác nhận kết nối Tailscale vẫn hoạt động,
đối chiếu listener và bộ đếm luật DROP trên VM3.

Không đưa tên máy, địa chỉ IP hoặc tài khoản của
thiết bị cá nhân vào hình ảnh minh chứng công khai.

### 8.2. Kiểm tra trên VM3

~~~bash
sudo ss -lntp

sudo iptables -t raw \
    -L HKDN-MONITOR-RAW -n -v -x

sudo ip6tables -t raw \
    -L HKDN-MONITOR-RAW -n -v -x
~~~

Ghi nhận bộ đếm trước và sau khi kiểm thử từ Windows.

MySQL hiện chỉ lắng nghe trên IPv4.
Không kết luận IPv6 đã được Firewall chặn chỉ dựa
trên kết quả Connection refused của cổng 3306.

### 8.3. Kiểm tra từ VM1

Yêu cầu netcat có sẵn trên VM1:

~~~bash
for port in 3306 9100 9104; do
    nc -4 -zv -w 3 100.75.248.109 "$port"
done

for port in 9100 9104; do
    nc -6 -zv -w 3 fd7a:115c:a1e0::342b:f86e "$port"
done
~~~

Kiểm tra Prometheus Targets:

~~~bash
curl -fsS http://localhost:9090/api/v1/targets |
python3 -c '
import json
import sys

data = json.load(sys.stdin)
assert data["status"] == "success"
targets = data["data"]["activeTargets"]

for target in targets:
    print(
        target["labels"].get("job"),
        target["labels"].get("instance"),
        target["health"]
    )

up = sum(t["health"] == "up" for t in targets)
print(f"TOTAL: {up}/{len(targets)} UP")

sys.exit(0 if up == len(targets) == 11 else 1)
'
~~~

Kiểm tra thêm probe_success và mysql_up:

~~~bash
curl -fsSG http://localhost:9090/api/v1/query \
    --data-urlencode 'query=probe_success'

curl -fsSG http://localhost:9090/api/v1/query \
    --data-urlencode 'query=mysql_up'
~~~

Xác nhận bốn Blackbox Probe có giá trị 1
và mysql_up có giá trị 1.

Phối hợp với Sương để kiểm tra từ VM2 theo TC40.
Không cấu hình hoặc thay đổi Firewall VM2.

## 9. Kiểm thử tính duy trì

Các ca kiểm thử gây gián đoạn phải có thông báo trước,
thực hiện trong khung 15:15 - 23:50 và không trùng
phiên đo của Nhóm 4.

Sau mỗi ca, kiểm tra kết nối từ Windows và VM1
theo mục 8 trước khi chạy lại script thủ công.

### 9.1. Kiểm tra idempotency

Thực hiện trên VM3:

~~~bash
sudo /usr/local/sbin/restrict-monitoring-ports-tailscale.sh --apply
sudo /usr/local/sbin/restrict-monitoring-ports-tailscale.sh --apply

for ipt in iptables ip6tables; do
    sudo "$ipt" -t raw -S PREROUTING |
        grep -Fc -- "-A PREROUTING -j HKDN-MONITOR-RAW"

    sudo "$ipt" -S INPUT |
        grep -Fc -- "-A INPUT -j HKDN-MONITOR"
done
~~~

Mỗi chain cha chỉ có một jump tương ứng.
Tiếp tục đối chiếu toàn bộ ruleset và kết nối thực tế.

### 9.2. Restart Tailscale

Thực hiện từ console VirtualBox của VM3:

~~~bash
sudo systemctl restart tailscaled

systemctl is-active tailscaled

systemctl status \
    restrict-monitoring-ports-tailscale.service --no-pager

sudo iptables -t raw -S PREROUTING
sudo iptables -t raw -S HKDN-MONITOR-RAW

sudo ip6tables -t raw -S PREROUTING
sudo ip6tables -t raw -S HKDN-MONITOR-RAW
~~~

Sau khi Tailscale kết nối trở lại:

- Kiểm tra ba cổng từ Windows bằng IPv4 và IPv6.
- Kiểm tra bộ đếm DROP trên VM3.
- Kiểm tra kết nối được phép từ VM1.
- Xác nhận Prometheus trở về 11/11 target UP.

Không chạy --apply thủ công trước khi thu thập kết quả.

### 9.3. Tắt và bật lại kết nối mạng

Thực hiện trên Windows PowerShell quản lý VirtualBox,
đồng thời mở console VM3 để theo dõi.

~~~powershell
$VBox = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"

& $VBox controlvm "VM3-Database" setlinkstate1 off

try {
    Start-Sleep -Seconds 10
} finally {
    & $VBox controlvm "VM3-Database" setlinkstate1 on
}
~~~

Xác nhận tên máy ảo và Adapter 1 trước khi thực hiện.

Sau khi mạng được bật lại, kiểm tra tại console VM3:

~~~bash
ip -br address
ip route

tailscale ip -4
tailscale ip -6

systemctl is-active tailscaled

sudo iptables -t raw -S HKDN-MONITOR-RAW
sudo ip6tables -t raw -S HKDN-MONITOR-RAW
~~~

Kiểm thử lại toàn bộ mục 8.

Không khắc phục thủ công trước khi ghi nhận
kết quả kiểm thử tính duy trì.

### 9.4. Reboot VM3

Sau khi hoàn thành các bước trên:

~~~bash
sudo reboot
~~~

Sau khi máy khởi động lại, thực hiện:

~~~bash
date
hostname
uptime

systemctl is-active restrict-monitoring-ports-tailscale
systemctl is-enabled restrict-monitoring-ports-tailscale

systemctl is-active restrict-mysql-tailscale
systemctl is-enabled restrict-mysql-tailscale

sudo journalctl -b \
    -u restrict-monitoring-ports-tailscale.service \
    --no-pager

for ipt in iptables ip6tables; do
    sudo "$ipt" -t raw -S PREROUTING
    sudo "$ipt" -t raw -S HKDN-MONITOR-RAW
    sudo "$ipt" -S HKDN-MONITOR
done
~~~

Kiểm thử lại toàn bộ mục 8.

### 9.5. Tiêu chí đánh giá

Kiểm tra cấu hình tự phục hồi trên VM3 sau triển khai:

~~~bash
systemctl show restrict-monitoring-ports-tailscale.service \
    -p Type \
    -p Restart \
    -p RestartUSec \
    -p NRestarts \
    -p ActiveState \
    -p Result

sudo journalctl \
    -u restrict-monitoring-ports-tailscale.service \
    --no-pager -n 50
~~~

Xác nhận Restart=on-failure và thời gian chờ 30 giây.

Kiểm thử tình huống Tailscale chưa sẵn sàng hoặc
script trả về lỗi trên môi trường kiểm thử phù hợp,
có sự thống nhất của nhóm.

Xác nhận systemd thử chạy lại service sau thất bại
và áp dụng luật thành công khi điều kiện đã sẵn sàng.

Kiểm tra nhật ký, số lần restart, ruleset IPv4/IPv6
và khả năng truy cập từ VM1 và thiết bị ngoài VM1.

Không chủ động gây lỗi Firewall trên hệ thống
đang vận hành khi chưa có phương án kiểm thử được duyệt.

| Ca kiểm thử | Kết quả yêu cầu |
|---|---|
| Chạy lại script | Không phát sinh jump trùng lặp |
| Restart tailscaled | Ba cổng vẫn bị chặn đối với nguồn khác VM1 |
| Ngắt và kết nối lại mạng | Luật bảo vệ vẫn có hiệu lực |
| Reboot VM3 | Service tự khởi động và áp dụng luật |
| Service thực thi thất bại | systemd thử chạy lại sau 30 giây và phục hồi khi điều kiện sẵn sàng |
| Kiểm tra VM1 | Các dịch vụ hỗ trợ vẫn truy cập được |
| Prometheus | 11/11 target UP sau khi hệ thống ổn định |

Nên thực hiện các phép thử truy cập lặp lại trong
giai đoạn chuyển trạng thái nếu điều kiện cho phép,
để phát hiện khoảng thời gian cổng mở ngoài ý muốn.

Các lần thử rời rạc không chứng minh tuyệt đối rằng
không tồn tại khoảng hở bảo vệ khi khởi động.

Chưa kết luận PASS nếu chưa có minh chứng thực tế.

## 10. Quy trình rollback

Thực hiện rollback nếu xảy ra một trong các trường hợp:

- Áp dụng một phần hoặc toàn bộ ruleset thất bại.
- VM1 không truy cập được các dịch vụ VM3.
- SSH hoặc dịch vụ cơ sở dữ liệu bị ảnh hưởng.
- Prometheus không phục hồi về trạng thái mong đợi.
- Firewall không duy trì sau restart, thay đổi mạng hoặc reboot.

Thông báo nhóm và sử dụng console VirtualBox của VM3.

### 10.1. Xác định bản sao lưu

~~~bash
read -r -p "Backup directory: " BACKUP

sudo ls -lah "$BACKUP"

sudo test -s "$BACKUP/iptables.rules"
sudo test -s "$BACKUP/ip6tables.rules"
sudo test -s "$BACKUP/restrict-mysql-tailscale.sh"
sudo test -s "$BACKUP/restrict-mysql-tailscale.service"
~~~

Chỉ sử dụng bản sao lưu đã xác nhận đúng với
phiên triển khai cần khôi phục.

### 10.2. Dừng service mới

~~~bash
sudo systemctl disable --now \
    restrict-monitoring-ports-tailscale.service
~~~

Việc dừng service oneshot không tự động xóa luật Firewall.

### 10.3. Khôi phục service cũ

~~~bash
sudo install -o root -g root -m 0750 \
    "$BACKUP/restrict-mysql-tailscale.sh" \
    /usr/local/sbin/restrict-mysql-tailscale.sh

sudo install -o root -g root -m 0644 \
    "$BACKUP/restrict-mysql-tailscale.service" \
    /etc/systemd/system/restrict-mysql-tailscale.service

sudo systemctl daemon-reload

sudo systemctl enable restrict-mysql-tailscale.service
sudo systemctl restart restrict-mysql-tailscale.service

sudo systemctl status \
    restrict-mysql-tailscale.service --no-pager
~~~

Trình tự này giả định service cũ active và enabled
trước phiên triển khai, như điều kiện tại mục 6.

Chỉ gỡ luật mới sau khi xác nhận service cũ đã khởi động.
Việc khởi động service cũ không đồng nghĩa AC24 đã đạt.

### 10.4. Gỡ luật do script mới tạo

Thực hiện trên VM3:

~~~bash
(
    set -e

    for ipt in iptables ip6tables; do
        while sudo "$ipt" -w 5 -t raw \
            -C PREROUTING -j HKDN-MONITOR-RAW 2>/dev/null
        do
            sudo "$ipt" -w 5 -t raw \
                -D PREROUTING -j HKDN-MONITOR-RAW
        done

        if sudo "$ipt" -w 5 -t raw \
            -S HKDN-MONITOR-RAW >/dev/null 2>&1
        then
            sudo "$ipt" -w 5 -t raw -F HKDN-MONITOR-RAW
            sudo "$ipt" -w 5 -t raw -X HKDN-MONITOR-RAW
        fi

        for parent in INPUT ts-input; do
            while sudo "$ipt" -w 5 \
                -C "$parent" -j HKDN-MONITOR 2>/dev/null
            do
                sudo "$ipt" -w 5 \
                    -D "$parent" -j HKDN-MONITOR
            done
        done

        if sudo "$ipt" -w 5 \
            -S HKDN-MONITOR >/dev/null 2>&1
        then
            sudo "$ipt" -w 5 -F HKDN-MONITOR
            sudo "$ipt" -w 5 -X HKDN-MONITOR
        fi
    done
)
~~~

Việc kiểm tra thêm jump cũ tại ts-input nhằm xử lý
trường hợp còn luật từ phiên bản trước của script.

Không flush toàn bộ bảng raw, filter hoặc chain ts-input.

### 10.5. Kiểm tra sau khi gỡ luật

~~~bash
for ipt in iptables ip6tables; do
    echo "=== $ipt raw ==="
    sudo "$ipt" -t raw -S

    echo "=== $ipt filter ==="
    sudo "$ipt" -S
done

sudo ufw status verbose

systemctl is-active mysql
systemctl is-active node_exporter
systemctl is-active mysqld_exporter
systemctl is-active tailscaled
~~~

Xác nhận không còn jump và chain HKDN-MONITOR-RAW,
HKDN-MONITOR do phiên triển khai mới tạo.

### 10.6. Phục hồi toàn bộ ruleset khi cần thiết

Chỉ sử dụng phương án này khi rollback có chọn lọc
không đủ và đã xác nhận backup còn phù hợp.

Phục hồi toàn bộ ruleset có thể ghi đè thay đổi
của Tailscale, UFW và các thành viên khác.

Thực hiện từ console VM3, có phối hợp với nhóm.

Kiểm tra backup trước:

~~~bash
sudo bash -c 'iptables-restore --test < "$1/iptables.rules"' \
    _ "$BACKUP"

sudo bash -c 'ip6tables-restore --test < "$1/ip6tables.rules"' \
    _ "$BACKUP"
~~~

Chỉ khi cả hai lần kiểm tra thành công mới được phục hồi:

~~~bash
sudo bash -c 'iptables-restore --wait 5 < "$1/iptables.rules"' \
    _ "$BACKUP"

sudo bash -c 'ip6tables-restore --wait 5 < "$1/ip6tables.rules"' \
    _ "$BACKUP"
~~~

Rà soát lại toàn bộ luật sau khi phục hồi,
bao gồm thứ tự luật Tailscale và cấu hình UFW.

Quy trình triển khai tại mục 7 không thay đổi UFW.
Nếu có thay đổi UFW được phê duyệt riêng, phải
khôi phục đúng các thay đổi đó theo biên bản triển khai.

### 10.7. Xác nhận trạng thái khôi phục

- SSH VM3 hoạt động bình thường.
- MySQL và hai Exporter hoạt động.
- VM1 truy cập được các dịch vụ cần thiết.
- Prometheus trở về 11/11 target UP.
- Service mới inactive và disabled.
- Service cũ được khôi phục đúng trạng thái đã sao lưu.

Rollback đưa hệ thống về chính sách trước khi sửa,
bao gồm các hạn chế bảo mật đã ghi nhận.

Không kết luận đạt AC24 sau rollback.
Thông báo nhóm và lập kế hoạch khắc phục tiếp theo.

## 11. Trạng thái

Mã nguồn đang ở giai đoạn chuẩn bị và review.

Kết quả kiểm thử thực tế, triển khai và reboot sẽ được ghi nhận
trong báo cáo SCRUM-120 sau khi hoàn thành.

## 12. Tài liệu tham chiếu

- [NFR-10](../../docs/requirements/requirements-fr-nfr.md)
- [Acceptance Criteria – AC24](../../docs/requirements/acceptance_criteria.md)
- [Baseline](../../docs/requirements/baseline.md)
- [Architecture and Alert Flow](../../docs/design/architecture-and-alert-flow.md)
- [Test Cases – TC40](../../docs/contributions/test-cases.md)
