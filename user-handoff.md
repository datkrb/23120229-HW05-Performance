# Việc còn lại của sinh viên — HW05 (23120229)

> **P12 (2026-12-02): đã xong toàn bộ** — sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»). Điểm tự đánh giá 090. Không nộp video, không chụp ảnh cùng khung Load/Stress/Spike (quyết định của sinh viên). Bảng dưới giữ lại làm lịch sử.

Lập bởi AI (chat B), bước P08, 2026-12-01. Xếp theo thứ tự ưu tiên. AI **không** làm thay các việc này: quyết định review, viết critique, quay video, upload, push, ký. Danh sách đầy đủ các chỗ còn chờ: `docs/pending-student.md`.

| # | Việc | Tệp / nơi làm | Ghi chú |
|---|---|---|---|
| 1 | **Duyệt soak K1–K4, K7** | `review/soak-human-review.md` | K4 là định nghĩa "ổn định" (1.5×). K7 là cách đọc endurance threshold: theo K4 thì chưa chứng minh; theo ngưỡng tuyệt đối 50 ms thì 100 VU giữ p95 ≤ 32 ms trong 15 phút. Sau khi chọn, sửa các chỗ chỗ chờ K4/K7 trong `report.md` §8, `README.md`, `demo/video-script.md` §6 |
| 2 | **Duyệt Task 2** | `review/t2-human-review.md` | Mục A–D (M1–M6, U1–U3, SLO, O1–O14); mục E để ghi lỗi tự phát hiện thêm; mục F để chọn tiêu chí soak |
| 3 | **Duyệt Task 3** | `review/t3-human-review.md` | Gồm D1–D10, H1–H7, trade-off. Hai quyết định ở mục E: cài mermaid-cli để kiểm khối Mermaid? chạy 3 lượt L1 đo nhiễu? |
| 4 | ~~Quyết định về tên sinh viên khác trong lịch sử git~~ **xong (P09)** | `review/cpt-ai-findings.md` H8, `docs/commit-hash-map.md` | SV chọn viết lại lịch sử; 0 blob còn tên. Bản sao lưu trước khi viết lại: `_tools/HW05/work/p09-history/backup-before-rewrite.bundle` (ngoài repo, không nộp) — xóa sau khi nộp nếu không cần |
| 5 | **Xác nhận AI Critique** | `ai-critique.md` | AI đã soạn 281 từ theo yêu cầu "AI soạn, em duyệt"; SV đọc và xác nhận ở đầu tệp (hoặc sửa) |
| 6 | **Chụp ảnh "tool + resource monitor cùng khung"** cho Load, Stress, Spike | `evidence/runs/<plan>/` | Checklist ở `evidence/runs/README.md` và `demo/video-script.md` §0, §3–§5. Soak 100 VU đã có ảnh |
| 7 | ~~Quay video demo kịch bản~~ **không làm** | — | Không nộp video — sinh viên quyết định 2026-12-01; rủi ro §17 đã được chat A nêu |
| 8 | ~~Quay video demo Agent Skill~~ **không làm** | — | Không nộp video — sinh viên quyết định 2026-12-01 |
| 9 | ~~Repo GitHub public~~ **xong (P10)** | https://github.com/datkrb/23120229-HW05-Performance | SV yêu cầu chat A tạo và push (2026-12-01); link đã điền vào `README.md`, `report.md`. Các commit mới sau đó do chat A push |
| 10 | **Điền self-assessment** | `README.md` mục Self-assessment | Tổng điểm dùng cho tên ZIP `23120229_HW05_AI_Performance_<grade>.zip` |
| 11 | **Hoàn tất AI Audit / Disclosure / Privacy** | `ai-audit.md` | Gồm: họ tên, lớp; kết luận §5 (viết lại); Mandatory Disclosure (phần X/Y/W); AI-03 (cấp độ AI, ngày, phần tự viết); tick các mục AI-05 còn trống; ký |
| 12 | **Thông tin cá nhân trong báo cáo** | `report.md` (bảng đầu) | Họ tên, lớp |
| 13 | **Rà soát cuối** | `report.md`, `README.md`, `submission-manifest.md` | Kiểm không còn nhãn chờ sinh viên (đã xong P12: 0); sau đó báo chat A để làm P09 (PDF, `git-log.txt` cuối, ZIP) |

**Tham khảo:** trạng thái từng yêu cầu của đề ở `submission-manifest.md`; tiến độ chung ở `working-context.md`.
