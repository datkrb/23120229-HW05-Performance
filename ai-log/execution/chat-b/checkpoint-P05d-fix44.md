## Sửa body issue #44 (yêu cầu trực tiếp của người dùng "Có, sửa #44")

- **Kết quả:** body #44 đã sửa xong, không còn `#n` tự liên kết tới #1–#3.
  - Trang công khai hiển thị "lần sai thứ 2" và "sai lần 1 → sai lần 2 → sai lần 3". Cả 2/2 ảnh vẫn hiển thị.
  - Ảnh chụp: `evidence/issues/issue-44-after-fix.png` (+ `.json`). Commit `6111856`.
- **Ai áp bản sửa:**
  - Bản sửa được áp lúc 2026-12-01T02:58:45Z bởi **một phiên khác**, nhiều khả năng là chat A (`evidence/issues/fix-44-receipt.json`; tệp này không do chat B tạo).
  - Lệnh PATCH của chat B (`_tools/HW05/fix_issue44.py`) chạy khoảng 10 giây sau với **cùng nội dung**, nên không thay đổi gì: sha256 trước = sau = `d3c17a80…`, `updated_at` không đổi (`evidence/issues/edit-44.json`).
- **Lần chụp đầu ra nội dung cũ:** trang cho khách không đăng nhập bị cache. Đã chụp lại với tham số chống cache (script `_tools/HW05/shoot_issues.js` đã được thêm tham số này).
- **Còn lại:** sự kiện "cross-referenced" từ #44 trong dòng thời gian của #1, #2, #3 **vẫn còn** (đã kiểm qua API công khai). GitHub không xóa sự kiện này khi sửa body.
- **Đã cập nhật:** `docs/github-issues.md`, `results/bug-candidates.md`, `submission-manifest.md`, `working-context.md`, `review/stress-spike-ai-findings.md` (G4 chuyển sang đã sửa).
