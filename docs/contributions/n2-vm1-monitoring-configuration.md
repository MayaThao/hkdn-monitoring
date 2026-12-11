# BÁO CÁO CÔNG VIỆC TUẦN 6

# VM1 – MÁY CHỦ GIÁM SÁT (MONITORING SERVER)

## 1. Thông tin chung

| Nội dung          | Thông tin                                                                                |
| ----------------- | ---------------------------------------------------------------------------------------- |
| Dự án             | N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và Trung tâm dữ liệu                    |
| Nhóm              | Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm                                       |
| Công việc         | SCRUM-82 – Tích hợp Prometheus File SD và xây dựng script triển khai môi trường giám sát |
| Thành viên        | Chung Tiểu Phi                                                                           |
| Máy chủ phụ trách | VM1 – Monitoring Server (`vm1-monitoring`)                                               |
| Phạm vi giám sát  | VM1 – Monitoring Server, VM2 – Web Server, VM3 – Database Server                         |
| Thời gian         | Tuần 6                                                                                   |

## 2. Mục tiêu thực hiện

Trong tuần 6, công việc tập trung vào việc hoàn thiện cấu hình giám sát tập trung trên VM1, tích hợp cơ chế File Service Discovery (File SD) vào Prometheus và xây dựng script hỗ trợ kiểm tra, triển khai cấu hình.

Các mục tiêu chính:

- Rà soát cấu hình Prometheus hiện tại và chuẩn hóa cấu trúc cấu hình phục vụ giám sát.
- Tích hợp File SD để quản lý danh sách các target giám sát thông qua tệp cấu hình riêng.
- Xây dựng và kiểm tra script `setup-monitoring.sh` nhằm hỗ trợ kiểm tra, triển khai và sao lưu cấu hình.
- Kiểm tra trạng thái hoạt động của Prometheus sau khi triển khai.
- Kiểm tra các target và dữ liệu giám sát liên quan đến VM1, VM2 và VM3.
- Rà soát cấu hình Alert Rules và trạng thái các cảnh báo đã được Prometheus nạp.
- Tổng hợp kết quả và lưu trữ minh chứng phục vụ báo cáo.

## 3. Môi trường và phạm vi phụ trách

### 3.1. Môi trường thực hiện

| Thành phần                | Thông tin               |
| ------------------------- | ----------------------- |
| Máy chủ thực hiện         | VM1 – Monitoring Server |
| Hostname                  | `vm1-monitoring`        |
| Hệ điều hành              | Ubuntu Server           |
| Công cụ giám sát          | Prometheus              |
| Công cụ kiểm tra cấu hình | `promtool`              |
| Công cụ quản lý dịch vụ   | `systemctl`             |
| Cơ chế phát hiện target   | File Service Discovery  |
| Script triển khai         | `setup-monitoring.sh`   |

### 3.2. Phạm vi giám sát

VM1 đóng vai trò máy chủ giám sát trung tâm, thực hiện thu thập và quản lý dữ liệu giám sát từ các máy chủ trong hệ thống.

| Máy chủ                | Vai trò           | Phạm vi                                                           |
| ---------------------- | ----------------- | ----------------------------------------------------------------- |
| VM1 – `vm1-monitoring` | Monitoring Server | Chạy Prometheus và quản lý cấu hình giám sát                      |
| VM2 – `vm2-webserver`  | Web Server        | Được đưa vào phạm vi giám sát và kiểm tra kết nối                 |
| VM3 – `vm3-database`   | Database Server   | Được đưa vào phạm vi giám sát, kiểm tra MySQL Exporter và kết nối |

### 3.3. Phân công công việc

**Phần công việc phụ trách của Chung Tiểu Phi:**

- Rà soát và chuẩn hóa cấu hình Prometheus trên VM1.
- Tích hợp cấu hình File SD vào Prometheus.
- Xây dựng, kiểm tra và triển khai script `setup-monitoring.sh`.
- Kiểm tra cấu hình trước và sau khi triển khai.
- Kiểm tra trạng thái dịch vụ Prometheus, target và dữ liệu giám sát.
- Rà soát cấu hình Alert Rules và kết quả nạp cảnh báo.
- Tổng hợp kết quả và chuẩn bị tài liệu minh chứng.

**Phần công việc phối hợp với Sương:**

- Thống nhất quy ước nhãn và cấu trúc dữ liệu target.
- Phối hợp kiểm tra khả năng giám sát các máy chủ trong hệ thống.
- Đối chiếu kết quả kết nối và trạng thái target giữa các máy chủ.
- Phối hợp kiểm thử các nội dung liên quan đến quản lý target và mô phỏng tài nguyên Cloud.

Các nội dung về script thêm/xóa target động và kiểm thử mô phỏng tài nguyên Cloud thuộc phần công việc được phân công cho Sương, không gộp thành phần triển khai trực tiếp của Chung Tiểu Phi.

## 4. Nội dung công việc đã thực hiện

### 4.1. Rà soát cấu hình Prometheus

Tiến hành kiểm tra cấu hình Prometheus hiện tại trên VM1 nhằm bảo đảm cấu trúc cấu hình thống nhất và phù hợp với phạm vi giám sát của hệ thống.

Các nội dung rà soát:

- Kiểm tra cấu trúc tệp cấu hình Prometheus.
- Kiểm tra các job giám sát và target tương ứng.
- Kiểm tra quy ước nhãn nhận diện máy chủ.
- Kiểm tra cấu hình tích hợp File SD.
- Kiểm tra sự tồn tại và khả năng sử dụng của các tệp cấu hình liên quan.
- Kiểm tra cấu hình trước khi triển khai lên hệ thống.

Cấu hình được kiểm tra bằng `promtool` để phát hiện lỗi cú pháp và lỗi cấu hình trước khi áp dụng.

Kết quả: Cấu hình Prometheus vượt qua bước kiểm tra bằng `promtool`, đủ điều kiện để thực hiện triển khai theo quy trình.

### 4.2. Tích hợp File Service Discovery

Thực hiện tích hợp File Service Discovery vào Prometheus để quản lý danh sách target thông qua tệp cấu hình riêng.

Các nội dung thực hiện:

- Bổ sung cấu hình File SD trong `prometheus.yml`.
- Tổ chức tệp target riêng trong thư mục `file_sd`.
- Chuẩn hóa cấu trúc target và nhãn nhận diện máy chủ.
- Kiểm tra cấu hình đường dẫn File SD trong Prometheus.
- Kiểm tra trạng thái target sau khi Prometheus nạp cấu hình.

Việc sử dụng File SD giúp tách danh sách target khỏi cấu hình job chính, thuận tiện hơn cho việc quản lý và cập nhật danh sách máy chủ giám sát.

Kết quả: Prometheus đã tích hợp cấu hình File SD và ghi nhận các target thuộc phạm vi giám sát. Các minh chứng về cấu hình, nhãn target và trạng thái target được lưu tại thư mục minh chứng.

### 4.3. Xây dựng script `setup-monitoring.sh`

Xây dựng script `setup-monitoring.sh` nhằm hỗ trợ chuẩn hóa quy trình kiểm tra và triển khai môi trường Prometheus trên VM1.

Script hỗ trợ các chế độ chính:

| Tham số    | Chức năng                                     |
| ---------- | --------------------------------------------- |
| `--help`   | Hiển thị hướng dẫn sử dụng                    |
| `--check`  | Kiểm tra cấu hình và các thành phần cần thiết |
| `--deploy` | Thực hiện quy trình triển khai cấu hình       |

Các nội dung xử lý chính của script:

- Kiểm tra quyền thực thi và các lệnh cần thiết.
- Kiểm tra sự tồn tại của các tệp cấu hình nguồn.
- Kiểm tra cấu hình Prometheus trước khi triển khai.
- Sao lưu cấu hình hiện tại trước khi thay thế.
- Triển khai các tệp cấu hình vào vị trí tương ứng.
- Kiểm tra lại cấu hình sau khi triển khai.
- Tải lại dịch vụ Prometheus để áp dụng cấu hình.
- Hạn chế ghi đè ngoài phạm vi đối với tệp `/etc/prometheus/alert_rules.yml`.

Script giúp giảm thao tác cấu hình thủ công và hỗ trợ thực hiện quy trình triển khai nhất quán hơn.

### 4.4. Kiểm tra và triển khai cấu hình

Thực hiện kiểm tra script trước khi triển khai nhằm hạn chế rủi ro gây ảnh hưởng đến dịch vụ Prometheus đang hoạt động.

Quy trình thực hiện:

1. Kiểm tra nội dung và cú pháp script.
2. Chạy chế độ `--help` để kiểm tra hướng dẫn sử dụng.
3. Chạy chế độ `--check` để kiểm tra cấu hình và các thành phần cần thiết.
4. Chạy chế độ `--deploy` để triển khai cấu hình.
5. Kiểm tra trạng thái dịch vụ Prometheus sau triển khai.
6. Kiểm tra danh sách target trên Prometheus.
7. Chạy lại quy trình triển khai để kiểm tra tính idempotent.

Kết quả kiểm tra:

- Chế độ `--check` thực hiện kiểm tra thành công.
- Chế độ `--deploy` thực hiện triển khai thành công.
- Cấu hình được sao lưu trước khi triển khai.
- Dịch vụ Prometheus hoạt động sau triển khai.
- Các target trong phạm vi kiểm tra đều ở trạng thái UP, tổng cộng 10/10 target.
- Khi chạy lại quy trình triển khai, script ghi nhận không có thay đổi cần áp dụng.

Kết quả trên cho thấy quy trình triển khai có thể thực hiện lại mà không tạo ra thay đổi không cần thiết khi cấu hình không thay đổi.

### 4.5. Kiểm tra sao lưu và cơ chế rollback

Trong quá trình triển khai, script thực hiện sao lưu cấu hình hiện tại trước khi áp dụng cấu hình mới nhằm hỗ trợ khôi phục khi phát sinh lỗi.

Các nội dung đã kiểm tra:

- Kiểm tra sự tồn tại của các tệp sao lưu.
- Rà soát cơ chế khôi phục cấu hình trong script.
- Kiểm tra nội dung xử lý liên quan đến rollback.

**Lưu ý về trạng thái kiểm thử:** Đã kiểm tra cơ chế và nội dung xử lý rollback, nhưng chưa thực hiện một lần rollback thực tế trên hệ thống đang hoạt động. Vì vậy, chưa kết luận rằng quy trình khôi phục đã được kiểm chứng đầy đủ trong điều kiện vận hành thực tế.

### 4.6. Kiểm tra kết nối và dữ liệu giám sát

Thực hiện kiểm tra khả năng giám sát các máy chủ trong hệ thống từ VM1.

Các nội dung kiểm tra gồm:

- Kiểm tra trạng thái target trên giao diện Prometheus.
- Kiểm tra dữ liệu giám sát được thu thập từ các exporter.
- Kiểm tra dữ liệu `mysql_up` liên quan đến MySQL Exporter trên VM3.
- Kiểm tra kết nối ICMP và TCP/HTTP liên quan đến VM2 và VM3.
- Đối chiếu trạng thái target trước và sau khi triển khai cấu hình.

Kết quả: Các minh chứng ghi nhận trạng thái kiểm tra kết nối và dữ liệu exporter liên quan đến VM2, VM3. Trên Prometheus, tổng số target được kiểm tra sau triển khai là 10/10 target ở trạng thái UP.

### 4.7. Kiểm tra Alert Rules

Tiến hành rà soát cấu hình cảnh báo và trạng thái các rule được Prometheus nạp.

Các nội dung kiểm tra:

- Kiểm tra tính hợp lệ của cấu hình Alert Rules.
- Kiểm tra trạng thái nạp các rule trên Prometheus.
- Kiểm tra trạng thái hoạt động của các rule.
- Đối chiếu kết quả hiển thị trên giao diện Prometheus.

Kết quả: Có minh chứng về quá trình kiểm tra cấu hình Alert Rules, danh sách rule đã được nạp và trạng thái rule trên Prometheus.

## 5. Quy trình kiểm tra và triển khai

Quy trình thực hiện được tổ chức theo thứ tự nhằm hạn chế rủi ro khi thay đổi cấu hình trên VM1.

| Bước | Nội dung                                   | Kết quả                                    |
| ---- | ------------------------------------------ | ------------------------------------------ |
| 1    | Rà soát cấu hình nguồn                     | Hoàn thành                                 |
| 2    | Kiểm tra cấu hình bằng `promtool`          | Thành công                                 |
| 3    | Kiểm tra script bằng `--help`              | Thành công                                 |
| 4    | Chạy `setup-monitoring.sh --check`         | Thành công                                 |
| 5    | Chạy `setup-monitoring.sh --deploy`        | Thành công                                 |
| 6    | Kiểm tra tệp sao lưu                       | Có minh chứng                              |
| 7    | Kiểm tra dịch vụ Prometheus sau triển khai | Hoạt động                                  |
| 8    | Kiểm tra trạng thái target                 | 10/10 target UP                            |
| 9    | Chạy lại để kiểm tra idempotency           | Không phát sinh thay đổi cần áp dụng       |
| 10   | Rà soát cơ chế rollback                    | Đã rà soát, chưa kiểm thử rollback thực tế |

## 6. Kết quả đạt được

Sau quá trình thực hiện, các nội dung chính đạt được như sau:

| STT | Nội dung                                      | Kết quả                       |
| --- | --------------------------------------------- | ----------------------------- |
| 1   | Rà soát cấu hình Prometheus                   | Hoàn thành                    |
| 2   | Kiểm tra cấu hình bằng `promtool`             | Thành công                    |
| 3   | Tích hợp File SD                              | Đã tích hợp và có minh chứng  |
| 4   | Chuẩn hóa cấu hình target và nhãn             | Có minh chứng                 |
| 5   | Xây dựng script `setup-monitoring.sh`         | Hoàn thành                    |
| 6   | Kiểm tra chế độ `--help` và `--check`         | Thành công                    |
| 7   | Triển khai bằng `--deploy`                    | Thành công                    |
| 8   | Sao lưu cấu hình trước triển khai             | Có minh chứng                 |
| 9   | Kiểm tra dịch vụ Prometheus sau triển khai    | Hoạt động                     |
| 10  | Kiểm tra target sau triển khai                | 10/10 target UP               |
| 11  | Kiểm tra tính idempotent                      | Thành công                    |
| 12  | Rà soát cơ chế rollback                       | Đã rà soát, chưa chạy thực tế |
| 13  | Kiểm tra cấu hình và trạng thái Alert Rules   | Có minh chứng                 |
| 14  | Kiểm tra kết nối và dữ liệu giám sát VM2, VM3 | Có minh chứng                 |

### 6.1. Kết quả nổi bật

- Hoàn thiện tích hợp File SD vào cấu hình Prometheus.
- Xây dựng script hỗ trợ kiểm tra và triển khai cấu hình.
- Thực hiện triển khai cấu hình trên VM1 và kiểm tra trạng thái dịch vụ sau triển khai.
- Ghi nhận 10/10 target ở trạng thái UP trong lần kiểm tra sau triển khai.
- Kiểm tra tính idempotent, xác nhận lần chạy tiếp theo không tạo thay đổi khi cấu hình không đổi.
- Có tệp sao lưu phục vụ quá trình khôi phục cấu hình.
- Có minh chứng về kiểm tra cấu hình và trạng thái Alert Rules.

### 6.2. Nội dung còn hạn chế

- Chưa thực hiện rollback thực tế để kiểm chứng toàn bộ quy trình khôi phục trong môi trường đang hoạt động.
- Cần tiếp tục kiểm tra khả năng cập nhật target khi nội dung File SD thay đổi trong các tình huống vận hành khác nhau.
- Cần tiếp tục phối hợp kiểm tra tính nhất quán giữa quy ước nhãn, dữ liệu target và các script quản lý target động.

## 7. Minh chứng hình ảnh

Các minh chứng được lưu trong thư mục Google Drive:

[Thư mục minh chứng Week 6 – N4.7](https://drive.google.com/drive/folders/1a10NI2Sg8o-_HG1fKw7sDhfpFLFuWkNE)

### 7.1. Cấu hình và trạng thái Prometheus

| STT | Tên minh chứng                              | Nội dung                                     |
| --- | ------------------------------------------- | -------------------------------------------- |
| 01  | `01-prometheus-service-status.png`          | Trạng thái dịch vụ Prometheus                |
| 02  | `02-prometheus-current-config-1.png`        | Nội dung cấu hình Prometheus (phần 1)        |
| 03  | `03-prometheus-current-config-2.png`        | Nội dung cấu hình Prometheus (phần 2)        |
| 04  | `04-prometheus-config-validation.png`       | Kết quả kiểm tra cấu hình Prometheus         |
| 05  | `05-prometheus-service-after-restart.png`   | Trạng thái Prometheus sau khi khởi động lại  |
| 06  | `06-prometheus-file-sd-targets-up.png`      | Trạng thái target File SD                    |
| 07  | `07-prometheus-file-sd-up-metrics.png`      | Dữ liệu metrics liên quan đến target File SD |
| 08  | `08-vm1-prometheus-targets-integration.png` | Kết quả tích hợp target trên Prometheus      |

### 7.2. Kiểm tra kết nối và exporter trên các máy chủ

| STT | Tên minh chứng                          | Nội dung                                         |
| --- | --------------------------------------- | ------------------------------------------------ |
| 09  | `09-vm3-blackbox-icmp-tcp-success.png`  | Kết quả kiểm tra ICMP và TCP đối với VM3         |
| 10  | `10-vm3-mysql-bind-address.png`         | Cấu hình bind-address của MySQL trên VM3         |
| 11  | `11-vm3-mysql-exporter-mysql-up.png`    | Metric `mysql_up` của MySQL Exporter trên VM3    |
| 12  | `12-vm3-firewall-default-policy.png`    | Chính sách mặc định của firewall trên VM3        |
| 13  | `13-vm2-blackbox-icmp-http-success.png` | Kết quả kiểm tra ICMP và HTTP đối với VM2        |
| 14  | `14-vm3-exporter-firewall-rules.png`    | Quy tắc firewall liên quan đến exporter trên VM3 |
| 27  | `27-vm3-mysql-firewall-rules.png`       | Quy tắc firewall liên quan đến MySQL trên VM3    |

### 7.3. Triển khai, sao lưu và kiểm tra script

| STT | Tên minh chứng                               | Nội dung                             |
| --- | -------------------------------------------- | ------------------------------------ |
| 15  | `15-vm1-prometheus-targets-after-deploy.png` | Trạng thái target sau khi triển khai |
| 16  | `16-vm1-prometheus-backup-files.png`         | Các tệp sao lưu cấu hình             |
| 17  | `17-setup-monitoring-script-rollback.png`    | Nội dung xử lý rollback trong script |
| 18  | `18-setup-monitoring-idempotency-test.png`   | Kết quả kiểm tra tính idempotent     |

### 7.4. Cấu hình File SD và Alert Rules

| STT | Tên minh chứng                                  | Nội dung                                     |
| --- | ----------------------------------------------- | -------------------------------------------- |
| 19  | `19-prometheus-source-config-jobs.png`          | Cấu hình các job trong Prometheus            |
| 20  | `20-file-sd-target-labels.png`                  | Cấu trúc target và nhãn trong File SD        |
| 21  | `21-prometheus-file-sd-config.png`              | Cấu hình tích hợp File SD                    |
| 22  | `22-prometheus-service-active-after-deploy.png` | Trạng thái dịch vụ Prometheus sau triển khai |
| 23  | `23-prometheus-alert-rules-validation.png`      | Kết quả kiểm tra cấu hình Alert Rules        |
| 24  | `24-prometheus-loaded-alert-rules.png`          | Danh sách Alert Rules đã được nạp            |
| 25  | `25-prometheus-alert-rule-states.png`           | Trạng thái các Alert Rules                   |

### 7.5. Hướng dẫn sử dụng script

| STT | Tên minh chứng                         | Nội dung                                |
| --- | -------------------------------------- | --------------------------------------- |
| 26  | `26-setup-monitoring-script-usage.png` | Hướng dẫn sử dụng các chế độ của script |

## 8. Đánh giá và hướng xử lý tiếp theo

### 8.1. Đánh giá

Trong tuần 6, công việc tập trung vào việc hoàn thiện cấu hình giám sát tập trung trên VM1 và chuẩn hóa quy trình triển khai Prometheus.

Các nội dung chính đã đạt được gồm tích hợp File SD, xây dựng script kiểm tra và triển khai cấu hình, kiểm tra trạng thái dịch vụ, kiểm tra target và rà soát Alert Rules.

Kết quả 10/10 target UP sau triển khai cho thấy các target thuộc phạm vi kiểm tra đã được Prometheus ghi nhận ở trạng thái hoạt động tại thời điểm kiểm thử.

Script triển khai đã được kiểm tra với các chế độ chính, có cơ chế sao lưu trước khi áp dụng cấu hình và đã kiểm tra tính idempotent.

### 8.2. Hướng xử lý tiếp theo

- Tiếp tục kiểm thử rollback trên môi trường phù hợp để xác nhận khả năng khôi phục cấu hình.
- Kiểm tra thêm các tình huống cập nhật, thêm và loại bỏ target trong File SD.
- Rà soát tính nhất quán giữa cấu hình nguồn trong repository và cấu hình triển khai trên VM1.
- Tiếp tục theo dõi trạng thái Prometheus, target và Alert Rules sau các lần cập nhật cấu hình.

### 8.3. Kết luận

Tuần 6 đã hoàn thành các nội dung trọng tâm liên quan đến cấu hình Prometheus File SD và xây dựng quy trình kiểm tra, triển khai môi trường giám sát trên VM1.

Kết quả thực hiện góp phần chuẩn hóa việc quản lý cấu hình, giảm thao tác triển khai thủ công và hỗ trợ quản lý tập trung các target giám sát trong hệ thống N4.7.

Một số nội dung như kiểm thử rollback thực tế và kiểm tra thêm các tình huống cập nhật target sẽ tiếp tục được hoàn thiện trong các giai đoạn tiếp theo.
