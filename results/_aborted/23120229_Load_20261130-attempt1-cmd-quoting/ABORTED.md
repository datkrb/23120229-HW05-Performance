# Run hỏng — Load lần 1 (2026-11-30 21:08:58–21:12)

**Lý do:** lỗi thao tác của AI trong `_tools/HW05/run_official.ps1`: `Start-Process cmd -ArgumentList '/c', "<"jmeter.bat"> … > "<console>" 2>&1"` — cmd.exe bỏ cặp ngoặc kép ngoài cùng khi dòng lệnh có nhiều hơn hai dấu ngoặc kép, nên đường dẫn jmeter.bat bị hỏng; JMeter **không khởi động** (cmd exit 1 sau 0.1 s, không có `.jtl`/`jmeter.log`/`jmeter-console.txt`).
**Đã xảy ra trước lỗi:** reset SUT (`reset-before.txt`, backend PID 6404) và 3 monitor đã chạy ~3 phút trên hệ thống rỗi (`monitor-*.csv`) — chỉ là dữ liệu nền khi không tải, không dùng cho phân tích.
**Xử lý:** dừng monitor (Stop-Process) lúc 2026-11-30T21:12:12.7089625+07:00; sửa script (bọc thêm một cặp ngoặc kép cho `cmd /c`); chạy lại run Load từ đầu (có reset mới). Không có dữ liệu tải nào bị loại.
