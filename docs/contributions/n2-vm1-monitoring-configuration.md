# BÁO CÁO CÔNG VIỆC TUẦN 6

# N2 – TÍCH HỢP FILE SD VÀ HOÀN THIỆN CẤU HÌNH PROMETHEUS TRÊN VM1

| Thông tin | Chi tiết |
|---|---|
| Dự án | N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và Trung tâm dữ liệu |
| Nhóm | Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm |
| Jira Issue | SCRUM-82 |
| Người thực hiện | Chung Tiểu Phi |
| Thời gian thực hiện | Tuần 6 |
| Máy chủ phụ trách | VM1 – `vm1-monitoring` |
| Máy chủ trong phạm vi giám sát | VM1 – Monitoring Server; VM2 – Web Server; VM3 – Database Server |
| Công cụ chính | Prometheus, Promtool, Node Exporter, MySQL Exporter, Blackbox Exporter |
| Mã nguồn | `MayaThao/hkdn-monitoring` |
| Pull Request liên quan | PR #56 |
| Thư mục minh chứng | `infra/evidence/7-12-2026/` |
| Trạng thái báo cáo | Đã thực hiện rà soát, xây dựng cấu hình, script và chuẩn bị minh chứng; việc xác nhận phiên bản cuối cùng của PR #56 cần căn cứ vào trạng thái merge và triển khai thực tế |

---

## 1. Mục tiêu thực hiện

Trong Tuần 6, công việc tập trung vào việc hoàn thiện hệ thống giám sát tập trung trên VM1 – Monitoring Server. Mục tiêu là tổ chức lại cấu hình Prometheus, tích hợp File Service Discovery, kiểm tra khả năng thu thập metrics từ các máy chủ và xây dựng script hỗ trợ triển khai cấu hình an toàn.

Các mục tiêu cụ thể:

- Hoàn thiện cấu hình Prometheus trên VM1 để giám sát tập trung VM1, VM2 và VM3.
- Duy trì việc khai báo các máy chủ hạ tầng cố định bằng `static_configs`.
- Tích hợp File Service Discovery (File SD) để quản lý các target thuộc môi trường Cloud Simulation.
- Chuẩn hóa các nhãn target theo quy ước chung của nhóm.
- Kiểm tra các job giám sát Node Exporter, MySQL Exporter và Blackbox Exporter.
- Hoàn thiện script `setup-monitoring.sh` với các chế độ kiểm tra và triển khai.
- Bổ sung bước kiểm tra tính hợp lệ của cấu hình bằng `promtool`.
- Bổ sung cơ chế sao lưu trước khi triển khai và kiểm tra tính đồng nhất của Alert Rules.
- Rà soát các job thử nghiệm và cấu hình không còn thuộc phạm vi công việc.
- Chuẩn bị minh chứng cấu hình, kiểm thử và vận hành để phục vụ review và nghiệm thu.

## 2. Môi trường thực hiện

### 2.1. Thông tin các máy chủ

| Thành phần | Hostname | Vai trò | Địa chỉ Tailscale |
|---|---|---|---|
| VM1 | `vm1-monitoring` | Monitoring Server | `100.88.182.70` |
| VM2 | `vm2-webserver` | Web Server | `100.96.202.53` |
| VM3 | `vm3-database` | Database Server | `100.75.248.109` |

VM1 đóng vai trò máy chủ giám sát trung tâm, cài đặt và vận hành Prometheus. VM2 cung cấp dịch vụ Web và metrics hệ điều hành. VM3 cung cấp dịch vụ cơ sở dữ liệu MySQL cùng các metrics phục vụ giám sát.

Các máy chủ kết nối với nhau thông qua mạng Tailscale để hỗ trợ việc thu thập metrics và kiểm tra kết nối giữa các dịch vụ.

### 2.2. Phạm vi công việc cá nhân

Công việc phụ trách trong tuần gồm:

- Rà soát cấu hình Prometheus trên VM1.
- Tổ chức lại các scrape job và cách khai báo target.
- Tích hợp File SD theo phạm vi Cloud Simulation.
- Kiểm tra khả năng thu thập metrics từ các máy chủ.
- Xây dựng và hoàn thiện script `setup-monitoring.sh`.
- Kiểm tra cấu hình, sao lưu và quy trình triển khai.
- Phối hợp với thành viên phụ trách File SD, quy ước nhãn và Alert Rules để bảo đảm cấu hình thống nhất.

**Phân định trách nhiệm:** Phi phụ trách VM1 – Monitoring Server và quy trình tích hợp, kiểm tra, triển khai cấu hình Prometheus. Việc xây dựng cơ chế quản lý target động và các nội dung liên quan đến quy ước nhãn được thực hiện theo phân công phối hợp của nhóm.

## 3. Nội dung công việc đã thực hiện

### 3.1. Rà soát cấu hình Prometheus hiện tại

Tiến hành kiểm tra cấu hình Prometheus và các thành phần liên quan trên VM1.

Các nội dung rà soát:

- Kiểm tra cấu trúc thư mục `monitoring/prometheus/`.
- Kiểm tra tệp cấu hình `prometheus.yml`.
- Kiểm tra danh sách target trong thư mục `file_sd/`.
- Kiểm tra các tệp Alert Rules.
- Rà soát tên job, địa chỉ target, nhãn và đường dẫn cấu hình.
- Đối chiếu cấu hình trong repository với yêu cầu tích hợp của nhóm.
- Xác định các job thử nghiệm hoặc cấu hình không còn thuộc phạm vi triển khai.

Minh chứng gồm trạng thái dịch vụ Prometheus, cấu hình hiện tại và kết quả kiểm tra cấu hình được lưu trong các ảnh 01–05.

Việc rà soát giúp xác định các thành phần cần duy trì, các thành phần cần điều chỉnh và những nội dung cần loại bỏ trước khi hoàn thiện cấu hình.

### 3.2. Tổ chức lại phương thức khai báo target

Cấu hình được phân chia thành hai nhóm rõ ràng.

**Nhóm 1 – Các máy chủ hạ tầng cố định**

Ba máy chủ VM1, VM2 và VM3 được khai báo bằng `static_configs`.

Cách khai báo này phù hợp với các máy chủ cố định trong hệ thống, giúp cấu hình giám sát rõ ràng và tránh sử dụng File SD không đúng mục đích.

**Nhóm 2 – Các target Cloud Simulation**

File SD được sử dụng để quản lý các target thuộc môi trường mô phỏng Cloud Simulation.

Danh sách target được tách thành tệp riêng trong thư mục:

`monitoring/prometheus/file_sd/`

Cách tổ chức này giúp việc bổ sung hoặc thay đổi target mô phỏng được thực hiện độc lập với cấu hình scrape job chính.

Không sử dụng File SD để thay thế danh sách target cố định của VM1, VM2 và VM3.

Minh chứng về trạng thái File SD, metrics, labels và cấu hình được thể hiện trong ảnh 06, 07, 20 và 21.

### 3.3. Chuẩn hóa nhãn target

Cấu hình mục tiêu sử dụng các nhãn theo quy ước chung của nhóm:

| Nhãn | Ý nghĩa |
|---|---|
| `site` | Địa điểm hoặc khu vực triển khai |
| `rack` | Nhóm hoặc vị trí rack |
| `environment` | Môi trường triển khai |
| `role` | Vai trò của máy chủ hoặc dịch vụ |

Không sử dụng nhãn `env` thay thế cho `environment` trong cấu hình mục tiêu.

Đối với job `blackbox-http`, giá trị nhãn `environment` được thống nhất là `Data Center Simulation` theo yêu cầu review và tài liệu baseline của nhóm.

Việc chuẩn hóa nhãn giúp thống nhất cách phân loại target, hỗ trợ truy vấn metrics và phục vụ việc xây dựng dashboard, alert rule.

Minh chứng về nhãn target được lưu tại ảnh 20 – `20-file-sd-target-labels.png`.

### 3.4. Rà soát các scrape job

Cấu hình Prometheus mục tiêu được tổ chức thành các job:

| Job | Chức năng |
|---|---|
| `prometheus` | Giám sát chính dịch vụ Prometheus trên VM1 |
| `alertmanager` | Giám sát Alertmanager |
| `node` | Thu thập metrics hệ điều hành từ các máy chủ |
| `mysql` | Thu thập metrics MySQL từ VM3 |
| `blackbox-icmp` | Kiểm tra khả năng kết nối ICMP |
| `blackbox-http` | Kiểm tra khả năng truy cập HTTP |
| `blackbox-tcp` | Kiểm tra khả năng kết nối TCP |
| `blackbox` | Job Blackbox theo cấu hình tích hợp của nhóm |

Trong quá trình rà soát PR #56, các thành phần sau được xác định không thuộc cấu hình mục tiêu:

- `node-file-sd`: không sử dụng để quản lý ba máy chủ hạ tầng cố định.
- `blackbox-http-slow`: job thử nghiệm không cần duy trì trong cấu hình mục tiêu.
- `ram-simulation`: job mô phỏng RAM không thuộc phạm vi SCRUM-82.

Tệp rule và tham chiếu cấu hình liên quan đến `ram-simulation` cũng cần được loại bỏ khỏi cấu hình triển khai.

Đối với việc giám sát RAM, hệ thống cần sử dụng metrics thực tế từ Node Exporter thay vì sử dụng job mô phỏng.

Nội dung cấu hình nguồn các scrape job được minh chứng qua ba ảnh 19a, 19b và 19c.

### 3.5. Tích hợp giám sát VM2 và VM3

VM2 và VM3 được kiểm tra khả năng kết nối và thu thập metrics thông qua các thành phần giám sát tương ứng.

| Máy chủ | Thành phần | Endpoint | Chức năng |
|---|---|---|---|
| VM2 | Node Exporter | `100.96.202.53:9100` | Thu thập metrics hệ điều hành |
| VM3 | Node Exporter | `100.75.248.109:9100` | Thu thập metrics hệ điều hành |
| VM3 | MySQL Exporter | `100.75.248.109:9104` | Thu thập metrics MySQL |

Đối với VM3, việc kiểm tra được thực hiện trên các nội dung:

- Khả năng kết nối ICMP và TCP.
- Cấu hình `bind-address` của MySQL.
- Khả năng kết nối của MySQL Exporter đến MySQL Server.
- Metric `mysql_up`.
- Quy tắc Firewall/UFW giới hạn truy cập đến các dịch vụ cần giám sát.

Đối với VM2, thực hiện kiểm tra khả năng kết nối ICMP và truy cập HTTP thông qua Blackbox Exporter.

Các ảnh 09–14 và ảnh 27 được sử dụng để minh chứng cho các nội dung kiểm tra kết nối, MySQL và Firewall trên VM2, VM3.

### 3.6. Xây dựng và hoàn thiện script triển khai

Script `scripts/setup-monitoring.sh` được xây dựng để hỗ trợ quá trình kiểm tra và triển khai cấu hình Prometheus trên VM1.

Các chức năng chính:

- Kiểm tra quyền thực thi và quyền quản trị.
- Kiểm tra các lệnh và thành phần phụ thuộc.
- Kiểm tra sự tồn tại của các tệp cấu hình nguồn.
- Kiểm tra cấu hình Prometheus bằng `promtool`.
- Kiểm tra tính hợp lệ của danh sách target File SD.
- Kiểm tra sự đồng nhất của Alert Rules giữa repository và VM1.
- Sao lưu cấu hình trước khi triển khai.
- Triển khai các tệp cấu hình theo quy trình đã xây dựng.
- Kiểm tra lại cấu hình sau khi áp dụng.
- Xử lý lỗi và hỗ trợ phục hồi theo logic rollback trong script.

Ảnh 16 ghi nhận các tệp sao lưu; ảnh 17 minh chứng nội dung kiểm tra rollback; ảnh 18 minh chứng kiểm tra triển khai lặp lại; ảnh 26 thể hiện cách sử dụng script.

### 3.7. Bổ sung kiểm tra an toàn đối với Alert Rules

Một yêu cầu quan trọng trong quá trình review PR #56 là bảo đảm script không tự động ghi đè Alert Rules đang chạy trên VM1 khi nội dung giữa repository và máy chủ không đồng nhất.

Script cần thực hiện:

1. Đọc tệp Alert Rules trong repository.
2. Đối chiếu với tệp Alert Rules đang sử dụng trên VM1.
3. Nếu hai tệp giống nhau, cho phép tiếp tục các bước kiểm tra.
4. Nếu hai tệp khác nhau, hiển thị phần khác biệt bằng `diff`.
5. Dừng quá trình triển khai, không tự động ghi đè tệp đang chạy.

Cơ chế này giúp hạn chế rủi ro làm mất các thay đổi cấu hình chưa được đối chiếu hoặc chưa được thống nhất.

Các nội dung kiểm tra Alert Rules được ghi nhận qua ảnh 23, 24 và 25.

## 4. Cấu hình Prometheus và File SD

### 4.1. Cấu trúc thư mục cấu hình

Các thành phần cấu hình liên quan trong repository:

| Đường dẫn | Chức năng |
|---|---|
| `monitoring/prometheus/prometheus.yml` | Cấu hình chính của Prometheus |
| `monitoring/prometheus/file_sd/targets.yml` | Danh sách target File SD |
| `monitoring/prometheus/alert_rules.yml` | Các luật cảnh báo |
| `scripts/setup-monitoring.sh` | Script kiểm tra và triển khai cấu hình |

Cấu trúc này giúp tách biệt cấu hình chính, danh sách target và luật cảnh báo, thuận tiện cho việc rà soát và quản lý mã nguồn.

### 4.2. Phương thức khai báo target

| Nhóm | Phương thức | Phạm vi |
|---|---|---|
| VM1 | `static_configs` | Monitoring Server |
| VM2 | `static_configs` | Web Server |
| VM3 | `static_configs` | Database Server |
| Cloud Simulation | `file_sd_configs` | Target mô phỏng |

File SD không được sử dụng thay thế danh sách máy chủ cố định.

### 4.3. Quy ước nhãn

Các target được tổ chức theo các nhãn:

- `site`
- `rack`
- `environment`
- `role`

Các giá trị nhãn phải thống nhất với tài liệu baseline và quy ước chung của nhóm.

### 4.4. Kiểm tra dữ liệu MySQL

Trên Prometheus, metric `mysql_up` được sử dụng để xác nhận trạng thái kết nối của MySQL Exporter.

Ở lần kiểm tra trước, hệ thống đã ghi nhận:

`mysql_up 1`

Kết quả này xác nhận MySQL Exporter có thể kết nối với MySQL Server tại thời điểm kiểm tra. Đây là kết quả của lần kiểm tra được ghi nhận trong ảnh 11, không thay thế cho việc kiểm tra lại sau khi cấu hình PR #56 được triển khai.

## 5. Xây dựng, kiểm tra và triển khai script `setup-monitoring.sh`

### 5.1. Chế độ kiểm tra

Script hỗ trợ chế độ `--check` để kiểm tra môi trường và cấu hình trước khi triển khai.

Lệnh sử dụng:

```bash
sudo bash scripts/setup-monitoring.sh --check
```

Các nội dung được kiểm tra:

- Quyền thực thi.
- Các lệnh phụ thuộc.
- Sự tồn tại của các tệp cấu hình.
- Cấu hình Prometheus.
- Cấu hình Alert Rules.
- Danh sách target File SD.
- Điều kiện cần thiết để triển khai.

### 5.2. Chế độ triển khai

Script hỗ trợ chế độ `--deploy` để áp dụng cấu hình sau khi các điều kiện kiểm tra được đáp ứng.

Lệnh sử dụng:

```bash
sudo bash scripts/setup-monitoring.sh --deploy
```

Quy trình triển khai bao gồm:

1. Kiểm tra quyền quản trị.
2. Kiểm tra các thành phần phụ thuộc.
3. Kiểm tra các tệp cấu hình nguồn.
4. Kiểm tra cấu hình Prometheus.
5. Đối chiếu Alert Rules.
6. Sao lưu cấu hình hiện tại.
7. Chuẩn bị các tệp cấu hình cần triển khai.
8. Áp dụng cấu hình.
9. Kiểm tra lại cấu hình bằng `promtool`.
10. Thực hiện bước áp dụng cấu hình theo quy trình của script.

### 5.3. Sao lưu cấu hình

Trước khi triển khai, các tệp cấu hình hiện tại cần được sao lưu để có thể đối chiếu và phục hồi khi phát sinh lỗi.

Các tệp cần được bảo vệ bao gồm:

- `prometheus.yml`
- `file_sd/targets.yml`
- `alert_rules.yml`

Ảnh 16 – `16-vm1-prometheus-backup-files.png` được sử dụng để minh chứng các tệp sao lưu đã được ghi nhận.

Việc sao lưu giúp giảm rủi ro mất cấu hình khi triển khai thay đổi.

### 5.4. Kiểm tra triển khai lặp lại

Script được thiết kế để có thể chạy lại khi cấu hình đã ở trạng thái mong muốn mà không tạo ra thay đổi không cần thiết.

Ảnh 18 – `18-setup-monitoring-idempotency-test.png` được sử dụng để minh chứng nội dung kiểm tra tính idempotent.

Kết quả cụ thể của phép thử cần được đối chiếu với nội dung ảnh và log thực tế; không suy diễn kết quả chỉ từ tên tệp minh chứng.

### 5.5. Kiểm tra rollback

Logic rollback được rà soát trong mã nguồn script nhằm hỗ trợ phục hồi cấu hình từ bản sao lưu khi quá trình triển khai gặp lỗi.

Ảnh 17 – `17-setup-monitoring-script-rollback.png` được đưa vào danh mục minh chứng cho nội dung rollback.

Tuy nhiên, việc có ảnh minh chứng về quy trình hoặc thao tác rollback không tự động chứng minh mọi tình huống lỗi đã được kiểm thử thành công. Kết quả kiểm thử thực tế cần căn cứ vào nội dung ảnh và log tương ứng.

## 6. Kết quả kiểm thử

### 6.1. Bảng tổng hợp kết quả

| STT | Hạng mục | Kết quả ghi nhận |
|---|---|---|
| 1 | Rà soát cấu hình Prometheus | Đã thực hiện |
| 2 | Tổ chức target VM1, VM2, VM3 bằng `static_configs` | Đã xác định trong cấu hình mục tiêu |
| 3 | Tổ chức File SD cho Cloud Simulation | Đã xác định trong cấu hình mục tiêu |
| 4 | Chuẩn hóa nhãn target | Đã rà soát theo quy ước nhóm |
| 5 | Rà soát các job thử nghiệm | Đã xác định các job cần loại bỏ theo review |
| 6 | Kiểm tra cấu hình Prometheus | Có ảnh minh chứng kiểm tra cấu hình |
| 7 | Kiểm tra trạng thái dịch vụ | Có ảnh trạng thái dịch vụ và sau restart |
| 8 | Kiểm tra File SD Targets | Có ảnh minh chứng tại thời điểm kiểm tra |
| 9 | Kiểm tra Blackbox VM2 và VM3 | Có ảnh minh chứng ICMP/HTTP/TCP |
| 10 | Kiểm tra MySQL Exporter | Có ảnh metric `mysql_up` |
| 11 | Kiểm tra Firewall và MySQL | Có ảnh minh chứng cấu hình liên quan |
| 12 | Sao lưu cấu hình | Có ảnh danh sách tệp sao lưu |
| 13 | Kiểm tra rollback | Có ảnh minh chứng; kết luận thành công cần đối chiếu kết quả thực tế |
| 14 | Kiểm tra tính idempotent | Có ảnh minh chứng; kết luận cần đối chiếu kết quả thực tế |
| 15 | Kiểm tra Alert Rules | Có ảnh validation, loaded rules và trạng thái rules |
| 16 | Kết quả 10/10 targets UP | Kết quả lịch sử, không đại diện phiên bản PR #56 |
| 17 | Xác nhận loại bỏ `node-file-sd` sau cập nhật | Chưa có ảnh Targets sau triển khai mới trong danh sách hiện tại |
| 18 | Xác nhận Targets sau PR #56 | Cần xác nhận sau khi PR được merge và triển khai thực tế |

### 6.2. Lưu ý về kết quả 10/10 targets UP

Trong lần kiểm tra trước đây, Prometheus ghi nhận 10/10 targets ở trạng thái `UP`.

Đây là kết quả của phiên bản cấu hình tại thời điểm kiểm tra trước, được giữ lại để ghi nhận quá trình thực hiện.

Không sử dụng số liệu 10/10 UP để khẳng định phiên bản cập nhật thuộc PR #56 đã đạt kết quả tương tự.

Sau khi PR #56 được merge và triển khai thực tế, cần kiểm tra lại trang Prometheus Targets và ghi nhận số lượng target UP theo trạng thái thực tế.

### 6.3. Lưu ý về `node-file-sd`

Truy vấn:

```promql
up{job="node-file-sd"}
```

đã từng hiển thị 4 chuỗi metric có giá trị `1`.

Kết quả này được ghi nhận trong ảnh 08 – `08-prometheus-node-file-sd-up-metrics.png`.

Đây là kết quả truy vấn dữ liệu metric của lần kiểm tra trước, không phải bằng chứng xác nhận job vẫn còn trong cấu hình đang hoạt động hoặc đã được loại bỏ.

Để xác nhận trạng thái cấu hình, cần đối chiếu:

- Trang Prometheus Targets.
- API `/api/v1/targets`.
- Kết quả kiểm tra sau khi triển khai cấu hình mới.

Không sử dụng riêng kết quả truy vấn metric cũ để kết luận trạng thái job.

## 7. Danh mục hình ảnh minh chứng

Toàn bộ hình ảnh minh chứng được cung cấp cho báo cáo được tổ chức trong thư mục:

`infra/evidence/7-12-2026/`

Danh mục dưới đây sử dụng đúng tên ảnh theo danh sách đã ghi nhận. Phần mở rộng `.png` được giữ theo tên tệp ảnh thực tế.

### 7.1. Minh chứng trạng thái dịch vụ và cấu hình Prometheus

| STT | Tên tệp | Nội dung minh chứng |
|---|---|---|
| 01 | `01-prometheus-service-status.png` | Trạng thái dịch vụ Prometheus |
| 02 | `02-prometheus-current-config-1.png` | Phần 1 cấu hình Prometheus hiện tại |
| 03 | `03-prometheus-current-config-2.png` | Phần 2 cấu hình Prometheus hiện tại |
| 04 | `04-prometheus-config-validation.png` | Kết quả kiểm tra tính hợp lệ của cấu hình |
| 05 | `05-prometheus-service-after-restart.png` | Trạng thái dịch vụ Prometheus sau restart |
| 22 | `22-prometheus-service-active-after-deploy.png` | Trạng thái dịch vụ Prometheus sau lần triển khai được ghi nhận |

### 7.2. Minh chứng File SD và cấu hình nguồn

| STT | Tên tệp | Nội dung minh chứng |
|---|---|---|
| 06 | `06-prometheus-file-sd-targets-up.png` | Trạng thái các File SD Targets tại thời điểm kiểm tra |
| 07 | `07-prometheus-file-sd-up-metrics.png` | Metrics liên quan đến File SD |
| 08 | `08-prometheus-node-file-sd-up-metrics.png` | Kết quả truy vấn `up{job="node-file-sd"}` với 4 chuỗi metric lịch sử; không dùng làm bằng chứng trạng thái cấu hình mới |
| 19a | `19a-prometheus-source-config-jobs-part1.png` | Phần 1 cấu hình nguồn các scrape job |
| 19b | `19b-prometheus-source-config-jobs-part2.png` | Phần 2 cấu hình nguồn các scrape job |
| 19c | `19c-prometheus-source-config-jobs-part3.png` | Phần 3 cấu hình nguồn các scrape job |
| 20 | `20-file-sd-target-labels.png` | Các labels của target File SD |
| 21 | `21-prometheus-file-sd-config.png` | Cấu hình File SD trong Prometheus |

### 7.3. Minh chứng kết nối và giám sát VM2, VM3

| STT | Tên tệp | Nội dung minh chứng |
|---|---|---|
| 09 | `09-vm3-blackbox-icmp-tcp-success.png` | Kết quả kiểm tra Blackbox ICMP và TCP đến VM3 |
| 10 | `10-vm3-mysql-bind-address.png` | Cấu hình `bind-address` của MySQL trên VM3 |
| 11 | `11-vm3-mysql-exporter-mysql-up.png` | Metric `mysql_up` của MySQL Exporter |
| 12 | `12-vm3-firewall-default-policy.png` | Chính sách mặc định của Firewall trên VM3 |
| 13 | `13-vm2-blackbox-icmp-http-success.png` | Kết quả kiểm tra Blackbox ICMP và HTTP đến VM2 |
| 14 | `14-vm3-exporter-firewall-rules.png` | Các quy tắc Firewall liên quan đến Exporter trên VM3 |
| 27 | `27-vm3-mysql-firewall-rules.png` | Các quy tắc Firewall liên quan đến MySQL trên VM3 |

### 7.4. Minh chứng sao lưu và script triển khai

| STT | Tên tệp | Nội dung minh chứng |
|---|---|---|
| 16 | `16-vm1-prometheus-backup-files.png` | Các tệp sao lưu cấu hình Prometheus trên VM1 |
| 17 | `17-setup-monitoring-script-rollback.png` | Nội dung hoặc thao tác kiểm tra rollback của script |
| 18 | `18-setup-monitoring-idempotency-test.png` | Nội dung kiểm tra tính idempotent của script |
| 26 | `26-setup-monitoring-script-usage.png` | Hướng dẫn và cách sử dụng script `setup-monitoring.sh` |

### 7.5. Minh chứng Alert Rules

| STT | Tên tệp | Nội dung minh chứng |
|---|---|---|
| 23 | `23-prometheus-alert-rules-validation.png` | Kết quả kiểm tra tính hợp lệ của Alert Rules |
| 24 | `24-prometheus-loaded-alert-rules.png` | Các Alert Rules được Prometheus nạp |
| 25 | `25-prometheus-alert-rule-states.png` | Trạng thái các Alert Rules trên Prometheus |

### 7.6. Minh chứng Prometheus Targets trước và sau cập nhật

| STT | Tên tệp | Nội dung minh chứng | Cách sử dụng |
|---|---|---|---|
| 15 | `15-vm1-prometheus-targets-old.png` | Trang Targets của cấu hình cũ | Chỉ sử dụng làm minh chứng lịch sử |
| 28a | `28a-vm1-prometheus-targets-before-deploy.png` | Trang Targets trước triển khai | Ghi nhận hiện trạng trước cập nhật |

Ảnh 15 được giữ với tên `15-vm1-prometheus-targets-old.png` để tránh nhầm lẫn với ảnh kết quả sau triển khai. Không sử dụng ảnh này để chứng minh cấu hình PR #56 đã được áp dụng.

Ảnh 28a ghi nhận trạng thái trước triển khai. Đây không phải ảnh xác nhận trạng thái sau triển khai.

**Ảnh sau triển khai chưa có trong danh sách minh chứng hiện tại.** Sau khi PR #56 được merge và cấu hình được triển khai thực tế, cần chụp lại trang:

`http://100.88.182.70:9090/targets`

Có thể lưu ảnh mới theo tên:

- `15-vm1-prometheus-targets-after-deploy.png`
- `28b-vm1-prometheus-targets-after-deploy.png`

Chỉ bổ sung hai ảnh này khi đã triển khai và kiểm tra thực tế. Không tạo ảnh giả lập hoặc sử dụng ảnh trước triển khai thay cho minh chứng sau triển khai.

### 7.7. Nguyên tắc sử dụng minh chứng

- Mỗi ảnh phải phản ánh đúng nội dung được mô tả.
- Ảnh 08 chỉ phản ánh truy vấn metric cũ của `node-file-sd`.
- Ảnh 15 là ảnh Targets cũ, không đại diện cấu hình mới.
- Ảnh 28a ghi nhận trạng thái trước triển khai.
- Ảnh 22 phản ánh trạng thái dịch vụ sau một lần triển khai được ghi nhận, nhưng không tự động chứng minh PR #56 đã được triển khai.
- Các ảnh Alert Rules được dùng để mô tả kết quả tại thời điểm chụp, không thay thế việc kiểm tra lại sau cập nhật.
- Không dùng số liệu 10/10 UP của lần kiểm tra trước để khẳng định kết quả của phiên bản mới.
- Ảnh 15 mới và ảnh 28b chỉ được bổ sung sau khi triển khai thực tế.
- Các ảnh có tên gần giống nhau cần được kiểm tra nội dung trước khi đưa vào báo cáo chính thức.

## 8. Các yêu cầu review PR #56

Trong quá trình hoàn thiện cấu hình, PR #56 được rà soát theo các yêu cầu sau:

| STT | Nội dung review | Hướng xử lý |
|---|---|---|
| 1 | Giá trị `environment` của job `blackbox-http` phải là `Data Center Simulation` | Thống nhất theo baseline của nhóm |
| 2 | Loại bỏ job `blackbox-http-slow` | Không đưa vào cấu hình mục tiêu |
| 3 | Loại bỏ job `ram-simulation` | Không đưa vào cấu hình mục tiêu |
| 4 | Loại bỏ tệp rule `ram_simulation_rules.yml` và tham chiếu liên quan | Không duy trì cấu hình mô phỏng RAM trong SCRUM-82 |
| 5 | Script phải triển khai Alert Rules từ repository | Bổ sung kiểm tra đồng nhất trước khi áp dụng |
| 6 | Nếu Alert Rules trên VM1 khác repository, phải hiển thị diff và dừng | Không tự động ghi đè khi phát hiện khác biệt |
| 7 | Không sử dụng `node-file-sd` để quản lý các máy chủ cố định | Ba VM sử dụng `static_configs` |
| 8 | Bổ sung ảnh Prometheus Targets sau triển khai | Chụp ảnh mới sau khi PR được merge và deploy |
| 9 | Cập nhật các ảnh minh chứng cũ không còn phù hợp | Thay thế hoặc ghi rõ là minh chứng lịch sử |
| 10 | Điều chỉnh mô tả File SD trong tài liệu | Nêu rõ File SD chỉ quản lý target Cloud Simulation |

Việc hoàn tất các yêu cầu review là điều kiện để cấu hình được thống nhất trước khi triển khai phiên bản cuối cùng lên VM1.

## 9. Đánh giá, tồn tại và hướng xử lý

### 9.1. Đánh giá

Qua quá trình thực hiện, công việc đã đạt được các nội dung chính:

- Rà soát cấu hình Prometheus trên VM1.
- Xác định rõ cách quản lý target cố định và target Cloud Simulation.
- Chuẩn hóa các nhãn target theo quy ước của nhóm.
- Rà soát các scrape job và các thành phần không còn thuộc phạm vi triển khai.
- Xây dựng và hoàn thiện script `setup-monitoring.sh`.
- Bổ sung cơ chế kiểm tra cấu hình và bảo vệ Alert Rules trước khi triển khai.
- Chuẩn bị các nhóm minh chứng về cấu hình, dịch vụ, File SD, kết nối VM2/VM3, Alert Rules và script triển khai.

### 9.2. Tồn tại

Một số nội dung chưa thể kết luận hoàn tất ở thời điểm lập báo cáo:

- PR #56 cần hoàn tất review và merge.
- Cấu hình phiên bản cuối cùng cần được triển khai thực tế lên VM1 sau khi PR được merge.
- Chưa có ảnh Targets sau triển khai phiên bản PR #56 trong danh sách minh chứng hiện tại.
- Số liệu 10/10 UP chỉ là kết quả lịch sử của lần kiểm tra trước.
- Chưa có minh chứng sau triển khai để xác nhận việc loại bỏ `node-file-sd`.
- Ảnh rollback và idempotency cần được đối chiếu nội dung, log và kết quả cụ thể trước khi kết luận các phép thử thành công.
- Cần kiểm tra lại trạng thái thực tế của Alert Rules sau khi áp dụng phiên bản cấu hình cuối cùng.
- Cần kiểm tra tên tệp và phần mở rộng ảnh trong thư mục minh chứng trước khi chốt repository.

### 9.3. Hướng xử lý tiếp theo

1. Hoàn tất các yêu cầu review PR #56.
2. Kiểm tra cấu hình cuối cùng trong repository.
3. Chờ PR #56 được merge.
4. Đối chiếu cấu hình repository với cấu hình đang chạy trên VM1.
5. Chỉ triển khai khi các điều kiện kiểm tra được đáp ứng.
6. Kiểm tra lại Prometheus Targets và API active targets.
7. Kiểm tra các metrics liên quan đến Node Exporter, MySQL Exporter và Blackbox Exporter.
8. Ghi nhận số lượng target UP thực tế sau triển khai.
9. Chụp ảnh minh chứng mới cho ảnh 15 và ảnh 28b.
10. Đối chiếu Alert Rules đã được nạp và trạng thái cảnh báo.
11. Thực hiện kiểm thử rollback trong môi trường phù hợp và bổ sung kết quả nếu được triển khai.

## 10. Kết luận

Trong Tuần 6, công việc tập trung vào VM1 – Monitoring Server, bao gồm rà soát cấu hình Prometheus, tổ chức lại phương thức khai báo target, tích hợp File Service Discovery và xây dựng script `setup-monitoring.sh`.

Cấu hình được định hướng theo nguyên tắc sử dụng `static_configs` cho ba máy chủ hạ tầng cố định VM1, VM2 và VM3; File SD chỉ được sử dụng để quản lý các target thuộc môi trường Cloud Simulation. Các nhãn target được chuẩn hóa theo quy ước `site`, `rack`, `environment` và `role`.

Script triển khai được xây dựng theo hướng kiểm tra cấu hình trước khi áp dụng, sao lưu các tệp liên quan và đối chiếu Alert Rules giữa repository với VM1 để tránh ghi đè cấu hình khi phát hiện khác biệt.

Danh mục minh chứng hiện tại bao gồm ảnh trạng thái dịch vụ Prometheus, cấu hình nguồn, File SD, kiểm tra kết nối VM2/VM3, MySQL Exporter, Firewall, sao lưu, script triển khai, Alert Rules và trạng thái Prometheus Targets trước cập nhật.

Các kết quả như 10/10 targets UP và truy vấn `node-file-sd` được giữ lại dưới dạng minh chứng lịch sử, không sử dụng để xác nhận phiên bản cập nhật PR #56. Ảnh 15 được phân loại là ảnh Targets cũ; ảnh 28a là ảnh trước triển khai. Ảnh Targets sau triển khai chưa được bổ sung và chỉ được chụp sau khi PR được merge, cấu hình được triển khai thực tế và các target được kiểm tra lại trên VM1.

Những nội dung còn lại tập trung vào việc hoàn tất review, triển khai phiên bản cuối cùng, bổ sung ảnh minh chứng sau triển khai và xác nhận kết quả kiểm thử. Đây là các bước cần thiết để bảo đảm báo cáo phản ánh đúng trạng thái thực tế của hệ thống, đồng thời đáp ứng yêu cầu rà soát và nghiệm thu của nhóm.

---

## 11. Cập nhật sau review ngày 17/12/2026

### 11.1. Yêu cầu cập nhật

Theo góp ý của trưởng nhóm, file `/etc/prometheus/file_sd/targets.yml` trên VM1 được xác định là dữ liệu vận hành.

Các target Cloud Simulation được thêm và gỡ thông qua script quản lý target động của Sương. Script `setup-monitoring.sh` chỉ được khởi tạo file targets.yml khi chưa tồn tại, không ghi đè khi nội dung khác repository.

Logic đối chiếu `prometheus.yml` và `alert_rules.yml` với repository được giữ nguyên.

### 11.2. Nội dung điều chỉnh

- Chỉ khởi tạo targets.yml khi file chưa tồn tại.
- Không ghi đè targets.yml đang vận hành.
- Ưu tiên kiểm tra dữ liệu File SD trên live.
- Chỉ tạo file staging targets khi cần khởi tạo.
- Sử dụng `mv -nT` để tránh ghi đè file đã tồn tại.
- Tiếp tục sao lưu targets phục vụ đối chiếu.
- Không ghi đè hoặc xóa targets trong quá trình rollback.
- Giữ nguyên logic đối chiếu Prometheus và Alert Rules.
- Bổ sung `return 0` vào hàm `cleanup()` để khắc phục lỗi mã thoát sau khi triển khai thành công.

### 11.3. Môi trường kiểm thử

Kiểm thử được thực hiện trên VM1 trong thư mục `/tmp/scrum-82-file-sd-test/`.

Sử dụng Bash, Python, PyYAML và promtool thực tế. Các thao tác systemctl được giả lập để tránh restart dịch vụ Prometheus đang vận hành.

Hai target Cloud Simulation giả lập:

- cloud-test-01: 192.0.2.10:9100
- cloud-test-02: 192.0.2.20:9100

Không thay đổi cấu hình trong `/etc/prometheus` và không triển khai bản sửa lên hệ thống thực tế.

### 11.4. Kết quả kiểm thử

| ID | Nội dung kiểm thử | Kết quả |
|---|---|---|
| TC-01 | Khởi tạo targets.yml khi chưa tồn tại | PASS |
| TC-02 | Giữ nguyên targets khác repository | PASS |
| TC-03 | Deploy cấu hình mới nhưng bảo vệ targets | PASS |
| TC-04 | Rollback và bảo vệ target động mới phát sinh | PASS |
| TC-05 | Từ chối targets.yml không hợp lệ | PASS |
| TC-06 | Từ chối alert_rules.yml khác repository | PASS |
| TC-07 | Deploy lặp lại ba lần | PASS |

Kết quả ghi nhận: 7/7 trường hợp kiểm thử, kèm 7 ảnh minh chứng.

TC-07 xác nhận nội dung cấu hình, Alert Rules, SHA256 và metadata của targets không thay đổi sau ba lần triển khai liên tiếp.

Prometheus thực tế vẫn ở trạng thái active.

### 11.5. Minh chứng kiểm thử

Thư mục: `infra/evidence/17-12-2026/`

| ID | Minh chứng |
|---|---|
| TC-01 | [Khởi tạo targets](../../infra/evidence/17-12-2026/01-initialize-missing-targets.png) |
| TC-02 | [Bảo vệ targets động](../../infra/evidence/17-12-2026/02-preserve-dynamic-targets.png) |
| TC-03 | [Deploy cấu hình mới](../../infra/evidence/17-12-2026/03-deploy-config-preserve-targets.png) |
| TC-04 | [Rollback và bảo vệ targets](../../infra/evidence/17-12-2026/04-rollback-preserve-dynamic-targets.png) |
| TC-05 | [Từ chối YAML không hợp lệ](../../infra/evidence/17-12-2026/05-reject-invalid-targets.png) |
| TC-06 | [Từ chối Alert Rules khác repository](../../infra/evidence/17-12-2026/06-reject-alert-rules-mismatch.png) |
| TC-07 | [Triển khai lặp lại](../../infra/evidence/17-12-2026/07-repeated-deployment-preserve-targets.png) |

### 11.6. Đánh giá và trạng thái

PR #56 đã được merge vào main.

Bản sửa bổ sung ngày 17/12/2026 đáp ứng yêu cầu bảo vệ dữ liệu vận hành File SD, đồng thời giữ nguyên cơ chế đối chiếu cấu hình.

Việc kiểm thử được thực hiện trong môi trường cô lập, không thay thế kiểm tra sau triển khai trên hệ thống thực tế.

Trường hợp file targets xuất hiện đồng thời trong lúc deploy chưa được kiểm thử riêng.

Bản sửa bổ sung chưa được merge và chưa được triển khai chính thức lên VM1. Cần gửi PR để trưởng nhóm review trước khi áp dụng.

### 11.7. Cập nhật theo review PR #75 ngày 19/12/2026

#### 11.7.1. Điều chỉnh khả năng tương thích coreutils

Theo góp ý của trưởng nhóm My tại PR #75, lệnh mv -nT có thể trả mã thoát 1 khi file đích đã tồn tại trên GNU coreutils 9.x. Với set -e, cách gọi trực tiếp có thể kích hoạt rollback không cần thiết.

Cập nhật scripts/setup-monitoring.sh bằng cách đưa mv -nT vào điều kiện if, đồng thời kiểm tra file staging sau khi thực hiện lệnh.

```bash
if mv -nT "$STAGED_TARGETS" "$LIVE_TARGETS" 2>/dev/null && [[ ! -e "$STAGED_TARGETS" ]]; then
    info "File SD targets.yml initialized successfully."
else
    info "File SD targets.yml already exists. Preserving it."
    rm -f "$STAGED_TARGETS"
fi
```

Bản sửa giữ nguyên cơ chế bảo vệ targets, đối chiếu cấu hình, sao lưu và rollback hiện có.

#### 11.7.2. Phiên bản công cụ trên VM1

| Công cụ | Phiên bản |
|---|---|
| GNU coreutils (mv --version) | 9.7 |
| Ubuntu package | 9.7-3ubuntu2.1 |
| Promtool | 2.53.5+ds1 |
| PyYAML | 6.0.3 |

SHA256 của script sau khi sửa, đã đối chiếu giữa Windows và VM1:

```text
629362996c90f3e8a19bffc0260f82dc01bd52c9ef2966509972987fb0347402
```

Kiểm tra cú pháp bash -n: PASS.

#### 11.7.3. Kiểm thử tương thích mv -nT

Kiểm thử bằng file tạm trong môi trường cô lập trên VM1.

| Nội dung | Kết quả |
|---|---|
| Bảo vệ nội dung file đích hiện có | PASS |
| SHA256 trước và sau giống nhau | PASS |
| Dọn dẹp file staging | PASS |
| Tiếp tục thực thi với set -e | PASS |

Kết quả SHA256 của file đích trước và sau kiểm thử:

```text
823aac22276ed8e8f9d62d36a53dd75c2561a78e02681ea600f34319460fd1a8
```

#### 11.7.4. Chạy lại TC-07 sau khi sửa

Thời điểm: 21:52:12 ngày 19/12/2026 (UTC+7).

Môi trường kiểm thử: /tmp/scrum82-tc07.1W2hat.

Sử dụng bản sao script và cấu hình repository, promtool thực tế và systemctl giả lập. Các đường dẫn cấu hình được chuyển sang thư mục kiểm thử cô lập.

| Nội dung kiểm thử | Kết quả |
|---|---|
| Deploy lần 1 | PASS |
| Deploy lần 2 | PASS |
| Deploy lần 3 | PASS |
| SHA256 prometheus.yml không đổi | PASS |
| SHA256 alert_rules.yml không đổi | PASS |
| SHA256 targets.yml không đổi | PASS |
| Metadata targets.yml không đổi | PASS |
| SHA256 ba file cấu hình live không đổi | PASS |
| Prometheus live active | PASS |

Kết quả TC-07 sau khi sửa: 3/3 lần deploy thành công.

#### 11.7.5. Minh chứng bổ sung

| ID | Minh chứng |
|---|---|
| 08 | [Kiểm thử tương thích GNU coreutils 9.7](../../infra/evidence/17-12-2026/08-file-sd-coreutils-9.7-mv-compatibility.png) |
| 09 | [Chạy lại TC-07 sau khi sửa](../../infra/evidence/17-12-2026/09-file-sd-tc07-coreutils-9.7-retest.png) |

Tổng số ảnh minh chứng SCRUM-82: 9 ảnh, gồm 7 ảnh kiểm thử ban đầu và 2 ảnh bổ sung sau review.

#### 11.7.6. Đánh giá và giới hạn kiểm thử

- Đã cập nhật mã nguồn theo yêu cầu review của My.
- Đã ghi nhận phiên bản GNU coreutils trên VM1.
- Đã chạy lại TC-07 thành công và bổ sung minh chứng.
- Kết quả 7/7 trường hợp kiểm thử ban đầu được giữ dưới dạng kết quả lịch sử; lần cập nhật này chạy lại TC-07 và kiểm thử tương thích mv.
- TC-07 xác nhận tính lặp lại khi cấu hình đã đồng nhất.
- Kiểm thử mv xác nhận khả năng bảo vệ file đích đã tồn tại, nhưng chưa mô phỏng toàn bộ tình huống tạo file đồng thời trong quá trình deploy.
- Nhánh else theo đề xuất review cũng có thể tiếp nhận lỗi mv khác ngoài trường hợp file đích đã tồn tại; các lỗi này chưa được kiểm thử riêng.
- Không thay đổi cấu hình Prometheus live và chưa triển khai bản sửa chính thức.
- Chờ trưởng nhóm review và merge PR #75 trước khi triển khai.

### 11.8. Cập nhật theo review PR #75 ngày 20/12/2026

Theo xác nhận của trưởng nhóm My, ảnh 08 cho thấy lệnh mv -nT trả mã thoát 0 trên GNU coreutils 9.7, Ubuntu package 9.7-3ubuntu2.1, khi file đích đã tồn tại.

Lỗi mã thoát 1 không tái hiện trong môi trường kiểm thử VM1. Bản sửa script vẫn được giữ nguyên để tăng tính an toàn và khả năng tương thích.

TC-07 được chạy lại lúc 16:41:21 ngày 20/12/2026 (UTC+7) trong môi trường cô lập /tmp/scrum82-tc07.9jtCUN.

SHA256 targets.yml trước và sau cả ba lần deploy:

`8acfaaa24a142f10a57ac9bcc65b5a2b2b294a6d0ad011e33d20f25749ad1c16`

| Nội dung kiểm thử | Kết quả |
|---|---|
| Deploy lần 1 | PASS |
| Deploy lần 2 | PASS |
| Deploy lần 3 | PASS |
| SHA256 targets.yml không đổi | PASS |
| Metadata targets.yml không đổi | PASS |
| Cấu hình Prometheus live không đổi | PASS |
| Prometheus active | PASS |

Đã thay thế ảnh 09 bằng ảnh hiển thị đầy đủ kết quả ba lần deploy và SHA256 trước/sau.

Minh chứng: [TC-07 retest ngày 20/12/2026](../../infra/evidence/17-12-2026/09-file-sd-tc07-coreutils-9.7-retest.png).

Kết quả: 3/3 PASS trong môi trường cô lập với cấu hình đã đồng nhất. Không triển khai bản sửa lên Prometheus live. Giữ nguyên mã nguồn và các ảnh minh chứng 01-08.
