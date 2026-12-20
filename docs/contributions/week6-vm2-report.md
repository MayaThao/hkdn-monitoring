# TUẦN 6 – XÂY DỰNG CƠ CHẾ QUẢN LÝ TARGET ĐỘNG BẰNG PROMETHEUS FILE SERVICE DISCOVERY

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Nhóm thực hiện:** Nhóm 2

**Thành viên thực hiện:** Mai Trần Thu Sương

**Máy ảo phụ trách:** VM2 – Web Server

**Thời gian thực hiện:** 06/12/2026 – 12/12/2026

**Ngày cập nhật sau review PR #58:** 17/12/2026

## I. MỤC TIÊU

Nghiên cứu và triển khai cơ chế quản lý target động thông qua File Service Discovery (File SD) của Prometheus, hỗ trợ quản lý linh hoạt danh sách đối tượng giám sát khi tài nguyên Cloud được cấp phát hoặc thu hồi mà không cần chỉnh sửa cấu hình scrape chính.

Các mục tiêu cụ thể:

1. Chuẩn hóa các nhãn giám sát `host`, `site`, `rack`, `environment`, `role`.
2. Phân biệt máy chủ cố định và target động thuộc môi trường Cloud Simulation.
3. Xây dựng cơ chế quản lý target động bằng Prometheus File SD.
4. Xây dựng script hỗ trợ thêm, xóa và khôi phục cấu hình target.
5. Kiểm tra dữ liệu đầu vào, phát hiện target trùng lặp, sao lưu cấu hình và ghi log.
6. Phối hợp tích hợp và kiểm thử trực tiếp trên Prometheus VM1.
7. Xác minh khả năng tự động cập nhật target và hành vi cảnh báo AS-09 khi thêm hoặc loại bỏ target động.

## II. NỘI DUNG CÔNG VIỆC THỰC HIỆN

### 1. Nghiên cứu và chuẩn hóa nhãn giám sát

#### 1.1. Quy ước nhãn

Theo QĐ-10 và quy ước cấu hình chung của nhóm, ba VM cố định được khai báo bằng `static_configs`. File Service Discovery chỉ sử dụng để quản lý các target động thuộc môi trường Cloud Simulation.

| Nhãn | Ý nghĩa |
|---|---|
| `host` | Tên nhận diện máy chủ |
| `site` | Khu vực triển khai |
| `rack` | Vị trí rack |
| `environment` | Môi trường triển khai |
| `role` | Vai trò máy chủ |

Không sử dụng nhãn `env` trong cấu hình mới và không ghi đè nhãn `instance`. Prometheus tự xác định giá trị `instance` theo địa chỉ và cổng của target đối với job `node`.

#### 1.2. Thông tin VM2 – Web Server

| Thuộc tính | Giá trị |
|---|---|
| Target | `100.96.202.53:9100` |
| Instance | `100.96.202.53:9100` |
| Host | `vm-web` |
| Site | `site-01` |
| Rack | `rack-02` |
| Environment | `Server` |
| Role | `webserver` |

VM2 là máy chủ cố định nên được khai báo trong `static_configs`, không đưa vào danh sách target động của File SD.

Sau khi PR #56 được tích hợp, thông tin nhãn và trạng thái giám sát VM2 đã được xác minh lại thông qua Prometheus HTTP API. Kết quả truy vấn `up{job="node",instance="100.96.202.53:9100"}` trả về giá trị `1`.

### 2. Xây dựng cơ chế File Service Discovery

#### 2.1. Nguyên lý hoạt động

Prometheus File Service Discovery cho phép đọc danh sách target từ file YAML hoặc JSON bên ngoài cấu hình scrape chính.

Các lợi ích:

- Tách danh sách target động khỏi cấu hình scrape chính.
- Hỗ trợ thêm và loại bỏ target linh hoạt.
- Hạn chế chỉnh sửa cấu hình Prometheus thủ công.
- Hỗ trợ mô phỏng cấp phát và thu hồi tài nguyên Cloud.
- Không yêu cầu restart Prometheus khi cập nhật danh sách target thông qua File SD.

#### 2.2. Chuẩn hóa nguồn quản lý target

Theo phản hồi review tại PR #58, loại bỏ hai file cấu hình riêng của VM2:

- `infra/target-management/vm2/file_sd/targets.yml`
- `infra/target-management/vm2/file_sd/targets.yml.baseline`

Repository chỉ duy trì một file quản lý target động chung được tích hợp từ PR #56:

`monitoring/prometheus/file_sd/targets.yml`

File cấu hình được Prometheus sử dụng thực tế trên VM1:

`/etc/prometheus/file_sd/targets.yml`

Hai đường dẫn trên tương ứng với cấu hình lưu trữ trong repository và cấu hình triển khai trên máy chủ.

Phiên bản cuối cùng của ba script sử dụng đường dẫn triển khai thực tế trên VM1 theo mặc định, đồng thời hỗ trợ thay đổi đường dẫn thông qua biến môi trường `TARGET_FILE`.

Không chỉnh sửa nội dung file target chung trong repository thuộc phạm vi phụ trách của thành viên VM1.

#### 2.3. Cấu trúc repository

```text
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
```

Trong đó:

- `targets.yml`: Nguồn quản lý target động chung trong repository.
- `scripts/`: Chứa ba script quản lý target.
- `logs/`: Lưu nhật ký thực thi script.

Các script được triển khai và kiểm thử trên VM1 tại thư mục `~/pr58-review-test/scripts/`.

#### 2.4. Cấu trúc target động

Ví dụ target Cloud Simulation được sử dụng trong kiểm thử tích hợp:

```yaml
- targets:
    - 100.96.202.53:19100
  labels:
    host: cloud-pr58-test-up
    site: site-01
    rack: rack-02
    environment: Cloud Simulation
    role: webserver
```

Target trên sử dụng Node Exporter tạm thời trên VM2 để mô phỏng tài nguyên Cloud có exporter hoạt động.

Đây là tài nguyên phục vụ kiểm thử, không phải máy chủ Cloud được cấp phát thực tế.

Danh sách rỗng `[]` là cấu hình hợp lệ khi không có target động.

#### 2.5. Cơ chế sao lưu và khôi phục

Không duy trì file baseline riêng trong repository.

Các script thực hiện sao lưu cấu hình trước khi cập nhật, sử dụng timestamp để phân biệt các phiên bản backup.

Quy ước tên file:

```text
targets.yml.bak.YYYYMMDD_HHMMSS_microseconds
targets.yml.pre-rebuild.YYYYMMDD_HHMMSS_microseconds
```

Script `rebuild.sh` nhận đường dẫn file backup thông qua tham số.

Cấu hình được cập nhật thông qua file tạm và `os.replace()` nhằm hạn chế nguy cơ Prometheus đọc phải file đang được ghi dở.

Phiên bản cuối cùng bổ sung cơ chế bảo toàn owner, group và quyền truy cập của file cấu hình trước khi thay thế.

### 3. Xây dựng script thêm target

#### 3.1. Mục đích

Script `add-target.sh` hỗ trợ tự động bổ sung target động vào danh sách giám sát mà không cần chỉnh sửa trực tiếp file YAML.

#### 3.2. Thông tin đầu vào

| STT | Tham số | Ý nghĩa |
|---|---|---|
| 1 | IP | Địa chỉ IP target |
| 2 | PORT | Cổng dịch vụ |
| 3 | HOST | Tên máy chủ |
| 4 | SITE | Khu vực triển khai |
| 5 | RACK | Vị trí rack |
| 6 | ENVIRONMENT | Môi trường Cloud Simulation |
| 7 | ROLE | Vai trò máy chủ |

Cú pháp sử dụng trên VM1:

```bash
sudo ./scripts/add-target.sh \
    IP PORT HOST SITE RACK "Cloud Simulation" ROLE
```

#### 3.3. Xác định đường dẫn file target

Cả ba script sử dụng biến môi trường `TARGET_FILE`:

```bash
FILE="${TARGET_FILE:-/etc/prometheus/file_sd/targets.yml}"
```

Nếu không truyền biến môi trường, script sử dụng file cấu hình thực tế trên VM1.

Để kiểm thử cô lập trên VM2, có thể chỉ định đường dẫn file khác:

```bash
TARGET_FILE="/path/to/test/targets.yml" \
./scripts/add-target.sh \
192.0.2.99 9100 cloud-test-01 site-01 rack-02 \
"Cloud Simulation" webserver
```

Cơ chế này cho phép sử dụng cùng một script cho môi trường kiểm thử và môi trường triển khai.

#### 3.4. Chức năng xử lý

- Kiểm tra số lượng tham số đầu vào.
- Kiểm tra sự tồn tại của file target.
- Kiểm tra địa chỉ IP bằng thư viện `ipaddress`.
- Kiểm tra cổng dịch vụ trong phạm vi từ 1 đến 65535.
- Kiểm tra cấu trúc YAML bằng `yaml.safe_load()`.
- Kiểm tra các nhãn bắt buộc.
- Yêu cầu target thuộc môi trường Cloud Simulation.
- Không cho phép ghi đè nhãn `instance` trong danh sách target.
- Phát hiện và từ chối target trùng lặp.
- Sao lưu cấu hình trước khi cập nhật.
- Sử dụng file tạm và `os.replace()` để cập nhật cấu hình.
- Bảo toàn owner, group và quyền truy cập của file.
- Ghi nhận kết quả thực hiện vào `add-target.log`.

#### 3.5. Kết quả kiểm thử

Kiểm thử hồi quy trên VM2: 8/8 trường hợp PASS.

Kiểm thử trực tiếp trên VM1:

- Thêm thành công target `100.96.202.53:19100`.
- Prometheus phát hiện target sau 2.10 giây.
- Target chuyển sang UP sau 16.54 giây.
- Tổng số target sau khi thêm: 12/12 UP.
- File cấu hình giữ nguyên owner/group `root:prometheus` và mode `644`.
- Không cần restart Prometheus.

### 4. Xây dựng script xóa target

#### 4.1. Mục đích

Script `remove-target.sh` hỗ trợ loại bỏ target không còn cần giám sát dựa trên địa chỉ IP và cổng dịch vụ.

#### 4.2. Thông tin đầu vào

| Tham số | Ý nghĩa |
|---|---|
| IP | Địa chỉ IP target cần xóa |
| PORT | Cổng dịch vụ của target |

Cú pháp sử dụng:

```bash
sudo ./scripts/remove-target.sh IP PORT
```

#### 4.3. Chức năng xử lý

- Sử dụng đường dẫn mặc định hoặc biến môi trường `TARGET_FILE`.
- Kiểm tra số lượng tham số, địa chỉ IP và port.
- Kiểm tra cấu trúc YAML và các nhãn bắt buộc.
- Kiểm tra môi trường Cloud Simulation và không cho phép ghi đè `instance`.
- Xác định target cần xóa.
- Giữ lại các target không thuộc phạm vi xóa.
- Loại bỏ nhóm target rỗng sau khi xóa.
- Thông báo lỗi nếu target không tồn tại.
- Sao lưu cấu hình trước khi thay đổi.
- Cập nhật cấu hình thông qua file tạm.
- Bảo toàn owner, group và quyền truy cập.
- Ghi nhận kết quả vào `remove-target.log`.

#### 4.4. Kết quả kiểm thử

Kiểm thử hồi quy trên VM2: 5/5 trường hợp PASS.

Kiểm thử trực tiếp trên VM1:

- Gỡ thành công target `100.96.202.53:19100`.
- Target biến mất khỏi danh sách Prometheus sau 1.06 giây.
- Không ghi nhận cảnh báo AS-09 của target thử nghiệm trong 150.8 giây theo dõi.
- Danh sách File SD trở về `[]`.
- Hệ thống trở về trạng thái 11/11 targets UP.

### 5. Xây dựng script kiểm tra và khôi phục cấu hình

#### 5.1. Mục đích

Script `rebuild.sh` hỗ trợ kiểm tra và khôi phục cấu hình target từ file backup hợp lệ.

Sau khi loại bỏ file baseline riêng của VM2, script nhận đường dẫn backup thông qua tham số.

Cú pháp sử dụng:

```bash
sudo ./scripts/rebuild.sh /path/to/backup.yml
```

#### 5.2. Quy trình xử lý

1. Kiểm tra tham số và sự tồn tại của file backup.
2. Kiểm tra sự tồn tại của file target.
3. Kiểm tra cấu trúc YAML và các nhãn bắt buộc.
4. Kiểm tra môi trường Cloud Simulation và nhãn `instance`.
5. Kiểm tra tính hợp lệ của IP và port.
6. Phát hiện target trùng lặp.
7. Sao lưu cấu hình hiện tại trước khi khôi phục.
8. Ghi dữ liệu vào file tạm và kiểm tra lại.
9. Bảo toàn owner, group và quyền truy cập của file.
10. Sử dụng `os.replace()` để cập nhật cấu hình.
11. Ghi nhận kết quả vào `rebuild.log`.

#### 5.3. Kết quả kiểm thử

Sau review PR #58, đã sửa lỗi thụt lề trong khối Python gây `IndentationError`.

Kiểm thử hồi quy trên VM2: 8/8 trường hợp PASS, bao gồm:

- Khôi phục từ backup hợp lệ.
- Từ chối backup chứa IP không hợp lệ.
- Từ chối backup chứa port không hợp lệ.
- Từ chối backup chứa target trùng lặp.
- Từ chối backup thiếu nhãn bắt buộc.
- Từ chối backup có cấu trúc labels không hợp lệ.
- Từ chối backup ghi đè nhãn `instance`.
- Khôi phục thành công từ backup chứa danh sách rỗng `[]`.

Chức năng rebuild đã được kiểm thử trong môi trường cô lập trên VM2. Không thực hiện rebuild trực tiếp trên File SD đang hoạt động của VM1 nhằm tránh thay thế toàn bộ danh sách target của hệ thống chung khi không cần thiết.

### 6. Hoàn thiện script và kiểm thử hồi quy

#### 6.1. Các nội dung chỉnh sửa sau review

| Nội dung | Kết quả chỉnh sửa |
|---|---|
| Lỗi thụt lề trong `rebuild.sh` | Đã sửa `IndentationError` |
| Dòng trống trước shebang | Đã loại bỏ trên cả ba script |
| Shebang | `#!/bin/bash` tại dòng đầu tiên |
| Quyền thực thi trong Git | Mode `100755` |
| Đường dẫn mặc định | `/etc/prometheus/file_sd/targets.yml` |
| Đường dẫn tùy chỉnh | Hỗ trợ `TARGET_FILE` |
| Kiểm tra nhãn | Kiểm tra các nhãn bắt buộc |
| Nhãn instance | Không cho phép ghi đè |
| Quyền file | Bảo toàn owner, group và mode |

#### 6.2. Kiểm tra cú pháp

Thực hiện kiểm tra cú pháp Bash bằng `bash -n` và kiểm tra cú pháp Python nhúng trong các script bằng `ast.parse()`.

| Script | Bash | Python |
|---|---|---|
| `add-target.sh` | PASS | PASS |
| `remove-target.sh` | PASS | PASS |
| `rebuild.sh` | PASS | PASS |

#### 6.3. Kiểm thử hồi quy phiên bản cuối cùng

Kiểm thử trên VM2 sử dụng file YAML riêng thông qua biến môi trường `TARGET_FILE`, không ảnh hưởng đến cấu hình Prometheus thực tế.

| Script | Số trường hợp | Kết quả |
|---|---:|---|
| `add-target.sh` | 8 | 8/8 PASS |
| `remove-target.sh` | 5 | 5/5 PASS |
| `rebuild.sh` | 8 | 8/8 PASS |
| **Tổng cộng** | **21** | **21/21 PASS** |

Các trường hợp dữ liệu không hợp lệ trả về mã lỗi và không làm thay đổi nội dung file target, được xác minh bằng checksum.

Các trường hợp thành công được đối chiếu với nội dung YAML mong đợi.

#### 6.4. Kiểm thử bảo toàn quyền file

Tạo file target thử nghiệm trên VM2 với owner/group `root:prometheus` và mode `644`.

| Thao tác | Owner/Group sau cập nhật | Mode | Kết quả |
|---|---|---|---|
| Add | root:prometheus | 644 | PASS |
| Remove | root:prometheus | 644 | PASS |
| Rebuild | root:prometheus | 644 | PASS |

Kết quả: 3/3 trường hợp PASS.

### 7. Phối hợp tích hợp và kiểm thử trên Prometheus VM1

#### 7.1. Kiểm thử phiên bản ban đầu trong tuần 6

Trong giai đoạn thực hiện ban đầu, đã phối hợp kiểm tra:

- Trạng thái hoạt động của Prometheus.
- Danh sách target và thông tin nhãn.
- Khả năng bổ sung và loại bỏ Cloud Test.
- Khả năng lọc target theo nhãn.
- Prometheus HTTP API.
- Tính hợp lệ của cấu hình bằng `promtool check config`.

Các ảnh minh chứng ban đầu được giữ lại để phản ánh quá trình thực hiện.

Một số nhãn như `env` và giá trị `instance="vm2-webserver"` trong ảnh cũ thuộc phiên bản cấu hình trước khi PR #56 được tích hợp, không phải quy ước cấu hình cuối cùng.

#### 7.2. Kiểm thử sau khi tích hợp PR #56

Ngày 15/12/2026, PR #56 được merge vào main tại commit merge `004d822`.

Nhánh `docs/week6-vm2-target-management` được rebase thành công lên `origin/main` tại commit `5991e66`, không phát sinh conflict.

Trong đợt chỉnh sửa này, ba script được kiểm thử trên bản sao cấu trúc repository tại VM2, sử dụng file target chung.

Kết quả:

- Kiểm tra cú pháp Bash: PASS.
- Thêm target `192.0.2.99:9100`: PASS.
- Xóa target `192.0.2.99:9100`: PASS.
- File YAML trở về `[]`.
- Có backup và log tương ứng.

Đây là kết quả kiểm thử cô lập của phiên bản trung gian, trước khi chuyển sang sử dụng đường dẫn triển khai thực tế trên VM1.

#### 7.3. Chuẩn bị kiểm thử tích hợp thực tế

Trong đợt kiểm thử ngày 16–17/12/2026:

- Đồng bộ ba script đã chỉnh sửa sang VM1.
- Đối chiếu SHA256 của script giữa VM2 và VM1.
- Kiểm tra quyền thực thi và cú pháp script.
- Xác minh Prometheus sử dụng `/etc/prometheus/file_sd/targets.yml`.
- Xác minh chu kỳ làm mới File SD là 30 giây.
- Kiểm tra rule AS-09 `ScrapeTargetFailure` với thời gian `for: 2m`.
- Xác nhận trạng thái ban đầu: 11/11 targets UP, không có cảnh báo AS-09.
- Tạo backup file cấu hình thực tế và xác minh checksum.
- Thông báo các nhóm liên quan trước khi kiểm thử cảnh báo.

Trên VM2, triển khai Node Exporter tạm thời tại port `19100` phục vụ kiểm thử target có exporter.

Port `19101` không có dịch vụ lắng nghe, được sử dụng để kiểm thử target DOWN.

Node Exporter chính tại port `9100` và Heartbeat runner không bị dừng trong quá trình kiểm thử.

#### 7.4. TC-01 – Thêm target có exporter thật

Thực hiện trên VM1:

```bash
sudo env -u TARGET_FILE ./scripts/add-target.sh \
100.96.202.53 19100 cloud-pr58-test-up \
site-01 rack-02 "Cloud Simulation" webserver
```

Việc loại bỏ biến môi trường `TARGET_FILE` khỏi môi trường thực thi nhằm xác minh script sử dụng đúng đường dẫn mặc định.

| Tiêu chí | Kết quả |
|---|---|
| Thêm target thành công | PASS |
| Phát hiện target trong 30 giây | 2.10 giây – PASS |
| Target chuyển sang UP | 16.54 giây – PASS |
| Nhãn giám sát | Đúng quy ước |
| Instance | `100.96.202.53:19100` |
| Tổng target | 12/12 UP |
| Owner/Group và mode | root:prometheus, 644 |
| Prometheus | Active |

Thời gian được đo từ khi script add hoàn thành đến khi Prometheus HTTP API ghi nhận trạng thái tương ứng.

**Kết quả TC-01: PASS.**

#### 7.5. TC-02 – Gỡ target không phát sinh AS-09

Thực hiện trên VM1 khi exporter tạm vẫn đang hoạt động:

```bash
sudo env -u TARGET_FILE \
./scripts/remove-target.sh 100.96.202.53 19100
```

| Tiêu chí | Kết quả |
|---|---|
| Xóa target thành công | PASS |
| Target biến mất | 1.06 giây |
| Thời gian theo dõi AS-09 | 150.8 giây |
| AS-09 của target thử nghiệm | Không ghi nhận |
| Tổng target | 11/11 UP |
| File SD | `[]` |
| Owner/Group và mode | root:prometheus, 644 |
| Prometheus | Active |

Kết quả xác nhận thao tác loại bỏ target động đang hoạt động không phát sinh cảnh báo AS-09 của target thử nghiệm trong thời gian quan sát.

**Kết quả TC-02: PASS.**

#### 7.6. TC-03 – Thêm target không có exporter và kiểm tra AS-09

Thực hiện trên VM1:

```bash
sudo env -u TARGET_FILE ./scripts/add-target.sh \
100.96.202.53 19101 cloud-pr58-test-down \
site-01 rack-02 "Cloud Simulation" webserver
```

| Tiêu chí | Kết quả |
|---|---|
| Thêm target thành công | PASS |
| Target DOWN | PASS |
| AS-09 Pending | PASS |
| AS-09 Firing | PASS |
| Thời gian từ khi add hoàn thành đến khi ghi nhận firing | 136.89 giây |
| Telegram nhận cảnh báo | Thành công |
| Tổng target | 12 |
| Target UP | 11 |
| Target DOWN | 1 |
| Owner/Group và mode | root:prometheus, 644 |
| Prometheus | Active |

Kết quả xác nhận Prometheus phát hiện target không có exporter và kích hoạt cảnh báo AS-09 theo rule hiện hành.

**Kết quả TC-03: PASS.**

#### 7.7. Dọn dẹp và khôi phục hệ thống

Sau khi kiểm thử AS-09, thực hiện gỡ target DOWN:

```bash
sudo env -u TARGET_FILE \
./scripts/remove-target.sh 100.96.202.53 19101
```

| Nội dung kiểm tra | Kết quả |
|---|---|
| Target DOWN được loại bỏ | PASS |
| Thời gian target biến mất | 5.33 giây |
| Thời gian hoàn tất cleanup | 25.54 giây |
| AS-09 của target thử nghiệm | Đã được giải quyết |
| Telegram resolved | Đã nhận thông báo |
| Tổng target | 11/11 UP |
| Target DOWN | 0 |
| File SD | `[]` |
| Checksum trước và sau test | Trùng khớp |
| Owner/Group và mode | root:prometheus, 644 |
| Prometheus | Active |

SHA256 của file cấu hình trước và sau kiểm thử:

```text
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570
```

Sau khi xác minh target thử nghiệm đã được loại bỏ khỏi Prometheus, dừng Node Exporter tạm trên VM2.

Kết quả kiểm tra cuối cùng:

- Exporter tạm: inactive.
- Port `19100` và `19101`: không còn dịch vụ lắng nghe.
- Node Exporter chính: active.
- Heartbeat runner: active.
- Prometheus tiếp tục thu thập metrics từ VM2.
- Truy vấn `up{job="node",instance="100.96.202.53:9100"}` trả về giá trị `1`.

Không thực hiện restart Prometheus hoặc thay đổi alert rule trong quá trình kiểm thử tích hợp.

## III. KẾT QUẢ ĐẠT ĐƯỢC

### 1. Về chuẩn hóa nhãn và File Service Discovery

- Chuẩn hóa bộ nhãn `host`, `site`, `rack`, `environment`, `role`.
- Phân biệt VM cố định với target động Cloud Simulation.
- Không ghi đè nhãn `instance`.
- Loại bỏ file target và baseline riêng của VM2 khỏi repository.
- Sử dụng một nguồn quản lý target động chung.
- Hỗ trợ thao tác trực tiếp trên file cấu hình thực tế của Prometheus thông qua đường dẫn mặc định.
- Hỗ trợ kiểm thử cô lập bằng biến môi trường `TARGET_FILE`.

### 2. Về tự động hóa quản lý target

| Script | Chức năng chính |
|---|---|
| `add-target.sh` | Thêm target, kiểm tra dữ liệu và target trùng lặp |
| `remove-target.sh` | Xóa target, kiểm tra dữ liệu và sao lưu cấu hình |
| `rebuild.sh` | Kiểm tra và khôi phục cấu hình từ backup |

Ba script đã được chỉnh sửa theo feedback PR #58, kiểm tra cú pháp Bash và Python, cấp quyền thực thi, bổ sung kiểm tra nhãn và bảo toàn quyền file.

### 3. Tổng hợp kết quả kiểm thử

| STT | Nội dung kiểm thử | Kết quả |
|---|---|---|
| 1 | Kiểm tra cú pháp Bash | 3/3 PASS |
| 2 | Kiểm tra cú pháp Python | 3/3 PASS |
| 3 | Kiểm thử hồi quy add/remove/rebuild | 21/21 PASS |
| 4 | Kiểm thử bảo toàn quyền file | 3/3 PASS |
| 5 | Đồng bộ script giữa VM2 và VM1 | SHA256 trùng khớp |
| 6 | Add target có exporter | PASS |
| 7 | Phát hiện target trong 30 giây | 2.10 giây |
| 8 | Target chuyển sang UP | 16.54 giây |
| 9 | Remove target | 1.06 giây |
| 10 | Không phát sinh AS-09 khi gỡ target UP | PASS |
| 11 | Add target không có exporter | PASS |
| 12 | AS-09 chuyển Pending và Firing | PASS |
| 13 | Thời gian ghi nhận AS-09 Firing | 136.89 giây |
| 14 | Telegram nhận cảnh báo firing và resolved | PASS |
| 15 | Gỡ target DOWN và giải quyết AS-09 | PASS |
| 16 | Khôi phục cấu hình ban đầu | SHA256 trùng khớp |
| 17 | Dọn dẹp exporter tạm | PASS |
| 18 | Trạng thái hệ thống sau kiểm thử | 11/11 targets UP |

### 4. Phạm vi và giới hạn kiểm thử

- Các target Cloud Simulation được mô phỏng bằng endpoint thử nghiệm trên VM2, không phải tài nguyên Cloud được cấp phát thực tế.
- Chức năng rebuild được kiểm thử trong môi trường cô lập, chưa thực hiện trên file cấu hình đang hoạt động của VM1.
- Các số liệu thời gian tích hợp là kết quả đo trong phiên kiểm thử ngày 16–17/12/2026.
- Kết quả kiểm thử không bao gồm trường hợp nhiều tiến trình đồng thời chỉnh sửa file target.

## IV. HÌNH ẢNH MINH CHỨNG

Tổng cộng 49 ảnh minh chứng, được phân chia theo ba đợt thực hiện và kiểm thử.

### 1. Minh chứng cấu hình File SD và baseline ban đầu

Thư mục: `infra/evidence/12-12-2026/`.

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 01 | [01-vm2-week6-targets-yaml-labels.png](../../infra/evidence/12-12-2026/01-vm2-week6-targets-yaml-labels.png) | Cấu hình target và nhãn ban đầu |
| 02 | [02-vm2-week6-baseline.png](../../infra/evidence/12-12-2026/02-vm2-week6-baseline.png) | Kiểm tra baseline ban đầu |

### 2. Minh chứng xây dựng và kiểm thử Shell Script ban đầu

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 03 | [03-vm2-week6-add-target.png](../../infra/evidence/12-12-2026/03-vm2-week6-add-target.png) | Script thêm target |
| 04 | [04-vm2-week6-remove-target.png](../../infra/evidence/12-12-2026/04-vm2-week6-remove-target.png) | Script xóa target |
| 05 | [05-vm2-week6-rebuild-validation.png](../../infra/evidence/12-12-2026/05-vm2-week6-rebuild-validation.png) | Kiểm tra script rebuild |
| 06 | [06-vm2-week6-invalid-ip-test.png](../../infra/evidence/12-12-2026/06-vm2-week6-invalid-ip-test.png) | IP không hợp lệ |
| 07 | [07-vm2-week6-invalid-port-test.png](../../infra/evidence/12-12-2026/07-vm2-week6-invalid-port-test.png) | Port không hợp lệ |
| 08 | [08-vm2-week6-duplicate-target-test.png](../../infra/evidence/12-12-2026/08-vm2-week6-duplicate-target-test.png) | Target trùng lặp |
| 09 | [09-vm2-week6-rebuild-success.png](../../infra/evidence/12-12-2026/09-vm2-week6-rebuild-success.png) | Rebuild thành công |
| 10 | [10-vm2-week6-add-target-success.png](../../infra/evidence/12-12-2026/10-vm2-week6-add-target-success.png) | Add target thành công |
| 11 | [11-vm2-week6-remove-target-success.png](../../infra/evidence/12-12-2026/11-vm2-week6-remove-target-success.png) | Remove target thành công |
| 12 | [12-vm2-rebuild-backup-log.png](../../infra/evidence/12-12-2026/12-vm2-rebuild-backup-log.png) | Backup và log rebuild |

### 3. Minh chứng tích hợp và kiểm tra VM1 ban đầu

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 13 | [13-vm1-prometheus-file-sd-add-cloud-target.png](../../infra/evidence/12-12-2026/13-vm1-prometheus-file-sd-add-cloud-target.png) | Bổ sung Cloud Test |
| 14 | [14-vm1-prometheus-file-sd-remove-cloud-target.png](../../infra/evidence/12-12-2026/14-vm1-prometheus-file-sd-remove-cloud-target.png) | Loại bỏ Cloud Test |
| 15 | [15-filter-target-by-site.png](../../infra/evidence/12-12-2026/15-filter-target-by-site.png) | Lọc theo site |
| 16 | [16-filter-target-by-role.png](../../infra/evidence/12-12-2026/16-filter-target-by-role.png) | Lọc theo role |
| 17 | [17-filter-target-by-rack.png](../../infra/evidence/12-12-2026/17-filter-target-by-rack.png) | Lọc theo rack |
| 18 | [18-filter-target-by-environment.png](../../infra/evidence/12-12-2026/18-filter-target-by-environment.png) | Lọc theo nhãn env trong cấu hình cũ |
| 19 | [19-filter-target-by-instance.png](../../infra/evidence/12-12-2026/19-filter-target-by-instance.png) | Lọc theo instance trong cấu hình cũ |
| 20 | [20-prometheus-api-file-sd-targets-verification.png](../../infra/evidence/12-12-2026/20-prometheus-api-file-sd-targets-verification.png) | Kiểm tra Prometheus HTTP API |
| 21 | [21-cloud-provisioning.png](../../infra/evidence/12-12-2026/21-cloud-provisioning.png) | Mô phỏng bổ sung target Cloud |
| 22 | [22-vm1-prometheus-promtool-check-config.png](../../infra/evidence/12-12-2026/22-vm1-prometheus-promtool-check-config.png) | Kiểm tra cấu hình bằng promtool |

### 4. Minh chứng kiểm thử sau review lần 1 – 15/12/2026

Thư mục: `infra/evidence/15-12-2026-week6-fix/`.

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 23 | [23-vm2-add-target-shared-file-sd.png](../../infra/evidence/15-12-2026-week6-fix/23-vm2-add-target-shared-file-sd.png) | Add target trên bản sao file chung |
| 24 | [24-vm2-remove-target-shared-file-sd.png](../../infra/evidence/15-12-2026-week6-fix/24-vm2-remove-target-shared-file-sd.png) | Remove target trên bản sao file chung |

### 5. Minh chứng kiểm thử sau review lần 2 – 16–17/12/2026

Thư mục: `infra/evidence/16-12-2026-pr58-review/`.

#### 5.1. Kiểm thử script trên VM2

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 01 | [01-vm2-pr58-script-permissions-bash-syntax.png](../../infra/evidence/16-12-2026-pr58-review/01-vm2-pr58-script-permissions-bash-syntax.png) | Quyền thực thi và cú pháp Bash |
| 02 | [02-vm2-pr58-add-target-custom-path.png](../../infra/evidence/16-12-2026-pr58-review/02-vm2-pr58-add-target-custom-path.png) | Add target với TARGET_FILE |
| 03 | [03-vm2-pr58-add-target-validation.png](../../infra/evidence/16-12-2026-pr58-review/03-vm2-pr58-add-target-validation.png) | Kiểm tra dữ liệu add |
| 04 | [04-vm2-pr58-add-target-label-validation.png](../../infra/evidence/16-12-2026-pr58-review/04-vm2-pr58-add-target-label-validation.png) | Kiểm tra nhãn khi add |
| 05 | [05-vm2-pr58-remove-target-custom-path.png](../../infra/evidence/16-12-2026-pr58-review/05-vm2-pr58-remove-target-custom-path.png) | Remove target với TARGET_FILE |
| 06 | [06-vm2-pr58-remove-target-validation.png](../../infra/evidence/16-12-2026-pr58-review/06-vm2-pr58-remove-target-validation.png) | Kiểm tra dữ liệu remove |
| 07 | [07-vm2-pr58-rebuild-valid-backup.png](../../infra/evidence/16-12-2026-pr58-review/07-vm2-pr58-rebuild-valid-backup.png) | Rebuild từ backup hợp lệ |
| 08 | [08-vm2-pr58-rebuild-invalid-backup-validation.png](../../infra/evidence/16-12-2026-pr58-review/08-vm2-pr58-rebuild-invalid-backup-validation.png) | Từ chối backup không hợp lệ |
| 09 | [09-vm2-pr58-rebuild-empty-baseline.png](../../infra/evidence/16-12-2026-pr58-review/09-vm2-pr58-rebuild-empty-baseline.png) | Rebuild từ danh sách rỗng |

#### 5.2. Chuẩn bị và xác minh môi trường tích hợp

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 10 | [10-vm1-pr58-as09-rule-before-test.png](../../infra/evidence/16-12-2026-pr58-review/10-vm1-pr58-as09-rule-before-test.png) | Kiểm tra rule AS-09 |
| 11 | [11-vm1-pr58-all-targets-up-before-test.png](../../infra/evidence/16-12-2026-pr58-review/11-vm1-pr58-all-targets-up-before-test.png) | Trạng thái 11/11 UP trước test |
| 12 | [12-vm2-pr58-temporary-exporter-verification.png](../../infra/evidence/16-12-2026-pr58-review/12-vm2-pr58-temporary-exporter-verification.png) | Xác minh exporter tạm |
| 13 | [13-vm1-pr58-exporter-connectivity-and-file-permissions.png](../../infra/evidence/16-12-2026-pr58-review/13-vm1-pr58-exporter-connectivity-and-file-permissions.png) | Kết nối exporter và quyền file |
| 14 | [14-vm2-pr58-file-ownership-preservation.png](../../infra/evidence/16-12-2026-pr58-review/14-vm2-pr58-file-ownership-preservation.png) | Bảo toàn quyền file 3/3 PASS |
| 15 | [15-vm2-pr58-final-regression-tests.png](../../infra/evidence/16-12-2026-pr58-review/15-vm2-pr58-final-regression-tests.png) | Kiểm thử hồi quy 21/21 PASS |
| 16 | [16-vm1-pr58-script-deployment-verification.png](../../infra/evidence/16-12-2026-pr58-review/16-vm1-pr58-script-deployment-verification.png) | Đồng bộ và xác minh script trên VM1 |
| 17 | [17-vm1-pr58-live-target-backup-verification.png](../../infra/evidence/16-12-2026-pr58-review/17-vm1-pr58-live-target-backup-verification.png) | Backup cấu hình thực tế |
| 18 | [18-vm1-pr58-pre-integration-test-verification.png](../../infra/evidence/16-12-2026-pr58-review/18-vm1-pr58-pre-integration-test-verification.png) | Kiểm tra điều kiện trước tích hợp |

#### 5.3. Kiểm thử tích hợp và khôi phục hệ thống

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 19 | [19-vm1-pr58-live-add-target-discovery.png](../../infra/evidence/16-12-2026-pr58-review/19-vm1-pr58-live-add-target-discovery.png) | TC-01: Add target, discovery 2.10s |
| 20 | [20-vm1-pr58-live-remove-target-no-as09.png](../../infra/evidence/16-12-2026-pr58-review/20-vm1-pr58-live-remove-target-no-as09.png) | TC-02: Remove target, không AS-09 |
| 21 | [21-vm1-pr58-live-down-target-as09-firing.png](../../infra/evidence/16-12-2026-pr58-review/21-vm1-pr58-live-down-target-as09-firing.png) | TC-03: AS-09 Firing |
| 22 | [22-telegram-pr58-as09-test-alert.png](../../infra/evidence/16-12-2026-pr58-review/22-telegram-pr58-as09-test-alert.png) | Telegram nhận cảnh báo |
| 23 | [23-vm1-pr58-as09-cleanup-and-config-restoration.png](../../infra/evidence/16-12-2026-pr58-review/23-vm1-pr58-as09-cleanup-and-config-restoration.png) | Gỡ target DOWN và khôi phục cấu hình |
| 24 | [24-telegram-pr58-as09-resolved.png](../../infra/evidence/16-12-2026-pr58-review/24-telegram-pr58-as09-resolved.png) | Telegram thông báo resolved |
| 25 | [25-vm2-pr58-temporary-exporter-cleanup.png](../../infra/evidence/16-12-2026-pr58-review/25-vm2-pr58-temporary-exporter-cleanup.png) | Dọn dẹp exporter tạm và xác minh VM2 |

## V. ĐÁNH GIÁ VÀ KẾT LUẬN

Trong tuần 6, đã nghiên cứu và xây dựng cơ chế quản lý target động bằng Prometheus File Service Discovery, hoàn thiện ba script `add-target.sh`, `remove-target.sh` và `rebuild.sh`.

Sau các đợt review tại PR #58, đã chuẩn hóa nguồn quản lý target chung, loại bỏ các file cấu hình riêng của VM2, sửa lỗi cú pháp, cấp quyền thực thi và bổ sung khả năng sử dụng trực tiếp file cấu hình thực tế của Prometheus trên VM1.

Phiên bản cuối cùng đạt 21/21 trường hợp kiểm thử hồi quy và 3/3 trường hợp kiểm thử bảo toàn quyền file trên VM2.

Kiểm thử tích hợp thực tế trên VM1 đạt 3/3 trường hợp theo yêu cầu review. Prometheus phát hiện target mới sau 2.10 giây, loại bỏ target đang hoạt động sau 1.06 giây mà không ghi nhận AS-09 trong thời gian quan sát, đồng thời phát sinh AS-09 đối với target không có exporter sau 136.89 giây.

Cảnh báo firing và resolved được ghi nhận qua Telegram. Sau kiểm thử, file cấu hình được khôi phục về trạng thái ban đầu với checksum trùng khớp, exporter tạm được dừng và hệ thống duy trì 11/11 targets UP.

Kết quả xác nhận cơ chế quản lý target động đáp ứng các yêu cầu chức năng và kiểm thử tích hợp được giao, hỗ trợ bổ sung và thu hồi target Cloud Simulation mà không cần restart Prometheus.

Mã nguồn, tài liệu và hình ảnh minh chứng được chuẩn bị để cập nhật vào PR #58 phục vụ review và tích hợp chung của nhóm.