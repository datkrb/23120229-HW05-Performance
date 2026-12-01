## Bổ sung cho EXEC-P04-001: gián đoạn do giới hạn sử dụng (chat B, viết 2026-12-01 ~08:34 +07:00)

Phần này không sửa record cũ, chỉ bổ sung theo yêu cầu điều phối. Nguồn thời gian: `run-info.md`, `reset-*.txt`, `s6-watch.log`, thời điểm khởi động máy (`Win32_OperatingSystem.LastBootUpTime`) và hash/thời gian commit.

- **Trước khi gián đoạn (2026-11-30):**
  - Đã commit checklist của sinh viên (`3c5aa05`) và tài liệu của chat A (`18f13da`).
  - Sửa F3 và áp dụng quyết định Load #8 (`e03f499`).
  - Run Load hỏng lần 1 (JMeter không khởi động), giữ ở `_aborted/`.
  - Run Load chính thức 21:13:06–21:20:18, có reset sau, commit `d192f53`; thêm `.gitattributes` (`5ff5335`).
  - Khởi động run Stress lúc 21:22:17, chạy nền. Watcher S6 không chạy được vì thư mục run chưa tồn tại.
- **Gián đoạn:** khoảng 21:24, phiên chạm giới hạn sử dụng. Tôi ghi `NOTE-P04-handover.md`, gửi tin nhắn dừng có liệt kê phần đã làm và còn lại, rồi ngừng làm việc. Run Stress vẫn chạy nền.
- **Run Stress không bị ảnh hưởng về thực thi:**
  - Theo `run-info.md`, JMeter chạy 21:22:17 → 21:29:28.996 (431.4 s), cmd exit code 0, 164 363 mẫu, 0 lỗi, có dashboard.
  - Monitor backend đủ 445 mẫu; monitor JVM 422 mẫu, dừng khi JMeter thoát.
  - Khi thông báo hoàn tất đến, tôi chỉ đọc `run-info.md`, không làm thêm việc gì.
- **Hệ quả của gián đoạn:**
  - Reset sau Stress không làm được ngay. Máy đã **khởi động lại lúc 2026-12-01 07:55:20**, nên backend dừng.
  - Bước "kiểm user neg còn khóa" sau run không thực hiện được. Bằng chứng lockout lấy từ `.jtl`.
  - Reset sau Stress làm lúc 2026-12-01 07:57:54–07:58:08, ghi trong `reset-after.txt`.
- **Sau gián đoạn (2026-12-01, người dùng gõ "cont"):**
  - Tổng hợp Stress, commit `525c419`.
  - Sửa watcher S6, chạy Spike 07:59:23–08:04:41, commit `50ca81b`.
  - Bug candidate, checklist ảnh, cập nhật manifest/working-context (`0d367f5`); AI log P04 (`9c6286b`).
