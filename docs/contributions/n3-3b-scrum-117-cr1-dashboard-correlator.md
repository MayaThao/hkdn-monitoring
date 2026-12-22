# [N3-3B] Kiểm tra dashboard Grafana và kết quả tương quan R2 trong CR-1

**Người thực hiện:** Nguyệt – Nhóm 3  
**Mã công việc:** SCRUM-117 (Epic SCRUM-110 – Tuần 8)  
**Thời gian thực hiện:** 21/12/2026  
**Phối hợp:** Nhóm 4 (tắt/bật vm-db), Tuyền – 3A (Correlator trên VM1)

## 1. Mục tiêu công việc

Theo phân công Epic SCRUM-110, phần 3B gồm:

- Kiểm tra dashboard **Linux Server Monitoring** hiển thị đúng dữ liệu từ các VM **trước, trong và sau** sự cố CR-1 (tắt VM Database – `vm-db`).
- Đối chiếu kết quả bộ tương quan với `topology.yml`: quy tắc **R2**, nguyên nhân gốc và **dịch vụ bị ảnh hưởng**.

## 2. Hai lượt chạy dùng để đối chiếu

| Lượt | Thời gian (giờ VN) | Đường đi cảnh báo | Dùng cho |
|---|---|---|---|
| **Tắt VM3 thật** (Nhóm 4) | 21/12, khoảng 15:18 → trước 15:26 | Prometheus → Alertmanager → Telegram | Dashboard trước / trong / sau (ảnh 01 – 10) |
| **Webhook mô phỏng CR-1** (3A) | 21/12, 11:09:10 → 11:11:25 | `curl` → Correlator VM1 (`127.0.0.1:5501`, commit `fdfb03d`, bộ gửi console) | R2, JSONL, 2 thông báo console (ảnh 11, file 12 – 13) |

Lượt tắt VM3 thật **chưa đi qua Correlator**: Alertmanager hiện gửi thẳng sang Telegram, việc chuyển cảnh báo sang Correlator (C3) theo kế hoạch tuần 10. Vì vậy, theo tiêu chí Epic:

- **Đã kiểm tra:** dashboard với dữ liệu thật; Correlator xử lý payload CR-1 và ra R2.
- **Bị chặn:** CR-1 đầu cuối Alertmanager → Correlator trong cùng một lượt.
- **Phương pháp tối thiểu:** webhook mô phỏng trên VM1 (3A) và chạy `rules.py` offline cùng commit `fdfb03d` (file 14).

## 3. Dashboard trong lượt tắt VM3 thật

### 3.1. Trước sự cố (14:45 – 15:01)

| Ảnh | Kiểm tra | Kết quả |
|---|---|---|
| 01 | Explore `up{host="vm-db"}` (14:54) | 4 job `node`, `mysql`, `blackbox-icmp`, `blackbox-tcp` = 1; nhãn `rack-02`, `site-01` |
| 02 | Explore `probe_success{host="vm-db"}` (14:56) | ICMP `100.75.248.109` = 1, TCP `100.75.248.109:3306` = 1 |
| 03 | Dashboard, bộ lọc All (15:00) | 3/3 ONLINE, 7 dịch vụ UP, không có cảnh báo |
| 04 | Dashboard, Rack = `rack-02` (khoảng 14:45 – 15:01) | 2/2 (vm-web, vm-db ONLINE); vm-monitoring, Prometheus, Alertmanager "Ngoài bộ lọc" |

### 3.2. Trong sự cố

| Ảnh | Kiểm tra | Kết quả |
|---|---|---|
| 05 | Explore `ALERTS{host="vm-db"}`, Range 30 phút | HostDown (AS-04) và MySQLUnavailable (AS-07) **pending** từ khoảng 15:18:30, chuyển **firing** khoảng 15:20 – khớp `for: 1m` trong `alert_rules.yml` |
| 06 | Explore `ALERTS{host="vm-db"}`, Instant (15:23) | 4 cảnh báo firing: HostDown (AS-04, critical), MySQLUnavailable (AS-07, critical), ScrapeTargetFailure `node` và `mysql` (AS-09, warning) |
| 07 | Dashboard, bộ lọc All (15:21) | 2/3; vm-db **OFFLINE**; MySQL, TCP 3306, Ping vm-db **DOWN**; bảng "Cảnh báo đang bật" có 4 cảnh báo của vm-db |
| 08 | Dashboard, Rack = `rack-02`, khoảng 15:00 – 15:23 | 1/2; vm-web ONLINE, vm-db OFFLINE; cảnh báo của vm-db vẫn hiện trong bộ lọc rack-02 |

### 3.3. Sau sự cố

| Ảnh | Kiểm tra | Kết quả |
|---|---|---|
| 09 | Dashboard, bộ lọc All (15:42) | 3/3 ONLINE, 7 dịch vụ UP, không có cảnh báo |
| 10 | Dashboard, Rack = `rack-02` (15:26) | 2/2 ONLINE, không có cảnh báo |

Ảnh 04 và 08 chụp bằng cách đặt **khoảng thời gian tuyệt đối** trên dashboard: các ô trạng thái lấy giá trị tại mốc cuối khoảng thời gian, nên hiển thị đúng trạng thái tại thời điểm đó.

### 3.4. Nhận xét

- Dashboard phản ánh đúng sự cố: máy, dịch vụ và cảnh báo đổi trạng thái cùng lúc với Prometheus, và trở lại bình thường sau khi bật vm-db.
- Bộ lọc `rack-02` giữ đúng phạm vi: chỉ vm-web, vm-db; thành phần giám sát trên rack-01 hiện "Ngoài bộ lọc".
- Bảng "Cảnh báo đang bật" lấy `ALERTS` từ Prometheus nên hiện **cả 4** cảnh báo. Tin gửi đi qua Alertmanager chỉ còn AS-04 vì **IH-1** chặn AS-05/AS-07/AS-09 cùng `host`; đây cũng là lý do payload mô phỏng chỉ có AS-04.
- Bảng "Máy chủ và dịch vụ theo bộ lọc" hiển thị `up` của từng target: với `blackbox-icmp`, `blackbox-tcp`, `up = 1` nghĩa là Blackbox Exporter (VM1) vẫn trả lời; kết quả dò tới vm-db nằm ở `probe_success` (ô Ping vm-db, MySQL TCP 3306 = DOWN).

## 4. Kết quả tương quan R2 (lượt webhook mô phỏng)

Payload do 3A dựng bằng `curl`: `alertname=HostDown`, `host=vm-db`, `scenario=AS-04`, `severity=critical`; firing rồi resolved, cùng fingerprint `cr1-vm-db-20261221T040910Z`, `startsAt` `2026-12-21T04:09:10Z`.

| Mục | Kết quả Correlator | Kỳ vọng theo `topology.yml` / R2 | Đạt |
|---|---|---|---|
| Quy tắc | `R2` | R2 (có AS-04 trên máy) | ✅ |
| Nguyên nhân gốc | `vm-db` – "vm-db không phản hồi (AS-04)" | Máy `vm-db` | ✅ |
| Dịch vụ ảnh hưởng | `web, db` | `db` trên vm-db và `web` phụ thuộc `db` | ✅ |
| Host ảnh hưởng | `vm-db` | `vm-db` | ✅ |
| Rack / Site | Tra từ `topology.yml` (payload không gửi): `rack-02`, `site-01` (file 14) | `rack-02`, `site-01` | ✅ |
| Gom cảnh báo | 1 sự cố `incident-1`, gộp 1 cảnh báo | 1 sự cố | ✅ |
| Thông báo | FIRING 11:10:10 (60 giây sau khi mở sự cố, đúng W_CORR); RESOLVED 11:11:25, gián đoạn 2 phút 15 giây; `notifications_sent = 2` | 1 tin sự cố + 1 tin khôi phục | ✅ |

Chạy `rules.py` offline cùng commit `fdfb03d` (file 14) với payload mẫu CR-1:

| Payload | Kết quả |
|---|---|
| `cr1-tat-vm3.json` (chỉ AS-04, đúng như khi có IH-1) | R2, `vm-db`, `rack-02`, `site-01`, ảnh hưởng `web, db` |
| `cr1-tat-vm3-khong-inhibition.json` (AS-04, AS-07, AS-09) | R2, `vm-db`; gộp cả 3 cảnh báo vào một nguyên nhân gốc |
| `cr1-da-khoi-phuc.json` (resolved) | Không kết luận nguyên nhân gốc |

## 5. Danh sách minh chứng

Thư mục `monitoring/evidence/2026-12-21/scrum-117-cr1/`:

| File | Nội dung |
|---|---|
| `01-truoc-up-vm-db.png` | `up{host="vm-db"}` trước sự cố |
| `02-truoc-probe-vm-db.png` | `probe_success{host="vm-db"}` trước sự cố |
| `03-truoc-dashboard-all.png` | Dashboard All trước sự cố |
| `04-truoc-dashboard-rack-02.png` | Dashboard rack-02 trước sự cố |
| `05-trong-pending-firing.png` | `ALERTS` pending → firing |
| `06-trong-alerts-firing.png` | 4 cảnh báo firing |
| `07-trong-dashboard-all.png` | Dashboard All trong sự cố |
| `08-trong-dashboard-rack-02.png` | Dashboard rack-02 trong sự cố |
| `09-sau-dashboard-all.png` | Dashboard All sau sự cố |
| `10-sau-dashboard-rack-02.png` | Dashboard rack-02 sau sự cố |
| `11-correlator-jsonl-r2-mo-phong.jpg` | Ảnh truy vấn `incidents.jsonl` trên VM1 (3A cung cấp) |
| `12-correlator-incident-r2.jsonl` | Dòng JSONL gốc của `incident-1` |
| `13-correlator-console-2-thong-bao.txt` | Nội dung 2 thông báo console FIRING / RESOLVED |
| `14-rules-offline-cr1-fdfb03d.txt` | Kết quả `rules.py` offline với payload mẫu CR-1 |

## 6. Kết luận

- **Dashboard:** đạt – hiển thị đúng trạng thái máy, dịch vụ, cảnh báo trước, trong và sau khi tắt vm-db; bộ lọc rack-02 đúng phạm vi.
- **Tương quan R2:** đạt trên lượt webhook mô phỏng – nguyên nhân gốc `vm-db` (rack-02, site-01), dịch vụ ảnh hưởng `web, db`, 1 sự cố với 2 thông báo.
- **Còn mở:** CR-1 đầu cuối qua Correlator trong cùng lượt tắt VM thật, chờ áp dụng C3 vào cấu hình Alertmanager (tuần 10).
