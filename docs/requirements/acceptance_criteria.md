# Acceptance Criteria – Tiêu chí nghiệm thu

**Dự án:** N4.7 – Hệ thống Monitoring cho Server, Cloud Simulation và Data Center Simulation  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-26, SCRUM-79  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 21/11/2026  
**Ngày cập nhật:** 17/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – Phiên bản 0.4

---

## 1. Mục đích

Tài liệu xác định các tiêu chí nghiệm thu đối với hệ thống Monitoring được xây dựng trong dự án N4.7 cho các đối tượng thuộc nhóm Server, Cloud Simulation và Data Center Simulation.

Các tiêu chí này được sử dụng để:

- Xác định những chức năng và yêu cầu hệ thống cần đáp ứng.
- Làm căn cứ xây dựng Test Plan và Test Case.
- Đánh giá kết quả kiểm thử Prototype.
- Đảm bảo các nhóm có cùng cách hiểu về phạm vi và kết quả cần đạt.

Lưu ý:

- Mọi ngưỡng và giới hạn thời gian được tham chiếu bằng ký hiệu và mã BL; giá trị nằm ở `docs/requirements/baseline.md` (nguồn duy nhất). Tài liệu này không chép lại giá trị.
- Thuật ngữ tuân thủ `docs/requirements/requirements-fr-nfr.md` mục 2.1: **Server**, **Cloud Simulation**, **Data Center Simulation**, **Monitoring**. Phạm vi theo `docs/requirements/scope-server-cloud-datacenter.md`.
- Cloud Simulation và Data Center Simulation là mô phỏng ở mức logic trên các VM của Prototype, không phải triển khai trên hạ tầng Cloud hoặc Data Center thực tế.
- Mã tiêu chí giữ dạng `ACxx` như các bản trước để không làm gãy truy vết ở các tài liệu khác (P-10 trong `requirements-fr-nfr.md`).

## 2. Cấu hình tham chiếu và nguyên tắc đo lường

### 2.1. Các thông số cấu hình

| Thông số                            | Ký hiệu  | Nguồn giá trị                               | Ghi chú                                                                |
| ----------------------------------- | -------- | ------------------------------------------- | ---------------------------------------------------------------------- |
| Prometheus scrape interval          | `S`      | Xem `baseline.md` BL-01                     | Chu kỳ thu thập Metrics                                                |
| Prometheus rule evaluation interval | `E`      | Xem `baseline.md` BL-02                     | Chu kỳ đánh giá Alert Rules                                            |
| Alert rule duration                 | `F`      | Xem `baseline.md` theo từng rule            | Thời gian điều kiện phải duy trì trước khi cảnh báo chuyển sang Firing |
| Alertmanager `group_wait`           | `G`      | Xem `baseline.md` BL-03                     | Thời gian chờ trước khi gửi nhóm cảnh báo đầu tiên                     |
| Số lượng VM tối thiểu               | `N`      | Xem `baseline.md` BL-16.1                   | Số VM cần giám sát trong Prototype                                     |
| Ngưỡng CPU                          | `Y_CPU`  | Xem `baseline.md` BL-04.1                   | Phần trăm CPU sử dụng                                                  |
| Ngưỡng RAM                          | `Y_RAM`  | Xem `baseline.md` BL-05.1                   | Phần trăm RAM sử dụng                                                  |
| Ngưỡng Disk                         | `Y_DISK` | Xem `baseline.md` BL-06.1                   | Phần trăm Disk sử dụng                                                 |
| Thời gian phục hồi tối đa           | `W`      | Xem `baseline.md` BL-13.10                  | Thời gian nhận thông báo phục hồi                                      |
| Thời gian triển khai tối đa         | `T`      | Xem `baseline.md` BL-16.2                   | Thời gian thành viên khác dựng lại môi trường                          |
| Giới hạn tài nguyên Prometheus      | `R`      | Xem `baseline.md` BL-15.1 – BL-15.3         | Mức sử dụng tài nguyên cho phép                                        |
| Khung giờ hoạt động VM1             | `H_ON`   | BL-22.8 (Draft, `rd2-rd3-specification.md`) | 16:00 – 23:00 mọi ngày (GĐ-18); mọi phép đo thực hiện trong khung      |

### 2.2. Nguyên tắc đo thời gian cảnh báo

Thời gian cảnh báo được tính từ thời điểm bắt đầu tạo ra sự cố (`t0`, `baseline.md` mục 2.2) đến thời điểm thông báo được nhận tại Telegram.

Thời gian này có thể bao gồm:

- Thời gian chờ đến lần scrape tiếp theo.
- Thời gian đánh giá Alert Rule.
- Thời gian duy trì điều kiện cảnh báo (`for`).
- Thời gian chờ nhóm cảnh báo (`group_wait`).
- Thời gian xử lý và gửi thông báo.

Công thức ước lượng:

`Alert Latency ≈ Scrape Delay + Evaluation Delay + Rule Duration + Group Wait + Notification Delay`

Lưu ý:

- Đây là công thức ước lượng, không phải cam kết rằng các thành phần luôn cộng tuyến tính trong mọi trường hợp. Cận trên lý thuyết của từng tình huống ở `baseline.md` mục 5.2.
- Thời gian thực tế được đo bằng kiểm thử và báo cáo bởi Nhóm 4.

Cần phân biệt:

- **Detection Time:** Thời gian từ khi sự cố bắt đầu đến khi Alert Rule chuyển sang trạng thái Firing.
- **Notification Time:** Thời gian từ khi sự cố bắt đầu đến khi thông báo được nhận tại Telegram.
- **Recovery Time:** Thời gian từ khi khắc phục sự cố đến khi nhận được thông báo Resolved.

Điều kiện chung của mọi phiên đo:

- Ba VM và máy dùng để đo đồng bộ giờ, sai lệch ≤ 1 giây (NFR-12). Kiểm tra `timedatectl` trước mỗi phiên và ghi vào kết quả.
- Phiên đo nằm trong khoảng 16:15 – 22:50 của khung `H_ON`; không đo trong 15 phút đầu khung (`baseline.md` P-32).
- Cấu hình đang chạy trên VM1 khớp với `main` (P-31): ghi mã commit của `main` và `sha256sum` của `prometheus.yml`, `alert_rules.yml`, `alertmanager.yml` trên VM1 vào kết quả.
- Mỗi phiên chỉ chạy một kịch bản sự cố; giữa hai lần đo chờ mọi Alert về Inactive (GĐ-12).
- Mốc thời gian ghi theo UTC.

### 2.3. Bảng quy ước tham số nghiệm thu (Variables Reference)

Bảng dưới liệt kê toàn bộ biến số xuất hiện trong các tiêu chí của tài liệu này. Giá trị của các biến **không** được ghi tại đây; nguồn duy nhất là `docs/requirements/baseline.md` (cột "Mã Baseline"). Khi có khác biệt giữa tài liệu này và `baseline.md`, `baseline.md` là nguồn quyết định. Riêng BL-22.x đang ở trạng thái Draft trong `docs/design/rd2-rd3-specification.md`, chuyển sang `baseline.md` khi chốt.

Phân biệt bắt buộc giữa `F_*` và `X_*` (chi tiết: `baseline.md` mục 2.1):

| Tiêu chí so sánh | `F_*` – Thời gian duy trì trong rule                                                    | `X_*` – Giới hạn thời gian phát hiện + gửi thông báo                                                                           |
| ---------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Bản chất         | Tham số cấu hình của Alert Rule (trường `for`)                                          | Giới hạn nghiệm thu trong Acceptance Criteria                                                                                  |
| Đo từ → đến      | Từ lần evaluation đầu tiên thấy điều kiện đúng (Pending) → lần evaluation chuyển Firing | Từ thời điểm sự cố thực sự bắt đầu (`t0`, `baseline.md` mục 2.2) → thời điểm notification được nhận tại Telegram               |
| Bao gồm          | Chỉ thời gian duy trì điều kiện                                                         | Chờ scrape + thời gian scrape/probe + trễ cửa sổ `rate()` (nếu có) + chờ evaluation + `F_*` + `group_wait` + trễ giao Telegram |
| Quan hệ          | `F_*` là một thành phần của `X_*`                                                       | `X_*` luôn lớn hơn `F_*` tương ứng                                                                                             |

| Ký hiệu      | Loại                                            | Ý nghĩa                                                                                                                                              | Dùng tại         | Mã Baseline                |
| ------------ | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | -------------------------- |
| `N`          | Giới hạn nghiệm thu                             | Số lượng VM tối thiểu có Node Exporter ở trạng thái `UP`                                                                                             | AC01             | BL-16.1                    |
| `Y_CPU`      | Ngưỡng kích hoạt (cấu hình rule)                | Ngưỡng CPU Usage (%)                                                                                                                                 | AC04             | BL-04.1                    |
| `Y_RAM`      | Ngưỡng kích hoạt (cấu hình rule)                | Ngưỡng RAM Usage (%) tính từ MemAvailable                                                                                                            | AC05             | BL-05.1                    |
| `Y_DISK`     | Ngưỡng kích hoạt (cấu hình rule)                | Ngưỡng Disk Usage (%) trên filesystem thuộc phạm vi giám sát                                                                                         | AC06             | BL-06.1                    |
| `Y_WEB_TIME` | Ngưỡng kích hoạt (cấu hình rule)                | Ngưỡng thời gian phản hồi HTTP; phải nhỏ hơn probe timeout                                                                                           | AC20             | BL-09.1                    |
| `Y_DB_CONN`  | Ngưỡng kích hoạt (cấu hình rule)                | Ngưỡng Connection Usage (%) của Database                                                                                                             | AC21             | BL-11.1                    |
| `F_CPU`      | Thời gian duy trì trong rule (`for`)            | Thời gian CPU Usage phải liên tục vượt `Y_CPU` trước khi Alert chuyển Firing                                                                         | AC04             | BL-04.2                    |
| `F_RAM`      | Thời gian duy trì trong rule (`for`)            | Thời gian RAM Usage phải liên tục vượt `Y_RAM` trước khi Alert chuyển Firing                                                                         | AC05             | BL-05.2                    |
| `F_DISK`     | Thời gian duy trì trong rule (`for`)            | Thời gian Disk Usage phải liên tục vượt `Y_DISK` trước khi Alert chuyển Firing                                                                       | AC06             | BL-06.2                    |
| `F_WEB_TIME` | Thời gian duy trì trong rule (`for`)            | Thời gian phản hồi HTTP phải liên tục vượt `Y_WEB_TIME` khi probe vẫn thành công                                                                     | AC20             | BL-09.2                    |
| `F_DB_CONN`  | Thời gian duy trì trong rule (`for`)            | Thời gian Connection Usage phải liên tục vượt `Y_DB_CONN`                                                                                            | AC21             | BL-11.2                    |
| `X_HOST`     | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Host Down                                                                                            | AC03             | BL-13.1                    |
| `X_CPU`      | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo CPU cao                                                                                              | AC04             | BL-13.2                    |
| `X_RAM`      | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo RAM cao                                                                                              | AC05             | BL-13.3                    |
| `X_DISK`     | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Disk cao                                                                                             | AC06             | BL-13.4                    |
| `X_WEB`      | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Web Service Down                                                                                     | AC07             | BL-13.5                    |
| `X_DB`       | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Database Unreachable                                                                                 | AC08             | BL-13.6                    |
| `X_SCRAPE`   | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Scrape Target Failure                                                                                | AC19             | BL-13.7                    |
| `X_WEB_TIME` | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Web Response Time cao                                                                                | AC20             | BL-13.8                    |
| `X_DB_CONN`  | Giới hạn nghiệm thu (phát hiện + gửi thông báo) | Thời gian tối đa từ `t0` đến khi nhận thông báo Database Connections cao                                                                             | AC21             | BL-13.9                    |
| `W`          | Giới hạn nghiệm thu (phục hồi)                  | Thời gian tối đa từ khi điều kiện được khắc phục đến khi nhận thông báo Resolved. Không chứa `F_*` và `group_wait`, nhưng phụ thuộc `group_interval` | AC10             | BL-13.10, BL-17            |
| `T`          | Giới hạn nghiệm thu (vận hành)                  | Thời gian tối đa (giờ) để thành viên khác dựng lại môi trường theo tài liệu và đạt AC01, AC02                                                        | AC12             | BL-16.2                    |
| `R`          | Giới hạn nghiệm thu (vận hành)                  | Mức sử dụng tài nguyên cho phép của Prometheus; gồm ba thành phần `R_MEM`, `R_CPU`, `R_DISK`                                                         | AC14             | BL-15.1, BL-15.2, BL-15.3  |
| `P_HB`       | Cấu hình bộ heartbeat                           | Chu kỳ kiểm tra của heartbeat                                                                                                                        | AC25             | BL-22.1 (Draft)            |
| `N_HB`       | Cấu hình bộ heartbeat                           | Số lần thất bại liên tiếp trước khi báo                                                                                                              | AC25             | BL-22.2 (Draft)            |
| `T_STALE`    | Cấu hình bộ heartbeat                           | Ngưỡng cũ của Watchdog                                                                                                                               | AC25             | BL-22.4 (Draft)            |
| `W_CORR`     | Cấu hình dịch vụ tương quan                     | Cửa sổ gom cảnh báo                                                                                                                                  | AC27, AC29       | BL-22.5 (Draft)            |
| `H_ON`       | Vận hành                                        | Khung giờ hoạt động VM1; khoảng gửi tin của heartbeat là `H_ON` trừ `G_START` đầu khung và `G_END` cuối khung                                        | AC14, AC26, AC31 | BL-22.8 – BL-22.10 (Draft) |

Ghi chú:

- `F_HOST`, `F_WEB_DOWN`, `F_DB`, `F_SCRAPE` (BL-07, BL-08, BL-10, BL-12) tồn tại trong `baseline.md` nhưng không được ghi tường minh trong điều kiện của AC03, AC07, AC08, AC19 vì các tình huống này dùng điều kiện trạng thái (probe/scrape thất bại). Chúng vẫn là một thành phần của `X_*` tương ứng.
- `S`, `E`, `G` ở mục 2.1 là tham số cấu hình, không phải giới hạn nghiệm thu; giá trị tại BL-01, BL-02, BL-03.
- Thay đổi bất kỳ `F_*`, `S`, `E`, `G` hoặc cửa sổ `rate()` đều làm thay đổi giá trị tối thiểu hợp lệ của `X_*` – phải tính lại theo `baseline.md` mục 5.2.

### 2.4. Quy tắc đạt khi kiểm thử lặp

Áp dụng cho mọi AC có kiểm thử lặp (AC15, AC25, AC27), thống nhất với `baseline.md` mục 2.3:

- Một tình huống **đạt** khi mọi lần chạy đều phát hiện đúng (tỷ lệ 100 %) và **giá trị lớn nhất** của các lần đo không vượt giới hạn `X_*` (hoặc `W`) tương ứng. Không dùng trung bình hay trung vị để kết luận đạt.
- Báo cáo vẫn ghi giá trị nhỏ nhất, lớn nhất và trung vị để phân tích.
- Lần chạy bị hỏng vì nguyên nhân ngoài hệ thống (mất điện máy host, Tailscale đứt ngoài kịch bản) ghi lại và chạy bù, không loại bỏ âm thầm.

## 3. Tiêu chí nghiệm thu chức năng

### 3.1. Quy ước mức độ

| Mức độ       | Ý nghĩa                                                  |
| ------------ | -------------------------------------------------------- |
| B – Bắt buộc | Tiêu chí cần đạt để Prototype được nghiệm thu.           |
| N – Nên có   | Tiêu chí nên đạt nếu đủ thời gian và điều kiện kỹ thuật. |
| T – Tùy chọn | Tiêu chí mở rộng, thực hiện nếu còn nguồn lực.           |

Cột Test Case dùng mã của Nhóm 4 trong `docs/contributions/test-cases.md` (TC01 – TC48), Nhóm 4 đã xác nhận ngày 15/12/2026. Cột này ghi các test case chính của mỗi AC; danh sách đầy đủ theo chiều TC → AC ở cột "Truy vết yêu cầu" của `test-cases.md`.

### 3.2. Phát hiện sự cố và thông báo

| ID   | Tiêu chí                                     | Mức độ       | Điều kiện nghiệm thu                                                                                                                                                                                                                                                                               | Phương pháp kiểm thử                                                                                                                                                                                                                                                                                                                                                        | Test Case   |
| ---- | -------------------------------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- |
| AC01 | Thu thập Metrics từ các Server               | B – Bắt buộc | Prometheus thu thập được Metrics từ Node Exporter trên tối thiểu `N` VM, gồm cả VM Monitoring (P-16). Các target hoạt động bình thường có trạng thái `UP`. Trong `N` VM, chỉ VM Web và VM Database được giám sát Host Down (AS-04); VM Monitoring do bộ heartbeat giám sát (AC25).                 | Kiểm tra trang Targets và chạy truy vấn của BL-16.1: `count(count by (host) (up{job="node"} == 1)) >= N`.                                                                                                                                                                                                                                                                   | TC26        |
| AC02 | Hiển thị thông tin Monitoring trên Dashboard | B – Bắt buộc | Grafana hiển thị CPU, RAM, Disk, Network và trạng thái của từng VM; Dashboard dịch vụ hiển thị trạng thái HTTP probe và thời gian phản hồi của Web, trạng thái TCP probe và số kết nối của Database (FR-11, FR-12).                                                                                | Truy cập Dashboard và đối chiếu giá trị từng panel với truy vấn trực tiếp trên Prometheus tại cùng thời điểm.                                                                                                                                                                                                                                                               | TC27, TC28  |
| AC03 | Phát hiện Host Down                          | B – Bắt buộc | Khi VM Web hoặc VM Database bị tắt hoặc mất kết nối, hệ thống gửi cảnh báo Host Down trong thời gian không quá `X_HOST` phút. Không áp dụng cho VM Monitoring (P-03, xem AC25).                                                                                                                    | Ngắt đột ngột VM (`VBoxManage controlvm <vm> poweroff` hoặc ngắt card mạng), ghi `t0` và thời điểm nhận Telegram.                                                                                                                                                                                                                                                           | TC07 – TC09 |
| AC04 | Phát hiện CPU Usage cao                      | B – Bắt buộc | Khi CPU Usage vượt `Y_CPU`% liên tục trong `F_CPU` phút, hệ thống gửi thông báo trong thời gian không quá `X_CPU` phút kể từ khi điều kiện bắt đầu.                                                                                                                                                | `stress-ng` có giới hạn thời gian trên VM Web hoặc VM Database, ghi `t0` và thời điểm nhận Telegram.                                                                                                                                                                                                                                                                        | TC01, TC02  |
| AC05 | Phát hiện Memory Usage cao                   | B – Bắt buộc | Khi RAM Usage (tính từ MemAvailable) vượt `Y_RAM`% liên tục trong `F_RAM` phút, hệ thống gửi thông báo trong thời gian không quá `X_RAM` phút kể từ khi điều kiện bắt đầu. Số liệu phải là RAM thật của VM, không dùng Metric giả lập.                                                             | Tạo tải bộ nhớ có kiểm soát bằng `stress-ng --vm`, ghi `t0` và thời điểm nhận Telegram.                                                                                                                                                                                                                                                                                     | TC03, TC04  |
| AC06 | Phát hiện Disk Usage cao                     | B – Bắt buộc | Khi Disk Usage của filesystem thuộc phạm vi giám sát (BL-06.1) vượt `Y_DISK`% liên tục trong `F_DISK` phút, hệ thống gửi thông báo trong thời gian không quá `X_DISK` phút kể từ khi điều kiện bắt đầu.                                                                                            | Ghi file dung lượng lớn vào filesystem thử nghiệm `/mnt/testfs` trên VM Web (P-17), không ghi vào `/`.                                                                                                                                                                                                                                                                      | TC05, TC06  |
| AC07 | Phát hiện Web Service Down                   | B – Bắt buộc | Khi Nginx ngừng hoặc không truy cập được qua HTTP trong khi VM Web vẫn chạy, hệ thống gửi cảnh báo trong thời gian không quá `X_WEB` phút.                                                                                                                                                         | Dừng Nginx bằng `systemctl stop nginx`, ghi `t0` và thời điểm nhận Telegram.                                                                                                                                                                                                                                                                                                | TC10 – TC12 |
| AC08 | Phát hiện Database Unreachable               | B – Bắt buộc | Khi cổng MySQL `3306` không kết nối được từ VM Monitoring (TCP probe, QĐ-02), hệ thống gửi cảnh báo `MySQLUnavailable` trong thời gian không quá `X_DB` phút.                                                                                                                                      | Dừng MySQL hoặc chặn cổng 3306 trong khi VM Database vẫn chạy, ghi `t0` và thời điểm nhận Telegram.                                                                                                                                                                                                                                                                         | TC16 – TC18 |
| AC19 | Phát hiện Prometheus Scrape Target Failure   | B – Bắt buộc | Khi một exporter không scrape được trong khi Server chứa nó vẫn hoạt động, hệ thống gửi cảnh báo trong thời gian không quá `X_SCRAPE` phút.                                                                                                                                                        | Dừng exporter thật (ví dụ `prometheus-node-exporter` trên VM Web). Không dùng target giả không có exporter.                                                                                                                                                                                                                                                                 | TC21 – TC23 |
| AC20 | Phát hiện Web Response Time cao              | N – Nên có   | Khi thời gian phản hồi HTTP vượt `Y_WEB_TIME` trong `F_WEB_TIME` phút trong khi probe vẫn thành công, hệ thống gửi thông báo trong thời gian không quá `X_WEB_TIME` phút. `Y_WEB_TIME` nhỏ hơn probe timeout.                                                                                      | Tạo độ trễ có kiểm soát trên chính target của job `blackbox-http` (P-18). Không dùng job tạm ngoài `prometheus.yml` trên `main`.                                                                                                                                                                                                                                            | TC13 – TC15 |
| AC21 | Phát hiện Database Connections cao           | N – Nên có   | Khi Connection Usage vượt `Y_DB_CONN`% trong `F_DB_CONN` phút, hệ thống gửi thông báo trong thời gian không quá `X_DB_CONN` phút. Khi vượt cả ngưỡng critical (BL-21.4), chỉ nhận tin critical (IH-2).                                                                                             | Mở số phiên MySQL thật có kiểm soát; được phép hạ tạm `max_connections` nếu ghi lại giá trị trước và sau khi thử.                                                                                                                                                                                                                                                           | TC19, TC20  |
| AC22 | Phát hiện lỗi gửi Notification               | N – Nên có   | Khi Alertmanager gửi Telegram thất bại, Alert `AlertmanagerTelegramNotificationFailure` chuyển Firing và hiển thị trên Alertmanager UI hoặc Grafana. Không yêu cầu tin AS-10 đến được Telegram (P-04).                                                                                             | Thay token Telegram bằng giá trị sai trong cấu hình thử nghiệm, kích hoạt một cảnh báo nguồn, kiểm tra Alert và Metric `alertmanager_notifications_failed_total`; khôi phục token.                                                                                                                                                                                          | TC24, TC25  |
| AC09 | Nội dung thông báo cảnh báo                  | B – Bắt buộc | Thông báo Telegram có tối thiểu `host` (hoặc `instance`), tên cảnh báo, `severity`, thời điểm phát sinh; dòng đầu nêu `severity`, tên cảnh báo, `host` (NFR-14). Nên kèm `environment` và đường dẫn Dashboard (FR-22).                                                                             | Kích hoạt một cảnh báo của mỗi nhóm (tài nguyên, Web, Database, Monitoring) và kiểm tra nội dung tin nhận được trên điện thoại.                                                                                                                                                                                                                                             | TC30        |
| AC10 | Thông báo phục hồi                           | B – Bắt buộc | Khi điều kiện cảnh báo không còn và Alert chuyển Resolved, hệ thống gửi thông báo phục hồi trong thời gian không quá `W` phút kể từ khi điều kiện được khắc phục. Áp dụng cho AS-01 – AS-09.                                                                                                       | Khắc phục sự cố đang Firing, ghi thời điểm khắc phục và thời điểm nhận tin `RESOLVED`.                                                                                                                                                                                                                                                                                      | TC31, TC35  |
| AC11 | Hạn chế cảnh báo trùng lặp do sự cố Host     | N – Nên có   | Khi một VM ngừng hoạt động, chỉ gửi cảnh báo Host Down (AS-04); AS-05, AS-07 và AS-09 cùng nhãn `host` bị chặn (IH-1). Khi dịch vụ lỗi nhưng VM vẫn hoạt động, cảnh báo dịch vụ vẫn được gửi. Khi cùng tình huống có cả warning và critical trên cùng máy, chỉ gửi critical (IH-2).                | Ca 1: ngắt đột ngột VM Web → chỉ nhận AS-04; AS-05 và AS-09 của VM Web bị chặn. Ca 2: ngắt đột ngột VM Database → chỉ nhận AS-04; AS-07 và AS-09 của VM Database bị chặn. Ca âm 1: chỉ dừng Nginx khi VM Web vẫn chạy → AS-05 vẫn được gửi. Ca âm 2: chỉ dừng MySQL khi VM Database vẫn chạy → AS-07 vẫn được gửi. Ca IH-2: AC21 với Connection Usage vượt ngưỡng critical. | TC09, TC29  |
| AC23 | Nhãn đối tượng và bộ lọc Dashboard           | B – Bắt buộc | Mọi target có đủ nhãn `host`, `environment`, `site`, `rack`, `role` theo `baseline.md` mục 2.5; không target nào có nhãn `env` hoặc `scenario`. Dashboard tổng quan lọc được theo `environment` (`Server`, `Cloud Simulation`, `Data Center Simulation`), `site`, `rack` và `host` (FR-09, FR-13). | Truy vấn `up` và `probe_success` trên Prometheus, đối chiếu nhãn từng target với bảng mục 2.5. Trên Grafana, chọn từng giá trị của mỗi biến lọc và kiểm tra panel chỉ còn target tương ứng.                                                                                                                                                                                 | TC26, TC28  |

Ghi chú về AC19:

- AC19 được chuyển lên nhóm Bắt buộc từ v0.3 vì PRB09 là **Bắt buộc** (`problem-survey.md` mục 5) và AS-09 là **Must** (`alert-scenarios.md` mục 9.2).
- Phép thử AC19 thực hiện khi Server chứa exporter vẫn hoạt động, để cảnh báo không bị IH-1 chặn.
- Trường hợp chính Prometheus hoặc Alertmanager ngừng hoạt động do bộ heartbeat phát hiện (AC25), không thuộc AC19.

Ghi chú về AC11:

- Không dùng lệnh `shutdown` để tắt VM: systemd dừng Nginx/MySQL trước khi mạng mất, khiến HTTP/TCP probe thất bại trước ICMP probe và AS-05/AS-07 có thể chuyển Firing trước AS-04.
- Khi kiểm thử, ghi thời điểm Firing của AS-04 và của cảnh báo phụ thuộc để xác nhận AS-04 Firing trước khi notification của cảnh báo phụ thuộc được gửi (`alert-scenarios.md` mục 8.2).
- AC11 giữ mức Nên có theo FR-24 (Should). Nếu bộ heartbeat và dịch vụ tương quan được nghiệm thu, AC27 kiểm tra tiếp tầng tương quan phía sau inhibition.

Ghi chú về AC20 – AC22: chuyển từ "đề xuất" (v0.3) thành tiêu chí chính thức mức Nên có, vì AS-06, AS-08, AS-10 đã có đặc tả chốt (`alert-scenarios.md` v0.2) và rule trên `main` (PR #61). Mức Nên có giữ theo PRB06, PRB08, PRB10.

## 4. Tiêu chí nghiệm thu kỹ thuật và vận hành

| ID   | Tiêu chí                              | Mức độ       | Điều kiện nghiệm thu                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Phương pháp kiểm thử                                                                                                                                                                         | Test Case         |
| ---- | ------------------------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- |
| AC12 | Khả năng tái tạo môi trường           | B – Bắt buộc | Một thành viên không tham gia dựng môi trường triển khai lại theo tài liệu trong thời gian không quá `T` giờ, xuất phát từ trạng thái GĐ-10, và đạt AC01, AC02.                                                                                                                                                                                                                                                                                                          | Bấm giờ, ghi nhật ký từng bước và mọi chỗ phải hỏi lại (mỗi lần hỏi là một lỗi tài liệu cần sửa).                                                                                            | TC33              |
| AC13 | Quản lý cấu hình                      | B – Bắt buộc | (a) Cấu hình Prometheus, Alert Rules, Alertmanager (cả `alertmanager.yml` và `alertmanager-c3.yml`), Blackbox, Dashboard và datasource Grafana nằm trong Git; Dashboard nạp bằng provisioning (FR-15). (b) `promtool check config`, `promtool check rules`, `amtool check-config` thành công (FR-26, FR-36). (c) Rule không ghi cứng địa chỉ IP (NFR-08). (d) Tập giá trị `host`, `environment`, `site`, `rack`, `role` khớp danh sách ở `baseline.md` mục 2.5 (NFR-11). | Kiểm tra repository, chạy ba lệnh kiểm tra, tìm địa chỉ IP trong file rule, liệt kê giá trị nhãn bằng `count by (<nhãn>) (up)`.                                                              | TC32, TC41        |
| AC14 | Kiểm thử ổn định                      | N – Nên có   | Hệ thống chạy tổng cộng ≥ 24 giờ trong ≥ 4 khung `H_ON` liên tiếp, không có lần `up == 0` nào ngoài kịch bản (bỏ 15 phút đầu mỗi khung). Prometheus không vượt `R`. Cách đo đã chốt ngày 15/12/2026 (`baseline.md` P-32 (2)). Phương án mở rộng, không bắt buộc: một lần chạy liên tục 24 giờ bằng `active-until` ở Tuần 11, khi P-30 đã xong và người giữ máy chứa VM1 đồng ý.                                                                                          | Không chạy kịch bản sự cố trong thời gian thử; đo theo BL-15.1 – BL-15.5 trong từng khung.                                                                                                   | TC37 – TC39       |
| AC15 | Kiểm thử lặp lại                      | B – Bắt buộc | Mỗi tình huống thuộc AC03 – AC08 và AC19 được kiểm thử 10 – 20 lần và đạt theo mục 2.4. Trong cùng phiên thử, không phát sinh cảnh báo nào không do kịch bản gây ra (không báo động giả, NFR-03). Mọi phiên thỏa điều kiện chung ở mục 2.2.                                                                                                                                                                                                                              | Chạy lại từng kịch bản bằng script của Nhóm 2 / Nhóm 4, tổng hợp Detection Time, Notification Time; đối chiếu danh sách Alert đã Firing trong phiên với danh sách mong đợi.                  | TC34 – TC36, TC42 |
| AC16 | Tài liệu giới hạn và hướng phát triển | B – Bắt buộc | Tài liệu nêu rõ giới hạn của Prototype, chức năng chưa triển khai và hướng phát triển; tối thiểu gồm các giới hạn còn lại sau khi có heartbeat (NFR-13): VM Monitoring và VM Web ngừng cùng lúc; Telegram lỗi hoàn toàn; sự cố ngoài khung `H_ON`; dịch vụ tương quan dừng; topology chỉ 1 site, 2 rack, 3 máy; kiểm thử ổn định đo cộng dồn theo khung (AC14) nên không kiểm chứng được lỗi chỉ xuất hiện khi chạy liên tục quá 7 giờ.                                  | Rà soát báo cáo kỹ thuật và tài liệu thiết kế theo danh sách trên.                                                                                                                           | TC44              |
| AC17 | Thêm và gỡ target Cloud Simulation    | N – Nên có   | Thêm một target Cloud Simulation chỉ bằng một mục trong `monitoring/prometheus/file_sd/targets.yml` (hoặc script quản lý target), kèm đủ nhãn theo AC23; Prometheus nhận target trong vòng `refresh_interval` và Dashboard hiển thị mà không sửa Dashboard. Gỡ target có chủ đích làm target biến mất khỏi Prometheus mà **không** sinh cảnh báo AS-09 (P-26).                                                                                                           | Thêm, rồi gỡ một target có exporter chạy thật; ghi thời điểm và kiểm tra trang Targets, Dashboard, danh sách Alert. Thêm một địa chỉ không có exporter phải sinh AS-09 (ca âm).              | TC33              |
| AC18 | Tài liệu và trách nhiệm nhóm          | B – Bắt buộc | Mỗi nhóm hoàn thiện tài liệu thuộc phạm vi phụ trách. Team Leader tổng hợp và kiểm tra tính nhất quán giữa các tài liệu trước khi bàn giao.                                                                                                                                                                                                                                                                                                                              | Rà soát tài liệu của các nhóm và kiểm tra tính nhất quán.                                                                                                                                    | – (rà soát)       |
| AC24 | Bảo mật cơ bản                        | B – Bắt buộc | Không có Telegram bot token, mật khẩu Database hoặc Grafana trong lịch sử Git; mật khẩu mặc định Grafana đã đổi; cổng exporter và MySQL chỉ cho VM Monitoring truy cập; tài khoản của `mysqld_exporter` chỉ có quyền tối thiểu (NFR-10).                                                                                                                                                                                                                                 | Quét lịch sử Git bằng công cụ tìm secret (ví dụ `gitleaks`); thử đăng nhập Grafana bằng mật khẩu mặc định; thử kết nối cổng exporter, MySQL từ VM Web; `SHOW GRANTS` cho tài khoản exporter. | TC40              |
| AC32 | Bền vững dữ liệu qua khởi động lại    | B – Bắt buộc | Sau khi khởi động lại VM Monitoring (hằng ngày theo `H_ON`), dữ liệu TSDB trước đó vẫn truy vấn được; Dashboard, datasource Grafana và silence của Alertmanager còn nguyên (NFR-16).                                                                                                                                                                                                                                                                                     | Ghi một mốc truy vấn và tạo một silence thử trước khi tắt VM1 cuối khung; đầu khung hôm sau kiểm tra lại.                                                                                    | TC45              |

## 5. Tiêu chí cho thành phần tự phát triển (RD-2, RD-3, RD-4)

Nguồn: `docs/design/rd2-rd3-specification.md` v0.3 mục 3.7, 4.11, 5.2. FR-29 – FR-36 trong `requirements-fr-nfr.md` mục 5.5 (Đề xuất). Kịch bản HB-x, CR-x định nghĩa trong tài liệu đặc tả, không chép lại ở đây.

| ID   | Tiêu chí                                    | Mức độ       | Điều kiện nghiệm thu                                                                                                                                                                                                                                                                                                                                                                                                | Phương pháp kiểm thử                                                                                                              | Test Case |
| ---- | ------------------------------------------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | --------- |
| AC25 | Heartbeat phát hiện hệ thống giám sát ngừng | B – Bắt buộc | HB-1, HB-2 chạy 10 lần mỗi kịch bản trong khoảng gửi tin: 10/10 lần có tin sự cố gửi từ VM Web (không qua Alertmanager) trong giới hạn thời gian ở `rd2-rd3-specification.md` mục 3.7 (Draft: HB-1 ≤ 110 s, HB-2 ≤ 255 s); 10/10 lần có tin khôi phục. HB-3 có tin `UNREACHABLE` trong giới hạn của HB-1.                                                                                                           | Theo HB-1 – HB-3; ghi `t0` (UTC); mốc gửi tin lấy từ trường `date` trong phản hồi Telegram ở nhật ký heartbeat. Đạt theo mục 2.4. | TC43      |
| AC26 | Heartbeat không báo giả theo lịch VM1       | B – Bắt buộc | HB-6, HB-7: ít nhất 4 khung `H_ON` liên tiếp (tổng ≥ 24 giờ trong khung) không có tin sự cố nào, kể cả lúc tắt và bật VM1 theo lịch.                                                                                                                                                                                                                                                                                | Theo HB-6, HB-7; đối chiếu nhật ký heartbeat với lịch sử tin Telegram.                                                            | TC43      |
| AC27 | Tương quan cảnh báo đúng nguyên nhân gốc    | B – Bắt buộc | CR-1 – CR-4 chạy 10 lần mỗi kịch bản với cấu hình C3: mỗi lần đúng 1 tin sự cố và 1 tin khôi phục; nguyên nhân gốc và phạm vi ảnh hưởng đúng như bảng 4.11. CR-6: 2 tin cho 2 sự cố. CR-7: đúng 1 tin "đã xảy ra và tự khôi phục". CR-8: `MySQLExporterCannotConnect` gửi thẳng Telegram, dịch vụ không nhận. CR-9: chuyển tiếp nguyên dạng, không mở sự cố. CR-6 – CR-9 mỗi kịch bản 1 lần. CR-10 (unit test) đạt. | Theo CR-1 – CR-10; đối chiếu tin Telegram với nhật ký JSON của dịch vụ (FR-35) và chỉ số `correlator_*`.                          | TC46      |
| AC28 | Cảnh báo khi dịch vụ tương quan dừng        | B – Bắt buộc | CR-5: `CorrelatorDown` đến Telegram trong vòng 2 phút sau khi dừng dịch vụ.                                                                                                                                                                                                                                                                                                                                         | Theo CR-5.                                                                                                                        | TC47      |
| AC29 | Độ trễ thêm của tương quan                  | N – Nên có   | Với cùng kịch bản, Notification Time của C3 không vượt Notification Time của C2 quá `W_CORR` + 15 giây.                                                                                                                                                                                                                                                                                                             | Thực nghiệm RD-4, so C2 với C3 trên CR-1 – CR-3.                                                                                  | TC48      |
| AC30 | Giám sát chính bộ heartbeat                 | N – Nên có   | HB-5: `HeartbeatStale` đến Telegram. Prometheus trên VM1 thu được `heartbeat_last_check_timestamp_seconds`, `heartbeat_status`, `heartbeat_alerting_enabled`, `heartbeat_telegram_up`; tuổi timestamp ≤ 2 × `P_HB` khi heartbeat chạy; `heartbeat_alerting_enabled` = 1 trong 16:15 – 22:50 và = 0 ngoài khoảng đó khi không có file ngoại lệ. HB-12: token sai thì `heartbeat_telegram_up` = 0 trong 10 phút.      | Theo HB-5, HB-12; truy vấn Prometheus trên VM1.                                                                                   | TC43      |
| AC31 | Heartbeat theo khung giờ và ngoại lệ        | B – Bắt buộc | HB-8: VM1 chưa lên lúc hết `G_START` thì có tin `UNREACHABLE` trong giới hạn mục 3.7 (Draft: trước 16:16:50). HB-9: không có tin khi `pause-until` còn hiệu lực; có tin khi hết hiệu lực mà VM1 chưa bật. HB-10: có tin khi `active-until` còn hiệu lực. HB-11: `pause-until` thắng, nhật ký ghi xung đột.                                                                                                          | Theo HB-8 – HB-11.                                                                                                                | TC43      |

Ghi chú:

- FR-29 – FR-36 và AC25 – AC31 đang ở trạng thái Đề xuất cùng `rd2-rd3-specification.md`. Các giá trị BL-22.x chốt sau HB-1 – HB-3 và RD-4; khi đó AC25, AC29 dùng giá trị chốt.
- Thực nghiệm so sánh C0 – C3 (STT 35) cần thêm tiêu chí cho C0, C1 (số tin gửi đi, số tin trùng). Chưa đưa vào bản này vì RD-4 chưa có thiết kế thực nghiệm chi tiết; bổ sung ở bản 0.5.

## 6. Quy tắc Alert Inhibition

Quy tắc đã chốt ở `docs/requirements/alert-scenarios.md` mục 8.1; tài liệu này chỉ tham chiếu.

| Mã   | Cảnh báo gốc        | Cảnh báo bị chặn    | Label so khớp      | Kiểm tra tại |
| ---- | ------------------- | ------------------- | ------------------ | ------------ |
| IH-1 | AS-04 Host Down     | AS-05, AS-07, AS-09 | `host`             | AC11         |
| IH-2 | Severity `critical` | Severity `warning`  | `scenario`, `host` | AC11, AC21   |

Nguyên tắc:

- Ghép theo nhãn `host`, không theo `instance`: ICMP probe, HTTP probe, TCP probe và exporter trên cùng một VM có `instance` khác nhau.
- Không mặc định mọi Scrape Failure đều do Host Down; exporter có thể ngừng trong khi Server vẫn chạy (AC19).
- Cảnh báo có `role="monitoring"` không bị chặn vì một Server đích gặp sự cố.

## 7. Phạm vi kiểm thử và giới hạn

- Ngưỡng CPU, RAM, Disk chốt bằng số đo 7 ngày (`baseline.md` mục 4.4). `F_*`, `X_*`, `W` chốt theo giả định, thay bằng số đo sau phiên đo thử Tuần 7.
- Thời gian cảnh báo và phục hồi phải đo thực tế, không suy ra từ cấu hình.
- Phép thử gây tải thực hiện có kiểm soát, có giới hạn thời gian và bước khôi phục (FR-27).
- VM1 chỉ chạy trong khung `H_ON`. Sự cố ngoài khung không được phát hiện và không thuộc phạm vi nghiệm thu.
- Database Unreachable kiểm tra bằng TCP probe: chứng minh cổng 3306 nhận kết nối, không chứng minh truy vấn SQL thành công. SQL Query Check (FR-06) là Could.
- HTTP probe không bảo đảm toàn bộ chức năng nghiệp vụ của ứng dụng.
- Cloud Simulation và Data Center Simulation kiểm thử qua target có thật trên 3 VM, phân biệt bằng nhãn `environment`, `site`, `rack`; không nghiệm thu hạ tầng Cloud hoặc Data Center thực tế.
- Kết quả kiểm thử chỉ có giá trị khi cấu hình VM1 khớp `main` (mục 2.2). Kết quả đo trên cấu hình lệch (job tạm, target giả, rule sửa tay) ghi là "Không kết luận".

## 8. Ma trận truy vết Problem – Alert – Yêu cầu – Acceptance Criteria – Test Case

Nguồn đối chiếu:

- `docs/requirements/problem-survey.md` – PRB01 – PRB10.
- `docs/requirements/alert-scenarios.md` v0.2 – AS-01 – AS-10.
- `docs/requirements/requirements-fr-nfr.md` – FR-01 – FR-36, NFR-01 – NFR-16.
- `docs/contributions/test-cases.md` (Nhóm 4) – TC01 – TC48.
- Tài liệu này – AC01 – AC32.

### 8.1. Truy vết theo vấn đề (PRB ↔ AS ↔ FR/NFR ↔ AC ↔ TC)

| Problem ID                                               | Ưu tiên  | Alert ID                                | FR                                                               | NFR                     | AC trực tiếp | AC dùng chung / liên quan           | Test Case                            |
| -------------------------------------------------------- | -------- | --------------------------------------- | ---------------------------------------------------------------- | ----------------------- | ------------ | ----------------------------------- | ------------------------------------ |
| PRB01 – CPU sử dụng quá cao                              | Bắt buộc | AS-01 CPU Usage High                    | FR-01, FR-11, FR-16, FR-21 – FR-23, FR-27                        | NFR-01 – NFR-03         | AC04         | AC09, AC10, AC15                    | TC01, TC02; TC30, TC31, TC34         |
| PRB02 – RAM sử dụng gần hết                              | Bắt buộc | AS-02 Memory Available Low              | FR-01, FR-11, FR-16, FR-21 – FR-23, FR-27                        | NFR-01 – NFR-03         | AC05         | AC09, AC10, AC15                    | TC03, TC04; TC30, TC31, TC34         |
| PRB03 – Dung lượng ổ đĩa gần đầy                         | Bắt buộc | AS-03 Disk Usage High                   | FR-01, FR-11, FR-16, FR-21 – FR-23, FR-27                        | NFR-01 – NFR-03, NFR-06 | AC06         | AC09, AC10, AC15                    | TC05, TC06; TC30, TC31, TC34         |
| PRB04 – Server mất kết nối hoặc ngừng hoạt động          | Bắt buộc | AS-04 Host Down                         | FR-02, FR-09, FR-11, FR-17, FR-21 – FR-24, FR-27, FR-31 – FR-33  | NFR-01 – NFR-03, NFR-12 | AC03         | AC09 – AC11, AC15, AC27             | TC07 – TC09; TC29 – TC31, TC34       |
| PRB05 – Dịch vụ Web ngừng hoạt động                      | Bắt buộc | AS-05 Web Service Down                  | FR-03, FR-12, FR-18, FR-21 – FR-24, FR-27, FR-31 – FR-33         | NFR-01 – NFR-03         | AC07         | AC09 – AC11, AC15, AC27             | TC10 – TC12; TC29 – TC31, TC34       |
| PRB06 – Thời gian phản hồi Web tăng bất thường           | Nên có   | AS-06 Web Response Time High            | FR-03, FR-12, FR-18, FR-21 – FR-23, FR-27                        | NFR-02                  | AC20         | AC09, AC10                          | TC13 – TC15                          |
| PRB07 – Database không thể truy cập                      | Bắt buộc | AS-07 Database Unreachable              | FR-04 – FR-06, FR-12, FR-19, FR-21 – FR-24, FR-27, FR-31 – FR-33 | NFR-01 – NFR-03         | AC08         | AC09 – AC11, AC15, AC27             | TC16 – TC18; TC29 – TC31, TC34       |
| PRB08 – Số lượng kết nối Database tăng cao               | Nên có   | AS-08 Database Connections High         | FR-05, FR-12, FR-19, FR-21 – FR-23, FR-27                        | NFR-02                  | AC21         | AC09 – AC11                         | TC19, TC20                           |
| PRB09 – Prometheus không thu thập được dữ liệu từ Target | Bắt buộc | AS-09 Prometheus Scrape Target Failure  | FR-07, FR-09, FR-14, FR-20 – FR-24, FR-27, FR-31 – FR-33         | NFR-01 – NFR-04, NFR-13 | AC19         | AC01, AC09 – AC11, AC14, AC15, AC27 | TC21 – TC23; TC26, TC29 – TC31, TC34 |
| PRB10 – Alertmanager không gửi được thông báo            | Nên có   | AS-10 Alertmanager Notification Failure | FR-08, FR-14, FR-20, FR-22, FR-27                                | NFR-13                  | AC22         | AC16                                | TC24, TC25; TC44                     |

### 8.2. Truy vết các tiêu chí nền tảng, dùng chung, vận hành và thành phần tự phát triển (AC ↔ FR/NFR ↔ TC)

| AC   | Tiêu chí                                     | Mức độ | FR                   | NFR                     | Problem / Alert / Kịch bản liên quan                      | Test Case         |
| ---- | -------------------------------------------- | ------ | -------------------- | ----------------------- | --------------------------------------------------------- | ----------------- |
| AC01 | Thu thập Metrics từ các Server               | B      | FR-01, FR-07         | NFR-07                  | PRB01 – PRB04, PRB09 / AS-01 – AS-04, AS-09               | TC26              |
| AC02 | Hiển thị thông tin Monitoring trên Dashboard | B      | FR-10, FR-11, FR-12  | NFR-07, NFR-14          | PRB01 – PRB08 / AS-01 – AS-08                             | TC27, TC28        |
| AC09 | Nội dung thông báo cảnh báo                  | B      | FR-21, FR-22, FR-25  | NFR-14                  | PRB01 – PRB09 / AS-01 – AS-09                             | TC30              |
| AC10 | Thông báo phục hồi                           | B      | FR-23, FR-25         | NFR-02                  | PRB01 – PRB09 / AS-01 – AS-09                             | TC31, TC35        |
| AC11 | Hạn chế cảnh báo trùng lặp do sự cố Host     | N      | FR-09, FR-24         | –                       | PRB04, PRB05, PRB07 – PRB09 / AS-04, AS-05, AS-07 – AS-09 | TC09, TC29        |
| AC12 | Khả năng tái tạo môi trường                  | B      | FR-15                | NFR-07                  | –                                                         | TC33              |
| AC13 | Quản lý cấu hình                             | B      | FR-15, FR-26, FR-36  | NFR-08, NFR-11          | AS-01 – AS-10 (file Alert Rules)                          | TC32, TC41        |
| AC14 | Kiểm thử ổn định                             | N      | FR-10                | NFR-04 – NFR-06         | PRB09 / AS-09                                             | TC37 – TC39       |
| AC15 | Kiểm thử lặp lại                             | B      | FR-27                | NFR-01 – NFR-03, NFR-12 | PRB01 – PRB05, PRB07, PRB09 / AS-01 – AS-05, AS-07, AS-09 | TC34 – TC36, TC42 |
| AC16 | Tài liệu giới hạn và hướng phát triển        | B      | –                    | NFR-13, NFR-15          | PRB09, PRB10                                              | TC44              |
| AC17 | Thêm và gỡ target Cloud Simulation           | N      | FR-09, FR-15, FR-28  | NFR-08, NFR-09          | STT 33 / AS-09 (ca âm)                                    | TC33              |
| AC18 | Tài liệu và trách nhiệm nhóm                 | B      | –                    | NFR-15                  | –                                                         | – (rà soát)       |
| AC23 | Nhãn đối tượng và bộ lọc Dashboard           | B      | FR-09, FR-13         | NFR-11                  | STT 34 / mọi AS (inhibition, tương quan dùng nhãn)        | TC26, TC28        |
| AC24 | Bảo mật cơ bản                               | B      | FR-05                | NFR-10                  | –                                                         | TC40              |
| AC25 | Heartbeat phát hiện hệ thống giám sát ngừng  | B      | FR-29                | NFR-13                  | STT 31 / HB-1 – HB-3                                      | TC43              |
| AC26 | Heartbeat không báo giả theo lịch VM1        | B      | FR-29                | NFR-13                  | STT 31 / HB-6, HB-7                                       | TC43              |
| AC27 | Tương quan cảnh báo đúng nguyên nhân gốc     | B      | FR-31 – FR-33, FR-35 | –                       | STT 32 / CR-1 – CR-4, CR-6 – CR-10                        | TC46              |
| AC28 | Cảnh báo khi dịch vụ tương quan dừng         | B      | FR-34                | NFR-13                  | STT 32 / CR-5                                             | TC47              |
| AC29 | Độ trễ thêm của tương quan                   | N      | FR-36                | NFR-01                  | STT 35 / RD-4                                             | TC48              |
| AC30 | Giám sát chính bộ heartbeat                  | N      | FR-30                | NFR-13                  | STT 31 / HB-5, HB-12                                      | TC43              |
| AC31 | Heartbeat theo khung giờ và ngoại lệ         | B      | FR-29                | NFR-13                  | STT 31 / HB-8 – HB-11                                     | TC43              |
| AC32 | Bền vững dữ liệu qua khởi động lại           | B      | FR-10, FR-15         | NFR-16                  | –                                                         | TC45              |

### 8.3. Kiểm tra độ phủ

| Chiều truy vết                                     | Độ phủ                                         | Ghi chú                                                                      |
| -------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------------------------------------- |
| Problem ID                                         | 10/10 (PRB01 – PRB10)                          | Mỗi PRB có ít nhất một AS, một FR, một NFR và một AC chính thức              |
| Alert ID                                           | 10/10 (AS-01 – AS-10)                          | AS-06, AS-08, AS-10 có AC mức Nên có (AC20 – AC22)                           |
| Acceptance Criteria                                | 32/32 (AC01 – AC32)                            | Mọi AC có Test Case, trừ AC18 (rà soát của Team Leader)                      |
| Test Case                                          | 48/48 (TC01 – TC48)                            | Nhóm 4 xác nhận 15/12/2026; TC43 gộp HB-1 – HB-12                            |
| PRB "Bắt buộc" có AC bắt buộc trực tiếp            | 7/7 (PRB01 – PRB05, PRB07, PRB09)              |                                                                              |
| PRB "Bắt buộc" thuộc phạm vi kiểm thử lặp AC15     | 7/7                                            |                                                                              |
| FR, NFR mức Must có AC Bắt buộc kiểm tra trực tiếp | FR-13, NFR-10, NFR-16 đã có (AC23, AC24, AC32) | Khoảng trống của v0.3 (`requirements-traceability-matrix.md` mục 3) đã xử lý |
| Thành phần tự phát triển (STT 31 – 35) có AC       | 5/5                                            | STT 35 mới có AC29 (C2 so với C3); C0, C1 bổ sung ở bản 0.5                  |

Tiêu chí dùng chung:

- **AC09, AC10:** áp dụng cho mọi cảnh báo gửi đến Telegram và có hỗ trợ trạng thái Resolved.
- **AC11:** áp dụng cho quan hệ giữa Host Down và các cảnh báo dịch vụ, scrape trên cùng `host`, và giữa warning, critical của cùng tình huống.
- **AC15:** áp dụng cho AC03 – AC08 và AC19, không mặc định cho mọi AS-01 – AS-10.

Khoảng trống còn mở:

- FR-28 (thêm target) đang mức Could nhưng AC17 đã nâng lên Nên có theo phạm vi STT 33; chưa có FR cho việc gỡ target có chủ đích (P-26). Đề xuất nâng FR-28 lên Should và bổ sung vế gỡ target ở lần cập nhật FR/NFR tiếp theo.
- NFR-03 trong `requirements-fr-nfr.md` giới hạn kiểm thử lặp ở AS-01 – AS-05, AS-07, chưa gồm AS-09 như AC15 (P-21).

## 9. Trạng thái xác nhận

| Nội dung                       | Trạng thái                                                                                   |
| ------------------------------ | -------------------------------------------------------------------------------------------- |
| AC01 – AC24, AC32              | Draft 0.4 – Chờ review                                                                       |
| AC25 – AC31                    | Đề xuất – theo `rd2-rd3-specification.md` v0.5 (PR #62)                                      |
| AC14 (cách đo)                 | Đã chốt 15/12/2026: đo cộng dồn ≥ 24 giờ qua ≥ 4 khung (`baseline.md` P-32 (2))              |
| Cột Test Case                  | Nhóm 4 đã xác nhận hệ mã TC01 – TC48 (15/12/2026)                                            |
| Bảng quy ước tham số (mục 2.3) | Tham chiếu `baseline.md`; BL-22.x còn Draft                                                  |
| Các ngưỡng và thời gian        | Ngưỡng tài nguyên chốt bằng số đo; `F_*`, `X_*`, `W` chốt theo giả định, cập nhật sau đo thử |
| Phê duyệt cuối cùng            | Pending                                                                                      |

---

## 10. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ---------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 21/11/2026 | 0.1       | Tạo bản nháp Acceptance Criteria ban đầu: AC01–AC18, thông số tham chiếu, ma trận truy vết S1–S6.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| 21/11/2026 | 0.2       | Làm rõ nguyên tắc đo thời gian, sửa cách diễn đạt các tiêu chí AC03–AC08, bổ sung AC19 và đề xuất AC20–AC22, cập nhật ma trận truy vết và Alert Inhibition.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 24/11/2026 | 0.3       | Chuyển AC19 lên nhóm tiêu chí bắt buộc (sau AC08) theo PRB09 "Bắt buộc" và đưa AC19 vào phạm vi kiểm thử lặp AC15; Mục 5 chỉ còn AC20–AC22. Bổ sung mục 2.3 Bảng quy ước tham số nghiệm thu, phân biệt `F_*` và `X_*`, tham chiếu `docs/requirements/baseline.md`. Đổi `X` → `X_HOST` (AC03), bổ sung `F_DISK` (AC06). Sửa AC11 theo topology 3 VM (2 ca chính, 2 ca âm, ngắt VM đột ngột); Mục 6 ghép inhibition theo nhãn `host` thay cho `instance`. Mở rộng Mục 8 thành ma trận truy vết PRB ↔ AS ↔ FR/NFR ↔ AC ↔ TC, thay mã S1–S6 bằng AS-xx, bổ sung kiểm tra độ phủ. Chuẩn hóa thuật ngữ Server, Cloud Simulation, Data Center Simulation, Monitoring. Chuyển định dạng tài liệu theo khuôn chung của các tài liệu Nhóm 1.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 15/12/2026 | 0.4       | SCRUM-79. Mục 2.1 trỏ về mã BL thay cho "Chưa xác định"; thêm `H_ON`. Mục 2.2 thêm điều kiện chung của phiên đo (đồng bộ giờ, khung giờ VM1, cấu hình VM1 khớp `main`, UTC). Mục 2.3 thêm `X_WEB_TIME`, `X_DB_CONN`, tham số BL-22.x. Thêm mục 2.4 quy tắc đạt theo giá trị lớn nhất. AC01 ghi điều kiện Node Exporter VM Monitoring (P-16); AC02 thêm Dashboard dịch vụ (FR-12); AC05 cấm Metric giả lập; AC06 dùng `/mnt/testfs`; AC19, AC20 cấm target giả, job tạm. AC20 – AC22 thành tiêu chí chính thức mức Nên có, có `X_*`. AC11 thêm IH-2. AC13 thêm `amtool`, provisioning, không ghi cứng IP, tập nhãn cố định. AC14 đo cộng dồn ≥ 24 giờ qua ≥ 4 khung (P-32, chốt 15/12), chạy liên tục là phương án mở rộng; AC16 thêm giới hạn tương ứng. AC15 thêm vế không báo động giả. AC16 cập nhật giới hạn sau khi có heartbeat. AC17 thêm gỡ target, nâng lên Nên có. Thêm AC23 (nhãn, bộ lọc Dashboard), AC24 (bảo mật), AC32 (bền vững dữ liệu), mục 5 AC25 – AC31 (RD-2, RD-3, RD-4). Mục 6 tham chiếu IH-1, IH-2 đã chốt. Cột Test Case chuyển sang mã TC01 – TC48 của Nhóm 4 (Nhóm 4 xác nhận 15/12; thêm TC46 – TC48, TC43 gộp HB-1 – HB-9; cột truy vết AC trong `test-cases.md` cập nhật theo 0.4). Sửa link tới file không có trên repo. |
| 17/12/2026 | 0.4       | Đồng bộ với `rd2-rd3-specification.md` v0.5 (review PR #62): AC25 dùng giới hạn thời gian mục 3.7 và mốc `date` của Telegram; AC27 thêm CR-6 – CR-10; AC30 thêm kiểm tra chỉ số heartbeat và HB-12; AC31 chuyển Bắt buộc, thêm HB-10, HB-11.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

---

**Tài liệu liên quan:**

- Jira: SCRUM-26 (bản 0.1 – 0.3), SCRUM-79 (bản 0.4).
- `docs/requirements/problem-survey.md`, `docs/requirements/metrics-inventory.md`.
- `docs/requirements/alert-scenarios.md` v0.2 – đặc tả rule, IH-1, IH-2.
- `docs/requirements/requirements-fr-nfr.md` – FR-01 – FR-36, NFR-01 – NFR-16.
- `docs/requirements/baseline.md` – nguồn duy nhất của BL-xx.
- `docs/requirements/scope-server-cloud-datacenter.md` – phạm vi, QĐ-xx.
- `docs/design/rd2-rd3-specification.md` v0.3 – HB-x, CR-x, BL-22.x.
- `docs/contributions/test-cases.md` (Nhóm 4) – TC01 – TC48.
