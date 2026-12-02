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
| P05c | `prompts/P05c-SOAK100-ANALYSIS-BUGPREP.md` | Phân tích soak 100 vs 150 VU, kết luận ngưỡng; chuẩn bị 3 issue + script đăng (A đăng) | completed (A OK 2026-12-01, commit f80fd6d…30a7fee; cả 2 mức soak chưa ổn định 15 phút theo K4, mem 119.45 MB) |
| (A) đăng issue | — | Chat A chạy `_tools/HW05/publish_issues.py` dry-run → push-assets (nhánh `hw05-23120229-evidence`, commit a9e52d8) → verify (5 PNG) → publish | completed 2026-12-01 09:51 +07:00: #44, #45, #46 (readback OK) |
| P05d | (gửi trực tiếp) | B điền URL issue, chụp trang công khai, commit | completed (commit 5c6ae3f, a40bfb0; phát hiện autolink #1–#3 trong #44) |
| (A) sửa #44 | — | SV đồng ý "Sửa #44"; A PATCH body bản `.fix-autolink.md`, readback khớp | completed 2026-12-01 09:58 +07:00 (`_tools/HW05/work/issues/fix-44-receipt.json`) |
| P05e | (gửi trực tiếp) | B ghi nhận sửa #44, chụp lại, thêm lỗi AI vào findings, thêm kiểm `#\d` vào dry-run + skill | completed (A OK 2026-12-01, commit 70d69c5; timeline #1–#3 còn cross-reference) |
| P06 | `prompts/P06-AI-ANALYSIS.md` | Task 2: subagent ngữ cảnh trắng (SV chọn) phân tích `.jtl` cô lập + đề xuất tối ưu → bảng misinterpretation có giá trị đúng từ `.jtl` + feasible/hallucinated + checklist SV | completed (A OK 2026-12-01, commit 344cb9f…400a90a; 35 claim: 26 đúng/6 sai-lệch/3 KKC; 14 tối ưu, 2 hallucinated; chờ SV `review/t2-human-review.md`) |
| P07 | `prompts/P07-CPT.md` | Task 3: mô hình CPT (trigger, gating theo diff, p95 gate + chống nhiễu), số nhiễu từ dữ liệu thật, demo mô phỏng trên commit/`.jtl` thật, flow chart Mermaid + PNG, trade-off, checklist SV | completed (A OK 2026-12-01, commit 10b4c6b…4793a13; Mermaid chưa kiểm renderer; chờ SV `review/t3-human-review.md`) |
| P08 | `prompts/P08-DOCS.md` | report.md, ai-audit (AI-02/03/05), nháp critique, README self-assessment trống, bug-report, git-log, kịch bản 2 video, user-handoff; `[CHỜ SV]` cho quyết định chưa có | completed (A OK 2026-12-01, commit 525bade…859165a; 42 `[CHỜ SV]`; H8 tên SV khác trong commit 29d55a0 chờ SV quyết) |
| P09 | `prompts/P09-HISTORY-PDF-ZIP.md` | SV quyết định: viết lại lịch sử xóa tên SV khác (H8) trước push đầu + map hash; PDF + ZIP bản xem trước | completed (A OK 2026-12-01, HEAD fbe8843; 0 blob còn tên, LFS fsck OK; 5 PDF; ZIP xem trước 17.58 MB; 43 `[CHỜ SV]`) |

Việc của sinh viên: xác nhận workflow với nhóm; video giọng thật + YouTube; repo public/push (nếu không giao); review & ký; chọn điểm.


Quyết định SV 2026-12-01: **đăng cả 3 bug candidate BC-P04-1..3** lên `datkrb/SUT_Issue` (sinh viên trả lời "Đăng cả 3" trong chat A). Cách làm theo HW04: chat B soạn nội dung + ảnh + script (tái dùng `_tools/HW04/publish_p05.py`), chat A chạy lệnh đăng; chat B điền URL và chụp trang issue. Thực hiện sau khi P05 xong (không chen vào run soak).

| (A) repo public | — | SV: "Bạn tạo và push". A tạo `datkrb/23120229-HW05-Performance` (public) qua API, `git lfs push --all`, `git push -u origin main` | completed 2026-12-01: main = c3aa4d0, LFS 2 đối tượng 98 MB |
| P10 | (gửi trực tiếp) | B điền link repo, chụp trang, git-log/PDF/ZIP xem trước; commit để A push | completed (67fa99b…9c46943; A push 2026-12-01) |
| P11 | `prompts/P11-FINALIZE-NO-VIDEO.md` | SV: không làm video; "AI soạn, em duyệt" critique + [CHỜ SV] (không ký/không chấm điểm/không quyết review thay) | sent 2026-12-01 (SendMessage) |
| P12 | `prompts/P12-STUDENT-CONFIRM.md` | SV xác nhận 2026-12-02 («ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»), điểm 090 (27/18/18/10/10/7), K7 ngưỡng 50 ms, không chụp ảnh cùng khung, chỉ MSSV; bản nộp thật | completed (167ebec…b338a0d; ZIP 090 18.27 MB, 0 [CHỜ SV]); A push 2026-12-02 |
