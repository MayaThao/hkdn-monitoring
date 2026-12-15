TUẦN 6 – XÂY DỰNG CƠ CHẾ QUẢN LÝ TARGET ĐỘNG BẰNG PROMETHEUS FILE SERVICE DISCOVERY
Dự án: Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

Chương trình: Học kỳ doanh nghiệp UTH – VNPT NET

Nhóm thực hiện: Nhóm 2

Thành viên thực hiện: Mai Trần Thu Sương

Máy ảo phụ trách: VM2 – Web Server

Thời gian thực hiện: 06/12/2026 – 12/12/2026

Ngày cập nhật sau review PR #58: 15/12/2026
I. MỤC TIÊU
Trong tuần 6, tập trung nghiên cứu và triển khai cơ chế quản lý target động thông qua File Service Discovery (File SD) của Prometheus, nhằm hỗ trợ quản lý danh sách các đối tượng giám sát một cách linh hoạt, hạn chế việc chỉnh sửa cấu hình Prometheus thủ công khi có tài nguyên mới được cấp phát hoặc tài nguyên cũ bị thu hồi.

Các mục tiêu cụ thể:
1. Nghiên cứu và chuẩn hóa các nhãn host, site, rack, environment, role phục vụ phân loại các đối tượng giám sát.
2. Phối hợp thống nhất thông tin nhãn cho VM1, VM2 và VM3 theo quy ước chung của nhóm.
3. Nghiên cứu cơ chế File Service Discovery phục vụ quản lý target động.
4. Xây dựng script hỗ trợ thêm target mới.
5. Xây dựng script hỗ trợ xóa target không còn cần giám sát.
6. Xây dựng script kiểm tra và khôi phục cấu hình target.
7. Kiểm thử dữ liệu đầu vào, phát hiện target trùng lặp và kiểm tra cơ chế sao lưu.
8. Phối hợp tích hợp và kiểm tra trên hệ thống Prometheus VM1.
II. NỘI DUNG CÔNG VIỆC THỰC HIỆN
1. Nghiên cứu và chuẩn hóa nhãn cho các target
1.1. Quy ước nhãn giám sát
Theo quy ước chung của nhóm, ba VM cố định được khai báo bằng static_configs. File Service Discovery chỉ sử dụng để quản lý các target động thuộc môi trường Cloud Simulation.
Nhãn	Ý nghĩa
host	Tên nhận diện máy chủ
site	Khu vực triển khai
rack	Vị trí rack
environment	Môi trường triển khai
role	Vai trò máy chủ
Không sử dụng nhãn env trong cấu hình mới và không ghi đè nhãn instance. Prometheus tự xác định giá trị instance theo địa chỉ và cổng của target.
1.2. Thông tin VM2 – Web Server
Thông tin VM2 theo quy ước cấu hình sau chỉnh sửa:
Thuộc tính	Giá trị
Target	100.96.202.53:9100
Instance mặc định	100.96.202.53:9100
Host	vm-web
Site	site-01
Rack	rack-02
Environment	Server
Role	webserver
VM2 là máy chủ cố định nên được khai báo trong static_configs, không đưa vào danh sách target động của File SD.

Các thông tin trên phản ánh quy ước cấu hình mới; chưa xác minh lại trên VM1 sau khi PR #56 được tích hợp.
2. Xây dựng cơ chế File Service Discovery
2.1. Tìm hiểu cơ chế File SD
Prometheus File Service Discovery cho phép đọc danh sách target từ file cấu hình YAML hoặc JSON bên ngoài cấu hình scrape chính.

Các lợi ích:
- Tách danh sách target động khỏi cấu hình scrape chính.
- Hỗ trợ bổ sung và loại bỏ target linh hoạt.
- Hạn chế chỉnh sửa cấu hình Prometheus thủ công.
- Hỗ trợ mô phỏng quá trình cấp phát và thu hồi tài nguyên Cloud.
- Thuận tiện cho việc tự động hóa quản lý target.
2.2. Chuẩn hóa nguồn quản lý target
Theo phản hồi review của nhóm trưởng tại PR #58, loại bỏ hai file cấu hình riêng:
- infra/target-management/vm2/file_sd/targets.yml
- infra/target-management/vm2/file_sd/targets.yml.baseline
Ba script quản lý target được chỉnh sửa để sử dụng chung file:

monitoring/prometheus/file_sd/targets.yml

File này thuộc PR #56, giúp repository chỉ duy trì một nguồn quản lý target động.

Không chỉnh sửa nội dung file target chung thuộc phạm vi phụ trách của thành viên VM1.
2.3. Cấu trúc repository sau chỉnh sửa
Cấu trúc repository sau khi PR #56 được merge và nhánh PR #58 được rebase lên main:
monitoring/
└── prometheus/
    └── file_sd/
        └── targets.yml

infra/
└── target-management/
    └── vm2/
        ├── logs/
        │   └── .gitkeep
        └── scripts/
            ├── add-target.sh
            ├── remove-target.sh
            └── rebuild.sh
Trong đó:
- targets.yml: Nguồn quản lý target động chung của nhóm.
- scripts/: Chứa ba script hỗ trợ quản lý target.
- logs/: Lưu nhật ký thực thi các script.
2.4. Cấu trúc target động
Target Cloud Simulation được kiểm thử trên bản sao cấu trúc repository tại VM2 ngày 15/12/2026:
- targets:
    - 192.0.2.99:9100
  labels:
    host: cloud-web-01
    site: site-01
    rack: rack-02
    environment: Cloud Simulation
    role: webserver
Đây là dữ liệu kiểm thử cô lập, không phải target Cloud thực tế đang hoạt động trên VM1.

Danh sách rỗng [] là hợp lệ khi chưa có target động.
2.5. Cơ chế sao lưu và khôi phục
Không duy trì file baseline riêng trong repository.

Các script sử dụng cơ chế sao lưu có timestamp trước khi cập nhật cấu hình, hỗ trợ đối chiếu và khôi phục dữ liệu khi cần thiết.

Phiên bản chỉnh sửa của rebuild.sh nhận đường dẫn file backup thông qua tham số. Phương án này cần được thống nhất với nhóm trưởng trước khi sử dụng trên file target chung.
3. Xây dựng script thêm target
3.1. Mục đích
Script add-target.sh hỗ trợ tự động bổ sung target động vào danh sách giám sát mà không cần chỉnh sửa trực tiếp file YAML.
3.2. Thông tin đầu vào
Script nhận 7 tham số:
STT	Tham số	Ý nghĩa
1	IP	Địa chỉ IP target
2	PORT	Cổng dịch vụ
3	HOST	Tên máy chủ
4	SITE	Khu vực triển khai
5	RACK	Vị trí rack
6	ENVIRONMENT	Môi trường Cloud Simulation
7	ROLE	Vai trò máy chủ
Cú pháp sử dụng từ thư mục gốc repository:
bash infra/target-management/vm2/scripts/add-target.sh \
    IP PORT HOST SITE RACK "Cloud Simulation" ROLE
3.3. Xác định đường dẫn file target chung
BASE_DIR="$(dirname "$(dirname "$(realpath "$0")")")"
REPO_ROOT="$(cd "$BASE_DIR/../../.." && pwd)"
FILE="$REPO_ROOT/monitoring/prometheus/file_sd/targets.yml"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/add-target.log"
Việc xác định đường dẫn từ thư mục gốc repository giúp script sử dụng đúng nguồn target chung thay cho file cấu hình riêng của VM2.
3.4. Chức năng xử lý
- Kiểm tra số lượng tham số đầu vào.
- Kiểm tra sự tồn tại của file target chung.
- Kiểm tra địa chỉ IP bằng thư viện ipaddress.
- Kiểm tra cổng dịch vụ trong phạm vi từ 1 đến 65535.
- Kiểm tra các nhãn bắt buộc.
- Yêu cầu target mới thuộc môi trường Cloud Simulation.
- Kiểm tra cấu trúc dữ liệu YAML bằng yaml.safe_load().
- Phát hiện và từ chối target trùng lặp.
- Sao lưu cấu hình trước khi cập nhật.
- Sử dụng file tạm và os.replace() để cập nhật cấu hình.
- Ghi nhận kết quả thực hiện vào add-target.log.
3.5. Kết quả kiểm thử
Phiên bản ban đầu đã được kiểm tra cú pháp, kiểm thử thêm target và kiểm tra các trường hợp dữ liệu không hợp lệ.

Ngày 15/12/2026, phiên bản sử dụng đường dẫn target chung được kiểm thử lại trên VM2: thêm thành công 192.0.2.99:9100 từ danh sách rỗng [], ghi đủ năm nhãn, không ghi đè instance, tạo backup và ghi log. Kết quả: PASS (ảnh 23).
4. Xây dựng script xóa target
4.1. Mục đích
Script remove-target.sh hỗ trợ loại bỏ target không còn cần giám sát dựa trên địa chỉ IP và cổng dịch vụ.
4.2. Thông tin đầu vào
Tham số	Ý nghĩa
IP	Địa chỉ IP target cần xóa
PORT	Cổng dịch vụ của target
Cú pháp sử dụng:
bash infra/target-management/vm2/scripts/remove-target.sh IP PORT
4.3. Chức năng xử lý
- Sử dụng file target chung tại monitoring/prometheus/file_sd/targets.yml.
- Kiểm tra số lượng tham số.
- Kiểm tra tính hợp lệ của IP và port.
- Kiểm tra cấu trúc YAML.
- Xác định chính xác target cần xóa.
- Giữ lại các target không thuộc phạm vi xóa.
- Thông báo lỗi nếu target không tồn tại.
- Sao lưu cấu hình trước khi thay đổi.
- Sử dụng file tạm và os.replace() để cập nhật cấu hình.
- Ghi nhận kết quả vào remove-target.log.
Quy ước tên file backup:
targets.yml.bak.YYYYMMDD_HHMMSS_microseconds
4.4. Kết quả kiểm thử
Phiên bản ban đầu đã được kiểm tra cú pháp và thực hiện thao tác xóa target thành công.

Ngày 15/12/2026, phiên bản mới xóa thành công target 192.0.2.99:9100, đưa file YAML về [], tạo backup và ghi log. Kết quả: PASS (ảnh 24).
5. Xây dựng script kiểm tra và khôi phục cấu hình
5.1. Mục đích
Script rebuild.sh hỗ trợ kiểm tra dữ liệu và khôi phục cấu hình target từ bản sao lưu hợp lệ.

Sau khi loại bỏ file targets.yml.baseline riêng, phiên bản chỉnh sửa của script nhận đường dẫn backup thông qua tham số.

Cú pháp sử dụng:
bash infra/target-management/vm2/scripts/rebuild.sh /path/to/backup.yml
5.2. Quy trình xử lý
1. Kiểm tra tham số và sự tồn tại của file backup.
2. Kiểm tra sự tồn tại của file target chung.
3. Kiểm tra cấu trúc YAML và các nhãn bắt buộc.
4. Kiểm tra tính hợp lệ của IP và port.
5. Phát hiện target trùng lặp.
6. Sao lưu cấu hình hiện tại trước khi khôi phục.
7. Ghi dữ liệu vào file tạm và kiểm tra lại.
8. Sử dụng os.replace() để cập nhật cấu hình.
9. Ghi nhận kết quả vào rebuild.log.
Quy ước tên file sao lưu trước khi rebuild:
targets.yml.pre-rebuild.TIMESTAMP
5.3. Kết quả kiểm thử
Phiên bản ban đầu đã được kiểm tra cú pháp và kiểm thử chức năng khôi phục từ baseline.

Phiên bản chỉnh sửa nhận backup qua tham số đã PASS kiểm tra cú pháp Bash ngày 15/12/2026, nhưng chưa chạy lại chức năng khôi phục. Do thao tác rebuild có thể thay thế toàn bộ danh sách target chung, cần thống nhất phương án với nhóm trưởng trước khi sử dụng trên hệ thống chung.
6. Kiểm thử cơ chế quản lý target động
Các kết quả trong mục này là kết quả kiểm thử phiên bản ban đầu trong tuần 6, trước khi chỉnh sửa theo phản hồi review của PR #58.
6.1. Môi trường kiểm thử
Sử dụng thư mục test-safe trên VM2 để kiểm thử các script mà không ảnh hưởng đến cấu hình chính.

Cấu trúc môi trường kiểm thử ban đầu:
/home/suong/target-management/
├── file_sd/
├── logs/
├── scripts/
└── test-safe/
    ├── file_sd/
    ├── logs/
    └── scripts/
Kiểm tra các thành phần trong môi trường thử nghiệm:
cd ~/target-management/test-safe
find . -maxdepth 3 -type f -print | sort
6.2. Kiểm tra cú pháp script
Thực hiện kiểm tra cú pháp ba script bằng các lệnh:
bash -n scripts/add-target.sh
bash -n scripts/remove-target.sh
bash -n scripts/rebuild.sh
Kết quả kiểm thử phiên bản ban đầu: không phát hiện lỗi cú pháp.
6.3. Kiểm thử dữ liệu không hợp lệ
Các trường hợp kiểm thử:
- Địa chỉ IP không hợp lệ.
- Cổng dịch vụ nằm ngoài phạm vi cho phép.
- Target đã tồn tại trong danh sách.
Kết quả ghi nhận script phát hiện dữ liệu không hợp lệ, thông báo lỗi và không thực hiện cập nhật cấu hình.
6.4. Kiểm thử chức năng thêm target
Sử dụng add-target.sh để bổ sung target thử nghiệm vào danh sách quản lý.

Kiểm tra nội dung file YAML và log sau khi thực hiện.

Kết quả phiên bản ban đầu: target được bổ sung thành công.
6.5. Kiểm thử chức năng xóa target
Sử dụng remove-target.sh để loại bỏ target thử nghiệm theo địa chỉ IP và cổng dịch vụ.

Kết quả phiên bản ban đầu:
- Target thử nghiệm được loại bỏ khỏi danh sách.
- Các target còn lại được giữ nguyên.
- Có file backup và log phục vụ đối chiếu.
6.6. Kiểm thử chức năng rebuild
Trong phiên bản ban đầu, sử dụng rebuild.sh để kiểm tra và khôi phục cấu hình từ file targets.yml.baseline.

Kết quả kiểm thử ghi nhận thao tác rebuild thành công và có bản sao lưu cấu hình trước khi thay đổi.

File baseline này thuộc phiên bản kiểm thử cũ và đã được loại bỏ khỏi cấu trúc repository sau chỉnh sửa.
6.7. Kiểm tra tính nhất quán và log
Đối chiếu file cấu hình với baseline trong môi trường test-safe.

Kết quả tại thời điểm kiểm tra không phát hiện khác biệt giữa hai file.

Các file log được kiểm tra:
- add-target.log
- remove-target.log
- rebuild.log
Các kết quả trên là minh chứng kiểm thử phiên bản ban đầu, chưa phải kết quả kiểm thử của phiên bản sử dụng file target chung.
7. Phối hợp tích hợp và kiểm tra trên Prometheus VM1
Các kết quả trong mục này phản ánh cấu hình và trạng thái tại thời điểm kiểm tra ban đầu trong tuần 6, trước khi tích hợp PR #56.
7.1. Kiểm tra cơ chế File Service Discovery
Phối hợp với thành viên phụ trách VM1 để kiểm tra:
- Trạng thái hoạt động của Prometheus.
- Danh sách target được phát hiện.
- Thông tin các nhãn giám sát.
- Khả năng cập nhật danh sách target.
Tại thời điểm kiểm tra, Prometheus VM1 sử dụng file:
/etc/prometheus/file_sd/targets.yml
Chu kỳ làm mới được ghi nhận là 30 giây (refresh_interval: 30s).
7.2. Kiểm tra bổ sung và loại bỏ Cloud Test
Sử dụng giao diện Prometheus để quan sát danh sách target trước và sau khi loại bỏ target Cloud Test.

Ở lần kiểm tra ban đầu, danh sách hiển thị các target VM1, VM2, VM3 và Cloud Test. VM1 và VM2 ở trạng thái UP; Cloud Test và VM3 Node Exporter ở trạng thái DOWN tại thời điểm chụp ảnh.

Sau khi loại bỏ, target Cloud Test không còn xuất hiện trong danh sách Targets.

Kết quả cho thấy Prometheus có thể cập nhật danh sách target khi nội dung File SD thay đổi.
7.3. Kiểm tra lọc target theo nhãn
Các truy vấn được sử dụng trong phiên bản cấu hình ban đầu:
STT	Nội dung	Truy vấn PromQL
1	Lọc theo khu vực	"up{site=""site-01""}"
2	Lọc theo vai trò	"up{role=""webserver""}"
3	Lọc theo rack	"up{rack=""rack-02""}"
4	Lọc theo môi trường	"up{env=""lab""}"
5	Lọc theo instance	"up{instance=""vm2-webserver""}"
Kết quả tại thời điểm kiểm tra:
- Lọc theo site: 8 series.
- Lọc theo role: 3 series.
- Lọc theo rack: 7 series.
- Lọc theo env: 4 series.
- Lọc theo instance: 1 series.
Các series hiển thị trong ảnh truy vấn có giá trị 1.

Theo quy ước cấu hình mới, sử dụng nhãn environment thay cho env và sử dụng giá trị instance mặc định của Prometheus.

Ví dụ truy vấn theo quy ước mới:
up{environment="Cloud Simulation"}
up{instance="100.96.202.53:9100"}
Các truy vấn mới cần được xác minh lại sau khi PR #56 được tích hợp.
7.4. Kiểm tra thông qua Prometheus HTTP API
Thực hiện truy vấn từ VM2:
curl -s http://100.88.182.70:9090/api/v1/targets \
| python3 -m json.tool
Kết quả kiểm tra ban đầu:
- API trả về status: success.
- Instance: vm2-webserver.
- Job: node.
- Scrape URL: http://100.96.202.53:9100/metrics.
- Health: up.
- Last Error: rỗng.
Truy vấn tại thời điểm kiểm tra:
up{instance="vm2-webserver"}
Kết quả trả về một time series có giá trị 1, xác nhận Prometheus thu thập metrics từ Node Exporter trên VM2 thành công tại thời điểm kiểm tra.

Giá trị instance trên thuộc cấu hình cũ, cần xác minh lại theo quy ước mới.
7.5. Mô phỏng bổ sung target Cloud
Trong phiên bản ban đầu, thực hiện bổ sung target thử nghiệm:
- Địa chỉ: 192.0.2.99:9100.
- Instance: cloud-test-01.
- Host: cloud-web-01.
- Site: site-01.
- Rack: rack-02.
- Environment: Server.
- Role: webserver.
Kết quả ghi nhận target được bổ sung vào file quản lý trên VM2.

Đây là thao tác mô phỏng cập nhật danh sách target, không phải bằng chứng cho thấy máy chủ Cloud thực tế đã được cấp phát hoặc đang hoạt động.

Địa chỉ 192.0.2.99:9100 trong môi trường kiểm thử VM2 và 192.0.2.10:9100 trong ảnh kiểm tra VM1 là hai trường hợp riêng biệt.

Theo cấu hình mới, target động phải sử dụng environment="Cloud Simulation" và không ghi đè nhãn instance.
7.6. Kiểm tra tính hợp lệ của cấu hình Prometheus
Thực hiện trên VM1:
sudo promtool check config /etc/prometheus/prometheus.yml
Kết quả ghi nhận tại thời điểm kiểm tra ban đầu:
- File cấu hình Prometheus hợp lệ về cú pháp.
- Prometheus tìm thấy 2 file rule.
- File alert_rules.yml có 15 rules hợp lệ.
- File ram_simulation_rules.yml có 2 rules hợp lệ.
- Các kết quả kiểm tra trả về SUCCESS.
7.7. Kết quả kiểm thử sau khi tích hợp PR #56
Ngày 15/12/2026, PR #56 đã được merge vào main (commit merge 004d822). Nhánh docs/week6-vm2-target-management được rebase thành công lên origin/main tại commit 5991e66, không phát sinh conflict.

Ba script sử dụng đường dẫn monitoring/prometheus/file_sd/targets.yml. File chung trên main có nội dung [] và không bị chỉnh sửa trong repository.

Kiểm thử trên VM2 tại ~/pr58-test, sử dụng bản sao cấu trúc repository và file target chung, không tác động đến cấu hình Prometheus đang chạy trên VM1.
cd ~/pr58-test
for f in infra/target-management/vm2/scripts/*.sh; do
    bash -n "$f" && echo "PASS: $f"
done
bash infra/target-management/vm2/scripts/add-target.sh \
    192.0.2.99 9100 cloud-web-01 site-01 rack-02 "Cloud Simulation" webserver
cat monitoring/prometheus/file_sd/targets.yml
bash infra/target-management/vm2/scripts/remove-target.sh 192.0.2.99 9100
cat monitoring/prometheus/file_sd/targets.yml
Nội dung	Kết quả
Kiểm tra cú pháp ba script	PASS
Add target lúc 22:20:30	PASS – thêm đúng địa chỉ và năm nhãn
Backup trước khi add	targets.yml.bak.20261215_222030_335930
Remove target lúc 22:22:55	PASS – file trở về []
Backup trước khi remove	targets.yml.bak.20261215_222255_493444
Log add và remove	Ghi nhận thành công
Minh chứng bổ sung: ảnh 23 và 24 tại mục IV.4.

Kết quả xác nhận thao tác add/remove trên bản sao file chung. Chưa xác minh lại việc tự động phát hiện target trên Prometheus VM1 sau khi tích hợp PR #56. Thay đổi file trong repository không tự động đồng bộ tới /etc/prometheus/file_sd/targets.yml trên VM1 nếu chưa có bước triển khai tương ứng.
III. KẾT QUẢ ĐẠT ĐƯỢC
1. Về chuẩn hóa nhãn
- Nghiên cứu và chuẩn hóa thông tin nhãn giám sát.
- Phân biệt VM cố định với target động Cloud Simulation.
- Sử dụng bộ nhãn host, site, rack, environment, role.
- Không ghi đè nhãn instance trong cấu hình mới.
2. Về quản lý File Service Discovery
- Xây dựng và kiểm thử cơ chế quản lý target động trong phiên bản ban đầu.
- Chỉnh sửa các script để sử dụng chung file monitoring/prometheus/file_sd/targets.yml.
- Loại bỏ hai file target và baseline riêng của VM2 khỏi phiên bản chỉnh sửa cục bộ của PR #58.
- Không chỉnh sửa nội dung file target chung thuộc PR #56.
3. Về tự động hóa bằng Shell Script
Script	Chức năng chính
add-target.sh	Thêm target, kiểm tra dữ liệu và target trùng lặp
remove-target.sh	Xóa target và sao lưu cấu hình
rebuild.sh	Kiểm tra và khôi phục cấu hình từ backup
Ba script đã được kiểm thử trong phiên bản ban đầu và được chỉnh sửa đường dẫn theo yêu cầu review.
4. Về kết quả kiểm thử phiên bản ban đầu
STT	Nội dung kiểm thử	Kết quả
1	Kiểm tra cú pháp ba script	Thành công
2	Kiểm tra IP không hợp lệ	Có minh chứng
3	Kiểm tra port không hợp lệ	Có minh chứng
4	Kiểm tra target trùng lặp	Có minh chứng
5	Đối chiếu baseline trong test-safe	Không phát hiện khác biệt
6	Kiểm tra thêm target	Thành công
7	Kiểm tra xóa target	Thành công
8	Kiểm tra rebuild và backup	Có log và minh chứng
9	Kiểm tra lọc target theo nhãn	Có minh chứng PromQL
10	Kiểm tra Prometheus HTTP API	API trả về success
5. Kết quả hoàn thiện sau review
- PR #56 đã merge; rebase nhánh PR #58 thành công.
- Loại bỏ hai file YAML riêng và chuyển ba script sang đường dẫn target chung.
- Kiểm tra cú pháp ba script: PASS.
- Kiểm thử lại add và remove trên bản sao file chung: PASS; file trở về [].
- Bổ sung hai ảnh minh chứng ngày 15/12/2026.
- Chưa chạy lại chức năng rebuild và các trường hợp lỗi trên phiên bản mới; cần thống nhất phương án rebuild từ backup trước khi sử dụng trên hệ thống chung.
- Chưa xác minh lại cấu hình triển khai và các truy vấn mới trên VM1.
IV. HÌNH ẢNH MINH CHỨNG
Thư mục lưu ảnh:
infra/evidence/12-12-2026/vm2-week-06/
Danh sách dưới đây gồm 22 ảnh minh chứng của phiên bản kiểm thử ban đầu trong tuần 6. Hai ảnh kiểm thử lại sau review được bổ sung riêng tại mục IV.4.
1. Minh chứng cấu hình File SD và baseline ban đầu
STT	Tên hình ảnh	Nội dung
01	01-vm2-week6-targets-yaml-labels.png	Kiểm tra cấu hình target và nhãn trên VM2
02	02-vm2-week6-baseline.png	Kiểm tra baseline và đối chiếu cấu hình ban đầu
2. Minh chứng xây dựng và kiểm thử Shell Script
STT	Tên hình ảnh	Nội dung
03	03-vm2-week6-add-target.png	Nội dung script thêm target
04	04-vm2-week6-remove-target.png	Nội dung script xóa target
05	05-vm2-week6-rebuild-validation.png	Kiểm tra script rebuild
06	06-vm2-week6-invalid-ip-test.png	Kiểm thử IP không hợp lệ
07	07-vm2-week6-invalid-port-test.png	Kiểm thử port không hợp lệ
08	08-vm2-week6-duplicate-target-test.png	Kiểm thử target trùng lặp
09	09-vm2-week6-rebuild-success.png	Kết quả rebuild thành công
10	10-vm2-week6-add-target-success.png	Kết quả thêm target thành công
11	11-vm2-week6-remove-target-success.png	Kết quả xóa target thành công
12	12-vm2-rebuild-backup-log.png	Kiểm tra backup và log rebuild
3. Minh chứng tích hợp và kiểm tra trên VM1
STT	Tên hình ảnh	Nội dung
13	13-vm1-prometheus-file-sd-add-cloud-target.png	Kiểm tra bổ sung target Cloud trên VM1
14	14-vm1-prometheus-file-sd-remove-cloud-target.png	Kiểm tra loại bỏ target Cloud trên VM1
15	15-filter-target-by-site.png	Kiểm tra lọc target theo site
16	16-filter-target-by-role.png	Kiểm tra lọc target theo role
17	17-filter-target-by-rack.png	Kiểm tra lọc target theo rack
18	18-filter-target-by-environment.png	Kiểm tra lọc target theo nhãn env trong cấu hình cũ
19	19-filter-target-by-instance.png	Kiểm tra lọc target theo instance trong cấu hình cũ
20	20-prometheus-api-file-sd-targets-verification.png	Kiểm tra danh sách target thông qua Prometheus API
21	21-cloud-provisioning.png	Mô phỏng bổ sung target Cloud trên VM2
22	22-vm1-prometheus-promtool-check-config.png	Kiểm tra tính hợp lệ của cấu hình Prometheus bằng promtool
4. Minh chứng kiểm thử lại sau review PR #58 (15/12/2026)
Thư mục: infra/evidence/15-12-2026-week6-fix/.
STT	Tên hình ảnh	Nội dung
23	[23-vm2-add-target-shared-file-sd.png](../../infra/evidence/15-12-2026-week6-fix/23-vm2-add-target-shared-file-sd.png)	Add target thành công, YAML, backup và log
24	[24-vm2-remove-target-shared-file-sd.png](../../infra/evidence/15-12-2026-week6-fix/24-vm2-remove-target-shared-file-sd.png)	Remove target thành công, YAML trở về [], backup và log
V. ĐÁNH GIÁ VÀ KẾT LUẬN
Trong tuần 6, đã nghiên cứu và xây dựng cơ chế quản lý target động bằng Prometheus File Service Discovery, hoàn thiện phiên bản ban đầu của ba script add-target.sh, remove-target.sh và rebuild.sh.

Quá trình kiểm thử phiên bản ban đầu đã ghi nhận kết quả đối với các thao tác thêm, xóa, khôi phục target, kiểm tra dữ liệu không hợp lệ và phát hiện target trùng lặp. Các kết quả được lưu thông qua log, file backup và hình ảnh minh chứng.

Sau phản hồi review tại PR #58, đã chỉnh sửa ba script theo hướng sử dụng duy nhất file target chung tại monitoring/prometheus/file_sd/targets.yml, loại bỏ hai file cấu hình riêng của VM2 và chuẩn hóa các nhãn theo quy ước chung của nhóm.

Ngày 15/12/2026, sau khi PR #56 được merge vào main, đã rebase nhánh PR #58 thành công, kiểm tra cú pháp ba script và kiểm thử lại add/remove trên bản sao cấu trúc repository tại VM2. Cả hai thao tác đều PASS, file target trở về [] và có hai ảnh minh chứng bổ sung. Kết quả này chưa xác nhận việc triển khai file chung hoặc khả năng cập nhật target trực tiếp trên VM1 sau khi tích hợp PR #56.

Phương án khôi phục cấu hình từ backup cần được thống nhất trước khi sử dụng trên hệ thống chung.