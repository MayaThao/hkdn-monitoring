# Ma trận truy vết yêu cầu

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-27  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 03/12/2026  
**Ngày cập nhật:** 15/12/2026  
**Người review:** Chờ review  
**Trạng thái:** Draft – phiên bản 0.3

---

File này nối mỗi vấn đề cần giám sát với tình huống cảnh báo, yêu cầu và tiêu chí nghiệm thu tương ứng, để kiểm tra xem vấn đề nào chưa có cách nghiệm thu. Đây là bản tối thiểu của Tuần 5. Bản đầy đủ (thêm cột test case và kết quả kiểm thử) làm ở Tuần 10.

Nguồn: `problem-survey.md`, `alert-scenarios.md`, `requirements-fr-nfr.md` (PR #24), `baseline.md` (PR #25), tiêu chí nghiệm thu bản 0.3 (PR #26), `scope-server-cloud-datacenter.md`.

## 1. Ma trận theo vấn đề

AC in đậm là tiêu chí kiểm tra trực tiếp vấn đề đó; các AC còn lại là tiêu chí dùng chung (nội dung tin nhắn, thông báo phục hồi, kiểm thử lặp...).

| Vấn đề                                 | Ưu tiên  | Tình huống cảnh báo | FR                                             | NFR               | AC                              | Baseline                | Nhận xét          |
| -------------------------------------- | -------- | ------------------- | ---------------------------------------------- | ----------------- | ------------------------------- | ----------------------- | ----------------- |
| PRB01 CPU quá cao                      | Bắt buộc | AS-01               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03         | **AC04**, AC09, AC10, AC15      | BL-04.1, BL-04.2, BL-20 | Đủ                |
| PRB02 RAM gần hết                      | Bắt buộc | AS-02               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03         | **AC05**, AC09, AC10, AC15      | BL-05.1, BL-05.2        | Đủ                |
| PRB03 Ổ đĩa gần đầy                    | Bắt buộc | AS-03               | FR-01, FR-16, FR-21–23, FR-25, FR-27           | NFR-01–03, NFR-06 | **AC06**, AC09, AC10, AC15      | BL-06.1, BL-06.2        | Đủ                |
| PRB04 Máy chủ mất kết nối              | Bắt buộc | AS-04               | FR-02, FR-09, FR-17, FR-21–25, FR-27           | NFR-01–03         | **AC03**, AC09–AC11, AC15       | BL-07, BL-13.1          | Đủ                |
| PRB05 Web ngừng hoạt động              | Bắt buộc | AS-05               | FR-03, FR-09, FR-12, FR-18, FR-21–25, FR-27    | NFR-01–03         | **AC07**, AC09–AC11, AC15       | BL-08, BL-13.5          | Đủ                |
| PRB06 Web phản hồi chậm                | Nên có   | AS-06               | FR-03, FR-12, FR-18, FR-21–23, FR-25           | NFR-02            | **AC20** (đề xuất)              | BL-09.1, BL-09.2        | Chỉ có AC đề xuất |
| PRB07 Database không kết nối được      | Bắt buộc | AS-07               | FR-04–06, FR-09, FR-12, FR-19, FR-21–25, FR-27 | NFR-01–03         | **AC08**, AC09–AC11, AC15       | BL-10, BL-13.6          | Đủ                |
| PRB08 Kết nối Database quá nhiều       | Nên có   | AS-08               | FR-05, FR-12, FR-19, FR-21–23, FR-25           | NFR-02            | **AC21** (đề xuất)              | BL-11.1, BL-11.2        | Chỉ có AC đề xuất |
| PRB09 Không lấy được số liệu từ target | Bắt buộc | AS-09               | FR-07, FR-09, FR-14, FR-20–25, FR-27           | NFR-01–04, NFR-13 | **AC19**, AC01, AC09–AC11, AC15 | BL-12, BL-13.7          | Đủ                |
| PRB10 Gửi thông báo thất bại           | Nên có   | AS-10               | FR-08, FR-14, FR-20–22                         | NFR-13            | **AC22** (đề xuất), AC16        | BL-12.1                 | Chỉ có AC đề xuất |

## 2. Phần mới theo phạm vi Tuần 5

Các mục dưới đây có trong phạm vi (`scope-server-cloud-datacenter.md`) và danh sách chức năng. Cập nhật 15/12/2026: FR-29 – FR-36 đã chép vào `requirements-fr-nfr.md` mục 5.5 (Đề xuất); AC25 – AC31 là đề xuất trong `rd2-rd3-specification.md` v0.3, đưa vào tiêu chí nghiệm thu bản 0.4.

| Nội dung                                                     | Danh sách chức năng | Đối tượng | FR                                   | AC                                         | Ghi chú                                                                                                                            |
| ------------------------------------------------------------ | ------------------- | --------- | ------------------------------------ | ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| Cloud Simulation: target thêm/bớt động                       | STT 33              | OBJ-05    | FR-28 (chỉ phần thêm)                | Chưa có (AC17 chỉ thêm target, chưa có gỡ) | Còn thiếu: FR và AC cho gỡ target có chủ đích (P-26). Làm ở AC 0.4                                                                 |
| Data Center Simulation: nhãn site, rack và mô hình phụ thuộc | STT 34              | OBJ-06    | FR-09 (nhãn), FR-32 (`topology.yml`) | AC27 (đề xuất, gián tiếp qua R1 – R3)      | Còn thiếu: AC kiểm tra nhãn `site`, `rack` trên target. Làm ở AC 0.4                                                               |
| Bộ heartbeat                                                 | STT 31              | OBJ-04    | FR-29, FR-30                         | AC25, AC26, AC30, AC31 (đề xuất)           | NFR-13 đã sửa (15/12). AC16 còn ghi máy giám sát ngừng là giới hạn, sửa ở AC 0.4. Khung VM1 16:00 – 23:00 (GĐ-18) đã tính vào AC26 |
| Dịch vụ tương quan cảnh báo                                  | STT 32              | OBJ-04    | FR-31 – FR-35                        | AC27, AC28 (đề xuất)                       |                                                                                                                                    |
| Thực nghiệm giảm cảnh báo dư thừa                            | STT 35              | –         | FR-36                                | AC29 (đề xuất, Nên có)                     | Chỉ so C2 với C3; chưa có AC so C0, C1. Xem lại ở AC 0.4                                                                           |

## 3. Yêu cầu Must chưa có AC bắt buộc kiểm tra trực tiếp

Theo quy ước, mỗi yêu cầu Must phải có ít nhất một AC Bắt buộc kiểm tra trực tiếp được nó. Hiện còn thiếu:

| Yêu cầu        | Đang được kiểm bởi          | Vấn đề                                                                   |
| -------------- | --------------------------- | ------------------------------------------------------------------------ |
| FR-03          | AC07, AC20 (đề xuất)        | Phần thời gian phản hồi chỉ có AC đề xuất                                |
| FR-09, FR-13   | AC11, AC17 (không bắt buộc) | Không AC bắt buộc nào kiểm tra nhãn và bộ lọc theo `environment`, `host` |
| FR-10, NFR-06  | AC14 (không bắt buộc)       | Không AC bắt buộc nào kiểm tra thời gian lưu dữ liệu                     |
| FR-12          | AC02                        | AC02 chỉ nêu tài nguyên máy chủ, không nêu dashboard Web, Database       |
| FR-15          | AC12, AC13                  | Chưa có câu kiểm tra dashboard được nạp từ file cấu hình                 |
| FR-26          | AC13                        | AC13 chỉ nêu `promtool`, thiếu `amtool`                                  |
| NFR-03         | AC15                        | Chưa có vế "không báo động giả"                                          |
| NFR-08, NFR-11 | AC13                        | Chưa có câu kiểm tra không ghi cứng IP và tập nhãn cố định               |
| NFR-10         | –                           | Chưa có AC (bảo mật cơ bản)                                              |
| NFR-12         | AC15                        | Đồng bộ giờ chưa được ghi thành điều kiện trước khi đo                   |
| NFR-16         | –                           | Chưa có bước kiểm tra sau khi khởi động lại                              |

Các mục này xử lý trong tiêu chí nghiệm thu bản 0.4 (Tuần 6). Phần lớn có thể gộp vào AC13 thành một danh sách kiểm tra cấu hình, không cần tạo nhiều AC mới.

## 4. Độ phủ

| Kiểm tra                                     | Kết quả                                                                                                                          |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Vấn đề có tình huống cảnh báo                | 10/10                                                                                                                            |
| Vấn đề có FR                                 | 10/10                                                                                                                            |
| Vấn đề có AC bắt buộc                        | 7/10 (PRB06, 08, 10 chỉ có AC đề xuất, phù hợp vì cả ba là Nên có)                                                               |
| Đặc trưng Cloud/Data Center Simulation có AC | 0/2 (Data Center có AC27 gián tiếp, đề xuất)                                                                                     |
| Thành phần tự phát triển có FR và AC         | FR 3/3, AC 3/3 (đều ở mức đề xuất)                                                                                               |
| Test case                                    | Chưa đưa vào. Mã test case của Nhóm 4 (TC01–TC45) đang khác mã giữ chỗ trong tiêu chí nghiệm thu (TC01–TC22), cần chốt một hệ mã |

## 5. Việc tiếp theo

| Việc                                                              | Người làm      | Hạn                                     |
| ----------------------------------------------------------------- | -------------- | --------------------------------------- |
| Thêm FR cho STT 31–35 vào `requirements-fr-nfr.md`                | Nhóm 1         | Xong 15/12 (thiếu FR gỡ target, STT 33) |
| Tiêu chí nghiệm thu bản 0.4: AC cho STT 31–35 và các mục ở phần 3 | Nhóm 1         | 18/12 (SCRUM-79)                        |
| Chốt hệ mã test case                                              | Nhóm 1, Nhóm 4 | 18/12 (SCRUM-79)                        |
| Bản đầy đủ: thêm cột test case và kết quả                         | Nhóm 1         | Tuần 10                                 |

## 6. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                 |
| ---------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 03/12/2026 | 0.1       | Tạo ma trận bản tối thiểu: 10 vấn đề, phần mới theo phạm vi Tuần 5, các yêu cầu Must chưa có AC bắt buộc.                                                |
| 07/12/2026 | 0.2       | Đổi mã vấn đề sang PRBxx và mức ưu tiên sang Bắt buộc/Nên có cho khớp `problem-survey.md`; dời tiêu chí nghiệm thu 0.4 và chốt mã test case sang Tuần 6. |
| 15/12/2026 | 0.3       | Mục 2 điền FR-29 – FR-36 và AC25 – AC31 (đề xuất) cho STT 31 – 35, ghi phần còn thiếu; mục 4, mục 5 cập nhật theo.                                       |
