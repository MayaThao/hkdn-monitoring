BÁO CÁO CÔNG VIỆC TUẦN 5
TRIỂN KHAI VÀ CẤU HÌNH VM3 – DATABASE SERVER
•	Dự án: N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu
•	Nhóm: Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm.
•	Thành viên thực hiện: Chung Tiểu Phi
•	Thời gian thực hiện: Tuần 5 (29/11/2026 – 05/12/2026)
1. Mục tiêu thực hiện
Trong tuần 5, nhiệm vụ được giao là triển khai máy chủ VM3 (Database Server), cài đặt và cấu hình MySQL Server, đồng thời tích hợp các công cụ giám sát nhằm thu thập dữ liệu hoạt động của máy chủ và cơ sở dữ liệu.
Các mục tiêu cụ thể:
•	Xây dựng máy ảo VM3 sử dụng hệ điều hành Ubuntu Server.
•	Cài đặt và cấu hình MySQL Server.
•	Cài đặt Node Exporter để thu thập thông tin tài nguyên hệ thống.
•	Cài đặt MySQL Exporter để thu thập các chỉ số hoạt động của MySQL.
•	Kiểm tra kết nối giữa VM1, VM2 và VM3 thông qua Tailscale.
•	Kiểm tra khả năng truy cập dữ liệu metrics từ các máy chủ.
2. Thông tin cấu hình máy chủ VM3
Máy chủ VM3 được triển khai trên VirtualBox với các thông tin cơ bản như sau:
Thông tin	Giá trị
Tên máy ảo	VM3-Database
Hệ điều hành	Ubuntu Server 26.04.1 LTS
Hostname	vm3-database
Tài khoản đăng nhập	vboxuser
Địa chỉ Tailscale	100.75.248.109
MySQL Server	Port 3306
Node Exporter	Port 9100
MySQL Exporter	Port 9104
Hình [01_vm3_server_information.png]. Thông tin máy chủ VM3

3. Cài đặt và cấu hình MySQL Server
3.1. Cài đặt MySQL Server
Tiến hành cập nhật danh sách gói phần mềm và cài đặt MySQL Server trên VM3 bằng các lệnh:
sudo apt update
sudo apt install mysql-server -y
Sau khi quá trình cài đặt hoàn tất, MySQL Server được kiểm tra thông qua systemd để xác nhận trạng thái hoạt động.
Lệnh kiểm tra:
sudo systemctl status mysql
Kết quả cho thấy dịch vụ MySQL Server hoạt động với trạng thái active (running).
Hình [02_mysql_server_status.png]. Trạng thái hoạt động của MySQL Server

4. Cài đặt và cấu hình Node Exporter trên VM3
4.1. Mục đích
Node Exporter là công cụ hỗ trợ thu thập các thông số tài nguyên của máy chủ Linux, bao gồm:
•	Mức sử dụng CPU.
•	Dung lượng RAM.
•	Tình trạng sử dụng ổ đĩa.
•	Thông tin hoạt động của mạng.
•	Các thông số hệ thống khác.
Dữ liệu được Node Exporter cung cấp thông qua cổng 9100 để hệ thống giám sát có thể truy cập và thu thập.
4.2. Kiểm tra dịch vụ
Sau khi cài đặt và cấu hình, tiến hành kiểm tra trạng thái Node Exporter bằng lệnh:
sudo systemctl status node_exporter
Kết quả cho thấy dịch vụ Node Exporter đang hoạt động bình thường.
Hình [03_vm3_node_exporter_status.png]. Trạng thái Node Exporter trên VM3

5. Cài đặt và cấu hình MySQL Exporter
5.1. Mục đích
MySQL Exporter được sử dụng để thu thập các chỉ số hoạt động bên trong MySQL Server, giúp hệ thống giám sát theo dõi tình trạng hoạt động của cơ sở dữ liệu.
MySQL Exporter cung cấp dữ liệu metrics thông qua cổng 9104.
5.2. Cấu hình MySQL Exporter
Quá trình triển khai bao gồm các công việc:
•	Tải và cài đặt MySQL Exporter phiên bản 0.21.0.
•	Tạo tài khoản MySQL riêng phục vụ hoạt động giám sát.
•	Cấp các quyền cần thiết cho tài khoản Exporter để truy vấn thông tin MySQL.
•	Tạo file cấu hình chứa thông tin kết nối đến MySQL Server.
•	Thiết lập systemd service để quản lý và duy trì hoạt động của MySQL Exporter.
5.3. Kiểm tra trạng thái dịch vụ
Sử dụng lệnh:
sudo systemctl status mysqld_exporter
Kết quả cho thấy dịch vụ MySQL Exporter đã được khởi chạy và đang hoạt động.
Hình [04_vm3_mysql_exporter_status.png]. Trạng thái MySQL Exporter trên VM3
 
5.4. Kiểm tra dữ liệu metrics
Để xác nhận MySQL Exporter có thể kết nối đến MySQL Server, sử dụng lệnh:
curl -s http://localhost:9104/metrics | grep mysql_up
Kết quả trả về:
mysql_up 1
Giá trị 1 cho biết MySQL Exporter kết nối thành công đến MySQL Server và có thể thu thập dữ liệu giám sát.
Hình [05_vm3_mysql_exporter_metrics.png]. Kết quả kiểm tra metrics của MySQL Exporter

6. Kiểm tra và cấu hình Node Exporter trên VM1
Bên cạnh việc triển khai các Exporter trên VM3, Node Exporter trên VM1 (Monitoring Server) cũng được kiểm tra nhằm đảm bảo máy chủ giám sát có thể cung cấp dữ liệu tài nguyên hệ thống.
6.1. Kiểm tra trạng thái Node Exporter
Sử dụng lệnh:
sudo systemctl status prometheus-node-exporter
Kết quả cho thấy dịch vụ Node Exporter trên VM1 đang hoạt động bình thường.
Hình [06_vm1_node_exporter_status.png]. Trạng thái Node Exporter trên VM1
 
6.2. Kiểm tra dữ liệu metrics
Sử dụng lệnh:
curl -s http://localhost:9100/metrics | head -n 20
Kết quả trả về các thông số metrics của máy chủ VM1, xác nhận Node Exporter đang cung cấp dữ liệu giám sát.
Hình [07_vm1_node_exporter_metrics.png]. Kết quả kiểm tra metrics của Node Exporter trên VM1
 
7. Kiểm tra khả năng kết nối từ VM1 đến VM2
Để kiểm tra khả năng kết nối giữa các máy chủ, sử dụng mạng riêng Tailscale.
VM1 thực hiện truy cập trực tiếp đến Node Exporter trên VM2 thông qua địa chỉ Tailscale và cổng 9100.
Lệnh kiểm tra:
curl --max-time 5 -s http://100.96.202.53:9100/metrics | head -n 20
Kết quả cho thấy VM1 có thể truy cập và nhận dữ liệu metrics từ Node Exporter trên VM2. Điều này xác nhận khả năng kết nối giữa hai máy chủ thông qua mạng Tailscale.
Hình [08_vm1_access_vm2_node_exporter.png]. Kiểm tra truy cập Node Exporter trên VM2 từ VM1
 
8. Kết quả đạt được
Sau quá trình triển khai và kiểm tra, các công việc đã đạt được những kết quả sau:
•	Hoàn thành triển khai máy chủ VM3 sử dụng Ubuntu Server.
•	Cài đặt và khởi chạy thành công MySQL Server.
•	Cài đặt và kiểm tra hoạt động của Node Exporter trên VM3.
•	Cài đặt và cấu hình thành công MySQL Exporter.
•	Kiểm tra thành công dữ liệu metrics của MySQL Exporter với giá trị mysql_up = 1.
•	Kiểm tra trạng thái hoạt động và dữ liệu metrics của Node Exporter trên VM1.
•	Xác nhận VM1 có thể truy cập dữ liệu metrics từ Node Exporter trên VM2 thông qua Tailscale.
9. Kết luận
Trong tuần 5, công việc triển khai VM3 Database Server đã hoàn thành các nội dung chính theo nhiệm vụ được giao. MySQL Server được cài đặt và hoạt động bình thường; Node Exporter và MySQL Exporter đã được triển khai để cung cấp dữ liệu giám sát.
Bên cạnh đó, việc kiểm tra Node Exporter trên VM1 và khả năng truy cập Node Exporter trên VM2 giúp xác nhận khả năng kết nối giữa các máy chủ trong hệ thống.
Các kết quả đạt được là cơ sở để tiếp tục hoàn thiện hệ thống giám sát tập trung bằng Prometheus và Grafana trong những giai đoạn tiếp theo.

