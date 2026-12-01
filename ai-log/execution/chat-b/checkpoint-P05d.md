## Checkpoint P05d — Ghi nhận 3 issue đã đăng #44–#46 (chat B)

**Kết quả:** đã điền URL của 3 issue chat A đăng và chụp 3 trang issue công khai. Cả 5/5 ảnh trong body đều hiển thị. **Chat B không chạy lệnh đăng hay push nào.** Khi xem trang công khai, tôi phát hiện một lỗi thật trong body do AI soạn (G4, mô tả bên dưới). Commit `5c6ae3f`.

### Tệp sửa
- **`docs/github-issues.md`**
  - Trạng thái chuyển sang ĐÃ ĐĂNG.
  - Thêm mục "Đã đăng": người chạy là chat A, lúc 2026-12-01 ~09:51 (+07:00); chuỗi lệnh dry-run → push-assets → verify-assets → publish; ảnh nằm ở nhánh `hw05-23120229-evidence` commit `a9e52d8…`; dẫn tới các tệp biên nhận.
  - Điền cột URL cho #44, #45, #46.
  - Thêm mục mô tả lỗi G4.
- **`results/bug-candidates.md`:** thêm bảng URL các issue đã đăng.
- **`submission-manifest.md`:** R15 chuyển sang done.
- **`working-context.md`:** thêm dòng P05d và việc sinh viên cần quyết định về body #44.
- **`review/stress-spike-ai-findings.md`:** thêm G4.
- **Tệp mới:**
  - `evidence/issues/issue-44.png`, `issue-45.png`, `issue-46.png`, `issues-screenshots.json`
  - `docs/issue-bodies/BC-P04-1.fix-autolink.md` (bản sửa đề xuất, chưa áp)
  - `_tools/HW05/shoot_issues.js` (ngoài repo, dựa trên `_tools/HW04/shoot_issues.js`)

### Kiểm ảnh
Chụp bằng Chromium headless, không đăng nhập, chỉ GET, lúc 2026-12-01 09:52:26 (+07:00). Mọi ảnh trong body đều có `naturalWidth > 0`, kích thước khớp PNG gốc:

| Issue | Số ảnh | Kích thước (px) |
|---|---|---|
| #44 | 2 | 980×271, 980×667 |
| #45 | 1 | 980×895 |
| #46 | 2 | 980×571, 997×607 |

### Lỗi AI tìm thấy (G4)
- **Nguyên nhân:** body BC-P04-1 (#44) có các cụm "lần sai #2" và "sai #1 → sai #2 → sai #3". GitHub tự biến các cụm này thành liên kết tới issue #1, #2, #3.
- **Hệ quả đã xác nhận** (qua API timeline công khai): mỗi issue #1, #2, #3 có 1 sự kiện *cross-referenced* từ #44 lúc 2026-12-01T02:51:23Z.
- **Phạm vi:** BC-P04-2 và BC-P04-3 không có lỗi này.
- **Bản sửa đề xuất:** `docs/issue-bodies/BC-P04-1.fix-autolink.md`, thay `#n` bằng "lần/thứ n".
- **Chưa áp lên GitHub**, vì sửa issue là thao tác ghi; sinh viên hoặc chat A quyết định. Sự kiện cross-reference đã ghi có thể vẫn còn sau khi sửa body.
- Body nguồn đã đăng giữ nguyên để khớp sha256 trong biên nhận.

### Trạng thái SUT
Không thay đổi: backend PID 9912, DB sạch.

### AI log
`EXEC-P05d-001` (partial). Prompt lưu nguyên văn từ tin nhắn nhận được, vì chat A chưa lưu prompt này thành tệp `docs/prompts`.

Dừng sau P05d.
