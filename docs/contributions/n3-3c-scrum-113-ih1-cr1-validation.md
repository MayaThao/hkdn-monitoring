# SCRUM-113 — Xác minh IH-1 và hỗ trợ kiểm chứng CR-1

| Thông tin | Giá trị |
| --- | --- |
| Phạm vi | N3-3C, tuần 8 |
| Người thực hiện | Lê Minh Đức |
| Ngày kiểm chứng | 21/12/2026 |
| Jira | [SCRUM-113](https://hkdn-monitoring.atlassian.net/browse/SCRUM-113) |
| PR minh chứng | [PR #86](https://github.com/MayaThao/hkdn-monitoring/pull/86), commit `767b96c` |

## 1. Mục tiêu và phạm vi

Xác minh Alertmanager áp dụng IH-1 khi một host mất kết nối, đồng thời bàn giao kết quả Alertmanager và Telegram cho lượt CR-1 của Nhóm 3. Hai lượt ngày 21/12/2026 gồm **CR-1 trên VM3** (`vm-db`) và **IH-1 trên VM2** (`vm-web`). VM1 là máy giám sát.

IH-1 dùng AS-04 làm cảnh báo nguồn và có thể chặn AS-05, AS-07 hoặc AS-09 cùng `host` khi cảnh báo đích thỏa điều kiện của rule. Trạng thái `suppressed` trong Alertmanager tác động đến gửi thông báo. Prometheus vẫn có thể hiển thị cảnh báo tương ứng ở trạng thái `firing`.

## 2. CR-1 trên VM3

| UTC | Kết quả của phần 3C |
| --- | --- |
| 08:13:00 | Ghi SHA256 của `alertmanager.yml` là `05d5bae10d81d6ebdae3400194d69155f4118e130afcaa828c87df54417fc48e`. AS-04 của `vm-db` khớp receiver `telegram-group`. |
| 08:19:28 | `StartsAt` của tin Telegram `FIRING` cho `HostDown – vm-db`. |
| 08:20:55 | `HostDown` ở trạng thái `active`. AS-07 `MySQLUnavailable` và hai AS-09 cho job `node`, `mysql` ở trạng thái `suppressed`. Cả ba có `inhibitedBy` trùng fingerprint `d07663c5b4399d62` của `HostDown`, với `silencedBy` rỗng. |
| 08:23:28 | `EndsAt` của tin Telegram `RESOLVED` có cùng `StartsAt` với tin `FIRING`. |
| 08:24:56 | ICMP, TCP MySQL và scrape MySQL Exporter đều trở về `1`. Không còn AS-04, AS-07 hoặc AS-09 đang `pending` hay `firing` trên `vm-db`. |

Lượt thật xác minh được **Prometheus → Alertmanager → Telegram**. Kết quả R2 và JSONL của Tuyền thuộc lượt webhook mô phỏng riêng. **CR-1 đầu cuối qua Correlator chờ C3**. Mốc thao tác VM3 và minh chứng Grafana được tổng hợp ở phần SCRUM-115. [SCRUM-115](https://hkdn-monitoring.atlassian.net/browse/SCRUM-115) · [PR #90 — Báo cáo CR-1](https://github.com/MayaThao/hkdn-monitoring/pull/90)

## 3. IH-1 trên VM2

- **Baseline lúc 08:29:26 UTC.** Đã ghi SHA256 của ba file cấu hình. ICMP, HTTP và Node Exporter đều bằng `1`. Prometheus chưa có AS-04, AS-05 hoặc AS-09 đang `pending` hay `firing` trên `vm-web`.
- **Trong lượt thử.** Ảnh 07a ghi AS-05 `WebServiceDown` ở trạng thái `suppressed`. Ảnh 07b lúc **08:39:33 UTC** ghi AS-09 `ScrapeTargetFailure` ở trạng thái `suppressed`. Hai output đều có `inhibitedBy` trùng fingerprint `24f3c05995c3b095` của AS-04 `HostDown` đang `active`, với `silencedBy` rỗng.
- **Telegram.** Hai tin `FIRING` và `RESOLVED` của `HostDown – vm-web` có cùng `StartsAt` **08:37:58 UTC**. Tin phục hồi ghi `EndsAt` **08:42:28 UTC**.
- **Phục hồi lúc 08:49:39 UTC.** ICMP, HTTP và Node Exporter đều về `1`. Prometheus hết AS-04, AS-05 và AS-09 trên `vm-web`.

Hai ảnh inhibition ghi hai lần quan sát trong cùng lượt. Ảnh 07a không chứa dấu thời gian. Các mốc `StartsAt` và `EndsAt` mô tả vòng đời cảnh báo. Mốc tắt/bật VM2 cần đối chiếu với bản ghi của người thao tác khi tổng hợp AC11. [Tiêu chí nghiệm thu](https://github.com/MayaThao/hkdn-monitoring/blob/main/docs/requirements/acceptance_criteria.md)

## Minh chứng

| Tệp | Nội dung |
| --- | --- |
| [01-cr1-alertmanager-pre-check.png](../../monitoring/evidence/21-12-2026/Scrum-113/01-cr1-alertmanager-pre-check.png) | VM3: SHA256 và tuyến AS-04 trước lượt thử |
| [02-cr1-alertmanager-during-vm3-outage.png](../../monitoring/evidence/21-12-2026/Scrum-113/02-cr1-alertmanager-during-vm3-outage.png) | VM3: AS-04 active và ba cảnh báo bị chặn |
| [03-cr1-telegram-hostdown-firing.png](../../monitoring/evidence/21-12-2026/Scrum-113/03-cr1-telegram-hostdown-firing.png) | VM3: Telegram FIRING |
| [04-cr1-telegram-hostdown-resolved.png](../../monitoring/evidence/21-12-2026/Scrum-113/04-cr1-telegram-hostdown-resolved.png) | VM3: Telegram RESOLVED |
| [05-cr1-vm3-recovery-check.png](../../monitoring/evidence/21-12-2026/Scrum-113/05-cr1-vm3-recovery-check.png) | VM3: ICMP, TCP MySQL và scrape phục hồi |
| [06-ih1-vm2-pre-run-check.png](../../monitoring/evidence/21-12-2026/Scrum-113/06-ih1-vm2-pre-run-check.png) | VM2: SHA256 và baseline |
| [07a-ih1-vm2-as05-suppression.png](../../monitoring/evidence/21-12-2026/Scrum-113/07a-ih1-vm2-as05-suppression.png) | VM2: AS-05 bị IH-1 chặn |
| [07b-ih1-vm2-as09-suppression.png](../../monitoring/evidence/21-12-2026/Scrum-113/07b-ih1-vm2-as09-suppression.png) | VM2: AS-09 bị IH-1 chặn |
| [08-ih1-vm2-telegram-hostdown-firing.png](../../monitoring/evidence/21-12-2026/Scrum-113/08-ih1-vm2-telegram-hostdown-firing.png) | VM2: Telegram FIRING |
| [09-ih1-vm2-telegram-hostdown-resolved.png](../../monitoring/evidence/21-12-2026/Scrum-113/09-ih1-vm2-telegram-hostdown-resolved.png) | VM2: Telegram RESOLVED |
| [10-ih1-vm2-recovery-check.png](../../monitoring/evidence/21-12-2026/Scrum-113/10-ih1-vm2-recovery-check.png) | VM2: ICMP, HTTP và scrape phục hồi |
