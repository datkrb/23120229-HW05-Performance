## Checkpoint P05e — ghi nhận sửa #44 và thêm kiểm `#số` trước khi đăng

**Tệp sửa (HW05):**
- `docs/github-issues.md`: ghi người chạy (chat A), thời điểm 02:58:45Z, lý do, biên nhận. `BC-P04-1.md` giữ làm bản đăng lần đầu; `BC-P04-1.fix-autolink.md` là bản đang trên GitHub. Thêm kết quả timeline và phần "phòng lại".
- `review/stress-spike-ai-findings.md`: viết lại dòng G4 (chat B phát hiện sau khi đăng; chat A đã đọc body trước khi đăng nhưng không bắt được; cách khắc phục; bài học; nguyên nhân).
- Cập nhật thêm `submission-manifest.md` (R15) và `working-context.md`.
- Evidence mới: `evidence/issues/timeline-1-3-after-fix.json`, `evidence/issues/check-refs-p05e.txt`.

**Ảnh chụp và timeline:**
- `evidence/issues/issue-44-after-fix.png` + `.json`: chụp lúc 2026-12-01 09:59:59 +07:00, **sau** bản sửa 02:58:45Z. Headless, không đăng nhập, tải chống cache; 2/2 ảnh `naturalWidth > 0`, trang hiển thị "lần sai thứ 2". Không chụp lại vì nội dung không đổi kể từ lúc đó.
- Timeline qua API công khai, chỉ đọc, lúc 10:03:19 +07:00: #1, #2, #3 mỗi issue **vẫn còn 1** sự kiện `cross-referenced` từ #44 (02:51:23Z).
  - Các issue này còn có cross-reference cũ từ #28, #33, #35, #39–#41. Chúng không thuộc HW05 nên không đánh giá.

**Script:**
- `_tools/HW05/publish_issues.py`:
  - Thêm hàm `issue_refs()`, bỏ qua code block, inline code, comment HTML, `&#..;`, URL fragment và `##`.
  - `dry-run` assert body không có `#số`; `publish` raise nếu body định tạo mới có `#số`.
  - Thêm lệnh offline `check-refs`.
- Kiểm tra:
  - `check-refs`: bản đầu BC-P04-1 → 5 chỗ (`#2 #1 #2 #3 #3`), exit 1. Bản sửa, BC-P04-2, BC-P04-3 → 0 chỗ.
  - `_tools/HW05/test_issue_refs.py`: 12/12 ca OK.
  - Không chạy `dry-run` qua mạng.
- Sự cố nhỏ: lần chèn regex đầu tiên bằng heredoc làm mất `\1`/`\b` (thành ký tự điều khiển). Phát hiện nhờ ca kiểm FAIL, đã sửa trước khi commit.

**Skill:**
- `_tools/skills/api-performance-testing-jmeter/references/analysis-and-regression.md`: thêm §6 "Báo bug hiệu năng / đăng issue", gồm kiểm autolink `#\d+` và `@tên` bằng máy.
- `SKILL.md`: thêm mục này vào bảng dẫn đường. `references/scoping-and-state.md`: thêm trỏ tới §6.
- Bản nộp `HW05/skills/` đã đồng bộ (`diff -r` chỉ khác `__pycache__`).

**Log:** EXEC-P05e-001. **Commit:** `docs(issues): record #44 body fix (autolinks) and add pre-publish check`.
