# Ma trận truy vết yêu cầu

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-27  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 03/12/2026  
**Ngày cập nhật:** 18/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – phiên bản 0.4

---

File này nối mỗi vấn đề cần giám sát với tình huống cảnh báo, yêu cầu và tiêu chí nghiệm thu tương ứng, để kiểm tra xem vấn đề nào chưa có cách nghiệm thu. Đây là bản tối thiểu của Tuần 5. Bản đầy đủ (thêm cột test case và kết quả kiểm thử) làm ở Tuần 10.

Nguồn: `problem-survey.md`, `alert-scenarios.md`, `requirements-fr-nfr.md` (PR #24), `baseline.md` (PR #25), tiêu chí nghiệm thu bản 0.4 (PR #72), `docs/contributions/test-cases.md` (TC01 – TC48), `scope-server-cloud-datacenter.md`. Bảng AC ↔ FR/NFR ↔ TC đầy đủ ở `acceptance_criteria.md` mục 8.

## 1. Ma trận theo vấn đề

AC in đậm là tiêu chí kiểm tra trực tiếp vấn đề đó; các AC còn lại là tiêu chí dùng chung (nội dung tin nhắn, thông báo phục hồi, kiểm thử lặp...).

| Vấn đề                                 | Ưu tiên  | Tình huống cảnh báo | FR                                             | NFR               | AC                              | Baseline                | Nhận xét        |
| -------------------------------------- | -------- | ------------------- | ---------------------------------------------- | ----------------- | ------------------------------- | ----------------------- | --------------- |
| PRB01 CPU quá cao                      | Bắt buộc | AS-01               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03         | **AC04**, AC09, AC10, AC15      | BL-04.1, BL-04.2, BL-20 | Đủ              |
| PRB02 RAM gần hết                      | Bắt buộc | AS-02               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03         | **AC05**, AC09, AC10, AC15      | BL-05.1, BL-05.2        | Đủ              |
| PRB03 Ổ đĩa gần đầy                    | Bắt buộc | AS-03               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03, NFR-06 | **AC06**, AC09, AC10, AC15      | BL-06.1, BL-06.2        | Đủ              |
| PRB04 Máy chủ mất kết nối              | Bắt buộc | AS-04               | FR-02, FR-09, FR-17, FR-21–25, FR-27           | NFR-01–03         | **AC03**, AC09–AC11, AC15, AC25 | BL-07, BL-13.1          | Đủ              |
| PRB05 Web ngừng hoạt động              | Bắt buộc | AS-05               | FR-03, FR-09, FR-12, FR-18, FR-21–25, FR-27    | NFR-01–03         | **AC07**, AC09–AC11, AC15       | BL-08, BL-13.5          | Đủ              |
| PRB06 Web phản hồi chậm                | Nên có   | AS-06               | FR-03, FR-12, FR-18, FR-21–23, FR-25           | NFR-02            | **AC20** (Nên có)               | BL-09.1, BL-09.2        | Đủ ở mức Nên có |
| PRB07 Database không kết nối được      | Bắt buộc | AS-07               | FR-04–06, FR-09, FR-12, FR-19, FR-21–25, FR-27 | NFR-01–03         | **AC08**, AC09–AC11, AC15       | BL-10, BL-13.6          | Đủ              |
| PRB08 Kết nối Database quá nhiều       | Nên có   | AS-08               | FR-05, FR-12, FR-19, FR-21–23, FR-25           | NFR-02            | **AC21** (Nên có), AC11         | BL-11.1, BL-11.2        | Đủ ở mức Nên có |
| PRB09 Không lấy được số liệu từ target | Bắt buộc | AS-09               | FR-07, FR-09, FR-14, FR-20–25, FR-27           | NFR-01–04, NFR-13 | **AC19**, AC01, AC09–AC11, AC15 | BL-12, BL-13.7          | Đủ              |
| PRB10 Gửi thông báo thất bại           | Nên có   | AS-10               | FR-08, FR-14, FR-20–22                         | NFR-13            | **AC22** (Nên có), AC16         | BL-12.1                 | Đủ ở mức Nên có |

## 2. Phần mới theo phạm vi Tuần 5

Các mục dưới đây có trong phạm vi (`scope-server-cloud-datacenter.md`) và danh sách chức năng. Cập nhật 18/12/2026: FR-29 – FR-36 ở `requirements-fr-nfr.md` mục 5.5; AC17, AC23, AC25 – AC32 chính thức trong tiêu chí nghiệm thu bản 0.4, đồng bộ với `rd2-rd3-specification.md` v0.7.

| Nội dung                                                     | Danh sách chức năng | Đối tượng | FR                                   | AC                                          | Ghi chú                                                                                                          |
| ------------------------------------------------------------ | ------------------- | --------- | ------------------------------------ | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Cloud Simulation: target thêm/bớt động                       | STT 33              | OBJ-05    | FR-28 (chỉ phần thêm)                | AC17 (Nên có: thêm và gỡ, không sinh AS-09) | AC đã có phần gỡ target (P-26); FR-28 chưa nêu phần gỡ, bổ sung khi cập nhật yêu cầu                             |
| Data Center Simulation: nhãn site, rack và mô hình phụ thuộc | STT 34              | OBJ-06    | FR-09 (nhãn), FR-32 (`topology.yml`) | AC23 (Bắt buộc), AC13 (d), AC27             | Đủ                                                                                                               |
| Bộ heartbeat                                                 | STT 31              | OBJ-04    | FR-29, FR-30                         | AC25, AC26, AC31 (Bắt buộc); AC30 (Nên có)  | AC16 cập nhật giới hạn theo heartbeat và soak test (AC 0.4). Khung VM1 15:00 – 00:00 (GĐ-18) tính vào AC26, AC31 |
| Dịch vụ tương quan cảnh báo                                  | STT 32              | OBJ-04    | FR-31 – FR-35                        | AC27, AC28 (Bắt buộc)                       | CR-1 – CR-10 (CR-10 là unit test)                                                                                |
| Thực nghiệm giảm cảnh báo dư thừa                            | STT 35              | –         | FR-36                                | AC29 (Nên có)                               | Chỉ so C2 với C3; C0, C1 bổ sung ở tiêu chí nghiệm thu bản 0.5                                                   |

## 3. Yêu cầu Must chưa có AC bắt buộc kiểm tra trực tiếp

Danh sách khoảng trống của bản 0.3 và cách xử lý trong tiêu chí nghiệm thu bản 0.4:

| Yêu cầu        | Bản 0.3                     | Bản 0.4                                                                  | Trạng thái                                            |
| -------------- | --------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------- |
| FR-03          | AC07, AC20 (đề xuất)        | AC07 (Bắt buộc, khả dụng); AC20 (Nên có, thời gian phản hồi)             | Chấp nhận: phần thời gian phản hồi là Should (AS-06)  |
| FR-09, FR-13   | AC11, AC17 (không bắt buộc) | AC23 (Bắt buộc): nhãn đối tượng và bộ lọc Dashboard                      | Đã xử lý                                              |
| FR-10, NFR-06  | AC14 (không bắt buộc)       | AC32 (Bắt buộc): dữ liệu còn sau khởi động lại; AC14 (Nên có): soak test | Một phần: thời gian lưu BL-14 chưa có phép kiểm riêng |
| FR-12          | AC02                        | AC02 nêu FR-12 (dashboard Web, Database)                                 | Đã xử lý                                              |
| FR-15          | AC12, AC13                  | AC13 (a): Dashboard nạp bằng provisioning                                | Đã xử lý                                              |
| FR-26          | AC13                        | AC13 (b): `promtool` và `amtool`                                         | Đã xử lý                                              |
| NFR-03         | AC15                        | AC15: không phát sinh cảnh báo ngoài kịch bản trong phiên thử            | Đã xử lý                                              |
| NFR-08, NFR-11 | AC13                        | AC13 (c), (d): không ghi cứng IP; nhãn đúng theo từng target             | Đã xử lý                                              |
| NFR-10         | –                           | AC24 (Bắt buộc): bảo mật cơ bản                                          | Đã xử lý                                              |
| NFR-12         | AC15                        | `acceptance_criteria.md` mục 2.2: đồng bộ giờ là điều kiện mọi phiên đo  | Đã xử lý                                              |
| NFR-16         | –                           | AC32 (Bắt buộc)                                                          | Đã xử lý                                              |

## 4. Độ phủ

| Kiểm tra                                     | Kết quả                                                                                 |
| -------------------------------------------- | --------------------------------------------------------------------------------------- |
| Vấn đề có tình huống cảnh báo                | 10/10                                                                                   |
| Vấn đề có FR                                 | 10/10                                                                                   |
| Vấn đề có AC chính thức                      | 10/10 (PRB06, PRB08, PRB10 có AC mức Nên có, phù hợp vì cả ba là Nên có)                |
| Vấn đề Bắt buộc có AC Bắt buộc               | 7/7                                                                                     |
| Đặc trưng Cloud/Data Center Simulation có AC | 2/2 (Cloud: AC17, Nên có; Data Center: AC23 Bắt buộc, AC27)                             |
| Thành phần tự phát triển có FR và AC         | FR 3/3, AC 3/3 (heartbeat, tương quan Bắt buộc; thực nghiệm RD-4 Nên có)                |
| Test case                                    | 48/48 (TC01 – TC48, Nhóm 4 xác nhận 15/12/2026); mọi AC có test case trừ AC18 (rà soát) |
| Yêu cầu Must còn khoảng trống                | FR-10, NFR-06: thời gian lưu dữ liệu chưa có phép kiểm riêng (mục 3)                    |

## 5. Việc tiếp theo

| Việc                                                   | Người làm      | Hạn     |
| ------------------------------------------------------ | -------------- | ------- |
| FR cho phần gỡ target Cloud Simulation (bổ sung FR-28) | Nhóm 1         | Tuần 8  |
| Phép kiểm thời gian lưu dữ liệu BL-14 (FR-10, NFR-06)  | Nhóm 1, Nhóm 4 | Tuần 8  |
| AC29 bổ sung C0, C1 (tiêu chí nghiệm thu bản 0.5)      | Nhóm 1         | Tuần 9  |
| Bản đầy đủ: thêm cột kết quả kiểm thử                  | Nhóm 1, Nhóm 4 | Tuần 10 |

## 6. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                                                                       |
| ---------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 03/12/2026 | 0.1       | Tạo ma trận bản tối thiểu: 10 vấn đề, phần mới theo phạm vi Tuần 5, các yêu cầu Must chưa có AC bắt buộc.                                                                                                                                                      |
| 07/12/2026 | 0.2       | Đổi mã vấn đề sang PRBxx và mức ưu tiên sang Bắt buộc/Nên có cho khớp `problem-survey.md`; dời tiêu chí nghiệm thu 0.4 và chốt mã test case sang Tuần 6.                                                                                                       |
| 15/12/2026 | 0.3       | Mục 2 điền FR-29 – FR-36 và AC25 – AC31 (đề xuất) cho STT 31 – 35, ghi phần còn thiếu; mục 4, mục 5 cập nhật theo.                                                                                                                                             |
| 18/12/2026 | 0.4       | Theo tiêu chí nghiệm thu bản 0.4 (PR #72): AC20 – AC22 chính thức mức Nên có; mục 2 cập nhật AC cho STT 31 – 35 (AC17, AC23, AC25 – AC31); mục 3 ghi cách xử lý khoảng trống của bản 0.3 (còn FR-10, NFR-06); mục 4 độ phủ có test case; mục 5 việc tiếp theo. |
