# Prometheus Rule Validation

**Người thực hiện:** Phan Khánh Du, Nhóm 4  
**Phạm vi:** Hướng dẫn và bằng chứng chạy `promtool check rules` trên `monitoring/prometheus/alert_rules.yml`.

## Mục đích kiểm tra bằng promtool

`promtool check rules` kiểm tra tính hợp lệ của các alert rule trong file Prometheus được chỉ định. Lệnh này không khởi chạy Prometheus, không xác nhận target đang hoạt động và không chứng minh alert hoặc notification đã được kích hoạt.

## Lệnh kiểm tra trong PowerShell

Các lệnh được chạy từ thư mục gốc `C:\HKDN\hkdn-monitoring`:

```powershell
Set-Location C:\HKDN\hkdn-monitoring
$promtool = "C:\prometheus-3.17.0-rc.0.windows-amd64\promtool.exe"
& $promtool --version
Test-Path .\monitoring\prometheus\alert_rules.yml
& $promtool check rules ".\monitoring\prometheus\alert_rules.yml"
```

## Kết quả và phạm vi bằng chứng

Ảnh terminal ghi nhận:

- Promtool phiên bản **3.17.0-rc.0**, Windows amd64.
- `Test-Path .\monitoring\prometheus\alert_rules.yml` trả về `True`.
- `promtool check rules` trên file đó trả về **`SUCCESS: 12 rules found`**.
- Lệnh được chạy trong checkout `C:\HKDN\hkdn-monitoring` trên nhánh `main`; ảnh không hiển thị mã commit.
- VM1 chạy Prometheus **2.53.5**, còn promtool trong ảnh là **3.17.0-rc.0**. Ghi nhận rõ khác biệt phiên bản này.

Kết quả chỉ chứng minh việc kiểm tra tính hợp lệ của 12 rules bằng phiên bản promtool nêu trên. Nó không chứng minh alert đã firing hoặc luồng Prometheus → Alertmanager → Telegram đã hoạt động.