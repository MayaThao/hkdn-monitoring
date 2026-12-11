# RD-1 – Giám sát Cloud và Data Center khác gì giám sát máy chủ

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-60  
**Người thực hiện:** Ngô Thảo My  
**Hỗ trợ thu thập tài liệu:** Nhóm 2 (thành phần Data Center), 3B (tổ chức dashboard nhiều site, nhiều cụm)  
**Ngày tạo:** 05/12/2026  
**Ngày cập nhật:** 11/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – phiên bản 0.2

---

## 1. Mục đích

Trả lời: giám sát Cloud và Data Center khác gì giám sát một máy chủ thông thường. Từ đó giải thích vì sao nhóm chọn mô phỏng một số đặc điểm trên 3 VM và để các đặc điểm còn lại ở mức lý thuyết. Phạm vi triển khai chi tiết xem `docs/requirements/scope-server-cloud-datacenter.md`.

## 2. Bảng so sánh

| Khía cạnh                            | Máy chủ đơn lẻ                                                            | Cloud                                                                                                                                                                                                                          | Data Center                                                                                                                                                                              |
| ------------------------------------ | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Đối tượng giám sát**               | Hệ điều hành, tài nguyên (CPU, RAM, ổ đĩa, mạng) và dịch vụ chạy trên máy | Các máy ảo (instance) được tạo và xóa theo nhu cầu, chạy trên hạ tầng dùng chung của nhà cung cấp [1]                                                                                                                          | Nhiều loại thiết bị vật lý: hệ thống điện (UPS, PDU, máy phát), làm mát, tủ rack, thiết bị mạng, máy chủ [8][9]                                                                          |
| **Cách biết có những đối tượng nào** | Khai báo cố định trong cấu hình                                           | Tự phát hiện qua API của nhà cung cấp; Prometheus có sẵn cơ chế service discovery cho EC2, GCE, Azure, OpenStack… [4]                                                                                                          | Theo danh sách kiểm kê thiết bị và vị trí lắp đặt (phòng, rack, vị trí trong rack)                                                                                                       |
| **Cách thu thập số liệu**            | Agent cài trên máy, ví dụ Node Exporter                                   | Agent trong instance, cộng với số liệu do nhà cung cấp đo từ bên ngoài, ví dụ kiểm tra trạng thái của EC2 [3]                                                                                                                  | Phần lớn thiết bị không cài được agent: UPS, PDU, switch dùng SNMP [6]; phần cứng máy chủ đọc qua bộ điều khiển quản lý (BMC) bằng chuẩn Redfish hoặc IPMI [5]; cảm biến nhiệt độ, độ ẩm |
| **Tầng bên dưới cần để ý**           | Không có, hoặc chỉ phần cứng của chính máy đó                             | Tầng ảo hóa dùng chung: máy ảo bị chậm khi các máy ảo khác trên cùng máy vật lý dùng nhiều CPU (thể hiện qua chỉ số CPU steal) [7]; lỗi của máy vật lý hoặc mạng nền làm instance hỏng dù hệ điều hành bên trong không lỗi [3] | Hạ tầng vật lý: điện là nguyên nhân phổ biến nhất của các sự cố nghiêm trọng [10]; nhiệt độ khí vào máy chủ được khuyến nghị trong khoảng 18–27 °C [11]                                  |
| **Một sự cố ảnh hưởng tới đâu**      | Một máy                                                                   | Một máy vật lý hoặc một vùng (zone) gặp sự cố làm nhiều instance hỏng cùng lúc                                                                                                                                                 | Một UPS, PDU, rack hoặc switch hỏng làm nhiều máy chủ mất cùng lúc                                                                                                                       |
| **Cách cảnh báo và xử lý**           | Cảnh báo theo ngưỡng của từng máy                                         | Cảnh báo theo mức dịch vụ; khi lỗi nằm ở máy vật lý, cách xử lý thường là chuyển instance sang máy vật lý khác hoặc tạo instance mới, thay vì sửa trong instance [3]                                                           | Phải nối các cảnh báo theo quan hệ vật lý để tìm nguyên nhân gốc; chặn bớt các cảnh báo hệ quả (inhibition) để không bị ngập thông báo [2][12]                                           |

## 3. Nhận xét

Đi từ máy chủ đơn lẻ sang Cloud rồi Data Center, cái khó không nằm ở việc đo thêm chỉ số, mà ở ba điểm:

1. **Tập đối tượng thay đổi liên tục.** Ở Cloud, danh sách máy cần giám sát thay đổi theo giờ. Hệ thống giám sát phải tự nhận máy mới, tự gỡ máy bị xóa và **không được báo động giả** khi một máy bị xóa có chủ đích.
2. **Quan hệ phụ thuộc.** Ở cả Cloud và Data Center, một lỗi ở tầng dưới (máy vật lý, rack, nguồn điện) gây ra hàng loạt cảnh báo ở tầng trên. Người vận hành cần biết **đâu là nguyên nhân, đâu là hệ quả**. Tài liệu SRE của Google cũng tách hai câu hỏi "cái gì hỏng" (triệu chứng) và "vì sao hỏng" (nguyên nhân) [2].
3. **Chính hệ thống giám sát cũng có thể hỏng.** Khi hệ thống lớn, việc máy giám sát ngừng hoạt động mà không ai biết là rủi ro thật, nên phải có cách giám sát từ bên ngoài.

Ba điểm này là lý do nhóm chọn các nội dung nghiên cứu và phát triển: target động, mô hình phân tầng rack, dịch vụ tương quan cảnh báo và bộ heartbeat.

## 4. Nhóm mô phỏng gì và vì sao

| Đặc điểm thực tế                                               | Cách nhóm làm trên 3 VM                                           | Mức        | Lý do                                                                                                                                                                                                                                                                 |
| -------------------------------------------------------------- | ----------------------------------------------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cloud: máy được tạo/xóa liên tục                               | Script thêm/bớt target qua `file_sd`; Prometheus tự nhận và tự gỡ | Mô phỏng   | `file_sd` mô phỏng vòng đời thêm/xóa target bằng file cấu hình, thử được cơ chế quản lý target động mà không cần tài khoản Cloud [4]. Cơ chế này không thay cho việc tự phát hiện instance qua API của nhà cung cấp (ví dụ `ec2_sd_config`); với Cloud thật xem QĐ-09 |
| Cloud: lỗi máy vật lý ảnh hưởng nhiều instance                 | Nhãn `rack` gắn cho nhiều target; tắt cùng lúc các VM cùng rack   | Mô phỏng   | Cùng bản chất với lỗi rack ở Data Center, dùng chung một cơ chế                                                                                                                                                                                                       |
| Data Center: phân tầng site → rack → máy → dịch vụ             | Nhãn `site`, `rack` và file mô hình phụ thuộc                     | Mô phỏng   | Là đầu vào cho dịch vụ tương quan cảnh báo                                                                                                                                                                                                                            |
| Data Center: tìm nguyên nhân gốc khi nhiều cảnh báo cùng lúc   | Dịch vụ tương quan cảnh báo (nhóm tự viết)                        | Triển khai | Trả lời trực tiếp điểm 2 ở mục 3; đo được hiệu quả bằng thực nghiệm                                                                                                                                                                                                   |
| Máy giám sát ngừng hoạt động                                   | Bộ heartbeat chạy ngoài VM1 (nhóm tự viết)                        | Triển khai | Trả lời điểm 3 ở mục 3                                                                                                                                                                                                                                                |
| Cloud thật: instance trên nhà cung cấp Cloud                   | Thử một instance AWS sau đánh giá chéo giữa kỳ (QĐ-09)            | Mở rộng    | Quyết định làm hay không ở Tuần 10; không tính vào nghiệm thu. Trước đó giữ Cloud ở mức mô phỏng (QĐ-03)                                                                                                                                                              |
| Cloud: tranh chấp CPU giữa các máy ảo (CPU steal)              | Chỉ quan sát nếu VirtualBox có báo chỉ số này                     | Mở rộng    | Chưa kiểm chứng VirtualBox có báo CPU steal hay không                                                                                                                                                                                                                 |
| Data Center: điện, làm mát, nhiệt độ, phần cứng, thiết bị mạng | Không làm                                                         | Lý thuyết  | Không có thiết bị thật. Nếu có, cách làm tương ứng là SNMP Exporter cho UPS, PDU, switch [6] và Redfish cho phần cứng máy chủ [5]                                                                                                                                     |

## 5. Tổ chức dashboard khi có nhiều địa điểm, nhiều cụm

Khi số máy tăng, một dashboard liệt kê từng máy không còn đọc được. Cách thường dùng là chia dashboard theo cấp, đi từ tổng quan xuống chi tiết [13][14]:

| Cấp       | Nội dung                                                                                  | Câu hỏi người vận hành cần trả lời |
| --------- | ----------------------------------------------------------------------------------------- | ---------------------------------- |
| Tổng quan | Số máy đang hoạt động và đang lỗi, mức CPU và RAM chung, trạng thái kết nối của từng nhóm | Có nhóm nào đang có vấn đề không?  |
| Nhóm      | Chọn một nhóm để xem CPU, RAM, ổ đĩa, mạng của các máy trong nhóm                         | Trong nhóm đó, máy nào bất thường? |
| Máy       | Chi tiết một máy                                                                          | Máy đó bị gì?                      |

Có hai cách chia nhóm:

|           | Theo địa điểm (multi-site)                                             | Theo cụm chức năng (multi-cluster)              |
| --------- | ---------------------------------------------------------------------- | ----------------------------------------------- |
| Chia theo | Nơi đặt máy: chi nhánh, trung tâm dữ liệu, phòng, rack                 | Việc máy làm: web, database, giám sát           |
| Dùng khi  | Muốn biết sự cố ở một nơi (mất điện, mất mạng) ảnh hưởng những máy nào | Muốn biết một dịch vụ còn đủ máy chạy hay không |
| Gần với   | Lỗi rack, lỗi site ở Data Center; lỗi zone ở Cloud                     | Cảnh báo theo mức dịch vụ ở Cloud               |

Hai cách không loại trừ nhau. Grafana làm được cả hai bằng biến dashboard: biến sau lọc theo biến trước, ví dụ chọn site rồi mới chọn rack, rồi chọn máy [14].

**Áp dụng vào hệ thống của nhóm:**

- Theo địa điểm: dùng nhãn `site`, `rack` đã có trong phạm vi mô phỏng (mục 4), biến dashboard đi theo thứ tự site → rack → `host`. Không thêm nhãn `cluster` riêng.
- `host` chỉ dùng để định danh từng máy (`vm-monitoring`, `vm-web`, `vm-db`), không dùng để phân nhóm.
- Theo chức năng: dùng nhãn `role` – `monitoring`, `webserver`, `database` (`baseline.md` mục 2.5, bổ sung 10/12/2026 theo PR #46). Với 3 VM, mỗi chức năng chỉ có một máy, nên lọc theo `role` cho cùng kết quả như lọc theo `host`; nhãn này có ích khi thêm máy cùng chức năng, ví dụ target động qua `file_sd`.
- Dashboard của 3B đã dùng `job="node"`, biến chọn máy theo `host` (#41) và có cấp tổng quan: số VM đang hoạt động, số cảnh báo đang firing (#50). Nhãn `site`, `rack` đã chốt (QĐ-10, `baseline.md` mục 2.5); bước tiếp theo là chuỗi biến site → rack → `host`.

Với 1 site và 2 rack, dashboard nhiều cấp chỉ cho thấy cách tổ chức hoạt động, không cho thấy lợi ích khi có hàng trăm máy (xem P-27 trong tài liệu phạm vi).

## 6. Giới hạn

- Mô phỏng trên 3 VM chỉ chứng minh **cơ chế** hoạt động đúng (tự nhận target, tìm đúng nguyên nhân gốc trên topology giả lập), không chứng minh hiệu quả ở quy mô Cloud hay Data Center thật.
- Các target động chạy trên chính 3 VM nên có cùng số liệu tài nguyên; chỉ dùng để thử vòng đời phát hiện đối tượng.
- Phần Data Center vật lý (điện, làm mát, phần cứng) chỉ trình bày lý thuyết.

## 7. Nguồn tham khảo

1. Mell, P., Grance, T. (2011). _The NIST Definition of Cloud Computing_, NIST SP 800-145. https://doi.org/10.6028/NIST.SP.800-145
2. Ewaschuk, R. _Monitoring Distributed Systems_, trong Google SRE Book, chương 6. https://sre.google/sre-book/monitoring-distributed-systems/
3. Amazon Web Services. _Status checks for Amazon EC2 instances_. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html
4. Prometheus. _Configuration – scrape_config, file_sd_config và các cơ chế service discovery_. https://prometheus.io/docs/prometheus/latest/configuration/configuration/ ; hướng dẫn file-based service discovery: https://prometheus.io/docs/guides/file-sd/
5. DMTF. _Redfish – Simple, Modern and Secure Management for Cloud and Web-Based Infrastructures_ (Technical Note; so sánh Redfish với IPMI, quản lý qua BMC). https://www.dmtf.org/sites/default/files/standards/documents/Redfish%20Tech%20Note.pdf
6. Prometheus. _SNMP Exporter_. https://github.com/prometheus/snmp_exporter
7. Opensource.com (2020). _Detecting CPU steal time in guest virtual machines_. https://opensource.com/article/20/1/cpu-steal-time
8. VNPT (2025). _Trung tâm dữ liệu (Data Center) là gì?_ https://vnpt.vn/doanh-nghiep/tu-van/trung-tam-du-lieu.html (Nhóm 2 thu thập)
9. ELCOM (2023). _Data Center là gì? Có gì bên trong một Trung tâm dữ liệu?_ https://www.elcom.com.vn/data-center-la-gi-co-gi-ben-trong-mot-trung-tam-du-lieu-1686199531 (Nhóm 2 thu thập)
10. Uptime Institute. _Annual Outage Analysis 2025_. https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2025
11. TechTarget. _Data center temperature and humidity guidelines_ (tóm tắt hướng dẫn nhiệt của ASHRAE TC 9.9). https://www.techtarget.com/searchdatacenter/tip/Data-center-temperature-and-humidity-guidelines
12. Prometheus. _Alertmanager – Grouping, Inhibition, Silences_. https://prometheus.io/docs/alerting/alertmanager/
13. Grafana Labs. _Grafana dashboard best practices – Dashboard management maturity model_ (dashboard phân cấp có drill-down, dùng biến thay vì mỗi máy một dashboard). https://grafana.com/docs/grafana/latest/best-practices/common-observability-strategies/
14. Grafana Labs. _Variables_. https://grafana.com/docs/grafana/latest/dashboards/variables/ (3B thu thập)

## 8. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                   |
| ---------- | --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 05/12/2026 | 0.1       | Tạo tài liệu: bảng so sánh 6 khía cạnh, nhận xét, lựa chọn mô phỏng, tổ chức dashboard nhiều địa điểm và nhiều cụm, nguồn tham khảo. Tổng hợp từ tài liệu của Nhóm 2 (Data Center) và 3B (dashboard).      |
| 10/12/2026 | 0.2       | Đồng bộ với QĐ-09, QĐ-10: thêm dòng Cloud thật (AWS) ở mức Mở rộng; mục 5 dùng nhãn `role` (`monitoring`, `webserver`, `database`) và nhãn `site`, `rack` đã chốt; cập nhật tình trạng dashboard theo #50. |
| 11/12/2026 | 0.2       | Mục 4, dòng Cloud tạo/xóa máy: sửa giải thích `file_sd` theo góp ý của Nhóm 2 – `file_sd` chỉ mô phỏng vòng đời target bằng file, không thay cho service discovery qua API nhà cung cấp.                   |
