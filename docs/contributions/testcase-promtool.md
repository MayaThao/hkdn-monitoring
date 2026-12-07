# Test Case and Promtool Validation

**Người thực hiện:** Phan Khánh Du, Nhóm 4
**Phạm vi testcase:** TC01–TC12, TC26–TC29 và TC34–TC39. Nội dung dưới đây dùng cấu trúc trường theo mẫu N4; các case được giữ đúng phạm vi công việc của Du.
**Trạng thái ban đầu:** Not Run. Ngưỡng/thời lượng chưa được phê duyệt phải ghi Chờ xác nhận; không tự đặt giá trị.

## Mục đích kiểm tra bằng promtool

`promtool check rules` dùng để kiểm tra tính hợp lệ của các alert rule trong file Prometheus. Trong phạm vi tài liệu này, lệnh được chạy trên `monitoring/prometheus/alert_rules.yml`. Lệnh này không khởi chạy Prometheus, không xác nhận target đang hoạt động và không chứng minh alert hoặc notification đã được kích hoạt.

## Lệnh kiểm tra trong PowerShell

Các lệnh được chạy từ thư mục gốc `C:\HKDN\hkdn-monitoring`:

```powershell
Set-Location C:\HKDN\hkdn-monitoring
$promtool = "C:\prometheus-3.17.0-rc.0.windows-amd64\promtool.exe"
& $promtool --version
Test-Path .\monitoring\prometheus\alert_rules.yml
& $promtool check rules ".\monitoring\prometheus\alert_rules.yml"
```

`check rules` kiểm tra cú pháp và tính hợp lệ của các rule trong file được chỉ định. Kết quả này không chứng minh alert đã firing hoặc notification đã được gửi. Lệnh `check config --syntax-only` chỉ kiểm tra cú pháp Prometheus config fixture; lệnh đó chưa xuất hiện trong ảnh minh chứng mới.

## Kết quả và phạm vi bằng chứng hiện có

Ảnh terminal mới ghi nhận:

- `promtool` phiên bản **3.17.0-rc.0**, nền tảng Windows amd64.
- `Test-Path .\monitoring\prometheus\alert_rules.yml` trả về `True`.
- `promtool check rules .\monitoring\prometheus\alert_rules.yml` trả về **`SUCCESS: 12 rules found`**.
- Lệnh kiểm tra được chạy trong checkout `C:\HKDN\hkdn-monitoring` trên nhánh `main`. Ảnh không hiển thị mã commit.
- VM1 đang chạy Prometheus **2.53.5**, còn promtool trong ảnh là **3.17.0-rc.0**. Ghi rõ khác biệt phiên bản này; nên chạy lại bằng promtool 2.53.5 nếu cần minh chứng khớp phiên bản triển khai.

Ảnh này chỉ chứng minh việc kiểm tra rules ở trên. Ảnh không ghi nhận lần chạy mới của `check config --syntax-only`, cũng không chứng minh alert firing hoặc luồng Prometheus → Alertmanager → Telegram đã hoạt động.