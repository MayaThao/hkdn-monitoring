# TUẦN 7 – HOÀN THIỆN QUẢN LÝ TARGET ĐỘNG QUA FILE SD

**Dự án:** Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu

**Chương trình:** Học kỳ doanh nghiệp UTH – VNPT NET

**Thành viên:** Mai Trần Thu Sương

**Nhóm:** Nhóm 2 – Xây dựng hạ tầng và môi trường thử nghiệm

**Máy ảo phụ trách:** VM2 – Web Server

**Thời gian thực hiện:** 13/12/2026 – 19/12/2026

**Mã công việc:** [SCRUM-106](https://hkdn-monitoring.atlassian.net/browse/SCRUM-106)

**Nhiệm vụ:** Task 3 – Hoàn thiện script, kiểm thử và tài liệu quản lý target động File SD

## 1. Mục tiêu

Kế thừa kết quả xây dựng cơ chế quản lý target động thông qua Prometheus File Service Discovery (File SD) từ tuần 6, hoàn thiện các script theo yêu cầu review của nhóm trưởng và quy định cấu hình của dự án.

Đảm bảo khả năng thêm, xóa và khôi phục danh sách target động an toàn, không thay đổi cấu hình của các target giám sát cố định thuộc VM1, VM2 và VM3.

## 2. Nội dung thực hiện

### 2.1. Rà soát và chuẩn hóa cấu hình File SD

- Rà soát cấu hình File SD và các script đã xây dựng trong tuần 6.
- Đối chiếu với yêu cầu review của nhóm trưởng tại [PR #58](https://github.com/MayaThao/hkdn-monitoring/pull/58).
- Tuân thủ quy định QĐ-10: File SD chỉ quản lý các target động thuộc môi trường `Cloud Simulation`; ba VM cố định tiếp tục sử dụng `static_configs`.
- Sử dụng một nguồn cấu hình target động chung trong repository tại `monitoring/prometheus/file_sd/targets.yml`, được tích hợp từ [PR #56](https://github.com/MayaThao/hkdn-monitoring/pull/56).
- Loại bỏ hai file target và baseline riêng của VM2 khỏi repository theo yêu cầu review.
- Sử dụng đường dẫn mặc định `/etc/prometheus/file_sd/targets.yml` khi thực thi script trên VM1.
- Hỗ trợ thay đổi đường dẫn file target thông qua biến môi trường `TARGET_FILE` để phục vụ kiểm thử cô lập.
- Chuẩn hóa các nhãn `host`, `site`, `rack`, `environment`, `role` theo quy định của dự án.
- Không sử dụng nhãn `env` trong cấu hình mới và không ghi đè nhãn `instance`. Đối với job node, Prometheus tự xác định instance theo địa chỉ và cổng của target.

Đường dẫn trong repository phục vụ quản lý cấu hình nguồn, còn đường dẫn trong `/etc/prometheus/` là cấu hình triển khai thực tế trên VM1.

### 2.2. Hoàn thiện các script quản lý target

| Script | Chức năng |
|---|---|
| `add-target.sh` | Thêm target động, kiểm tra dữ liệu đầu vào, nhãn bắt buộc và target trùng lặp. |
| `remove-target.sh` | Xóa target động theo địa chỉ IP và port, báo lỗi nếu target không tồn tại, giữ lại các target không thuộc phạm vi xóa. |
| `rebuild.sh` | Xây dựng lại danh sách target động từ file backup hợp lệ, hỗ trợ khôi phục cả danh sách rỗng. |

Các script kiểm tra địa chỉ IP, port, nhãn bắt buộc, cấu trúc YAML và tính hợp lệ của danh sách target. Cấu hình được sao lưu trước khi cập nhật và thay thế thông qua file tạm bằng `os.replace()`, đồng thời bảo toàn owner, group và quyền truy cập của file.

Sau review PR #58, đã sửa lỗi cú pháp Python trong `rebuild.sh`, chuẩn hóa shebang và quyền thực thi của cả ba script.

Trong các trường hợp kiểm thử dữ liệu đầu vào không hợp lệ, script trả về mã lỗi và không làm thay đổi nội dung file target; kết quả được xác minh thông qua checksum. Script ghi log kết quả thực hiện và hỗ trợ khôi phục cấu hình từ file backup hợp lệ.

### 2.3. Hướng dẫn sử dụng và rollback

Mã nguồn các script được lưu tại [infra/target-management/vm2/scripts/](../../infra/target-management/vm2/scripts/).

Cú pháp sử dụng trên Linux (thay các tham số minh họa bằng giá trị thực tế):

| Thao tác | Cú pháp |
|---|---|
| Thêm target | `./scripts/add-target.sh IP PORT HOST SITE RACK "Cloud Simulation" ROLE` |
| Xóa target | `./scripts/remove-target.sh IP PORT` |
| Khôi phục từ backup | `./scripts/rebuild.sh /path/to/backup.yml` |

Khi kiểm thử, sử dụng biến môi trường `TARGET_FILE` để chỉ định bản sao cấu hình riêng, tránh tác động đến File SD đang vận hành. Khi triển khai trên VM1, thực thi từ thư mục triển khai script với quyền phù hợp và phối hợp với thành viên phụ trách VM1 trước khi thay đổi cấu hình thực tế.

Quy trình sử dụng:

1. Kiểm tra cấu hình target hiện tại, xác định đúng file cần cập nhật và chuẩn bị bản sao lưu.
2. Sử dụng `add-target.sh` để bổ sung target Cloud Simulation.
3. Kiểm tra kết quả thực thi, tính hợp lệ của YAML và trạng thái target trên Prometheus.
4. Sử dụng `remove-target.sh` để loại bỏ target không còn nhu cầu giám sát.
5. Nếu cần rollback, chọn file backup phù hợp, kiểm tra tính hợp lệ và sử dụng `rebuild.sh` để khôi phục danh sách target.
6. Kiểm tra lại nội dung cấu hình, checksum (khi cần đối chiếu bản khôi phục), quyền file, nhật ký và trạng thái các target sau khi khôi phục.

Các file backup được lưu với tên có timestamp để phân biệt từng phiên bản cấu hình. Khi cập nhật thất bại do dữ liệu không hợp lệ, các trường hợp đã kiểm thử xác nhận file target không bị thay đổi.

Hướng dẫn chi tiết về cú pháp sử dụng, cơ chế sao lưu, kiểm thử và rollback được kế thừa từ [báo cáo tuần 6](week6-vm2-report.md), mục II.2.5 và II.3–II.7, đã được review và tích hợp tại PR #58.

## 3. Kết quả kiểm thử

Kết quả dưới đây được kế thừa từ các phiên kiểm thử sau review PR #58 trong ngày 16–17/12/2026.

### 3.1. Kiểm thử script trên VM2

Kiểm thử được thực hiện trên bản sao cấu hình riêng thông qua biến môi trường `TARGET_FILE`, không tác động đến cấu hình File SD đang vận hành trên VM1.

| Nội dung kiểm thử | Kết quả |
|---|---|
| Kiểm tra cú pháp Bash | 3/3 PASS |
| Kiểm tra cú pháp Python nhúng trong script | 3/3 PASS |
| Kiểm thử hồi quy `add-target.sh` | 8/8 PASS |
| Kiểm thử hồi quy `remove-target.sh` | 5/5 PASS |
| Kiểm thử hồi quy `rebuild.sh` | 8/8 PASS |
| Tổng kiểm thử hồi quy | 21/21 PASS |
| Kiểm thử bảo toàn owner, group và quyền file | 3/3 PASS |
| Kiểm tra dữ liệu đầu vào không hợp lệ | PASS |
| Kiểm tra target trùng lặp hoặc không tồn tại | PASS |
| Kiểm tra khôi phục từ backup hợp lệ và từ danh sách rỗng | PASS |
| Từ chối backup không hợp lệ | PASS |

Các trường hợp thành công được đối chiếu với nội dung YAML mong đợi. Các trường hợp lỗi được xác minh không làm thay đổi file target. Chi tiết từng nhóm kiểm thử được trình bày tại mục II.6 của [báo cáo tuần 6](week6-vm2-report.md).

### 3.2. Kiểm thử tích hợp trên Prometheus VM1

Phối hợp với thành viên phụ trách VM1 để kiểm tra cấu hình File SD, đồng bộ script và xác minh khả năng tự động nhận diện thay đổi target thông qua Prometheus HTTP API.

Các target Cloud Simulation được mô phỏng bằng Node Exporter tạm thời trên VM2 tại port 19100 và endpoint không có dịch vụ lắng nghe tại port 19101. Đây là các target mô phỏng phục vụ kiểm thử, không phải tài nguyên Cloud được cấp phát thực tế.

| Nội dung kiểm thử | Kết quả |
|---|---|
| Trạng thái trước kiểm thử | 11/11 scrape targets UP |
| Đồng bộ script giữa VM2 và VM1 | SHA256 trùng khớp |
| Thêm target có exporter hoạt động (Ca 1) | PASS |
| Prometheus phát hiện target mới | 2,10 giây |
| Target mới chuyển sang UP | 16,54 giây |
| Trạng thái sau khi thêm target hoạt động | 12/12 scrape targets UP |
| Gỡ target đang hoạt động khỏi Prometheus (Ca 2) | 1,06 giây |
| Gỡ target có chủ đích không phát sinh AS-09 của target thử nghiệm | PASS trong 150,8 giây theo dõi |
| Thêm target không có exporter (Ca 3) | PASS |
| AS-09 chuyển sang Firing | 136,89 giây kể từ khi add hoàn thành |
| Trạng thái trong kiểm thử Ca 3 | 11/12 scrape targets UP, 1 target DOWN |
| Gỡ target DOWN khỏi Prometheus | 5,33 giây |
| Hoàn tất cleanup sau khi gỡ target DOWN | 25,54 giây |
| Cảnh báo AS-09 sau cleanup | Đã được giải quyết; Telegram nhận thông báo resolved |
| Khôi phục nội dung cấu hình File SD ban đầu | SHA256 trước và sau trùng khớp |
| Dọn dẹp Node Exporter tạm | PASS |
| Trạng thái sau kiểm thử | 11/11 scrape targets UP |

Prometheus được xác minh sử dụng File SD với chu kỳ làm mới 30 giây. Trong phiên kiểm thử tích hợp, các thao tác add/remove không yêu cầu restart Prometheus hoặc thay đổi alert rule hiện có.

Kết quả cho thấy các thao tác cập nhật File SD thực hiện trên target động, không thay đổi cấu hình static của VM1, VM2 và VM3. Sau khi dọn dẹp, danh sách File SD trở về trạng thái ban đầu và các target giám sát hiện có đều UP tại thời điểm xác minh.

Chức năng `rebuild.sh` đã được kiểm thử trong môi trường cô lập trên VM2; không thực hiện rebuild trực tiếp trên File SD đang hoạt động của VM1 nhằm tránh thay thế toàn bộ danh sách target chung khi không cần thiết.

Chi tiết kịch bản, cách đo và minh chứng được trình bày tại mục II.7 của [báo cáo tuần 6](week6-vm2-report.md).

## 4. Đối chiếu yêu cầu SCRUM-106

| Yêu cầu được giao trên Jira | Kết quả thực hiện |
|---|---|
| Rà soát cấu hình File SD và script tuần 6 | Đã hoàn thành. |
| Đối chiếu yêu cầu mới nhất của nhóm trưởng và quy định dự án | Đã thực hiện theo review PR #58, PR #56 và QĐ-10. |
| Hoàn thiện ba script add/remove/rebuild | Đã hoàn thành và tích hợp tại PR #58. |
| Kiểm tra dữ liệu đầu vào, target trùng lặp hoặc không tồn tại | Đã kiểm thử hồi quy. |
| Chuẩn hóa cấu trúc YAML và labels | Đã thực hiện và kiểm tra kết quả cập nhật. |
| Kiểm tra tính hợp lệ của YAML sau khi cập nhật | Đã kiểm tra nội dung YAML trong các trường hợp kiểm thử thành công. |
| Sao lưu và khôi phục khi cập nhật thất bại | Có cơ chế backup, từ chối dữ liệu không hợp lệ và kiểm thử khôi phục bằng rebuild trên bản sao. |
| Kiểm thử thêm, xóa và xây dựng lại danh sách target | 21/21 trường hợp hồi quy PASS; add/remove đã kiểm thử trực tiếp trên VM1. |
| Prometheus tự động nhận diện thay đổi File SD | Đã xác minh qua Prometheus HTTP API trên VM1. |
| File SD chỉ quản lý target Cloud Simulation | Đã thực hiện theo QĐ-10. |
| Không ảnh hưởng đến target giám sát cố định | Không thay đổi cấu hình static; 11/11 scrape targets UP sau kiểm thử. |
| Tài liệu sử dụng, kiểm thử, rollback và ảnh minh chứng | Đã có tài liệu, minh chứng tại PR #58 và tổng hợp trong báo cáo tuần 7. |
| Script, cấu hình và tài liệu quản lý target động trên GitHub | Các sản phẩm kỹ thuật liên quan đã tích hợp vào main qua PR #56 và PR #58. |
| Tạo Pull Request bàn giao SCRUM-106 | Báo cáo và minh chứng bổ sung được bàn giao tại [PR #81](https://github.com/MayaThao/hkdn-monitoring/pull/81). |

## 5. Rà soát bổ sung theo tiêu chí nghiệm thu của dự án

Đối chiếu tiêu chí AC17 trong [tài liệu tiêu chí nghiệm thu v0.4](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/acceptance_criteria.md) trên nhánh main, được tích hợp qua PR #72 ngày 20/12/2026. AC17 được kiểm thử bằng test case TC33 của Nhóm 4.

Các nội dung thêm target, tự động nhận diện target, gỡ target có chủ đích và phát sinh AS-09 đối với target không có exporter đã được kiểm thử tại PR #58.

Ngoài ra, thực hiện rà soát tĩnh cấu hình Dashboard tại [monitoring/grafana/dashboards/linux-server-monitoring.json](../../monitoring/grafana/dashboards/linux-server-monitoring.json) trên nhánh `origin/main` tại commit `67dcaab`.

Ghi nhận:

- Các biến lọc `environment`, `site`, `rack` và `server` sử dụng truy vấn động từ các nhãn của Prometheus.
- Các panel giám sát tài nguyên sử dụng biến `$server` để lựa chọn máy chủ.

Nội dung rà soát Dashboard phục vụ đối chiếu tiêu chí nghiệm thu chung của dự án, không phải yêu cầu kiểm thử trực tiếp của SCRUM-106. Chưa thực hiện kiểm thử hiển thị target Cloud Simulation thực tế trên Grafana, do đó chưa kết luận hoàn thành toàn bộ AC17.

Ngày 18/12/2026, Prometheus VM1 được kiểm tra thêm thông qua HTTP API mà không thay đổi cấu hình hệ thống. Tại thời điểm 19:41:16 (UTC+7), kết quả ghi nhận 11/11 scrape targets ở trạng thái UP. Đây là kết quả tại thời điểm kiểm tra, không đại diện cho độ ổn định liên tục của hệ thống.

## 6. Tài liệu và minh chứng

### 6.1. Sản phẩm kế thừa từ tuần 6

- Pull Request: [PR #58 – SCRUM-76](https://github.com/MayaThao/hkdn-monitoring/pull/58).
- Commit merge: `67dcaab`.
- Báo cáo chi tiết: [week6-vm2-report.md](week6-vm2-report.md).
- Mã nguồn: [infra/target-management/vm2/scripts/](../../infra/target-management/vm2/scripts/).
- Minh chứng kiểm thử sau review: [infra/evidence/16-12-2026-pr58-review/](../../infra/evidence/16-12-2026-pr58-review/) (25 ảnh).

Các script, tài liệu và minh chứng đã được merge vào nhánh main ngày 18/12/2026 thông qua PR #58. Báo cáo tuần 7 tham chiếu lại các sản phẩm này, không tạo bản sao mã nguồn hoặc ảnh minh chứng đã có trên repository.

Một số minh chứng chính:

| Hình ảnh | Nội dung |
|---|---|
| [15-vm2-pr58-final-regression-tests.png](../../infra/evidence/16-12-2026-pr58-review/15-vm2-pr58-final-regression-tests.png) | Kiểm thử hồi quy 21/21 PASS. |
| [14-vm2-pr58-file-ownership-preservation.png](../../infra/evidence/16-12-2026-pr58-review/14-vm2-pr58-file-ownership-preservation.png) | Kiểm thử bảo toàn quyền file 3/3 PASS. |
| [19-vm1-pr58-live-add-target-discovery.png](../../infra/evidence/16-12-2026-pr58-review/19-vm1-pr58-live-add-target-discovery.png) | Prometheus tự động phát hiện target mới. |
| [20-vm1-pr58-live-remove-target-no-as09.png](../../infra/evidence/16-12-2026-pr58-review/20-vm1-pr58-live-remove-target-no-as09.png) | Gỡ target có chủ đích không phát sinh AS-09. |
| [21-vm1-pr58-live-down-target-as09-firing.png](../../infra/evidence/16-12-2026-pr58-review/21-vm1-pr58-live-down-target-as09-firing.png) | Kiểm thử target không có exporter và cảnh báo AS-09. |
| [23-vm1-pr58-as09-cleanup-and-config-restoration.png](../../infra/evidence/16-12-2026-pr58-review/23-vm1-pr58-as09-cleanup-and-config-restoration.png) | Cleanup và xác minh cấu hình được khôi phục. |

### 6.2. Minh chứng bổ sung tuần 7

| STT | Hình ảnh | Nội dung |
|---|---|---|
| 01 | [01-week7-ac17-dashboard-variables.png](../../infra/evidence/week7-vm2-file-sd-ac17/01-week7-ac17-dashboard-variables.png) | Rà soát các biến lọc động của Dashboard trên repository. |
| 02 | [02-week7-ac17-dashboard-panel-queries.png](../../infra/evidence/week7-vm2-file-sd-ac17/02-week7-ac17-dashboard-panel-queries.png) | Rà soát truy vấn PromQL của các panel giám sát. |
| 03 | [03-week7-ac17-prometheus-target-baseline.png](../../infra/evidence/week7-vm2-file-sd-ac17/03-week7-ac17-prometheus-target-baseline.png) | Xác minh trạng thái 11/11 scrape targets UP trên VM1 tại thời điểm kiểm tra. |

## 7. Phạm vi và giới hạn kiểm thử

- File SD chỉ quản lý các target động thuộc Cloud Simulation; không thay đổi cấu hình static của ba VM cố định.
- Các target Cloud Simulation trong phiên kiểm thử là endpoint mô phỏng trên VM2.
- Chức năng rebuild được kiểm thử trong môi trường cô lập, chưa thực hiện trên file cấu hình đang hoạt động của VM1.
- Chưa kiểm thử trường hợp nhiều tiến trình đồng thời thay đổi file target.
- Các số liệu thời gian là kết quả đo trong phiên kiểm thử ngày 16–17/12/2026, không phải cam kết thời gian cho mọi lần triển khai.
- Rà soát Dashboard là nội dung bổ sung phục vụ đối chiếu AC17, chưa bao gồm kiểm thử hiển thị target động thực tế trên Grafana và không thay đổi cấu hình Dashboard của Nhóm 3B.

## 8. Kết luận

Đã hoàn thiện ba script quản lý target động theo yêu cầu review của nhóm trưởng, chuẩn hóa cấu hình File SD và labels, kiểm tra dữ liệu đầu vào, bổ sung cơ chế sao lưu và khôi phục cấu hình. Kiểm thử hồi quy đạt 21/21 PASS và kiểm thử bảo toàn quyền file đạt 3/3 PASS.

Kết quả kiểm thử tích hợp trên VM1 xác nhận Prometheus tự động nhận diện thao tác thêm và xóa target động mà không cần restart dịch vụ hoặc thay đổi cấu hình static của ba VM cố định. Sau kiểm thử, nội dung file cấu hình được khôi phục về trạng thái ban đầu với SHA256 trùng khớp và 11/11 scrape targets UP tại thời điểm xác minh.

Các kết quả kỹ thuật đã được review và merge tại PR #58. Báo cáo tuần 7 tổng hợp kết quả kế thừa, đối chiếu yêu cầu Jira SCRUM-106 và bổ sung minh chứng bàn giao Task 3 tại [PR #81](https://github.com/MayaThao/hkdn-monitoring/pull/81). Phần rà soát Dashboard chỉ là nội dung bổ sung, không được sử dụng để kết luận hoàn thành toàn bộ AC17.