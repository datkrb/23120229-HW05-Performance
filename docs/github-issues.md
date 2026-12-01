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

**Đã sửa (2026-12-01, người dùng đồng ý "Có, sửa #44"):** body #44 được PATCH bằng `docs/issue-bodies/BC-P04-1.fix-autolink.md` (thay `#n` bằng "lần/thứ n"; tiêu đề, marker, ảnh giữ nguyên).
- Lần PATCH thực tế áp nội dung lúc **2026-12-01T02:58:45Z** do **một phiên khác** (biên nhận `evidence/issues/fix-44-receipt.json`, `hash_refs_left: []` — tệp không do chat B tạo; nhiều khả năng chat A).
- Chat B chạy `_tools/HW05/fix_issue44.py` ~10 s sau với **cùng nội dung** → không thay đổi gì (`evidence/issues/edit-44.json`: sha256 body trước = sau = `d3c17a80…`, = sha256 tệp sửa; `updated_at` vẫn 02:58:45Z).
- Kiểm sau sửa: API trả body không còn `#n`; trang công khai (tải chống cache) hiển thị "lần sai thứ 2", 2/2 ảnh hiển thị → `evidence/issues/issue-44-after-fix.png` + `.json`. Ảnh chụp lần đầu không chống cache vẫn ra nội dung cũ (cache trang cho khách) nên không dùng.
- **Còn lại:** sự kiện *cross-referenced* từ #44 trong dòng thời gian #1, #2, #3 **vẫn còn** sau khi sửa body (kiểm API công khai: mỗi issue 1 sự kiện) — GitHub không xóa sự kiện này khi sửa body.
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
