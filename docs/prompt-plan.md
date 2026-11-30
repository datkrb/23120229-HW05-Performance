# HW05 — Kế hoạch prompt (chat A)

Tài liệu điều phối của chat A, không phải AI log. Trạng thái ghi theo sự kiện thật: `draft` → `sent` → `completed`/`needs-fix`. Mỗi bước A đọc checkpoint/artifact/log/commit của B rồi mới soạn prompt tiếp theo (nội dung P01+ sẽ chỉnh theo kết quả thực).

| ID | Tệp prompt | Mục tiêu | Trạng thái |
|---|---|---|---|
| P00 | `prompts/P00-INTAKE-SETUP.md` | Intake đề/slide, manifest, git local, cài JMeter 5.6.3, SUT up + smoke API workflow, hardware report, đo baseline 1 VU | completed (A OK 2026-11-30, commit d95ca80…f47f641) — chat B `local_d869d0b2-c040-4d57-8cd5-3a8ceaabeb11` |
| P01 | `prompts/P01-SKILL.md` | Agent Skill `api-performance-testing-jmeter`: quy trình, template plan, script seed user/reset lockout, script phân tích `.jtl` (p50/p90/p95/p99, RPS, error%, theo label + theo cửa sổ thời gian), giám sát tài nguyên node, so sánh p95 regression | sent 2026-11-30 (SendMessage) |
| P02 | `prompts/P02-LOAD-DESIGN.md` | AI thiết kế từng bước Load plan: workflow → CSV → tham số → assertion → listener; snapshot bản AI đầu; review/fix + diff; commit | draft (chưa viết) |
| P03 | `prompts/P03-STRESS-SPIKE-DESIGN.md` | Stress + Spike từ cùng workflow, listener khác loại, xử lý lockout; snapshot/review/fix | draft (chưa viết) |
| P04 | `prompts/P04-EXECUTE.md` | Chạy 3 kịch bản non-GUI → `.jtl` + HTML dashboard; resource CSV + ảnh; reset lockout giữa run có ghi bước; bug candidate | draft (chưa viết) |
| P05 | `prompts/P05-SOAK.md` | Soak 10–15 phút ở tải bền vững; ngưỡng max stable RPS, memory ceiling | draft (chưa viết) |
| P06 | `prompts/P06-AI-ANALYSIS.md` | Task 2: lượt AI phân tích `.jtl` (snapshot nguyên văn) → đối chiếu giá trị từ script → bảng misinterpretation + feasible/hallucinated | draft (chưa viết) |
| P07 | `prompts/P07-CPT.md` | Task 3: mô hình continuous perf testing, flow chart Mermaid, trade-off | draft (chưa viết) |
| P08 | `prompts/P08-BUGS-DOCS.md` | Bug report (+ đăng Issues nếu SV cho phép), report.md, audit, critique, README, kịch bản video, git-log | draft (chưa viết) |
| P09 | `prompts/P09-PDF-ZIP.md` | PDF, QA, script đóng gói `23120229_HW05_AI_Performance_<grade>.zip` | draft (chưa viết) |

Việc của sinh viên: xác nhận workflow với nhóm; video giọng thật + YouTube; repo public/push (nếu không giao); review & ký; chọn điểm.
