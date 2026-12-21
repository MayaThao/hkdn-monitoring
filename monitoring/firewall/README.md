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

Script sử dụng chain riêng HKDN-MONITOR và đặt jump tại INPUT
và ts-input nhằm xử lý lưu lượng trước luật ACCEPT chung.

Script không xóa toàn bộ bảng Firewall.

Hai chế độ thực hiện:

- `--check`: kiểm tra môi trường và ruleset, không áp dụng luật.
- `--apply`: kiểm tra và áp dụng luật Firewall.

Mặc định sử dụng chế độ `--check`.

## 5. Điều kiện trước khi triển khai

- PR đã được review và chấp thuận.
- Triển khai trong khung 15:15 – 23:50 theo quy định của trưởng nhóm.
- Thông báo các thành viên liên quan, không trùng phiên đo Nhóm 4.
- VM1, VM2 và VM3 đang hoạt động ổn định.
- Prometheus có đầy đủ 11/11 target UP trước triển khai.
- Có quyền truy cập console VirtualBox để phục hồi nếu SSH gặp sự cố.
- Xác nhận với Du về vị trí thực thi script kiểm thử AS-08.

## 6. Sao lưu trước triển khai

Tạo bản sao lưu mới ngay trước khi áp dụng thay đổi, bao gồm:

- Toàn bộ luật iptables và ip6tables hiện tại.
- Thư mục cấu hình UFW.
- Script restrict-mysql-tailscale.sh hiện hành.
- Service restrict-mysql-tailscale.service hiện hành.
- Trạng thái enable/disable của các service liên quan.

Kiểm tra bản sao lưu tồn tại và có thể đọc được.

Không sử dụng bản sao lưu cũ làm phương án phục hồi duy nhất
nếu cấu hình Firewall đã thay đổi kể từ thời điểm sao lưu.

## 7. Quy trình triển khai

Chỉ thực hiện trên VM3 sau khi PR được chấp thuận.

1. Lấy đúng phiên bản mã nguồn đã được duyệt.
2. Kiểm tra cú pháp Bash.
3. Cài script vào `/usr/local/sbin/` với quyền root và quyền thực thi.
4. Cài service vào `/etc/systemd/system/`.
5. Kiểm tra cấu hình systemd bằng `systemd-analyze verify`.
6. Chạy script với tham số `--check`.
7. Chỉ áp dụng tiếp khi toàn bộ kiểm tra thành công.
8. Reload systemd và khởi động service mới.
9. Xác nhận luật IPv4 và IPv6 đã được áp dụng.
10. Kiểm tra kết nối từ VM1 và máy Windows.
11. Enable service mới để tự áp dụng khi khởi động.
12. Disable và dừng service restrict-mysql-tailscale cũ.
13. Dọn các luật MySQL cũ sau khi xác nhận luật mới hoạt động.
14. Kiểm thử lại toàn bộ kết nối liên quan.

Giữ lại bản sao script và service cũ phục vụ rollback.

Không gỡ rule UFW liên quan đến IP của Du trước khi
thống nhất phương án kiểm thử AS-08 với thành viên liên quan.

## 8. Kiểm thử sau triển khai

| Hạng mục | Kết quả mong đợi |
|---|---|
| Windows tới VM3 IPv4: 3306, 9100, 9104 | Không kết nối được |
| Windows tới VM3 IPv6: 3306, 9100, 9104 | Không kết nối được |
| VM1 tới VM3 IPv4: 3306, 9100, 9104 | Kết nối thành công |
| VM1 tới VM3 IPv6: 9100, 9104 | Kết nối thành công |
| MySQL IPv6: 3306 | Đối chiếu listener và bộ đếm luật Firewall |
| SSH VM3 | Hoạt động bình thường |
| Prometheus Targets | 11/11 UP |
| Blackbox Probe | 4/4 PASS |
| mysql_up | 1 |
| Service Firewall mới | active và enabled |
| Service Firewall cũ | inactive và disabled |

MySQL hiện chỉ lắng nghe trên IPv4. Không kết luận Firewall
IPv6 đã chặn cổng 3306 chỉ dựa trên kết quả Connection refused.

Cần đối chiếu luật và bộ đếm DROP để xác nhận.

Phối hợp với Sương để thực hiện kiểm tra từ VM2 theo TC40.

## 9. Kiểm thử tính duy trì

- Chạy lại script và kiểm tra không phát sinh jump trùng lặp.
- Reboot VM3 trong khung giờ đã thống nhất.
- Xác nhận service mới tự khởi động.
- Kiểm tra lại luật IPv4 và IPv6.
- Kiểm tra lại kết nối từ Windows và VM1.
- Xác nhận Prometheus Targets trở về 11/11 UP.

Không kết luận đạt tính duy trì nếu chưa kiểm thử thực tế.

## 10. Quy trình rollback

Thực hiện rollback nếu xảy ra một trong các trường hợp:

- Áp dụng luật IPv4 hoặc IPv6 thất bại.
- VM1 không truy cập được dịch vụ VM3.
- Prometheus mất target sau khi triển khai.
- SSH hoặc dịch vụ cơ sở dữ liệu bị ảnh hưởng.
- Luật Firewall không được duy trì sau reboot.

Trình tự khôi phục:

1. Thông báo nhóm và sử dụng console VM3 nếu cần.
2. Dừng và disable service Firewall mới.
3. Khôi phục script và service cũ từ bản sao lưu nếu cần.
4. Reload systemd, khởi động lại service Firewall cũ.
5. Xóa các jump do script mới tạo tại INPUT và ts-input
   trên cả IPv4 và IPv6.
6. Xóa chain HKDN-MONITOR sau khi đã gỡ toàn bộ jump tham chiếu.
7. Khôi phục rule UFW đã thay đổi trong phiên triển khai nếu có.
8. Chỉ phục hồi toàn bộ bảng Firewall từ backup khi việc khôi phục
   có chọn lọc không đủ và đã xác nhận cấu hình backup phù hợp.
9. Kiểm tra SSH, MySQL, Node Exporter và MySQL Exporter.
10. Xác nhận Prometheus Targets 11/11 UP.

Lưu ý: dừng service oneshot không tự động xóa các luật đã áp dụng.

Rollback sẽ đưa hệ thống về hiện trạng trước khi sửa, bao gồm
những hạn chế bảo mật đã ghi nhận trong SCRUM-120. Cần thông báo
nhóm nếu phải rollback và lập kế hoạch khắc phục tiếp theo.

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
