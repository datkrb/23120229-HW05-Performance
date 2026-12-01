# Việc còn lại của sinh viên — HW05 (23120229)

Lập bởi AI (chat B), bước P08, 2026-12-01. Xếp theo thứ tự ưu tiên. AI **không** làm thay các việc này: quyết định review, viết critique, quay video, upload, push, ký. Tìm mọi chỗ cần điền bằng chuỗi `[CHỜ SV`.

| # | Việc | Tệp / nơi làm | Ghi chú |
|---|---|---|---|
| 1 | **Duyệt soak K1–K4, K7** | `review/soak-human-review.md` | K4 là định nghĩa "ổn định" (1.5×). K7 là cách đọc endurance threshold: theo K4 thì chưa chứng minh; theo ngưỡng tuyệt đối 50 ms thì 100 VU giữ p95 ≤ 32 ms trong 15 phút. Sau khi chọn, sửa các chỗ `[CHỜ SV: K4/K7]` trong `report.md` §8, `README.md`, `demo/video-script.md` §6 |
| 2 | **Duyệt Task 2** | `review/t2-human-review.md` | Mục A–D (M1–M6, U1–U3, SLO, O1–O14); mục E để ghi lỗi tự phát hiện thêm; mục F để chọn tiêu chí soak |
| 3 | **Duyệt Task 3** | `review/t3-human-review.md` | Gồm D1–D10, H1–H7, trade-off. Hai quyết định ở mục E: cài mermaid-cli để kiểm khối Mermaid? chạy 3 lượt L1 đo nhiễu? |
| 4 | ~~Quyết định về tên sinh viên khác trong lịch sử git~~ **xong (P09)** | `review/cpt-ai-findings.md` H8, `docs/commit-hash-map.md` | SV chọn viết lại lịch sử; 0 blob còn tên. Bản sao lưu trước khi viết lại: `_tools/HW05/work/p09-history/backup-before-rewrite.bundle` (ngoài repo, không nộp) — xóa sau khi nộp nếu không cần |
| 5 | **Viết lại AI Critique** (200–300 từ, đề §10) | `ai-critique.md` | Hiện là **bản nháp AI** (295 từ). Viết bằng lời của mình, giữ hai mốc `<!-- critique-start/end -->`, đếm lại: `python -I _tools/HW04/count_words.py HW05/ai-critique.md` |
| 6 | **Chụp ảnh "tool + resource monitor cùng khung"** cho Load, Stress, Spike | `evidence/runs/<plan>/` | Checklist ở `evidence/runs/README.md` và `demo/video-script.md` §0, §3–§5. Soak 100 VU đã có ảnh |
| 7 | **Quay video demo kịch bản** (≥ 6 phút, giọng Việt, tool + monitor cùng khung) → YouTube **unlisted** | `demo/video-script.md` | Dán link vào `README.md` |
| 8 | **Quay video demo Agent Skill** (đề §7) → YouTube unlisted | `demo/skill-video-script.md` | Chọn nhóm endpoint (đề xuất: coupon); dán link vào `README.md` |
| 9 | **Repo GitHub public** (plan + data, đề §14) | — | Tạo repo, push nhánh `main` **kèm Git LFS** (`git lfs push --all origin` trước khi push thường), hoặc cho phép chat A làm. Dán link vào `README.md`. Lưu ý mục 4 trước khi push |
| 10 | **Điền self-assessment** | `README.md` mục Self-assessment | Tổng điểm dùng cho tên ZIP `23120229_HW05_AI_Performance_<grade>.zip` |
| 11 | **Hoàn tất AI Audit / Disclosure / Privacy** | `ai-audit.md` | Gồm: họ tên, lớp; kết luận §5 (viết lại); Mandatory Disclosure (phần X/Y/W); AI-03 (cấp độ AI, ngày, phần tự viết); tick các mục AI-05 còn trống; ký |
| 12 | **Thông tin cá nhân trong báo cáo** | `report.md` (bảng đầu) | Họ tên, lớp |
| 13 | **Rà soát cuối** | `report.md`, `README.md`, `submission-manifest.md` | Kiểm không còn chuỗi `[CHỜ SV`; sau đó báo chat A để làm P09 (PDF, `git-log.txt` cuối, ZIP) |

**Tham khảo:** trạng thái từng yêu cầu của đề ở `submission-manifest.md`; tiến độ chung ở `working-context.md`.
