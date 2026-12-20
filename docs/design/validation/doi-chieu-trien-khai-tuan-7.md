# Đối chiếu triển khai Tuần 7 với thiết kế

**Dự án:** N4.7 – Xây dựng hệ thống giám sát máy chủ, Cloud và trung tâm dữ liệu  
**Nhóm phụ trách:** Nhóm 1 – Phân tích & Thiết kế  
**Mã Jira:** SCRUM-99  
**Người thực hiện:** Ngô Thảo My  
**Ngày tạo:** 18/12/2026  
**Người review:** Lê Minh Đức (3C)  
**Trạng thái:** Draft – phiên bản 0.3

---

## 1. Mục đích và phạm vi

File này so cấu hình đã merge vào `main` và minh chứng triển khai của Tuần 7 (13/12 – 19/12/2026) với tài liệu thiết kế của Nhóm 1. Mỗi mục ghi một trong bốn kết quả:

- **Khớp:** cấu hình đúng thiết kế và đã kiểm chứng.
- **Lệch:** cấu hình khác thiết kế; ghi bên nào phải sửa.
- **Chưa kiểm:** chưa có minh chứng để kết luận.
- **Chưa triển khai:** thành phần chưa có trên `main`.

Tài liệu thiết kế đối chiếu: `baseline.md` mục 2.5 (job, nhãn), `alert-scenarios.md` v0.3 mục 8 (inhibition), 9.3 (Alert Rule), `requirements-fr-nfr.md`, `acceptance_criteria.md` 0.4, `rd2-rd3-specification.md` v0.7.

Không thuộc phạm vi: kết quả nghiệm thu AC (Nhóm 4 đo theo `acceptance_criteria.md` mục 2.2). Mục 5 chỉ tóm tắt các lần chạy thử của Tuần 7 để quyết định có thay giả định trong baseline hay chưa.

## 2. Cấu hình tham chiếu

`main` tại commit `8754e1c` (18/12/2026, sau khi merge PR #70, #71, #73, #79).

| File                                       | `sha256sum` trên `main`                                            | Trên VM1                                                                                                               |
| ------------------------------------------ | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| `monitoring/alertmanager/alertmanager.yml` | `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e` | **Khớp** – 3C triển khai PR #70 ngày 17/12, ghi sha256 sau triển khai trùng                                            |
| `monitoring/prometheus/alert_rules.yml`    | `e944922b9174772842d69c9f0508f5a464c223a7210d659f1e12f6322ef207e4` | **Khớp** – 3C triển khai PR #71 tối 17/12, sha256 sau triển khai trùng; 16 rule nạp, AS-10 health ok (review PR #80)   |
| `monitoring/prometheus/prometheus.yml`     | `076017606721ddbef8246d8c5eefa037d7f8f5e3965e1ac01fd767a9914a9853` | **Khớp** – cùng lần triển khai; 11/11 target UP, 4/4 probe Blackbox thành công, job `blackbox` không còn `environment` |

Kiểm tra tĩnh trên `main` (Nhóm 1 chạy lại 18/12):

| Lệnh                                                             | Kết quả                             |
| ---------------------------------------------------------------- | ----------------------------------- |
| `promtool check rules alert_rules.yml`                           | SUCCESS, 16 rule                    |
| `promtool test rules tests/as10_labels_test.yml`                 | SUCCESS                             |
| `promtool check config prometheus.yml` (đổi đường dẫn tương đối) | SUCCESS                             |
| `amtool check-config alertmanager.yml`                           | SUCCESS, 2 inhibit rule, 2 receiver |
| Tìm địa chỉ IP trong `alert_rules.yml` (NFR-08)                  | Không có                            |

## 3. Đối chiếu cấu hình

### 3.1. Job và nhãn (`baseline.md` mục 2.5, FR-09, NFR-11)

| Job             | Target                                | `environment`                    | `role`                                | Kết quả                                          |
| --------------- | ------------------------------------- | -------------------------------- | ------------------------------------- | ------------------------------------------------ |
| `prometheus`    | `localhost:9090`                      | không có                         | `monitoring`                          | Khớp                                             |
| `alertmanager`  | `localhost:9093`                      | không có                         | `monitoring`                          | Khớp                                             |
| `blackbox`      | `localhost:9115`                      | không có                         | `monitoring`                          | Khớp (PR #71, chốt 16/12)                        |
| `node`          | 3 VM, `static_configs`                | `Server`                         | `monitoring`, `webserver`, `database` | Khớp                                             |
| `node` (động)   | `/etc/prometheus/file_sd/targets.yml` | `Cloud Simulation` (theo target) | theo target                           | Khớp cấu hình; file trong repo rỗng (`[]`)       |
| `mysql`         | VM3 `:9104`                           | `Data Center Simulation`         | `database`                            | Khớp                                             |
| `blackbox-icmp` | VM2, VM3                              | `Server`                         | `webserver`, `database`               | Khớp; không probe VM1 (`alert-scenarios.md` 8.2) |
| `blackbox-http` | VM2                                   | `Data Center Simulation`         | `webserver`                           | Khớp                                             |
| `blackbox-tcp`  | VM3 `:3306`                           | `Data Center Simulation`         | `database`                            | Khớp                                             |

Mọi target có `host`, `site`, `rack`. Không còn nhãn `env`. `scenario` chỉ gắn trên rule (QĐ-10).

### 3.2. Alert Rule (`alert-scenarios.md` mục 9.3)

| AS / rule      | Kết quả        | Ghi chú                                                                                                                                                                                                                              |
| -------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| AS-01 CPU      | Khớp           | `avg without (cpu, mode)`, `rate[1m]`, 80 % / 95 %, `for: 5m`                                                                                                                                                                        |
| AS-02 RAM      | Khớp           | MemAvailable, 85 % / 95 %, `for: 5m`                                                                                                                                                                                                 |
| AS-03 Disk     | Khớp           | `mountpoint=~"/\|/mnt/testfs"`, loại tmpfs, overlay, squashfs, rootfs; `alert-scenarios.md` 9.3 sửa theo ở v0.3                                                                                                                      |
| AS-04 HostDown | Khớp           | `probe_success{job="blackbox-icmp"} == 0`, `for: 1m`, critical                                                                                                                                                                       |
| AS-05, AS-06   | Khớp           |                                                                                                                                                                                                                                      |
| AS-07 (2 rule) | Khớp           | Nguồn chính TCP; `MySQLExporterCannotConnect` warning                                                                                                                                                                                |
| AS-08          | Khớp           | Không dùng `on(...)`, giữ `host`                                                                                                                                                                                                     |
| AS-09          | Khớp           | Có job `blackbox`                                                                                                                                                                                                                    |
| AS-10          | Khớp           | Nhãn `host`, `site`, `rack`, `role: monitoring`, không `environment` (PR #71); `alert-scenarios.md` 9.3 sửa theo ở v0.3                                                                                                              |
| `Watchdog`     | **Lệch (nhỏ)** | Còn `environment: Server`, thiếu `site`, `rack`, `role: monitoring`. Không ảnh hưởng heartbeat (RD-2 tìm theo `alertname`) và không gửi Telegram, nhưng khác quy ước nhãn tự giám sát. Đề xuất 3C sửa cùng lần thêm `HeartbeatStale` |

Chênh lệch ghi ở `alert-scenarios.md` mục 9.4 (09/12): cả 8 mục đã xử lý trên `main` (chi tiết ở `alert-scenarios.md` v0.3 mục 9.4).

### 3.3. Inhibition và mẫu tin (`alert-scenarios.md` mục 8.1, FR-24, NFR-14)

| Hạng mục                                                                                 | Kết quả                           | Minh chứng                                                                                                                                                                                                                                                                                                                                                       |
| ---------------------------------------------------------------------------------------- | --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| IH-1: `scenario="AS-04"` chặn AS-05, AS-07, AS-09 có `role!="monitoring"`, `equal: host` | Khớp                              | `alertmanager.yml`; `amtool`; test TC-18 của 3C (PR #70)                                                                                                                                                                                                                                                                                                         |
| IH-2: chỉ trong cảnh báo có `scenario=~"AS-.+"`, `equal: scenario, host`                 | Khớp                              | `alertmanager.yml`; test TC-19 – TC-21 của 3C (PR #70)                                                                                                                                                                                                                                                                                                           |
| Dòng đầu tin Telegram `[TRẠNG THÁI][MỨC ĐỘ] tên – host`                                  | Khớp                              | Tin thật `SCRUM90TelegramTest` FIRING và RESOLVED (PR #70, 17/12)                                                                                                                                                                                                                                                                                                |
| `group_by: alertname, host, severity`                                                    | Khớp                              | Dòng đầu luôn có `host`, `severity`                                                                                                                                                                                                                                                                                                                              |
| IH-1 end-to-end khi tắt thật một VM (AC11)                                               | Đã quan sát; nghiệm thu chưa kiểm | 19/12 khoảng 13:00, khi VM2 mất kết nối, Alertmanager trên VM1 có HostDown `vm-web` active, AS-05 và AS-09 `vm-web` bị chặn (`inhibitedBy` trùng HostDown), `Watchdog` không bị chặn; tin CRITICAL Firing/Resolved đúng mẫu (3C, comment PR #80). Ngoài khung `H_ON`, không ghi sha256 nên là kiểm thử kỹ thuật; nghiệm thu AC11 theo phiên đo Tuần 8 của Nhóm 4 |

### 3.4. Dashboard (FR-11 – FR-15, AC23)

| Hạng mục                                                  | Kết quả           | Ghi chú                                                                                                                                                               |
| --------------------------------------------------------- | ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bốn bộ lọc nối tiếp `environment`, `site`, `rack`, `host` | Khớp              | PR #66, #73                                                                                                                                                           |
| Ô trạng thái "Ngoài bộ lọc" khi mất scrape                | Khớp              | PR #73                                                                                                                                                                |
| CPU `rate[1m]`, Disk theo mountpoint như AS-03            | Khớp              | PR #73                                                                                                                                                                |
| Truy vấn khi có nhiều target                              | Đã ghi giới hạn   | PR #79; sửa khi thêm target `file_sd`                                                                                                                                 |
| Datasource UID cố định, nạp bằng provisioning (FR-15)     | **Lệch trên VM1** | Repo có `uid: prometheus`; Grafana trên VM1 dùng UID tự sinh (`cg4w0aj168we8b`, ảnh PR #66), tức đang import tay. Người phụ trách VM1 triển khai provisioning từ repo |

### 3.5. Triển khai và dữ liệu vận hành (P-31)

| Hạng mục                                                             | Kết quả         | Ghi chú                                                                                              |
| -------------------------------------------------------------------- | --------------- | ---------------------------------------------------------------------------------------------------- |
| Script triển khai giữ `targets.yml` đang chạy trên VM1               | Chưa triển khai | PR #75 đang mở (Request changes: `mv -nT` trên coreutils 9.x)                                        |
| Ngoại lệ P-31 cho `targets.yml` ghi trong baseline                   | Khớp            | `baseline.md` mục 2.5, P-31 (cùng PR #80)                                                            |
| Rule thử `as03_test_rules.yml`, `as04_test_rules.yml` trên VM1 đã gỡ | Khớp            | 3C xác minh trên trang Rules VM1 ngày 18/12: nạp đúng 16 rule của `alert_rules.yml` (comment PR #80) |

### 3.6. Thành phần tự phát triển (RD-2, RD-3)

| Thành phần      | Kết quả         | Ghi chú                                                                                      |
| --------------- | --------------- | -------------------------------------------------------------------------------------------- |
| Heartbeat RD-2  | Chưa triển khai | PR #67, #74, #76, #77, #78 đang mở, cập nhật theo đặc tả v0.7; #74 đã được 3C duyệt (19/12)  |
| Tương quan RD-3 | Chưa triển khai | PR #64, #65 đã merge 18/12; PR #69 đang mở, cập nhật theo v0.7 (mốc sau cửa sổ, thử gửi lại) |

## 4. Tổng hợp

| Kết quả         | Số mục | Mục                                                                                  |
| --------------- | ------ | ------------------------------------------------------------------------------------ |
| Khớp            | 29     | 3.1 (9 job), 3.2 (9 dòng rule), 3.3 (4), 3.4 (3), 3.5 (2), mục 2 (2 file trên VM1)   |
| Lệch            | 2      | `Watchdog` thiếu nhãn tự giám sát (nhỏ); Grafana VM1 chưa provisioning (FR-15, AC13) |
| Chưa kiểm       | 1      | Nghiệm thu IH-1 theo AC11 (đã quan sát vận hành 19/12, chờ phiên đo Tuần 8)          |
| Chưa triển khai | 3      | Script giữ `targets.yml` (PR #75); heartbeat; tương quan                             |
| Đã ghi giới hạn | 1      | Truy vấn dashboard khi có nhiều target (PR #79)                                      |

Cấu hình trên `main` khớp thiết kế. Cả ba file cấu hình trên VM1 đã khớp `main` (sha256 sau triển khai PR #70, #71). Rủi ro còn lại: Grafana chưa provisioning và `Watchdog` chưa theo quy ước nhãn tự giám sát. Theo `acceptance_criteria.md` mục 2.2, mọi lần đo trên VM1 lệch `main` chỉ được ghi "Không kết luận", nên Grafana phải nạp bằng provisioning trước đợt kiểm thử chức năng Tuần 8 có dùng Dashboard (AC13, AC23).

## 5. Các lần chạy thử Tuần 7 và quyết định với baseline

| Kịch bản              | Nguồn       | Thời điểm (giờ VN)  | Trong khung `H_ON` | sha256 VM1 | Kết quả quan sát                                                          | Dùng để chốt `X_*`?                |
| --------------------- | ----------- | ------------------- | ------------------ | ---------- | ------------------------------------------------------------------------- | ---------------------------------- |
| AS-05, AS-07 (3 lượt) | PR #68      | 16/12 00:16 – 01:26 | Không              | Không      | Phát hiện ước tính 1m05 – 1m37; thông báo ứng viên 1m23 – 2m06            | Không – tham khảo                  |
| AS-01 – AS-04, AS-09  | PR #57      | 17/12 18:26 – 21:33 | Có                 | Không      | Cả 5 FIRING bằng metric thật; chưa có mốc Resolved, Telegram              | Không                              |
| AS-10                 | PR #68      | 17/12 22:16         | Có                 | Không      | `failed_total` tăng khi token sai; alert FIRING rồi về 0 active           | Không (AS-10 không có `X_*`, P-04) |
| AS-08 Critical        | PR #59, #68 | 14/12 12:35         | Không              | Không      | Không vượt 90 % liên tục 5 phút nên Critical không firing – đúng với rule | Không                              |

Quyết định: **giữ nguyên các giá trị `X_*`, `W` đang là giả định** trong `baseline.md`. Lý do: chưa lần chạy nào đủ điều kiện ở `acceptance_criteria.md` mục 2.2 (thiếu sha256 cấu hình VM1, thiếu mốc gửi tin lấy từ log Alertmanager). Các số đo của PR #68 nằm dưới giới hạn 3 phút, phù hợp với giả định hiện tại.

## 6. Việc cần làm trước đợt kiểm thử chức năng Tuần 8

| Việc                                                                                                                       | Người làm                        | Liên quan            |
| -------------------------------------------------------------------------------------------------------------------------- | -------------------------------- | -------------------- |
| Grafana VM1 nạp datasource và dashboard bằng provisioning từ repo                                                          | Nhóm 3 (3B), người phụ trách VM1 | Mục 3.4; FR-15, AC13 |
| `Watchdog` thêm `site`, `rack`, `role: monitoring`, bỏ `environment`                                                       | 3C                               | Mục 3.2              |
| Sửa và merge PR #75                                                                                                        | Phi (Nhóm 2)                     | Mục 3.5              |
| Nghiệm thu IH-1: tắt VM2 trong khung `H_ON`, ghi sha256 cấu hình VM1, chụp Alertmanager thấy AS-05, AS-09 `vm-web` bị chặn | Nhóm 4                           | Mục 3.3; AC11        |

## 7. Lịch sử cập nhật

| Ngày       | Phiên bản | Nội dung                                                                                                                                                                                                                                                                                         |
| ---------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 18/12/2026 | 0.1       | Tạo bản đối chiếu Tuần 7 (SCRUM-99): cấu hình `main` tại `8754e1c`, kiểm tra tĩnh, đối chiếu job, rule, inhibition, dashboard, triển khai, thành phần tự phát triển; tóm tắt lần chạy thử Tuần 7 và quyết định giữ giả định `X_*`.                                                               |
| 18/12/2026 | 0.2       | Theo review của Đức (3C) trên PR #80: `alert_rules.yml`, `prometheus.yml` trên VM1 khớp `main` (triển khai PR #71 tối 17/12); mục 3.3 ghi điều kiện ICMP đã xác minh trước IH-1; mục 4, 6 cập nhật theo.                                                                                         |
| 20/12/2026 | 0.3       | Theo review của Đức (3C) trên PR #80 và minh chứng 18 – 19/12: rule thử trên VM1 đã gỡ (trang Rules 16 rule); IH-1 đã quan sát vận hành khi VM2 mất kết nối 19/12, nghiệm thu AC11 chờ Tuần 8; ngoại lệ P-31 đã ghi trong `baseline.md`; mục 3.6 cập nhật trạng thái PR; mục 4, 6 cập nhật theo. |
