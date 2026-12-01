# HW05 — Công bố GitHub Issues (`datkrb/SUT_Issue`)

**Trạng thái (2026-12-01): ĐÃ ĐĂNG** — 3 issue mới #44–#46, đọc lại (readback) thành công; ảnh hiển thị trên trang công khai (kiểm P05d); body #44 đã sửa lỗi autolink (02:58:45Z).

## Đã đăng

- **Người chạy: chat A** (session `local_187df611-…`), 2026-12-01 ~09:51 (+07:00) — `created_at` 02:51:22Z, 02:51:28Z, 02:51:33Z (UTC), sau khi sinh viên đồng ý "Đăng cả 3". **Chat B không chạy lệnh đăng/push nào.**
- Lệnh (từ `D:/KI7/testing`): `python -I _tools/HW05/publish_issues.py dry-run` → `push-assets` → `verify-assets` (`{"verified_png": 5}`) → `publish`.
- Ảnh: nhánh `hw05-23120229-evidence` của `datkrb/SUT_Issue`, commit `a9e52d8ea666e59bef97f4d5fef2c5358cdef6ce` (5 PNG trong `evidence/HW05_23120229/`).
- Biên nhận: `_tools/HW05/work/issues/receipts.json` (URL, api id, `readback_verified: true`, sha256 body — trùng sha256 ở dry-run), `_tools/HW05/work/issues/assets-verified.json`.
- Ảnh trang issue công khai (chat B, P05d, Chromium headless không đăng nhập, chỉ GET): `evidence/issues/issue-44.png`, `issue-45.png`, `issue-46.png`; kiểm ảnh trong body: `evidence/issues/issues-screenshots.json` (5/5 ảnh `naturalWidth > 0`).

### Lỗi trong body đã đăng (AI soạn) — đã sửa body #44

Body BC-P04-1 ban đầu viết "lần sai #2", "sai #1 → sai #2 → sai #3" → GitHub tự liên kết tới issue **#1, #2, #3** và ghi sự kiện *cross-referenced* từ #44 vào dòng thời gian của 3 issue đó (2026-12-01T02:51:23Z).

**Đã sửa (2026-12-01, sinh viên đồng ý "Sửa #44" trong chat A và "Có, sửa #44" trong chat B).** Lý do: link `#n` dẫn người đọc sang issue không liên quan và tạo sự kiện cross-reference trên các issue đó.
- **Người chạy: chat A** (xác nhận trong prompt P05e), từ `D:/KI7/testing`, helper `_tools/HW04/gh_api.py`, token GCM chỉ trong bộ nhớ. Các bước: kiểm body sửa không còn `#\d` → `PATCH /repos/datkrb/SUT_Issue/issues/44` với nội dung `docs/issue-bodies/BC-P04-1.fix-autolink.md` → đọc lại. Biên nhận: `evidence/issues/fix-44-receipt.json` (`updated_at` **2026-12-01T02:58:45Z**, `readback_equal: true`, `hash_refs_left: []`, sha256 `d3c17a80…`). Tiêu đề, marker và ảnh giữ nguyên.
- Chat B cũng chạy `_tools/HW05/fix_issue44.py` khoảng 10 s sau, với **cùng nội dung**, nên không thay đổi gì: sha256 body trước = sau = `d3c17a80…`, `updated_at` không đổi (`evidence/issues/edit-44.json`).
- **Tệp body:** `docs/issue-bodies/BC-P04-1.md` = bản **đăng lần đầu** (02:51:22Z, giữ để truy vết; sha256 khớp `receipts.json`). `docs/issue-bodies/BC-P04-1.fix-autolink.md` = **bản hiện đang trên GitHub**. `publication-batch.json` vẫn trỏ bản đầu vì đó là lô đã đăng. Nếu chạy lại `dry-run`, script sẽ từ chối bản đầu (kiểm `#số`, xem dưới).
- **Kiểm sau sửa (chat B):** API trả body không còn `#n`. Trang công khai (tải chống cache, 2026-12-01 09:59:59 +07:00) hiển thị "lần sai thứ 2", 2/2 ảnh `naturalWidth > 0` → `evidence/issues/issue-44-after-fix.png` + `.json`. Ảnh chụp đầu tiên không chống cache vẫn ra nội dung cũ (trang cho khách bị cache) nên không dùng.
- **Timeline #1/#2/#3** (API công khai, chỉ đọc, 2026-12-01 10:03:19 +07:00, `evidence/issues/timeline-1-3-after-fix.json`): mỗi issue **vẫn còn đúng 1** sự kiện `cross-referenced` từ #44 (02:51:23Z). GitHub không xóa sự kiện này khi sửa body. Các issue này còn có cross-reference từ issue cũ (#28, #33, #35, #39–#41, 2026-11-09/15); không thuộc HW05 và không đánh giá ở đây.
- **Phòng lại:** `_tools/HW05/publish_issues.py` thêm hàm `issue_refs()`. `dry-run` và `publish` (khi tạo mới) giờ từ chối body có `#số` ngoài code; có thêm lệnh offline `check-refs`. Kết quả kiểm: `evidence/issues/check-refs-p05e.txt` (bản đầu BC-P04-1 → 5 chỗ, exit 1; bản sửa, BC-P04-2, BC-P04-3 → 0 chỗ; 12/12 ca của `_tools/HW05/test_issue_refs.py` OK).
- `evidence/issues/issue-44.png` là ảnh trước khi sửa (giữ làm lịch sử).

## Trạng thái trước khi đăng (P05c)

**ĐÃ SOẠN, CHƯA ĐĂNG** (lịch sử). Sinh viên đã đồng ý đăng cả 3 bug candidate ("Đăng cả 3", trả lời trong chat A 2026-12-01). Theo cách HW04 (`HW04/docs/github-issues.md`), **chat B không chạy lệnh đăng/push**; chat A chạy các lệnh dưới đây.

## Đã chuẩn bị (chat B)

- Body từng issue: `docs/issue-bodies/BC-P04-{1,2,3}.md` (mỗi body mở đầu bằng marker `<!-- HW05-23120229:BC-P04-n -->` để đăng idempotent). Danh sách payload: `docs/issue-bodies/publication-batch.json`.
- Ảnh bằng chứng `evidence/issues/*.png` (5 ảnh) — **render từ dữ liệu thật** bằng `_tools/HW05/issue_evidence.py` (HTML/SVG từ `.jtl` và probe P00) + `_tools/HW05/render_png.mjs` (Playwright Chromium headless, chụp trang local; ảnh dashboard là trang `html-report` của run Stress). Không chụp màn hình desktop.
- Repo issue clone local `_tools/HW05/work/issues/repository`, nhánh `hw05-23120229-evidence`, commit local **`a9e52d8ea666e59bef97f4d5fef2c5358cdef6ce`** chỉ thêm 5 PNG trong `evidence/HW05_23120229/` (không sửa `main`/thư mục khác). URL ảnh trong body gắn với commit này → **chỉ hiển thị sau khi nhánh được push**.
- Script `_tools/HW05/publish_issues.py` (dry-run → push-assets → verify-assets → publish; readback từng issue; token từ GCM chỉ trong bộ nhớ, dùng `_tools/HW04/gh_api.py`).
- **Dry-run đã chạy** (chat B, 2026-12-01 ~10:00): body/ảnh/commit khớp, 0 marker đã tồn tại trong 43 issue hiện có → sẽ tạo 3 issue mới. Output: `docs/issue-bodies/dry-run-output.txt` (+ `_tools/HW05/work/issues/dry-run.json`).

## Lệnh chat A cần chạy (từ `D:/KI7/testing`)

```
python -I _tools/HW05/publish_issues.py dry-run
python -I _tools/HW05/publish_issues.py push-assets
python -I _tools/HW05/publish_issues.py verify-assets
python -I _tools/HW05/publish_issues.py publish
```

Kết quả ghi `_tools/HW05/work/issues/{assets-verified,receipts}.json`; sau đó điền cột URL bên dưới.

## Mapping

| ID | Hành động | Tiêu đề | Severity / Priority (đề xuất) | URL |
|---|---|---|---|---|
| BC-P04-1 | tạo issue mới | [HW05][FR-02] Khóa tài khoản sau 2 lần đăng nhập sai và khóa ~180 giây (SRS: ≥ 3 lần, 30 giây) | Serious / Medium | https://github.com/datkrb/SUT_Issue/issues/44 |
| BC-P04-2 | tạo issue mới | [HW05][FR-11][Perf] GET /api/orders/my-orders trả toàn bộ đơn không phân trang — response và p95 tăng dần theo số đơn | Moderate / Low | https://github.com/datkrb/SUT_Issue/issues/45 |
| BC-P04-3 | tạo issue mới | [HW05][Perf] Vượt ~300 VU throughput giảm 681.9 → 585.2 req/s, p95 806 ms (không lỗi, backend chạm trần 1 core CPU) | Minor / Low | https://github.com/datkrb/SUT_Issue/issues/46 |
