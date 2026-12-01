## Checkpoint P10 — điền link repo public, chụp trang repo

- **Repo:** https://github.com/datkrb/23120229-HW05-Performance — **chat A** tạo (public) và push `main` (`c3aa4d0`) + `git lfs push --all` ngày 2026-12-01, theo yêu cầu "Bạn tạo và push" của sinh viên. Chat B **không** push.
- **Tệp sửa:**
  - `README.md`: thay `[CHỜ SV: link]` của repo.
  - `report.md`: thêm dòng "Repo public" vào bảng đầu.
  - `submission-manifest.md`: R26 → done.
  - `user-handoff.md`: mục 9 → xong.
  - `ai-audit.md`: vai trò chat A, thêm việc tạo repo và push; P00–P10.
  - `working-context.md`: dòng P10.
  - PDF render lại: 5 tệp, không tràn lề, 0 link hỏng.
  - `git-log.txt` tái tạo.
- **Ảnh repo** `evidence/repo/` (Chromium headless, không đăng nhập, chỉ GET; `repo-public.json`):

  | Ảnh | Trang | Kết quả |
  |---|---|---|
  | `repo-public.png` | Trang repo | HTTP 200, nhãn Public, có README (self-assessment) |
  | `lfs-1.png` | `.jtl` soak 150 VU | HTTP 200, **"Stored with Git LFS"**, 55 MB |
  | `lfs-2.png` | `.jtl` soak 100 VU | HTTP 200, **"Stored with Git LFS"**, 38.4 MB |

- **`[CHỜ SV]` còn lại** (tài liệu nộp): **42**.

  | Tệp | Số mục |
  |---|---|
  | `report.md` | 13 (1 là ví dụ ở bảng đầu) |
  | `ai-audit.md` | 20 |
  | `README.md` | 4 (self-assessment, K4/K7, 2 link video) |
  | `ai-critique.md` | 1 |
  | `demo/video-script.md` | 2 |
  | `demo/skill-video-script.md` | 2 |

- **ZIP xem trước:** chạy lại `--grade 0 --no-render` vào `_tools/HW05/work/p09-preview/` sau commit cuối (kết quả ghi ở tin nhắn trả về).
- **Commit cần chat A push** (sau `c3aa4d0` trên remote): `67fa99b` (link repo + ảnh), `e90a2d1` (PDF), cộng commit log P10 và commit `git-log.txt`.

**Log:** EXEC-P10-001.
