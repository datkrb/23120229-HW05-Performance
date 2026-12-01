# HW05 — Submission manifest

Lập bởi chat B (thực hiện) bước P00, 2026-11-30 (Asia/Saigon). Nguồn: đề `2026.HW05.Performance Testing_En (1).pdf` (9 trang, đọc toàn văn; "tr." = trang vật lý PDF), `___2026.Homework.Policies.md`, phân tích của chat A `docs/assignment-analysis.md` (đã đối chiếu lại). Trạng thái: `todo` / `in-progress` / `done` / `SV` (việc sinh viên tự làm) / `blocked`.

Student ID `23120229`. Công cụ: JMeter 5.6.3 (Java 24). Workflow duy nhất: login → search → product detail → add to cart → checkout → my-orders (chờ sinh viên xác nhận không trùng nhóm).

## 1. Bản đồ yêu cầu

| # | Yêu cầu | Nguồn §/trang | Sản phẩm | Loại | Trạng thái |
|---|---|---|---|---|---|
| R01 | Chọn 3 nhóm endpoint read-heavy / auth-heavy / transactional, không trùng workflow với thành viên nhóm | §5 tr.3–4 | Bảng mapping trong report | bắt buộc | **done** — workflow 6 bước phủ auth/read/transactional; SV đã báo nhóm, không trùng (`report.md` §1) |
| R02 | AI thiết kế **từng bước** (không một prompt chung) 3 test plan Load / Stress / Spike | §2 tr.1, §6 T1 tr.4 | 3 `.jmx` + snapshot bản AI đầu + AI log | bắt buộc | **done** (P02a–P03b) — từng bước, bản AI đầu ở `ai-draft/`, AI log chat B |
| R03 | Cả 3 plan cùng một workflow end-to-end, phủ đủ 3 nhóm endpoint; lý giải ngắn cách phủ | §6 T1 tr.4 | report | bắt buộc | **done** — `report.md` §1, `design/workflow.md` §1 |
| R04 | AI hỗ trợ chọn tham số thực tế (think-time, ramp-up, số thread/VU) cho từng kịch bản | §6 T1 tr.4 | report + `.jmx` | bắt buộc | **done** — calibration + lý do tham số (`design/load-parameters.md`, `stress.md`, `spike.md`; `report.md` §6) |
| R05 | Data-driven bằng CSV (credentials, product id, order payload) | §6 T1 tr.4 | `data/*.csv` | bắt buộc | **done** — 4 CSV (`data/`), `report.md` §5 |
| R06 | 3 listener/report view **khác loại**, không lặp (vd View Results Tree, Summary Report, Aggregate Report) | §6 T1 tr.4 | trong 3 `.jmx` | bắt buộc | **done** — Aggregate (Load) / Summary (Stress) / View Results Tree errors-only (Spike) |
| R07 | Tên plan `{StudentID}_{ScenarioType}_{YYYYMMDD}` (vd `23120229_Load_20261130`) | §6 T1 tr.4, §11 tr.7, §14 tr.8 | tên tệp `.jmx` | bắt buộc, TA kiểm | **done** — `plans/23120229_{Load,Stress,Spike}_20261130.jmx` |
| R08 | Human review & sửa plan AI; báo AI sai/thiếu gì (ramp-up/think-time, thread count, assertion yếu, **thiếu xử lý lockout**) và vì sao | §6 T1 tr.4–5 | report + diff | bắt buộc | **done** — SV đã duyệt checklist 3 plan (`review/*-human-review.md`); AI sai/thiếu gì: `report.md` §4 |
| R09 | Chạy cả 3 kịch bản; **mỗi run** có ảnh tool + resource usage của process backend | §6 T1 tr.5 | `evidence/runs/` | bắt buộc | **partial** — 3 run chạy đủ, số tài nguyên trong `monitor-*.csv`; ảnh cùng khung: soak 100 VU có (SV chụp); [CHỜ SV: ảnh Load/Stress/Spike `evidence/runs/<plan>/`] |
| R10 | Hardware report: ảnh dxdiag/screenfetch + bảng spec; hostname khớp HW trước | §6 T1 tr.5, §11 tr.7 | `evidence/hardware/` | bắt buộc, TA kiểm | **done** (P00) — khớp HW04; HW03 chưa thấy chuỗi hostname |
| R11 | Khi Stress/Spike gây lockout đăng nhập, reset giữa các run và ghi các bước | §6 T1 tr.5 | report + log reset | bắt buộc | **done** (P04) — Stress bật neg-login: lockout thật (N3 = 403 sau 2 lần sai) + `reset-after.txt` có bước; mọi run reset trước/sau |
| R12 | Raw `.jtl` đầy đủ (không chỉ summary) + thư mục HTML report | §6 T1 tr.5, §11 tr.7, §14 tr.8 | `results/` | bắt buộc, TA kiểm | **done** (P04) — 3 `.jtl` raw (Load 2.9 MB, Stress 29.3 MB, Spike ~11 MB) giữ nguyên byte (`.gitattributes`) + 3 `html-report/` lọc `S0`/`N` |
| R13 | Soak/endurance ~10–15 phút ở tải bền vững; ngưỡng bằng số cụ thể (max stable RPS, memory ceiling) | §6 T1 tr.5 | `.jtl` + số liệu | bắt buộc | **done (chờ SV K4/K7)** — soak 150 VU + 100 VU; endurance threshold có số (`results/soak-threshold.md`, `report.md` §8); K4 chưa được SV duyệt (đính chính P08) |
| R14 | Video YouTube unlisted ≥ 6 phút (có thể tách mỗi kịch bản 1 clip), tool + resource monitor cùng khung, **giọng Việt của SV** | §6 T1 tr.5, §11 tr.7 | link | bắt buộc, TA kiểm | **không nộp — SV quyết định 2026-12-01**. Yêu cầu chưa đáp ứng; rủi ro §17. Kịch bản lưu trữ `demo/video-script.md` |
| R15 | Bug/performance issue thật lên GitHub Issues có ảnh; perf issue khuyến khích | §6 T1 tr.5 | `bug-report.md` + issue | bắt buộc nếu có bug thật | **done** — 3 issue đã đăng (chat A, 2026-12-01): #44, #45, #46 (`docs/github-issues.md`); ảnh trang công khai `evidence/issues/issue-4{4,5,6}.png` (P05d). Body #44 đã sửa lỗi autolink #1–#3 (chat A, 02:58:45Z; sự kiện cross-reference cũ ở #1–#3 vẫn còn — `evidence/issues/timeline-1-3-after-fix.json`); thêm kiểm `#số` trước khi đăng (P05e) |
| R16 | Task 2: AI phân tích `.jtl` + đề xuất ngưỡng | §6 T2 tr.5 | snapshot output AI | bắt buộc | **done (chờ SV review)** (P06) — subagent Claude Code ngữ cảnh trắng, input cô lập (18 tệp, sha256): `analysis/ai-raw/T2-1-{prompt,output}.md` + script AI `T2-1-artifacts/`; 5 SLO có số |
| R17 | Task 2: review — mỗi chỗ AI đọc sai chỉ số phải trích **giá trị đúng từ raw `.jtl`** | §6 T2 tr.5 | bảng misinterpretation | bắt buộc | **done (chờ SV review)** (P06) — `analysis/T2-misinterpretations.md`: 35 nhóm claim, 26 đúng, 6 sai/lệch (M1–M6, có giá trị đúng + lệnh tái lập `_tools/HW05/p06_verify.py`), 3 không kiểm chứng được; SLO 3 không khớp K4; checklist `review/t2-human-review.md` |
| R18 | Task 2: AI đề xuất tối ưu (index, connection pool, SQLite WAL…) → phân loại feasible / hallucinated có lý do | §6 T2 tr.5–6 | bảng phân loại | bắt buộc | **done (chờ SV review)** (P06) — `analysis/ai-raw/T2-2-*.md` (cùng subagent); `analysis/T2-optimizations.md`: 14 mục, 1 feasible nhắm đúng vấn đề (index + phân trang my-orders), 2 hallucinated (O3b lợi ích login, O7a NODE_ENV) |
| R19 | Task 3: mô hình continuous performance testing (theo dõi commit → quyết định chạy → gắn cờ p95 regression), flow chart, trade-off chi phí / báo động giả | §6 T3 tr.6 | mục kết luận | bắt buộc | **done (chờ SV review)** (P07) — `design/continuous-perf-testing.md` (trigger polling read-only, gating runtime closure, L1–L4, p95 gate 20% + 10 ms + xác nhận, baseline cuộn + neo, gate độ dốc soak), flow chart `design/cpt-flow.png` (Mermaid trong md chưa render cục bộ), trade-off có số; demo trên commit/PR thật + `.jtl` thật `evidence/cpt-demo/`; bản AI đầu `ai-draft/cpt/`, lỗi AI `review/cpt-ai-findings.md` (H1–H7), checklist `review/t3-human-review.md` |
| R20 | Agent Skill áp dụng quy trình perf + phân tích log, tái dùng cho endpoint khác; nộp kèm video demo trên **một nhóm endpoint trọn vẹn** | §7 tr.6, §15 tr.9 (10 điểm) | skill + link video | khuyến khích nhưng chiếm 10đ rubric | **partial** — skill `skills/api-performance-testing-jmeter/` xong; **video demo không nộp — SV quyết định 2026-12-01** |
| R21 | Khai báo công cụ (JMeter, AI, resource monitor) trong AI Audit | §8 tr.6 | `ai-audit.md` | bắt buộc | **done (chờ SV ký)** — `ai-audit.md` mục Khai báo (Claude Code chat A/B/subagent, JMeter, Task Manager) |
| R22 | AI Audit Report: mỗi tương tác có tên công cụ, ngày giờ, prompt, output | §9 tr.6–7 | `ai-audit.md` (+PDF) + AI log | bắt buộc | **done (chờ SV ký)** — `ai-audit.md` bảng 20 tương tác chat B (sinh từ `prompt_log.jsonl` bằng `_tools/HW05/make_audit_table.py`); PDF ở P09 |
| R23 | AI Critique 200–300 từ (AI sai/thiên lệch/thiếu ở đâu, vì sao, nguyên tắc học được) | §10 tr.7 | `ai-critique.md` (+PDF) | bắt buộc | **done (chờ SV xác nhận)** — `ai-critique.md` 281 từ, AI soạn theo yêu cầu SV ("AI soạn, em duyệt"), có trong `report.md` §13 |
| R24 | Commit cho **mỗi bước** (mỗi plan, phân tích AI, đề xuất CPT…) + git log dạng text | §12 tr.7 | `git-log.txt` | bắt buộc | **done (tái tạo ở P09 sau khi viết lại lịch sử)** — `git-log.txt`; hash cũ → mới: `docs/commit-hash-map.md` |
| R25 | Main report Markdown + PDF (báo cáo perf + critique) | §2 tr.2, §14 tr.8 | `report.md` + PDF | bắt buộc | **done (bản xem trước)** — `report.md` + `pdf/report.pdf` (P09, `_tools/HW05/render_pdfs.py`); render lại sau khi SV điền `[CHỜ SV]` |
| R26 | Link **public** GitHub repo (test plan + data) | §14 tr.8 | link | bắt buộc | **done** — https://github.com/datkrb/23120229-HW05-Performance (public; chat A tạo qua API và push `main` + `git lfs push --all` ngày 2026-12-01 theo yêu cầu SV; commit sau P10 chờ chat A push) |
| R27 | Ảnh resource monitor + hardware spec trong ZIP | §14 tr.8 | `evidence/` | bắt buộc | **partial** — hardware xong; ảnh cùng khung còn thiếu Load/Stress/Spike (R09) |
| R28 | README.md: bảng tự đánh giá + test summary (kịch bản đã chạy, nhóm endpoint, ngưỡng endurance có số, số bug/perf issue, link video) | §14 tr.8 | `README.md` | bắt buộc | **done (chờ SV)** — `README.md`: bảng self-assessment (cột SV trống), test summary, tái lập; link video/repo `[CHỜ SV]` |
| R29 | ZIP `23120229_HW05_AI_Performance_<000–100>.zip`, nộp Moodle | §14 tr.8 | ZIP | bắt buộc | **bản xem trước** (P09) — `_tools/HW05/package_submission.py --grade 000` → `_tools/HW05/work/p09-preview/` (1 ZIP ~17.6 MB ≤ 20 MB, 968 tệp, QA sạch); bản nộp: `--grade NNN --final` sau khi SV điền xong (script từ chối nếu còn `[CHỜ SV]`) |
| R30 | Thiếu bất kỳ tài liệu bắt buộc → 0 điểm; không nộp trễ; chép (kể cả prompt) → 0 | §17 tr.9 | QA trước nộp | bắt buộc | in-progress — `user-handoff.md` liệt kê việc còn thiếu; QA cuối ở P09 |
| R31 | Oral defense ngẫu nhiên 30%, 5–7 phút | §13 tr.7 | SV nắm được quy trình | thông tin | **SV** |

Rubric §15 tr.8–9: Load 30 · Stress 20 · Spike 20 · Task 2 10 · Task 3 10 · Agent Skill 10 = 100. Không áp rubric HW02–HW04.

## 3a. Tài liệu nộp (P08, 2026-12-01)

| Tài liệu | Tệp | Trạng thái |
|---|---|---|
| Báo cáo chính | `report.md` | MD xong; PDF ở P09 |
| AI Audit + Disclosure + Privacy | `ai-audit.md` | xong, chờ SV điền/ký |
| AI Critique | `ai-critique.md` | bản nháp AI 295 từ, chờ SV viết lại |
| README (self-assessment + test summary) | `README.md` | chờ SV điền điểm, link |
| Bug report | `bug-report.md` | xong (#44–#46) |
| Git log | `git-log.txt` | xuất ở P08, tái tạo ở P09 |
| Kịch bản video | `demo/video-script.md`, `demo/skill-video-script.md` | xong; SV quay |
| Việc còn lại của SV | `user-handoff.md` | 13 mục |

## 2. Đối chiếu phân tích của chat A (sai lệch / bổ sung)

| # | Điểm trong `assignment-analysis.md` | Kết quả kiểm lại (P00) |
|---|---|---|
| D1 | Bản đồ yêu cầu thiếu dòng **main report Markdown + PDF** và dòng **link public GitHub repo** (§14 tr.8) | Bổ sung R25, R26. |
| D2 | Không nhắc §17 (thiếu tài liệu bắt buộc = 0 điểm) và §13 oral defense | Bổ sung R30, R31. |
| D3 | "Lockout code +2, khóa 180 s → khóa sau 2 lần sai" (đọc code) | **Xác nhận thực nghiệm**: sai 2 lần → lần đăng nhập đúng kế tiếp nhận 403; mở khóa sau ~180 s (xem mục 3). Đề tr.5 viết "3-fail login lockout" (theo SRS); hành vi thật là 2-fail. |
| D4 | "Checkout tin `total_amount` từ client, không xóa giỏ" | Xác nhận: `GET /api/cart` sau checkout vẫn còn item (đã có issue #15, #5 trong `datkrb/SUT_Issue`). Hệ quả perf: giỏ in-memory tăng mãi qua các vòng lặp. |
| D5 | "Chỉ có 2 user seed → cần pool user riêng qua register" | Xác nhận `POST /api/register` trả 200 + `id`, không validate mật khẩu, **cho đăng ký trùng email** (issue #41 đã có). Đăng nhập email trùng lấy bản ghi đầu tiên. |
| D6 | Không nêu | `GET /api/products/:id` id chẵn trả `price` dạng **chuỗi**, id không tồn tại trả **200 `{}`** → assertion chi tiết sản phẩm cần kiểm `id`/`name`, không chỉ status 200. |
| D7 | Không nêu | Response login trả nguyên object `user` gồm **mật khẩu plaintext** — không có issue trên `datkrb/SUT_Issue`, nhưng **đã được ghi nhận ở HW04** (`HW04/working-context.md`, A quyết định chỉ ghi chú, không đăng); ngoài trọng tâm perf. |
| D8 | "Hostname khớp HW trước" | Tìm thấy trong HW04 (Playwright `Host`); không có chuỗi hostname trong tệp văn bản HW03. |

## 3. Lockout — kết quả đo thực nghiệm (P00)

Đo 2026-11-30 16:17–16:23 với 4 user tự đăng ký (không dùng seed). SRS FR-02: +1/lần, khóa 30 s khi ≥3 lần sai.

| Kịch bản | Quan sát thật | Theo SRS |
|---|---|---|
| 1 sai → đúng | 401 → 200 | 200 |
| 2 sai → đúng | 401, 401 → **403** | 200 |
| 4 sai liên tiếp | 401, 401, **403**, 403 | 401, 401, 401, 403 |
| Thời gian khóa (poll đúng mật khẩu mỗi 5 s) | 403 đến +175.5 s, 200 tại **+180.6 s** | 30 s |
| Khóa hết hạn nhưng chưa đăng nhập đúng → sai 1 lần → đúng | **403** (khóa lại ngay) | chưa khóa |

Bug candidate mới (không trùng 43 issue ở `datkrb/SUT_Issue`): `../_tools/HW05/work/lockout-probe/bug-candidate-lockout.md`. Reset: restart backend (seed lại, mất user đăng ký → setUp đăng ký lại), hoặc chờ ≥181 s rồi đăng nhập đúng 1 lần, hoặc dùng pool email mới mỗi run. Chi tiết: `../_tools/HW05/work/lockout-probe/lockout-probe.md` (+ `.json`).

## 4. Sản phẩm hiện có

| Tệp | Bước | Ghi chú |
|---|---|---|
| `submission-manifest.md` | P00 | tệp này |
| `docs/slide-notes.md` | P00 | trang slide đã đọc |
| `evidence/hardware/spec.md`, `dxdiag.txt`, `dxdiag-system.png` | P00 | hardware report |
| `evidence/setup/p00-jmeter-smoke.md` | P00 | cài JMeter (checksum) + smoke 1 VU baseline — không phải plan nộp |
| `working-context.md` | P00, P01 | bàn giao |
| `skills/api-performance-testing-jmeter/` | P01, P03b, P04 | Agent Skill (bản nộp; nguồn `_tools/skills/`) |
| `plans/23120229_{Load,Stress,Spike}_20261130.jmx` | P02c–P03b | 3 test plan nộp |
| `review/` | P02d–P04 | AI review + checklist SV (đã điền, commit 3c5aa05) |
| `results/23120229_{Load,Stress,Spike}_20261130/` | P04 | run chính thức: `.jtl`, `html-report/`, monitor CSV, reset log, `run-info.md`, `summary.md` |
| `results/23120229_Soak_20261201/`, `design/soak.md`, `review/soak-*.md` | P05 | soak/endurance (`.jtl` 57.7 MB qua Git LFS — clone cần `git lfs pull`) |
| `results/bug-candidates.md`, `results/_aborted/` | P04 | bug candidate; run hỏng có lý do |
| `ai-log/execution/chat-b/` | P00 | AI log chat B |
