## Checkpoint P09 — viết lại lịch sử (H8), PDF, ZIP xem trước

### (1) Viết lại lịch sử repo `HW05` (sinh viên quyết định; repo chưa từng push)

**Sao lưu** (ngoài repo, không nộp) ở `_tools/HW05/work/p09-history/`:
- `backup-before-rewrite.bundle` (`git bundle create … --all`, verify OK, 7.7 MB);
- `refs-before.txt` (`refs/heads/main 859165a…`);
- `lfs-before.txt` (`git lfs ls-files -l`).
- Bundle **không chứa đối tượng LFS**. Các đối tượng này không bị đụng tới, vẫn nằm ở `.git/lfs/objects`.

**Tìm blob chứa tên** trên **mọi blob của mọi commit** (`git rev-list --objects --all` + `git cat-file --batch`), bằng `_tools/HW05/p09_scan_names.py`. Script chỉ in đường dẫn và số lần khớp, không in tên.
- Mẫu ban đầu bắt cả chữ tiếng Việt không dấu (ví dụ "chuyển") và byte ngẫu nhiên trong PNG, nên đã thu hẹp về token tên trong đường dẫn PR cộng với 228 đường dẫn thô.
- Kết quả: **3 blob**:
  - `evidence/cpt-demo/upstream-prs.json` (bản thô ở P07);
  - `evidence/cpt-demo/results.json` (bản thô ở P07);
  - `evidence/cpt-demo/scripts/anonymize_cpt_evidence.py` (chứa token tên trong regex).
- Commit message và tên tệp: 0 khớp.

**Công cụ và lệnh:**
- Không có `git filter-repo`.
- `filter-branch` không dùng được vì working tree có thay đổi chưa commit của chat A, mà P09 không cho stash. Vì vậy dùng fast-export/fast-import qua `_tools/HW05/p09_rewrite_history.py`:
  1. `git -C HW05 fast-export --all --show-original-ids --signed-tags=strip`
  2. Thay nội dung 3 blob theo `original-oid`. Hai tệp JSON dùng `walk()` của `anonymize_cpt_evidence.py`. Script được thay bằng bản mới: đọc token tên từ tệp cục bộ ngoài repo; kiểm `anon()` của bản mới khác bản cũ trên 551 đường dẫn: 0.
  3. `git init --bare rewritten.git && git -C rewritten.git fast-import --quiet`
  4. `git fetch rewritten.git main:refs/rewrite/main`
  5. `git update-ref refs/original/main <cũ>`, rồi `git update-ref refs/heads/main 7c2c5d7 859165a`
  6. Chép script mới vào working tree và `git add` đúng tệp đó (index khớp HEAD mới; không chạm tệp của chat A).

**Kết quả kiểm:**

| Mục | Kết quả |
|---|---|
| (a) Blob còn tên | Quét repo tạm rồi repo thật sau gc: **0** khớp (1016 blob có đường dẫn) |
| (b) Cây HEAD mới so với cũ | Chỉ khác `evidence/cpt-demo/scripts/anonymize_cpt_evidence.py` (HEAD cũ còn tên); con trỏ `.jtl` soak cùng blob |
| (c) LFS | `git lfs fsck` OK; `git lfs ls-files -l` khớp danh sách cũ |
| (d) Commit | 88/88; tác giả, email, author date, committer date, message khớp 88/88; 70 commit trước `29d55a0` giữ nguyên hash; 18 commit đổi hash |
| (e) Dọn dẹp | Xóa `refs/original/main`, `refs/rewrite/main`; `git reflog expire --expire=now --all`; `git gc --prune=now`. 0 object rác; blob cũ `5240792…` và script cũ `c0a2829…` không còn. Đã xóa stream export và repo tạm (chứa bản thô); **chỉ giữ bundle** |

**Bảng map:** `docs/commit-hash-map.md`, 18 dòng cũ → mới, ví dụ `29d55a0 → 0590080`, `859165a → 7c2c5d7`.

**Redaction AI log:** **không cần**. Quét mọi blob, kể cả `ai-log/` và `analysis/ai-raw/`, cho 0 khớp. AI log nguyên văn không bị sửa.

**Tài liệu cập nhật** (commit `efa5d2d`):
- `review/cpt-ai-findings.md` H8;
- `report.md` §11 (đạo đức dữ liệu);
- `ai-audit.md` (AI-05 mục 2);
- `user-handoff.md` mục 4 (xong);
- `working-context.md`;
- `docs/commit-hash-map.md`.

`docs/prompt-plan.md` (tệp của chat A, chưa commit) còn hash cũ, nên tôi không sửa.

### (2) PDF + ZIP xem trước

**PDF** (`_tools/HW05/render_pdfs.py` + `print_pdfs.js`, Chromium headless qua Playwright của HW04) → `HW05/pdf/`:

| PDF | Trang | Ghi chú |
|---|---|---|
| `report.pdf` | 11 | Có flow chart PNG |
| `ai-audit.pdf` | 6 | |
| `ai-critique.pdf` | 1 | |
| `bug-report.pdf` | 7 | Phụ lục 4 ảnh trang issue, gồm #44 trước/sau khi sửa |
| `README.pdf` | 2 | |

- QA: 0 ký tự lỗi; 0 trang có chữ vượt lề phải; ảnh nhúng tải được (0 ảnh hỏng); link tương đối 0 hỏng.
- Đã xem preview từng trang của report, trang bảng audit và trang bug report. Bảng audit 9 cột ban đầu bị ngắt dòng ở ID/Verdict → rút gọn cột (công cụ, giờ, tên tệp) + CSS `nowrap` → đọc được.
- Footer ghi "BẢN XEM TRƯỚC — còn N mục [CHỜ SV]".
- Bảng audit tái tạo: **21 hàng** (thêm EXEC-P08): VALID 5, INVALID 0, INCOMPLETE 16.

**ZIP xem trước** (`python _tools/HW05/package_submission.py --grade 0 --no-render`) → `_tools/HW05/work/p09-preview/`:

- Tệp: `23120229_HW05_AI_Performance_000.zip` (**17.56 MB ≤ 20 MB, 1 tệp upload**, 968 thành viên), `SHA256SUMS.txt`, `.contents.txt`, `package-qa.json`.
- Nội dung (kích thước nén):

  | Thành phần | Kích thước nén |
  |---|---|
  | `results/` 5 run (`.jtl` thật + HTML report + monitor CSV) | 1.18 / 2.82 / 1.66 / 4.12 / 3.09 MB |
  | `evidence/` | 1.87 MB |
  | `pdf/` | 1.59 MB |
  | `ai-log/` | 0.21 MB |
  | `ai-draft/` | 0.05 MB |
  | Còn lại: plans, data, design, analysis, review, skills, demo, docs, tài liệu gốc | phần nhỏ |

- **Giữ** `ai-draft/`: là bằng chứng AI-first, gồm bản AI đầu nguyên văn để so với bản cuối, phục vụ yêu cầu đề §6 T1 "report what the AI got wrong".
- **Loại** `_tools/`, bundle, DB, cache; `jmeter.log` ở gốc vốn đã bị `.gitignore`.
- **QA:**
  - 0 link gãy (31 link); 0 bí mật; 0 chuỗi giống JWT; 0 email cá nhân (đã bỏ qua metadata thư viện JS do dashboard JMeter tự đóng gói); 0 tên sinh viên khác; 0 `.jtl` là con trỏ LFS.
  - `[CHỜ SV]` còn **43** trong 6 tài liệu nộp: `report.md` 13 (1 là ví dụ ở bảng đầu), `ai-audit.md` 20, `README.md` 5, `ai-critique.md` 1, hai kịch bản video 2 + 2.
- **Lệnh tạo bản nộp cuối** (sau khi SV điền xong và chọn điểm; script **từ chối** nếu còn `[CHỜ SV]` trong tài liệu nộp):

  ```
  python _tools/HW05/package_submission.py --grade NNN --final
  ```

  → `D:/KI7/testing/HW05-submission/`. Trước đó: chạy lại `python -I -X utf8 _tools/HW05/fill_audit_table.py` (thêm hàng P09) và `python -I -X utf8 _tools/HW05/export_git_log.py`.

**Log:** EXEC-P09-001.

**Commit:**

| Commit | Nội dung |
|---|---|
| `efa5d2d` | Ghi nhận viết lại lịch sử |
| `ca5921a` | PDF |
| `e61b35d` | Audit + PDF |
| `9f395a5` | Manifest |

Cuối cùng là commit log và `git-log.txt`.

Không push, không tạo repo, không upload.
