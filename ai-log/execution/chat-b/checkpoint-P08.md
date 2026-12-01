## Checkpoint P08 — tài liệu nộp (chưa PDF/ZIP)

### Tài liệu

| Tệp | Kích thước | Ghi chú |
|---|---|---|
| `report.md` | 34 328 B | Gồm: §1 SUT/workflow; §2 phần cứng; §3 quy trình AI-first P00–P07; §4 AI sai/thiếu gì (F, G, K, H, M; có G4 autolink #44 mà chat A cũng bỏ sót); §5 CSV; §6 Load/Stress/Spike; §7 lockout + reset; §8 soak + endurance threshold; §9 Task 2; §10 issue #44–#46; §11 giới hạn đo; §12 kết luận + Task 3 (nhúng `design/cpt-flow.png`, ghi chú Mermaid chưa kiểm bằng renderer); §13 critique; §14 tham chiếu slide (trang vật lý) |
| `ai-audit.md` | 23 132 B | Mẫu AI-02: khai báo "I use AI tools for the following tasks", bảng 20 tương tác chat B + subagent (sinh từ JSONL bằng `_tools/HW05/make_audit_table.py` + `fill_audit_table.py`), thống kê VALID 5 (25%) / INVALID 0 / INCOMPLETE 15 (75%); AI-03 disclosure; AI-05 privacy (chỉ tick mục có căn cứ); chữ ký trống |
| `ai-critique.md` | 2 396 B | **Bản nháp AI**, phần thân **295 từ** (`_tools/HW04/count_words.py`), ghi rõ ở đầu là sinh viên phải viết lại |
| `README.md` | 5 716 B | Bảng self-assessment §15 (cột SV trống), test summary (5 run kể cả 2 soak, 3 nhóm endpoint, endurance threshold có số, 3 issue có link), link video/repo `[CHỜ SV]`, lệnh tái lập + `git lfs pull` |
| `bug-report.md` | 4 855 B | #44–#46 với bước tái hiện, expected/actual, ảnh `evidence/issues/` |
| `git-log.txt` | (xuất cuối P08) | `_tools/HW05/export_git_log.py` (`git log --stat`, chỉ tên tác giả, không email); tái tạo ở P09 |
| `demo/video-script.md` | 9 185 B | ~9–10 phút; checklist trước khi quay, lệnh rút gọn ghi vào `_tools/HW05/work/video/`, chỗ chụp ảnh cùng khung `evidence/runs/<plan>/`, lời gợi ý tiếng Việt với số thật |
| `demo/skill-video-script.md` | 3 784 B | Đề xuất nhóm coupon (chưa dùng trong workflow chính), 9 bước lệnh skill, ~6–8 phút |
| `user-handoff.md` | 3 462 B | 13 việc của SV theo thứ tự ưu tiên, kèm đường dẫn |
| `submission-manifest.md` | 15 186 B | R01–R30 cập nhật trạng thái; thêm mục 3a (tài liệu nộp) |

### Các mục `[CHỜ SV]`

Tổng **42** mục thật:

| Tệp | Số mục | Nội dung |
|---|---|---|
| `report.md` | 12 | Họ tên/lớp; K1–K4/K7 (§3, §8, §12); t2 (§3, §9 ×2); t3 (§3, §12); ảnh cùng khung (§11); critique (§13) |
| `ai-audit.md` | 20 | Họ tên/lớp, review, kết luận §5, disclosure, AI-03, các mục AI-05 chưa tick |
| `README.md` | 5 | Self-assessment, K4/K7, 3 link |
| `ai-critique.md` | 1 | Viết lại |
| `demo/video-script.md` | 2 | — |
| `demo/skill-video-script.md` | 2 | — |

Ngoài ra `report.md` có 1 chỗ nhắc `[CHỜ SV: …]` như ví dụ ở bảng đầu, không phải mục cần điền.

### Mâu thuẫn số liệu / nội dung đã phát hiện và sửa

1. `results/23120229_Soak_20261201/summary.md` ghi `.jtl` "chưa commit" và mức 100 VU "chưa chạy". Cả hai đã cũ (đã commit qua LFS ở P05b, đã chạy 100 VU ở P05c) → thêm ghi chú cập nhật, giữ câu gốc. Commit `2fcc76f`.
2. `results/soak-threshold.md` ghi "Kết luận (theo K4, **đã duyệt**)" và `analysis/T2-misinterpretations.md` ghi "tiêu chí sinh viên đã duyệt: … K4". Thực tế **K4 chưa được SV duyệt** → đính chính cả hai, thêm finding **K-F4**. Commit `a4ce7dd`.
3. **Riêng tư:** `evidence/cpt-demo/upstream-prs.json` và `results.json` chứa đường dẫn PR công khai có tên riêng của sinh viên khác.
   - Đã ẩn danh bằng `anonymize_cpt_evidence.py`; quyết định gating không đổi (0 khác biệt). Commit `58715b2`.
   - Thêm finding **H8**. Commit `29d55a0` cũ vẫn chứa tên → chờ SV quyết trước khi push.
4. Không đổi số liệu nào. Số trong `report.md` và `README.md` lấy nguyên từ `summary.md` / `soak-threshold.md` / `T2-*.md`.
   - Các định nghĩa cửa sổ khác nhau giữa `summary.md` (bậc Stress lấy [+15, +60) s) và Task 2 (`p06_verify.py` lấy [+10, +60) s) là khác **định nghĩa**, không phải mâu thuẫn. Báo cáo dùng số của `summary.md` cho Task 1 và số của Task 2 cho Task 2.
   - `design/workflow.md` §2.1 còn ghi "300 dòng". Đây là giá trị P02a, đã được giải thích ở bảng lịch sử của chính tệp đó; `report.md` §5 có ghi chú.

### Commit

| Commit | Nội dung |
|---|---|
| `2fcc76f` | Ghi chú cập nhật summary soak 150 |
| `525bade` | `report.md` |
| `a4ce7dd` | Đính chính K4 |
| `58715b2` | Ẩn danh evidence cpt-demo |
| `ff9c3bb` | Finding H8 |
| `5cc3b1a` | `ai-audit.md` |
| `83101ea` | `ai-critique.md` |
| `0645df9` | `bug-report.md` |
| `a4a3cac` | `README.md` |
| `0f9e95e` | Kịch bản video |
| `761bd69` | `user-handoff.md` |
| `e3123e9` | Manifest + working-context |

Cuối cùng là commit AI log và `git-log.txt`.

**Log:** EXEC-P08-001. Không push, không tạo repo, không upload.
