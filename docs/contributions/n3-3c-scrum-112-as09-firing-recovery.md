# SCRUM-112 — Kiểm chứng AS-09 và Telegram phục hồi

| Thông tin | Giá trị |
| --- | --- |
| Phạm vi | N3-3C, tuần 8 |
| Người thực hiện | Lê Minh Đức |
| Ngày kiểm chứng | 21/12/2026 |
| Jira | [SCRUM-112](https://hkdn-monitoring.atlassian.net/browse/SCRUM-112) |
| PR minh chứng | [PR #89](https://github.com/MayaThao/hkdn-monitoring/pull/89), commit `c1b29da` |

## 1. Mục tiêu và môi trường

Kiểm chứng mất nguồn scrape và gửi thông báo phục hồi trong cùng một lượt. VM1 chạy Prometheus và Alertmanager. Nguồn thử là MySQL Exporter trên VM3 (`vm-db`), instance `100.75.248.109:9104`, job `mysql`. Thao tác tại VM3 chỉ áp dụng cho service `mysqld_exporter.service`. VM3 và MySQL cổng `3306` tiếp tục hoạt động.

## 2. Cấu hình và cách kiểm tra

- AS-09 (`ScrapeTargetFailure`) dùng `up{job=~"node|mysql|prometheus|alertmanager|blackbox"} == 0` với thời gian duy trì điều kiện **120 giây**.
- `amtool config routes test` xác nhận bộ nhãn của nguồn thử khớp receiver `telegram-group`. Receiver có `send_resolved: true`.
- Baseline lúc **09:05:42 UTC** ghi SHA256 của `prometheus.yml`, `alert_rules.yml` và `alertmanager.yml`. Ba file khớp bộ cấu hình đã đối chiếu trong [SCRUM-111](https://hkdn-monitoring.atlassian.net/browse/SCRUM-111). Scrape exporter, ICMP và TCP MySQL đều bằng `1`.

## 3. Kết quả lượt thử ngày 21/12/2026

| UTC | Giờ Việt Nam | Quan sát |
| --- | --- | --- |
| 09:10:18 | 16:10:18 | Dừng `mysqld_exporter.service`. Service chuyển `inactive`. |
| 09:10:46 | 16:10:46 | Scrape bằng `0`, ICMP và TCP MySQL bằng `1`. AS-09 ở trạng thái `pending`. |
| 09:12:41 | 16:12:41 | Mốc `StartsAt` của tin Telegram `FIRING`. |
| 09:12:56 | 16:12:56 | Quan sát AS-09 `firing` trong Prometheus. Scrape vẫn bằng `0`, ICMP và TCP MySQL vẫn bằng `1`. |
| 09:14:52 | 16:14:52 | Bật lại `mysqld_exporter.service`. Service trở về `active`. |
| 09:15:11 | 16:15:11 | Mốc `EndsAt` của tin Telegram `RESOLVED`. |
| 09:15:48 | 16:15:48 | Scrape, ICMP và TCP MySQL đều bằng `1`. AS-09 cho exporter đã hết. |

Cặp tin Telegram có cùng `ScrapeTargetFailure`, `host=vm-db`, `job=mysql`, `instance=100.75.248.109:9104`, `severity=warning` và `StartsAt=09:12:41 UTC`. Giao diện Telegram hiển thị **16:13** cho `FIRING` và **16:15** cho `RESOLVED` theo giờ Việt Nam.

## 4. Phạm vi xác nhận

Lượt thử xác nhận được mất scrape của một nguồn trong khi máy vẫn truy cập được, và nhận đủ thông báo sự cố/phục hồi qua Alertmanager → Telegram. Giờ hiển thị trên Telegram có độ chính xác đến phút. Nhóm 4 cần dùng các mốc đo phù hợp khi đối chiếu ngưỡng thời gian của AC19 và AC10. Ca AS-10 ngày 19/12 là minh chứng kiểm thử tích hợp riêng cho chức năng nên có. [Tiêu chí nghiệm thu](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/acceptance_criteria.md) · [Minh chứng AS-10 ngày 19/12](https://github.com/MayaThao/hkdn-monitoring/pull/80#issuecomment-7864369939)

## Minh chứng

| Tệp | Nội dung |
| --- | --- |
| [01-as09-mysql-exporter-pre-run-check.png](../../monitoring/evidence/21-12-2026/Scrum-112/01-as09-mysql-exporter-pre-run-check.png) | SHA256 và trạng thái trước lượt thử |
| [02-as09-mysql-exporter-firing.png](../../monitoring/evidence/21-12-2026/Scrum-112/02-as09-mysql-exporter-firing.png) | Exporter mất scrape, ICMP và TCP MySQL vẫn hoạt động |
| [03-as09-telegram-firing.png](../../monitoring/evidence/21-12-2026/Scrum-112/03-as09-telegram-firing.png) | Telegram FIRING |
| [04-as09-telegram-resolved.png](../../monitoring/evidence/21-12-2026/Scrum-112/04-as09-telegram-resolved.png) | Telegram RESOLVED |
| [05-as09-mysql-exporter-recovery-check.png](../../monitoring/evidence/21-12-2026/Scrum-112/05-as09-mysql-exporter-recovery-check.png) | Prometheus scrape lại được exporter và AS-09 đã hết |
