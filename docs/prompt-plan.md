# HW05 — Kế hoạch prompt (chat A)

Tài liệu điều phối của chat A, không phải AI log. Trạng thái ghi theo sự kiện thật: `draft` → `sent` → `completed`/`needs-fix`. Mỗi bước A đọc checkpoint/artifact/log/commit của B rồi mới soạn prompt tiếp theo (nội dung P01+ sẽ chỉnh theo kết quả thực).

| ID | Tệp prompt | Mục tiêu | Trạng thái |
|---|---|---|---|
| P00 | `prompts/P00-INTAKE-SETUP.md` | Intake đề/slide, manifest, git local, cài JMeter 5.6.3, SUT up + smoke API workflow, hardware report, đo baseline 1 VU | completed (A OK 2026-11-30, commit d95ca80…f47f641) — chat B `local_d869d0b2-c040-4d57-8cd5-3a8ceaabeb11` |
| P01 | `prompts/P01-SKILL.md` | Agent Skill `api-performance-testing-jmeter`: quy trình, template plan, script seed user/reset lockout, script phân tích `.jtl` (p50/p90/p95/p99, RPS, error%, theo label + theo cửa sổ thời gian), giám sát tài nguyên node, so sánh p95 regression | completed (A OK 2026-11-30, commit c2e62cf, dd1db85) |
| P02a | `prompts/P02a-LOAD-WORKFLOW-DATA.md` | Load bước 1: workflow + correlation + CSV + state/reset (snapshot AI) | completed (A OK 2026-11-30, commit 151cf0c, 626bc24; 5 quyết định chờ SV duyệt ở P02d) |
| P02b | `prompts/P02b-LOAD-PARAMETERS.md` | Load bước 2: calibration thật theo bậc VU → tham số Load + đỉnh sơ bộ Stress/Spike | completed (A OK 2026-11-30, commit 689bef0, 9db3f58; 10 quyết định chờ SV duyệt) |
| P02c | `prompts/P02c-LOAD-JMX.md` | Load bước 3: assertion + phân bổ 3 listener + lắp `.jmx` nộp + dry-run | completed (A OK 2026-11-30, commit 0e4dce7…e3253e5; 2 lỗi Groovy/Java 24 đã sửa) |
| P02d | `prompts/P02d-LOAD-REVIEW.md` | Load bước 4: AI review theo checklist skill, sửa lỗi khách quan, `review/load-ai-findings.md` + checklist 13 quyết định cho SV | completed (A OK 2026-11-30, commit fa47735, 38294e4, 14811ec; chờ SV điền `review/load-human-review.md`) |
| P03a | `prompts/P03a-STRESS-DESIGN.md` | Stress: mô hình bậc → lockout (neg-login tùy chọn) → lắp `.jmx` Summary Report → dry-run → AI review + checklist SV | completed (A OK 2026-11-30, commit 022c07a…520db6c; review 10/12, 2 mở) |
| P03b | `prompts/P03b-SPIKE-DESIGN.md` | Spike: mô hình nền→đỉnh→nền + recovery → lockout → lắp `.jmx` VRT chỉ lỗi → dry-run → AI review + checklist SV + `review/README.md` | completed (A OK 2026-11-30, commit 341fad1…e093649; review 11/12) — SV đã điền + ký 3 checklist 2026-11-30 (sửa Load #8, giữ Java 24) |
| P04 | `prompts/P04-EXECUTE.md` | Commit quyết định SV, áp dụng, chạy chính thức Load → Stress → Spike (reset có log, monitor backend/JVM/máy, `.jtl` + HTML lọc), lockout Stress, recovery Spike, summary số liệu script, ảnh, bug candidate | completed (A OK 2026-12-01, commit 3c5aa05…9c6286b; Load đạt 5/5, Stress gãy ~400 VU, Spike recovery 0.7 s; ảnh cùng khung + đăng bug chờ SV) |
| P05 | `prompts/P05-SOAK.md` | Soak 12–15 phút ở mức chọn từ số Stress; max stable RPS, memory ceiling + xu hướng; checklist SV | completed (A OK 2026-12-01, commit 82cd93b…7f980c0; 150 VU không bền vững, mem 119.45 MB) |
| P05b | `prompts/P05b-SOAK-100VU-LFS.md` | SV quyết định K5 chạy soak 100 VU, K6 Git LFS cho `.jtl` | completed (K6 LFS xong; K5 do SV tự chạy 2026-12-01 09:11–09:27, 238 607 mẫu, 264.5 req/s, 0 lỗi; ảnh SV 09:26:54) |
| P05c | `prompts/P05c-SOAK100-ANALYSIS-BUGPREP.md` | Phân tích soak 100 vs 150 VU, kết luận ngưỡng; chuẩn bị 3 issue + script đăng (A đăng) | sent 2026-12-01 (SendMessage) |
| P06 | `prompts/P06-AI-ANALYSIS.md` | Task 2: lượt AI phân tích `.jtl` (snapshot nguyên văn) → đối chiếu giá trị từ script → bảng misinterpretation + feasible/hallucinated | draft (chưa viết) |
| P07 | `prompts/P07-CPT.md` | Task 3: mô hình continuous perf testing, flow chart Mermaid, trade-off | draft (chưa viết) |
| P08 | `prompts/P08-BUGS-DOCS.md` | Bug report (+ đăng Issues nếu SV cho phép), report.md, audit, critique, README, kịch bản video, git-log | draft (chưa viết) |
| P09 | `prompts/P09-PDF-ZIP.md` | PDF, QA, script đóng gói `23120229_HW05_AI_Performance_<grade>.zip` | draft (chưa viết) |

Việc của sinh viên: xác nhận workflow với nhóm; video giọng thật + YouTube; repo public/push (nếu không giao); review & ký; chọn điểm.


Quyết định SV 2026-12-01: **đăng cả 3 bug candidate BC-P04-1..3** lên `datkrb/SUT_Issue` (sinh viên trả lời "Đăng cả 3" trong chat A). Cách làm theo HW04: chat B soạn nội dung + ảnh + script (tái dùng `_tools/HW04/publish_p05.py`), chat A chạy lệnh đăng; chat B điền URL và chụp trang issue. Thực hiện sau khi P05 xong (không chen vào run soak).
