# TUẦN 6 – XÂY DỰNG CƠ CHẾ QUẢN LÝ TARGET ĐỘNG BẰNG PROMETHEUS FILE SERVICE DISCOVERY

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Nhóm thực hiện:** Nhóm 2

**Thành viên thực hiện:** Mai Trần Thu Sương

**Máy ảo phụ trách:** VM2 – Web Server

**Thời gian thực hiện:** 06/12/2026 – 12/12/2026

## I. MỤC TIÊU

Trong tuần 6, tập trung nghiên cứu và triển khai cơ chế quản lý target động thông qua File Service Discovery (File SD) của Prometheus, nhằm hỗ trợ quản lý danh sách các đối tượng giám sát một cách linh hoạt, hạn chế việc phải chỉnh sửa cấu hình Prometheus thủ công khi có tài nguyên mới được cấp phát hoặc tài nguyên cũ bị thu hồi.

Các mục tiêu cụ thể:

1. Nghiên cứu và xây dựng quy ước nhãn `site`, `rack`, `env`, `role` phục vụ chuẩn hóa thông tin và phân loại các đối tượng giám sát.
2. Áp dụng các nhãn vào target của VM1 – Monitoring Server, VM2 – Web Server và VM3 – Data Server theo quy ước chung của nhóm.
3. Tìm hiểu cơ chế File Service Discovery và xây dựng cấu trúc file SD để lưu trữ danh sách target.
4. Xây dựng script shell hỗ trợ tự động thêm target mới vào danh sách giám sát.
5. Xây dựng script shell hỗ trợ xóa target không còn cần giám sát, bảo đảm không ảnh hưởng đến các target còn lại.
6. Xây dựng script hỗ trợ kiểm tra và dựng lại cấu hình từ file baseline.
7. Kiểm thử dữ liệu đầu vào, xử lý target trùng lặp, kiểm tra sao lưu và tính toàn vẹn của file cấu hình.
8. Phối hợp tích hợp và kiểm tra cơ chế quản lý target trên Prometheus VM1, bao gồm khả năng phân loại, tìm kiếm và lọc target theo nhãn.

## II. NỘI DUNG CÔNG VIỆC THỰC HIỆN

### 1. Nghiên cứu và chuẩn hóa nhãn cho các target

#### 1.1. Tìm hiểu ý nghĩa của các nhãn

Nghiên cứu các nhãn được sử dụng trong hệ thống giám sát nhằm chuẩn hóa thông tin nhận diện máy chủ, hỗ trợ quản lý các target theo mô hình phân tầng Data Center.

Các nhãn được sử dụng trong hệ thống:

| Nhãn | Ý nghĩa | Mục đích |
|---|---|---|
| `site` | Địa điểm hoặc khu vực triển khai | Phân loại máy chủ theo khu vực |
| `rack` | Vị trí rack | Quản lý vị trí thiết bị |
| `env` | Môi trường triển khai, ví dụ `lab` | Lọc các target theo môi trường |
| `role` | Vai trò máy chủ | Phân loại theo chức năng |

Ngoài các nhãn trên, hệ thống còn sử dụng `instance` và `host` để nhận diện từng máy chủ.

Trong cấu hình thực tế, một số target còn có nhãn `environment` để mô tả nhóm hoặc loại môi trường triển khai, chẳng hạn `Server` hoặc `Data Center Simulation`. Nhãn `env` và `environment` là hai trường riêng biệt, không thay thế cho nhau. Việc sử dụng từng nhãn cần được thống nhất theo cấu hình chung của nhóm.

#### 1.2. Áp dụng nhãn cho các máy chủ

Phối hợp với các thành viên phụ trách VM1 và VM3 để xác định thông tin nhãn tương ứng với chức năng của từng máy chủ.

Đối với VM2 – Web Server, cấu hình target thực tế như sau:

| Thuộc tính | Giá trị |
|---|---|
| Target | `100.96.202.53:9100` |
| Instance | `vm2-webserver` |
| Host | `vm-web` |
| Site | `site-01` |
| Rack | `rack-02` |
| Environment | `Server` |
| Role | `webserver` |

Các thông tin trên được lưu trong file `targets.yml`.

#### 1.3. Kiểm tra thông tin nhãn

Sử dụng các lệnh trên VM2 để kiểm tra nội dung file cấu hình:

```bash
cd ~/target-management

cat file_sd/targets.yml
```

Kiểm tra riêng các trường thông tin:

```bash
grep -E 'targets:|labels:|instance:|host:|site:|rack:|environment:|role:' \
file_sd/targets.yml
```

Kết quả cho thấy target VM2 có đầy đủ thông tin nhận diện và các nhãn đã được khai báo.

### 2. Xây dựng cấu trúc File Service Discovery

#### 2.1. Tìm hiểu cơ chế File Service Discovery

Tìm hiểu cơ chế File Service Discovery của Prometheus, cho phép Prometheus lấy danh sách target từ các file cấu hình bên ngoài thay vì phải khai báo cố định từng target trực tiếp trong cấu hình chính.

File SD hỗ trợ lưu trữ danh sách target theo định dạng YAML hoặc JSON. Khi nội dung file được cập nhật, Prometheus có thể phát hiện thay đổi thông qua cơ chế làm mới file discovery đã cấu hình.

Việc sử dụng File SD mang lại các lợi ích:

- Tách danh sách target khỏi cấu hình scrape chính.
- Dễ dàng bổ sung hoặc loại bỏ target.
- Thuận tiện quản lý nhiều máy chủ và dịch vụ.
- Hỗ trợ tự động hóa quá trình cấp phát và thu hồi tài nguyên.
- Giảm thao tác chỉnh sửa cấu hình Prometheus thủ công khi danh sách target thay đổi.

#### 2.2. Xây dựng cấu trúc thư mục quản lý target trên VM2

Tổ chức các thành phần quản lý target thành những thư mục riêng biệt nhằm thuận tiện cho quá trình triển khai, kiểm thử, lưu trữ cấu hình và bảo trì hệ thống.

Trong repository, các thành phần phục vụ quản lý target của VM2 được sắp xếp theo cấu trúc:

```text
infra/
└── target-management/
    └── vm2/
        ├── file_sd/
        │   ├── targets.yml
        │   └── targets.yml.baseline
        ├── logs/
        │   └── .gitkeep
        └── scripts/
            ├── add-target.sh
            ├── rebuild.sh
            └── remove-target.sh
```

Trong quá trình chạy và kiểm thử trên máy ảo, các thành phần được tổ chức tại thư mục:

```text
/home/suong/target-management/
├── file_sd/
├── logs/
├── scripts/
└── test-safe/
    ├── file_sd/
    ├── logs/
    └── scripts/
```

Trong đó, `file_sd`, `logs` và `scripts` chứa file cấu hình, log và các script quản lý target. Thư mục `test-safe` được sử dụng làm môi trường kiểm thử riêng, giúp hạn chế tác động đến file cấu hình chính trên VM2.

Việc tách riêng cấu trúc lưu trữ trong repository và môi trường thực thi trên VM2 giúp thuận tiện cho việc quản lý mã nguồn, triển khai và kiểm thử.

#### 2.3. Xây dựng file targets.yml

File `targets.yml` được xây dựng theo cấu trúc target group của Prometheus File SD.

Nội dung cấu hình thực tế:

```yaml
- targets:
    - '100.96.202.53:9100'
  labels:
    instance: vm2-webserver
    host: vm-web
    site: site-01
    rack: rack-02
    environment: Server
    role: webserver
```

Trong đó:

- `targets`: Chứa địa chỉ IP và cổng dịch vụ cần giám sát.
- `instance`: Tên nhận diện máy chủ.
- `host`: Tên máy chủ.
- `site`: Khu vực triển khai.
- `rack`: Vị trí rack.
- `environment`: Môi trường hoặc nhóm triển khai.
- `role`: Vai trò của máy chủ.

#### 2.4. Xây dựng file baseline

Tạo file `targets.yml.baseline` để lưu trạng thái cấu hình chuẩn ban đầu của VM2.

File baseline chứa target VM2 Web Server:

`100.96.202.53:9100`

Trong quá trình kiểm thử, sử dụng baseline để đối chiếu cấu hình và kiểm tra chức năng khôi phục dữ liệu.

Đối với môi trường kiểm thử `test-safe`, tiến hành so sánh hai file:

```bash
cd ~/target-management/test-safe

diff -u file_sd/targets.yml.baseline \
        file_sd/targets.yml

echo "DIFF EXIT CODE: $?"
```

Kết quả đối chiếu ghi nhận hai file giống nhau tại thời điểm kiểm tra, với mã thoát `0`.

Đối với file quản lý chính trên VM2, trong quá trình kiểm thử có phát sinh thêm target thử nghiệm `192.0.2.99:9100`. Vì vậy, không sử dụng kết quả đối chiếu của `test-safe` để khẳng định file chính luôn giống baseline.

Việc duy trì baseline giúp lưu giữ cấu hình chuẩn, hỗ trợ kiểm tra tính toàn vẹn và khôi phục danh sách target khi cần thiết.

### 3. Xây dựng script shell hỗ trợ thêm target

#### 3.1. Mục đích

Xây dựng script `add-target.sh` nhằm tự động hóa thao tác bổ sung máy chủ hoặc dịch vụ mới vào danh sách giám sát.

Thay vì chỉnh sửa trực tiếp file YAML, người quản trị có thể truyền thông tin target thông qua các tham số của script.

#### 3.2. Thông tin đầu vào

Script nhận 8 tham số:

| STT | Tham số | Ý nghĩa |
|---|---|---|
| 1 | IP | Địa chỉ IP target |
| 2 | PORT | Cổng dịch vụ |
| 3 | INSTANCE | Tên nhận diện instance |
| 4 | HOST | Tên máy chủ |
| 5 | SITE | Khu vực triển khai |
| 6 | RACK | Vị trí rack |
| 7 | ENVIRONMENT | Môi trường triển khai |
| 8 | ROLE | Vai trò máy chủ |

Cú pháp sử dụng:

```bash
bash scripts/add-target.sh \
IP PORT INSTANCE HOST SITE RACK ENVIRONMENT ROLE
```

#### 3.3. Phân tích chức năng của script

Script được xây dựng bằng Bash kết hợp Python để xử lý dữ liệu YAML.

Các thành phần chính:

**a. Khởi tạo đường dẫn và file log**

Sử dụng `realpath` và `dirname` để xác định thư mục gốc của dự án, từ đó xác định vị trí file `targets.yml` và thư mục log.

```bash
BASE_DIR="$(dirname "$(dirname "$(realpath "$0")")")"
FILE="$BASE_DIR/file_sd/targets.yml"
LOG_DIR="$BASE_DIR/logs"
LOG_FILE="$LOG_DIR/add-target.log"
```

**b. Kiểm tra tham số đầu vào**

Kiểm tra số lượng tham số được truyền vào. Nếu không đủ hoặc không đúng 8 tham số, script thông báo cú pháp sử dụng và kết thúc.

**c. Kiểm tra địa chỉ IP và cổng dịch vụ**

Sử dụng thư viện `ipaddress` của Python để xác thực địa chỉ IPv4 hoặc IPv6.

Kiểm tra cổng dịch vụ phải nằm trong phạm vi từ 1 đến 65535.

**d. Kiểm tra thông tin nhãn**

Kiểm tra các giá trị nhãn không được để trống, không chứa khoảng trắng ở đầu hoặc cuối và phải phù hợp với định dạng ký tự đã quy định.

**e. Kiểm tra cấu trúc YAML**

Sử dụng `yaml.safe_load()` để đọc dữ liệu trong file.

Kiểm tra cấu trúc danh sách target, từng nhóm target và phần labels trước khi bổ sung dữ liệu.

**f. Kiểm tra target trùng lặp**

Đối chiếu địa chỉ IP và cổng dịch vụ với các target hiện có.

Nếu target đã tồn tại, script từ chối thao tác thêm mới nhằm tránh khai báo trùng lặp.

**g. Ghi dữ liệu vào file**

Sau khi kiểm tra hợp lệ, script bổ sung một nhóm target mới vào cấu trúc YAML.

Sử dụng file tạm cùng thư mục và `os.replace()` để thay thế file chính sau khi dữ liệu được ghi và kiểm tra lại.

Cách thực hiện này hạn chế nguy cơ file cấu hình bị ghi dở khi thao tác cập nhật xảy ra lỗi.

**h. Ghi log**

Ghi nhận thời gian thực hiện, trạng thái thêm target và đường dẫn file đã cập nhật vào `add-target.log`.

#### 3.4. Kiểm tra script

Sử dụng lệnh:

```bash
bash -n scripts/add-target.sh
```

Kết quả kiểm tra cú pháp:

```text
SYNTAX OK
```

Tiếp tục thực hiện kiểm thử thêm target mới và kiểm tra nội dung file sau khi thao tác.

### 4. Xây dựng script shell hỗ trợ xóa target

#### 4.1. Mục đích

Xây dựng script `remove-target.sh` nhằm tự động hóa việc loại bỏ target không còn cần giám sát.

Script sử dụng địa chỉ IP và cổng dịch vụ để xác định chính xác target cần xóa.

#### 4.2. Thông tin đầu vào

Script nhận hai tham số:

| Tham số | Ý nghĩa |
|---|---|
| IP | Địa chỉ IP target cần xóa |
| PORT | Cổng dịch vụ của target |

Cú pháp sử dụng:

```bash
bash scripts/remove-target.sh IP PORT
```

#### 4.3. Phân tích chức năng của script

**a. Khởi tạo đường dẫn và log**

Xác định file `targets.yml`, thư mục lưu log và file `remove-target.log`.

**b. Kiểm tra tham số**

Yêu cầu người dùng cung cấp đúng hai tham số IP và PORT.

Nếu thiếu hoặc sai số lượng tham số, script thông báo cách sử dụng.

**c. Kiểm tra địa chỉ IP và cổng**

Sử dụng thư viện `ipaddress` để kiểm tra địa chỉ IP.

Kiểm tra cổng dịch vụ là số hợp lệ và nằm trong phạm vi 1–65535.

**d. Đọc và kiểm tra file YAML**

Sử dụng `yaml.safe_load()` để đọc dữ liệu.

Kiểm tra cấu trúc danh sách target, từng nhóm target, danh sách địa chỉ và phần labels.

**e. Xác định target cần xóa**

Duyệt qua các nhóm target để tìm địa chỉ IP và cổng dịch vụ trùng với thông tin đầu vào.

Các target không nằm trong danh sách cần xóa được giữ lại.

Nếu target không tồn tại, script thông báo lỗi và không thực hiện cập nhật file.

**f. Sao lưu trước khi xóa**

Trước khi thay đổi file cấu hình, script tạo một bản sao lưu có dấu thời gian.

Quy ước tên file:

```text
targets.yml.bak.YYYYMMDD_HHMMSS_microseconds
```

Việc tạo backup có timestamp giúp giữ lại lịch sử cấu hình và hạn chế việc ghi đè các bản sao lưu trước đó.

**g. Ghi lại file cấu hình**

Tạo file tạm trong cùng thư mục, ghi danh sách target sau khi loại bỏ target được chỉ định.

Sau đó đọc lại dữ liệu để kiểm tra cấu trúc YAML.

Sử dụng `os.replace()` để thay thế file chính sau khi dữ liệu được kiểm tra.

Đồng thời giữ lại quyền truy cập của file cấu hình ban đầu.

**h. Ghi log**

Ghi nhận kết quả xóa, thông tin backup và trạng thái cập nhật vào `remove-target.log`.

#### 4.4. Kiểm tra script

Sử dụng lệnh:

```bash
bash -n scripts/remove-target.sh
```

Kết quả:

```text
SYNTAX OK
```

Tiếp tục kiểm tra thao tác xóa target và nội dung file sau khi thực hiện.

**Kết quả:** Script `remove-target.sh` được xây dựng, kiểm tra cú pháp và thực hiện kiểm thử xóa target thành công. Cơ chế backup timestamp được sử dụng để lưu giữ cấu hình trước khi thay đổi.

### 5. Xây dựng script kiểm tra và dựng lại cấu hình

#### 5.1. Mục đích

Xây dựng script `rebuild.sh` để kiểm tra cấu hình baseline và hỗ trợ dựng lại file `targets.yml` từ trạng thái chuẩn đã lưu.

Script giúp hạn chế việc đưa dữ liệu sai hoặc target trùng lặp vào cấu hình đang sử dụng.

#### 5.2. Quy trình xử lý

**Bước 1: Kiểm tra file baseline**

Xác định file:

```text
file_sd/targets.yml.baseline
```

Nếu file baseline không tồn tại, script thông báo lỗi và dừng thực hiện.

**Bước 2: Kiểm tra cấu trúc YAML**

Sử dụng Python và PyYAML để đọc dữ liệu.

Kiểm tra:

- File baseline phải có cấu trúc danh sách target hợp lệ.
- Các nhóm target phải có cấu trúc đúng.
- Danh sách target không được rỗng.
- Phần labels phải có cấu trúc hợp lệ.
- Giá trị nhãn không được rỗng hoặc chứa ký tự không phù hợp.

**Bước 3: Kiểm tra địa chỉ IP và cổng**

Sử dụng `ipaddress.ip_address()` để xác thực địa chỉ IP.

Kiểm tra cổng dịch vụ phải là số và nằm trong khoảng 1–65535.

**Bước 4: Kiểm tra target trùng lặp**

Duyệt toàn bộ target trong baseline và phát hiện địa chỉ IP cùng cổng dịch vụ bị khai báo trùng.

Nếu phát hiện lỗi, script dừng và không thay thế cấu hình hiện tại.

**Bước 5: Sao lưu cấu hình hiện tại**

Trước khi thực hiện thay đổi, script tạo bản sao lưu của file cấu hình hiện tại với timestamp:

```text
targets.yml.pre-rebuild.TIMESTAMP
```

**Bước 6: Tạo file tạm và kiểm tra dữ liệu**

Ghi dữ liệu baseline vào file tạm.

Đọc lại nội dung file tạm và kiểm tra tính hợp lệ.

Đối chiếu dữ liệu sau khi ghi với nội dung baseline.

**Bước 7: Thay thế file cấu hình**

Chỉ thực hiện thay thế file chính khi toàn bộ quá trình kiểm tra đạt yêu cầu.

Sử dụng `os.replace()` để cập nhật file, hạn chế tình trạng cấu hình bị ghi dở.

**Bước 8: Ghi log**

Ghi nhận quá trình rebuild, kết quả kiểm tra baseline và trạng thái cập nhật vào `rebuild.log`.

#### 5.3. Kiểm tra cú pháp

Sử dụng:

```bash
bash -n scripts/rebuild.sh
```

Kết quả:

```text
SYNTAX OK
```

**Kết quả:** Script `rebuild.sh` được xây dựng với các bước kiểm tra dữ liệu, phát hiện IP/port không hợp lệ, kiểm tra target trùng lặp, sao lưu và cập nhật cấu hình từ baseline.

### 6. Kiểm thử cơ chế quản lý target động

Để kiểm tra hoạt động của các script mà không làm ảnh hưởng đến cấu hình chính trên VM2, tiến hành sử dụng thư mục kiểm thử riêng `test-safe` bên trong thư mục `target-management`.

Thư mục này lưu trữ file cấu hình, baseline, script và log phát sinh trong quá trình kiểm thử.


#### 6.1. Kiểm tra cấu trúc môi trường kiểm thử

Sử dụng lệnh:

```bash
cd ~/target-management/test-safe

find . -maxdepth 3 -type f -print | sort
```

Kiểm tra các thành phần gồm file `targets.yml`, file baseline, các script quản lý target và các file log tương ứng.

#### 6.2. Kiểm thử dữ liệu đầu vào không hợp lệ

Sử dụng môi trường kiểm thử để đánh giá khả năng xác thực dữ liệu của các script.

Các trường hợp được kiểm tra gồm:

- Địa chỉ IP không hợp lệ.
- Cổng dịch vụ nằm ngoài phạm vi cho phép.
- Target đã tồn tại trong danh sách.

Mục tiêu là kiểm tra khả năng phát hiện dữ liệu không hợp lệ, thông báo lỗi và ngăn chặn việc cập nhật cấu hình khi dữ liệu không đạt yêu cầu.

#### 6.3. Kiểm thử target trùng lặp

Thực hiện bổ sung target đã tồn tại trong danh sách thử nghiệm để kiểm tra cơ chế phát hiện trùng lặp.

Kết quả kiểm thử được ghi nhận trong log. Script nhận diện target trùng và không thực hiện thêm một bản ghi trùng vào danh sách.

#### 6.4. Kiểm thử chức năng thêm target

Sử dụng `add-target.sh` trong môi trường kiểm thử để bổ sung target mới.

Kiểm tra thông tin địa chỉ IP, cổng dịch vụ, instance, host và các nhãn đi kèm sau khi thực hiện.

Kết quả được ghi nhận trong log thêm target.

#### 6.5. Kiểm thử chức năng xóa target

Sử dụng `remove-target.sh` để loại bỏ target thử nghiệm theo địa chỉ IP và cổng dịch vụ.

Kết quả kiểm tra ghi nhận target được xác định và xóa khỏi danh sách; script tạo bản sao lưu trước khi cập nhật file cấu hình và ghi nhận kết quả vào log.

#### 6.6. Kiểm thử chức năng rebuild

Sử dụng `rebuild.sh` để kiểm tra file baseline và khôi phục cấu hình từ trạng thái chuẩn.

Log ghi nhận quá trình kiểm tra baseline thành công, cấu hình được khôi phục từ file `targets.yml.baseline` và quá trình rebuild hoàn tất.

Trước khi thực hiện rebuild, script tạo các file backup có timestamp để lưu lại cấu hình trước thay đổi.

#### 6.7. Kiểm tra tính nhất quán và log

Đối chiếu file cấu hình trong môi trường `test-safe` với baseline. Kết quả `diff` không phát hiện khác biệt tại thời điểm kiểm tra.

Đồng thời kiểm tra các file log:

- `add-target.log`
- `remove-target.log`
- `rebuild.log`

Các log ghi nhận lịch sử thực hiện thao tác thêm, xóa và khôi phục target, hỗ trợ theo dõi và kiểm tra kết quả thực thi.

**Kết quả:** Các script được kiểm tra cú pháp thành công; môi trường `test-safe` được sử dụng để kiểm thử thao tác thêm, xóa, phát hiện dữ liệu trùng lặp và khôi phục cấu hình. Các thao tác có log và bản sao lưu phục vụ đối chiếu.

### 7. Phối hợp tích hợp và kiểm tra trên VM1

#### 7.1. Kiểm tra cơ chế File Service Discovery trên VM1

Phối hợp với thành viên phụ trách VM1 để kiểm tra hệ thống Prometheus và danh sách target đang được giám sát.

VM1 là máy chủ chạy Prometheus Server, trong khi VM2 phụ trách xây dựng bộ script quản lý target và kiểm thử các thao tác trên file cấu hình riêng.

Các nội dung phối hợp kiểm tra gồm:

- Trạng thái hoạt động của Prometheus.
- Danh sách target được Prometheus phát hiện.
- Thông tin labels của các target.
- Khả năng cập nhật danh sách target và phản ánh trạng thái trên giao diện Prometheus.

Kiểm tra cấu hình `/etc/prometheus/prometheus.yml` trên VM1, ghi nhận job Node Exporter sử dụng `file_sd_configs` để đọc danh sách target từ file `/etc/prometheus/file_sd/targets.yml`. Chu kỳ làm mới danh sách target được cấu hình là 30 giây (`refresh_interval: 30s`).

#### 7.2. Kiểm tra trạng thái target trước và sau khi loại bỏ Cloud Test

Sử dụng giao diện Prometheus trên VM1 để quan sát danh sách target.

Ở lần kiểm tra ban đầu, danh sách hiển thị các target VM1, VM2, VM3 và một target Cloud Test. Trong đó, VM1 và VM2 ở trạng thái UP; Cloud Test và VM3 Node Exporter ở trạng thái DOWN tại thời điểm chụp ảnh.

Ở lần kiểm tra tiếp theo, target Cloud Test không còn xuất hiện trong danh sách Targets của Prometheus. Trạng thái các target còn lại được đối chiếu theo kết quả hiển thị tại thời điểm kiểm tra.

Kết quả giúp kiểm tra sự thay đổi của danh sách target và trạng thái thu thập metrics trên Prometheus.

Lưu ý: File quản lý target trên VM2 và file File SD mà Prometheus VM1 sử dụng là hai vị trí riêng biệt. Việc cập nhật file trên VM2 không tự động đồng bộ sang VM1 nếu chưa có cơ chế truyền hoặc triển khai cấu hình tương ứng.

#### 7.3. Kiểm tra lọc target theo nhãn

Sử dụng giao diện Prometheus để kiểm tra khả năng truy vấn và phân loại target bằng PromQL.

| STT | Nội dung kiểm tra | Truy vấn |
|---|---|---|
| 1 | Lọc theo khu vực | `up{site="site-01"}` |
| 2 | Lọc theo vai trò máy chủ | `up{role="webserver"}` |
| 3 | Lọc theo vị trí rack | `up{rack="rack-02"}` |
| 4 | Lọc theo môi trường | `up{env="lab"}` |
| 5 | Lọc theo tên instance | `up{instance="vm2-webserver"}` |

Kết quả tại thời điểm kiểm tra:

- Lọc theo `site="site-01"`: trả về 8 series.
- Lọc theo `role="webserver"`: trả về 3 series.
- Lọc theo `rack="rack-02"`: trả về 7 series.
- Lọc theo `env="lab"`: trả về 4 series.
- Lọc theo `instance="vm2-webserver"`: trả về 1 series.

Các series hiển thị trong ảnh truy vấn có giá trị `1`.

Lưu ý: Truy vấn `env="lab"` sử dụng nhãn `env`, trong khi một số target được cấu hình thêm nhãn riêng `environment`. Đây là hai nhãn khác nhau. Kết quả kiểm tra target VM2 thông qua Prometheus HTTP API ghi nhận `environment="Cloud Simulation"`. Do đó, cần phân biệt rõ tên nhãn và giá trị nhãn khi thực hiện truy vấn.

#### 7.4. Kiểm tra thông qua Prometheus HTTP API

Thực hiện truy vấn Prometheus HTTP API từ VM2 thông qua địa chỉ VM1:

```bash
curl -s http://100.88.182.70:9090/api/v1/targets \
| python3 -m json.tool
```

Kết quả API trả về trạng thái `success`, cho thấy yêu cầu truy vấn được xử lý thành công.

Tiếp tục lọc danh sách `activeTargets` theo nhãn `instance="vm2-webserver"` để xác minh thông tin target VM2.

Kết quả ghi nhận:

- Instance: `vm2-webserver`.
- Job: `node`.
- Scrape URL: `http://100.96.202.53:9100/metrics`.
- Health: `up`.
- Last Error: rỗng.

Các nhãn được Prometheus trả về gồm `site`, `rack`, `role`, `instance`, `host` và `environment`.

Tiếp tục thực hiện truy vấn PromQL API:

```promql
up{instance="vm2-webserver"}
```

Kết quả trả về một time series có giá trị `1`, xác nhận target VM2 đang ở trạng thái UP và Prometheus thu thập metrics thành công tại thời điểm kiểm tra.

Qua đó xác minh Prometheus VM1 có thể nhận diện, truy vấn và theo dõi trạng thái hoạt động của Node Exporter trên VM2 thông qua HTTP API.

#### 7.5. Mô phỏng bổ sung target Cloud vào danh sách quản lý

Thực hiện bổ sung một target thử nghiệm vào file `targets.yml` trên VM2 để mô phỏng tình huống phát sinh tài nguyên mới cần quản lý.

Target thử nghiệm được khai báo:

- Địa chỉ: `192.0.2.99:9100`.
- Instance: `cloud-test-01`.
- Host: `cloud-web-01`.
- Site: `site-01`.
- Rack: `rack-02`.
- Environment: `Server`.
- Role: `webserver`.

Sau khi bổ sung, sử dụng lệnh kiểm tra nội dung file để xác nhận target đã được ghi vào danh sách.

Đây là thao tác mô phỏng việc bổ sung target vào file quản lý, không phải bằng chứng cho thấy một máy chủ Cloud thực tế đã được cấp phát hoặc đang hoạt động.

Ngoài ra, địa chỉ `192.0.2.99:9100` trong file VM2 khác với địa chỉ `192.0.2.10:9100` xuất hiện trong ảnh kiểm tra Prometheus VM1. Vì vậy, hai target này được xem là các trường hợp riêng biệt, không đồng nhất trong báo cáo.

#### 7.6. Kiểm tra tính hợp lệ của cấu hình Prometheus trên VM1

Sử dụng công cụ `promtool` trên VM1 để kiểm tra cấu hình Prometheus:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Kết quả kiểm tra ghi nhận:

- File cấu hình `/etc/prometheus/prometheus.yml` hợp lệ về cú pháp.
- Prometheus tìm thấy 2 file rule.
- File `alert_rules.yml` có 15 rules hợp lệ.
- File `ram_simulation_rules.yml` có 2 rules hợp lệ.

Các kết quả đều trả về `SUCCESS`, xác nhận cấu hình Prometheus và các file rule được kiểm tra không có lỗi cú pháp.

Qua đó, hoàn thành bước kiểm tra tính hợp lệ của cấu hình Prometheus trên VM1.

## III. KẾT QUẢ ĐẠT ĐƯỢC

Sau quá trình triển khai và kiểm thử trong tuần 6, đạt được các kết quả sau:

### 1. Về chuẩn hóa nhãn

- Nghiên cứu ý nghĩa và cách sử dụng các nhãn phục vụ phân loại target.
- Xây dựng thông tin nhận diện cho VM2 – Web Server.
- Phối hợp thống nhất thông tin nhãn với các thành viên phụ trách VM1 và VM3.
- Kiểm tra khả năng truy vấn và lọc target theo các nhãn trên Prometheus.

### 2. Về File Service Discovery

- Xây dựng cấu trúc thư mục quản lý target trên VM2.
- Tạo file `targets.yml` theo cấu trúc File SD của Prometheus.
- Tạo file `targets.yml.baseline` phục vụ đối chiếu và dựng lại cấu hình.
- Kiểm tra tính nhất quán giữa file target và baseline.

### 3. Về tự động hóa bằng Shell Script

Hoàn thiện ba script:

| Script | Chức năng chính | Kết quả |
|---|---|---|
| `add-target.sh` | Thêm target, kiểm tra dữ liệu và target trùng | Đã kiểm tra cú pháp và thao tác thêm |
| `remove-target.sh` | Xóa target, tạo backup timestamp | Đã kiểm tra cú pháp và thao tác xóa |
| `rebuild.sh` | Kiểm tra baseline và dựng lại cấu hình | Đã kiểm tra cú pháp và các trường hợp lỗi |

### 4. Về kiểm thử

| STT | Trường hợp kiểm thử | Kết quả ghi nhận |
|---|---|---|
| 1 | Kiểm tra cú pháp ba script | Thành công |
| 2 | Kiểm tra IP không hợp lệ | Có ảnh minh chứng kiểm thử |
| 3 | Kiểm tra port không hợp lệ | Có ảnh minh chứng kiểm thử |
| 4 | Kiểm tra target trùng lặp | Có ảnh minh chứng kiểm thử |
| 5 | Kiểm tra baseline trong `test-safe` | Hai file giống nhau tại thời điểm đối chiếu |
| 6 | Kiểm tra thêm target | Có log và ảnh minh chứng thành công |
| 7 | Kiểm tra xóa target | Có log và ảnh minh chứng thành công |
| 8 | Kiểm tra backup cấu hình | Có file backup và log rebuild |
| 9 | Kiểm tra lọc target theo nhãn | Có ảnh minh chứng truy vấn PromQL |
| 10 | Kiểm tra Prometheus HTTP API | API trả về `status: success` |

### 5. Về tích hợp và kiểm tra trên Prometheus VM1

- Xác minh cấu hình File Service Discovery trên VM1 trỏ đến `/etc/prometheus/file_sd/targets.yml`, với chu kỳ làm mới 30 giây.
- Kiểm tra target VM2 thông qua Prometheus HTTP API, ghi nhận trạng thái `UP` và không có lỗi scrape tại thời điểm kiểm tra.
- Truy vấn `up{instance="vm2-webserver"}` trả về giá trị `1`.
- Sử dụng `promtool check config` để xác nhận cấu hình Prometheus và các file rule được kiểm tra hợp lệ về cú pháp.
## IV. HÌNH ẢNH MINH CHỨNG

```text
Thư mục lưu ảnh: infra/evidence/12-12-2026/vm2-week-06/

```

### 1. Minh chứng cấu hình File SD và baseline trên VM2

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 01 | `01-vm2-week6-targets-yaml-labels.png` | Kiểm tra cấu hình target và các nhãn trên VM2. |
| 02 | `02-vm2-week6-baseline.png` | Kiểm tra file baseline và đối chiếu cấu hình. |

### 2. Minh chứng xây dựng và kiểm tra Shell Script

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 03 | `03-vm2-week6-add-target.png` | Nội dung script thêm target. |
| 04 | `04-vm2-week6-remove-target.png` | Nội dung script xóa target. |
| 05 | `05-vm2-week6-rebuild-validation.png` | Kiểm tra script rebuild và các điều kiện xác thực. |
| 06 | `06-vm2-week6-invalid-ip-test.png` | Kiểm thử địa chỉ IP không hợp lệ. |
| 07 | `07-vm2-week6-invalid-port-test.png` | Kiểm thử cổng dịch vụ không hợp lệ. |
| 08 | `08-vm2-week6-duplicate-target-test.png` | Kiểm thử target trùng lặp. |
| 09 | `09-vm2-week6-rebuild-success.png` | Kết quả thực hiện rebuild thành công. |
| 10 | `10-vm2-week6-add-target-success.png` | Kết quả thêm target thành công. |
| 11 | `11-vm2-week6-remove-target-success.png` | Kết quả xóa target thành công. |
| 12 | `12-vm2-rebuild-backup-log.png` | Kiểm tra thông tin backup và log rebuild. |

### 3. Minh chứng tích hợp và kiểm tra trên VM1

| STT | Tên hình ảnh | Nội dung |
|---|---|---|
| 13 | `13-vm1-prometheus-file-sd-add-cloud-target.png` | Kiểm tra target Cloud thử nghiệm xuất hiện trong danh sách Targets của Prometheus trên VM1. |
| 14 | `14-vm1-prometheus-file-sd-remove-cloud-target.png` | Kiểm tra target Cloud thử nghiệm không còn xuất hiện trong danh sách Targets sau khi loại bỏ. |
| 15 | `15-filter-target-by-site.png` | Kiểm tra lọc target theo nhãn `site`. |
| 16 | `16-filter-target-by-role.png` | Kiểm tra lọc target theo nhãn `role`. |
| 17 | `17-filter-target-by-rack.png` | Kiểm tra lọc target theo nhãn `rack`. |
| 18 | `18-filter-target-by-environment.png` | Kiểm tra lọc target bằng truy vấn PromQL `up{env="lab"}`. |
| 19 | `19-filter-target-by-instance.png` | Kiểm tra lọc target theo nhãn `instance`, tập trung vào VM2 Web Server. |
| 20 | `20-prometheus-api-file-sd-targets-verification.png` | Kiểm tra khả năng truy xuất danh sách target thông qua Prometheus API. |
| 21 | `21-cloud-provisioning.png` | Minh chứng bổ sung target Cloud thử nghiệm vào file quản lý target trên VM2. |
| 22 | `22-vm1-prometheus-promtool-check-config.png` | Kiểm tra tính hợp lệ của cấu hình Prometheus và các file rule trên VM1 bằng promtool. |


## V. ĐÁNH GIÁ VÀ KẾT LUẬN

### 1. Đánh giá kết quả

Trong tuần 6, đã triển khai các nội dung chính được giao liên quan đến cơ chế quản lý target động trên VM2 – Web Server.

Đã xây dựng cấu trúc thư mục quản lý target, file `targets.yml`, file baseline và ba script `add-target.sh`, `remove-target.sh`, `rebuild.sh`. Các script được kiểm tra cú pháp và sử dụng để thực hiện các thao tác thêm, xóa, kiểm tra dữ liệu và khôi phục cấu hình.

Quá trình kiểm thử được tổ chức trong thư mục `test-safe` nhằm hạn chế ảnh hưởng đến file cấu hình chính. Các thao tác được ghi nhận thông qua log và các bản sao lưu có timestamp, hỗ trợ theo dõi và đối chiếu trạng thái cấu hình.

Bên cạnh đó, đã phối hợp kiểm tra trên Prometheus VM1 để quan sát trạng thái target, kiểm tra khả năng lọc theo các nhãn `site`, `rack`, `env`, `role`, `instance` và truy vấn thông qua Prometheus HTTP API.

Qua quá trình thực hiện, đã nắm được cách tổ chức danh sách target theo File Service Discovery, cách xây dựng các script hỗ trợ quản lý dữ liệu và cách kiểm tra target trên Prometheus. Phần đồng bộ tự động giữa file quản lý trên VM2 và File SD thực tế trên VM1 chưa được xác nhận trong phạm vi minh chứng tuần này.