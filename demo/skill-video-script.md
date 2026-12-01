# Kịch bản video demo Agent Skill (đề §7) — sinh viên quay

> **LƯU TRỮ — KHÔNG DÙNG.** Không nộp video — sinh viên quyết định 2026-12-01 (chat A ghi nhận; hệ quả ghi ở `report.md` §11). Tệp giữ lại để truy vết.

Đề §7 yêu cầu video cho thấy **end to end** cách dùng skill trên **một nhóm endpoint trọn vẹn**. Skill: `skills/api-performance-testing-jmeter/` (bản nộp; bản làm việc ở `_tools/skills/api-performance-testing-jmeter/`). AI soạn kịch bản này; **AI không quay, không upload**.

## Nhóm endpoint đề xuất: coupon

Chuỗi: `GET /api/coupons` → `POST /api/apply-coupon` → `POST /api/coupon-usage` (`server.js` dòng 356, 363, 444).

Lý do chọn nhóm này:
- **Chưa dùng** trong workflow chính, nên chứng minh được skill **tái dùng cho endpoint mới** (đề §7: "reused on additional endpoints").
- Có cả đọc (danh sách coupon) lẫn ghi (ghi nhận lượt dùng), tức là một nhóm hoàn chỉnh.
- Không đụng nhóm admin/category của bạn cùng nhóm.

Phương án thay thế: nhóm hồ sơ người dùng `POST /api/login` → `GET /api/users/me` → `PUT /api/users/me`.

(không dùng)

## Chuẩn bị

- Reset SUT bằng `_tools/HW05/reset_sut.ps1 -Log …`; Task Manager tab Details cùng khung với terminal (như video chính).
- Mở chat AI mới (Claude Code) trong thư mục `D:\KI7\testing`.
- Thư mục làm việc tạm: `_tools/HW05/work/skill-demo/`. Không ghi vào `HW05/results/`.

## Trình tự quay (~6–8 phút)

| # | Thời lượng | Việc trên màn hình | Tệp/lệnh của skill |
|---|---|---|---|
| 1 | 40 s | Mở `SKILL.md`, giới thiệu bảng "Khi nào đọc tệp nào" và các script | `SKILL.md` |
| 2 | 60 s | **Phạm vi + probe contract:** yêu cầu AI đọc `references/scoping-and-state.md` rồi probe 3 endpoint coupon bằng script/curl, lưu request/response (che token) | `references/scoping-and-state.md` |
| 3 | 60 s | **Thiết kế từng bước:** dùng prompt mẫu (workflow → CSV → tham số → assertion → listener), lưu bản AI đầu vào `ai-draft/` | `references/prompt-templates.md`, `assets/workflow-template.jmx` |
| 4 | 45 s | **Review plan AI** theo checklist, chỉ ra ít nhất một chỗ cần sửa | `references/review-checklist.md` |
| 5 | 60 s | **Baseline 1 VU + run ngắn:** `jmeter -n -t <plan>.jmx -l run.jtl -j run.log`, kèm monitor CPU/RAM backend | `references/execution.md`, `scripts/monitor_process.ps1 -Port 3000 -IntervalSec 1 -DurationSec <n> -Out backend.csv` |
| 6 | 60 s | **Phân tích có kiểm chứng:** p95 theo label, loại setUp | `python scripts/jtl_stats.py run.jtl --exclude-prefix S0 --window 10 --md stats.md` |
| 7 | 45 s | **Regression p95:** chạy lần 2 rồi so với lần 1 (kỳ vọng OK); giải thích ngưỡng % + sàn ms | `python scripts/p95_regression.py run1.jtl run2.jtl --threshold-pct 20 --min-abs-ms 10 --min-samples 200` |
| 8 | 30 s | (Tùy chọn) soak ngắn hoặc recovery | `scripts/soak_trend.py`, `scripts/recovery_time.py` |
| 9 | 20 s | Kết: skill giữ phương pháp; số liệu tính từ raw `.jtl`; người review quyết định | — |

**Lời gợi ý mở đầu:**
> "Đây là Agent Skill em xây trong HW05 để áp lại quy trình kiểm thử hiệu năng cho endpoint khác. Em sẽ dùng nó từ đầu đến cuối trên nhóm endpoint coupon: probe contract, cho AI thiết kế plan từng bước, review, chạy, rồi tính p95 và kiểm regression từ raw .jtl."

## Lưu ý

- `p95_regression.py` trả exit code 1 khi có REGRESSION. Nên chiếu exit code trên terminal để thấy skill dùng được làm gate CI.
- Nếu probe cho thấy contract khác README, nói rõ trong video; skill nhấn mạnh probe vì lý do này.
- Sau khi upload unlisted, dán link vào `README.md` (không dùng).
