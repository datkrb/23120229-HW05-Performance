# HW05 — Working context (chat B thực hiện)

Cập nhật: 2026-11-30 ~17:20 (+07:00), sau P01. Hỗ trợ tiếp tục công việc; không thay prompt/output nguyên văn trong AI log.

## Vai trò

- Chat A (phân tích/điều phối): session `local_187df611-758f-4f38-bb84-0919dd3aac2f` (id do app cung cấp cho B); tài liệu A ở `HW05/docs/` (`assignment-analysis.md`, `prompt-plan.md`, `prompts/`) — không phải AI log.
- Chat B (thực hiện, Claude Code desktop — Opus 5.5): session ghi trong `HW05/docs/prompt-plan.md` là `local_d869d0b2-…` (theo A, B chưa tự kiểm); log tại `HW05/ai-log/execution/chat-b/`.

## Đề và phạm vi

- Đề: `HW05/2026.HW05.Performance Testing_En (1).pdf` (9 tr.). Bản đồ yêu cầu + sai lệch so với phân tích A: `HW05/submission-manifest.md`. Slide đã đọc: `HW05/docs/slide-notes.md` (S11.2 31 tr., AIF 51 tr.).
- Student ID `23120229`. Công cụ JMeter 5.6.3. Rubric §15: Load 30 · Stress 20 · Spike 20 · Task 2 10 · Task 3 10 · Skill 10.
- Workflow duy nhất cho Load/Stress/Spike (chờ SV xác nhận với nhóm): `POST /api/login` (auth) → `GET /api/products?search=` → `GET /api/products/:id` (read) → `POST /api/cart` → `POST /api/checkout` (transactional) → `GET /api/orders/my-orders`. Không dùng admin/category.
- Không: tạo repo GitHub, push, đăng issue, upload YouTube, sửa mã SUT, cài plugin JMeter (chưa được hỏi).

## Trạng thái

| Bước | Trạng thái | Ghi chú |
|---|---|---|
| P00 intake + setup | completed, A đã chấp nhận | manifest, slide-notes, git local, JMeter 5.6.3, SUT up + probe API, lockout đo thật, hardware report, smoke 1 VU |
| P01 Agent Skill | completed, A đã chấp nhận | skill `api-performance-testing-jmeter` (nguồn `_tools/skills/`, bản nộp `HW05/skills/`); 4 script + template `.jmx` kiểm chạy thật, kể cả âm tính: `_tools/HW05/work/p01-skill-check/RESULTS.md` |
| P02a Load: workflow + CSV (AI draft) | completed, A chấp nhận làm bản AI đầu (SV chưa duyệt) | bản AI đầu `ai-draft/load/P02a-workflow-data.md`; bản làm việc `design/workflow.md`; `data/users.csv` 300, `search_keywords.csv` 18, `orders.csv` 40 (sinh bởi `_tools/HW05/gen_load_data.py`); chưa có `.jmx` |
| P02b Load: tham số (AI draft) | completed, A chấp nhận làm bản AI đầu (SV chưa duyệt) | calibration thật 25→300 VU (0 lỗi SUT, p95 8→11 ms, chưa gãy); đề xuất Load 100 VU, ramp 120 s, hold 300 s, think uniform 1–3 s; Stress ~400 VU (giảm think), Spike 100→500; pool `users.csv` = 600. `ai-draft/load/P02b-parameters.md`, `design/load-parameters.md`, `evidence/calibration/` |
| P02c Load: assertion + listener + `.jmx` (AI draft) | completed, A chấp nhận | `plans/23120229_Load_20261130.jmx` (bản AI đầu `ai-draft/load/*.ai-draft.jmx`, commit 0e4dce7; sửa sau dry-run c425919: Groovy/Java 24). Listener: Load=Aggregate, Stress=Summary, Spike=VRT chỉ lỗi. Dry-run dương 0 lỗi, âm bắt lỗi: `evidence/dryrun/p02c-dryrun.md`. Chưa chạy run Load chính thức |
| P02d Load: AI review + checklist human review | completed, A chấp nhận (**chờ SV điền** `review/load-human-review.md`) | Sửa khách quan fa47735 (thứ tự assertion giữ `failureMessage`, guard giá); dry-run `evidence/dryrun/p02d-dryrun.md`; `review/load-ai-findings.md` (11 lỗi thật F1–F11), `review/load-ai-review-checklist.md` (12/12 đạt sau sửa). JBR 21.0.7 có sẵn trong IntelliJ (chưa dùng). Chưa chạy run Load chính thức |
| P03a Stress: model + lockout + plan + review (AI draft) | completed, A chấp nhận (chờ SV điền `review/stress-human-review.md`) | `plans/23120229_Stress_20261130.jmx` (= bản AI đầu 6c5c7f6): 6 bậc 50→400 VU × 60 s + hạ tải 60 s, think 200–500 ms, Summary Report, neg-login `-Jneg_login=1` (`data/neg_users.csv`). Dry-run thu nhỏ 0 lỗi, lịch bậc đúng, lockout 401→403 + reset có ghi bước, 2 âm bắt lỗi: `evidence/dryrun/p03a-dryrun.md`. Review 10/12 đạt, 2 mở. Chưa chạy run Stress chính thức |
| P03b Spike: model + lockout + plan + review (AI draft) | completed, A chấp nhận; SV đã điền 3 checklist (3c5aa05) | `plans/23120229_Spike_20261130.jmx` (= bản AI đầu 920a62d): nền 100 VU think Load → +400 VU ramp 5 s think 200–500 ms giữ 60 s → nền, quan sát 120 s; VRT chỉ lỗi; neg-login tùy chọn. Skill thêm `recovery_time.py` (+ sửa `--peak-thread-prefix` fdc7e4b). Dry-run: lịch đúng, 0 lỗi, VRT chỉ giữ 74/74 mẫu lỗi ở ca âm, dashboard lọc `S0`/`N`. Review 11/12. Chỉ mục SV: `review/README.md`. Chưa chạy run Spike chính thức |
| P04 chạy chính thức 3 kịch bản | completed, A chấp nhận | Load d192f53: ĐẠT 5/5 (hold 49.84 req/s, p95 5 ms, 0 lỗi). Stress 525c419: 0 lỗi; đỉnh 681.9 req/s @300 VU, giảm 585 @400 VU; p95 806 ms @400 VU (gãy theo S5); knee theo quy tắc S5 rơi ở bậc 2 vì p95 6→13 ms (quy tắc 2× quá nhạy — ghi nhận); max stable ~546 req/s @200 VU; phục hồi ĐẠT; lockout + reset (sau máy khởi động lại 2026-12-01 07:55). Spike 50ca81b: 0 lỗi, đỉnh ~883 req/s p95 377 ms, phục hồi trong cửa sổ 10 s đầu (ĐẠT). Bug candidate `results/bug-candidates.md`. Ảnh tool+monitor cùng khung: SV (`evidence/runs/README.md`). Run hỏng Load lần 1 ở `results/_aborted/` |
| P05 soak/endurance | completed, A chấp nhận | Plan `plans/23120229_Soak_20261201.jmx` (150 VU, ramp 60 s, 900 s, think 200–500 ms; c4a47f3). Run 08:39:31–08:54:42 (8bb1dce): 0 lỗi; KHÔNG bền vững (p95 26→267 ms, +17.2 ms/phút; 404→343 req/s); ổn định tới t=300 s ở 408 req/s; memory Private max 119.45 MB (+0.84 MB/phút); CPU backend tb 87%. Suy giảm song song dữ liệu tích lũy (đơn ~14k→56k, my-orders 3.6→17.8 KB). Run 100 VU bị bộ phân loại quyền chặn → đề xuất K5. `.jtl` 57.7 MB chưa commit (K6). Skill thêm `soak_trend.py` (35ea433) |
| P05b K6 LFS + K5 soak 100 VU | K6 done; **K5 bị chặn** | Git LFS 3.5.1, `git lfs install --local`, track `results/23120229_Soak_*/*.jtl` (319a22f); `.jtl` soak 150 VU qua LFS (1d30eb7, oid = sha256 tệp gốc `e8a40ca1…`). `.jtl` Load/Stress/Spike giữ nguyên trong lịch sử (không migrate). **TA/SV clone cần `git lfs pull`**; chưa push. Run 100 VU: lệnh bị bộ phân loại quyền chặn 2 lần → script cho SV `_tools/HW05/run_soak_100vu.ps1`, ghi `results/_blocked/P05b-soak-100vu-blocked.md` |
| P05c soak 100 VU (SV chạy) + chuẩn bị đăng issue | completed, A chấp nhận | Run 100 VU do SV khởi chạy 09:11–09:27 (script AI): 0 lỗi, 273.2 req/s, p95 15.5→25.5 ms (1.65× — không đạt K4), +1.42 ms/phút; Private max 113.05 MB. So sánh `results/soak-threshold.md`: max stable RPS 15 phút theo K4 chưa chứng minh ở cả 100/150 VU; cận ~274.6 req/s ổn định ~6 phút; memory ceiling 119.45 MB (150 VU). `.jtl` 100 VU qua LFS (f80fd6d). Issue: body + 5 PNG render từ dữ liệu, nhánh local `hw05-23120229-evidence` @ a9e52d8 (chưa push), `publish_issues.py` dry-run đạt → **chat A đăng** theo `docs/github-issues.md` |
| P05d ghi nhận issue đã đăng | completed (chờ A) | Chat A đăng #44 (BC-P04-1), #45 (BC-P04-2), #46 (BC-P04-3) lúc 2026-12-01 ~09:51; chat B không đăng. Ảnh trang công khai `evidence/issues/issue-4{4,5,6}.png`, 5/5 ảnh body hiển thị. **Lỗi AI:** body #44 dùng "#1/#2/#3" → GitHub tạo cross-reference tới issue #1–#3; đã sửa body #44 (02:58:45Z), ảnh `evidence/issues/issue-44-after-fix.png`; cross-reference cũ ở #1–#3 vẫn còn |
| P05e ghi nhận sửa #44 + kiểm trước khi đăng | completed (chờ A) | Chat A PATCH #44 lúc 02:58:45Z (bản hiện hành `docs/issue-bodies/BC-P04-1.fix-autolink.md`; `BC-P04-1.md` = bản đăng lần đầu). Timeline #1–#3: mỗi issue còn 1 cross-reference từ #44. `publish_issues.py` chặn `#số` (dry-run/publish, lệnh `check-refs`); skill §6 báo bug; finding G4 |
| P06 Task 2 AI analysis + misinterpretation | completed (chờ A, chờ SV review) | Subagent ngữ cảnh trắng (Agent tool) phân tích input cô lập `_tools/HW05/work/p06-ai-input/` (T2-1), cùng subagent đề xuất tối ưu (T2-2). Đối chiếu: `analysis/T2-misinterpretations.md` (M1 hàng đợi "không giới hạn" sai với closed model; M2–M5 lệch pha/cửa sổ; M6 cpu_pct ≠ luồng JS), `analysis/T2-optimizations.md` (O1 feasible chính; O3b, O7a hallucinated). Checklist SV `review/t2-human-review.md` |
| P07 Task 3 CPT | completed (chờ A, chờ SV review) | Bản AI đầu `ai-draft/cpt/P07-1-proposal.md` → demo `_tools/HW05/cpt_simulate.py` (gating 16 thay đổi thật: bản đầu 15 RUN, bản cuối 10 RUN; gate p95 8 cặp `.jtl` × 3 bộ ngưỡng) → `design/continuous-perf-testing.md` (sàn 10 ms, ≥200 mẫu, baseline neo, gate soak). Flow chart PNG qua Playwright (không có mermaid-cli). Lỗi AI H1–H7 `review/cpt-ai-findings.md`; checklist `review/t3-human-review.md` |
| P08 tài liệu nộp | completed (chờ A, chờ SV) | `report.md`, `ai-audit.md` (20 tương tác, VALID 5 / INCOMPLETE 15), `ai-critique.md` (bản nháp AI 295 từ), `README.md`, `bug-report.md`, `git-log.txt`, `demo/video-script.md`, `demo/skill-video-script.md`, `user-handoff.md`. Đính chính: K4 chưa được SV duyệt (K-F4); summary soak 150 cũ (LFS, 100 VU); ẩn danh tên SV khác trong `evidence/cpt-demo/` (H8). Còn `[CHỜ SV]` cho K1–K4/K7, t2, t3, critique, video, repo, self-assessment, ký |
| P09 viết lại lịch sử (H8) + PDF + ZIP xem trước | completed (chờ A, chờ SV) | Viết lại lịch sử: 3 blob thay, 88/88 commit giữ metadata, 70 giữ hash, 18 đổi (`docs/commit-hash-map.md`); 0 blob còn tên; LFS fsck OK; bundle ngoài repo. PDF 5 tệp (`pdf/`, `_tools/HW05/render_pdfs.py`), QA không tràn lề. ZIP xem trước 1 tệp ~17.6 MB (`_tools/HW05/work/p09-preview/`), QA sạch; còn 43 `[CHỜ SV]` trong 6 tài liệu nộp. Bản nộp: `python _tools/HW05/package_submission.py --grade NNN --final` |
| P10 link repo public | completed (chờ A push) | Chat A tạo repo public https://github.com/datkrb/23120229-HW05-Performance và push `main` (`c3aa4d0`) + LFS theo yêu cầu SV. Chat B điền link vào README/report/manifest/handoff/audit, chụp `evidence/repo/repo-public.png`, tái tạo git-log/PDF/ZIP xem trước; commit mới **chưa push** |
| P11 không video + critique AI soạn | completed (gián đoạn do hết hạn mức, hoàn tất đầu P12) | `167ebec`, `24810db` |
| P12 xác nhận SV + bản nộp | completed (chờ A push) | SV xác nhận 2026-12-02 «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»: K1–K7/T2/T3 chấp nhận, K7 ngưỡng tuyệt đối 50 ms, điểm 090, không chụp ảnh cùng khung; nhãn chờ 0; bản nộp `HW05-submission/23120229_HW05_AI_Performance_090.zip` |

## Hạ tầng

- Repo git local `HW05/` (branch `main`). `.gitignore` ignore `_scratch/`, `scratch/`, `work/`, `tmp/`, `/jmeter.log`; **không** ignore `.jtl`/report. Tài liệu của A (`docs/assignment-analysis.md`, `docs/prompt-plan.md`, `docs/prompts/`) và PDF đề chưa được B commit (để A quyết định).
- JMeter: xem mục "JMeter" bên dưới.
- Script phụ trợ `_tools/HW05/`: `probe_api.py` (workflow + register, che JWT), `probe_lockout.py` (đo lockout), `capture_window.ps1` (chụp **riêng một cửa sổ** bằng PrintWindow — không chụp toàn màn hình; dùng cho ảnh tool/resource monitor sau này). Text trích PDF đề/slide: `_tools/HW05/work/sources/`.

## SUT

- Khởi động: `powershell -NoProfile -ExecutionPolicy Bypass -File eshop-sut/start.ps1` (không `-Mobile`; chạy cả backend :3000, web :5173, admin :5174). Dừng: `stop.ps1`. Backend DROP + seed mỗi lần khởi động (2 user, 5 sản phẩm id 1–5).
- Git SUT được đọc bằng `git -c safe.directory=D:/KI7/testing/eshop-sut …` (repo thuộc owner khác; không đổi cấu hình global). Baseline trước/sau P00: `_tools/HW05/work/sut-baseline/`. Thay đổi có sẵn từ trước HW05: `backend/database.sqlite` (runtime), `frontend-mobile/App.js` modified; untracked `.gitignore`, `LOCAL_SETUP.md`, `start.ps1`, `stop.ps1`.
- Contract thật (probe `_tools/HW05/work/api-probe/workflow-probe.md`):
  - login body `{email,password}` → 200 `{message, token, user}` (user có `password` plaintext).
  - search → 200 mảng sản phẩm; không thấy → `[]`. Chi tiết `/api/products/:id` → 200 object; id chẵn `price` là **chuỗi**; id không tồn tại → **200 `{}`**.
  - cart body `{id,name,price,quantity}` + Bearer → 200 `{"message":"Added to cart"}`; không token → 401.
  - checkout body `{total_amount, shipping_address}` + Bearer → 200 `{message, orderId}`; giỏ **không** bị xóa sau checkout (giỏ in-memory tăng mãi).
  - my-orders + Bearer → 200 mảng đơn mới nhất trước (`created_at` lưu UTC).
  - register `{name,email,password}` → 200 `{message,id}`; không validate mật khẩu; **cho trùng email** (login trả bản ghi đầu tiên).

## Lockout (đo thật 2026-11-30, user tự đăng ký)

- Khóa sau **2** lần sai (lần thứ 3 trả 403); thời gian khóa ∈ (175.5 s; 180.6 s]; sau khi khóa hết hạn mà chưa đăng nhập đúng, **1 lần sai lại khóa ngay**. SRS: 3 lần, 30 s. Bug candidate mới (không trùng 43 issue): `_tools/HW05/work/lockout-probe/bug-candidate-lockout.md`.
- Reset: (1) restart backend → seed lại, mất user đăng ký → setUp Thread Group đăng ký lại pool; (2) chờ ≥181 s rồi đăng nhập đúng 1 lần cho từng user; (3) pool email mới mỗi run (hậu tố run-id).
- Thiết kế plan cần: mỗi VU dùng user riêng (CSV `shareMode.all`, số user ≥ số VU tối đa), không cố ý đăng nhập sai trong workflow chính; nếu có kịch bản negative-login thì dùng user riêng.

## JMeter

- `D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat` (5.6.3, SHA-512 khớp, Java 24.0.1). Không có plugin. Chi tiết: `HW05/evidence/setup/p00-jmeter-smoke.md`.
- Smoke tạm `_tools/HW05/work/smoke/p00_infra_smoke.jmx` (tham số `-Jdatadir -Jloops -Jthreads -Jthink -Jhost -Jport`); run 1 VU × 20 vòng → 122 sample, 0 lỗi; `.jtl` + dashboard ở `_tools/HW05/work/smoke/run-1vu/`.
- Baseline 1 VU p95 (ms, nearest-rank): login 7 · search 5 · detail 6 · cart 7 · checkout 10 · my-orders 5; tổng 9; ~4.6 req/s với think 200 ms.
- Dashboard JMeter nội suy percentile và tính cả setUp vào Total → lệch nhẹ so với số chuẩn.

## Skill và script (từ P01 chỉ dùng bản trong skill)

- Nguồn `_tools/skills/api-performance-testing-jmeter/` (SKILL.md, `references/` 5 tệp, `assets/workflow-template.jmx`, `scripts/`); bản nộp copy ở `HW05/skills/api-performance-testing-jmeter/` — sửa nguồn rồi copy lại, không sửa riêng bản nộp.
- `scripts/jtl_stats.py <jtl> --exclude-prefix S0 [--window N] [--md] [--json]` — số liệu chuẩn (nearest-rank).
- `scripts/p95_regression.py base.jtl cand.jtl [--threshold-pct 20 --min-abs-ms 5 --min-samples 20]` — exit 1 khi regression.
- `scripts/monitor_process.ps1 -Port 3000 -IntervalSec 1 -DurationSec N -Out x.csv` — CPU/WS/Private/handles/threads của backend.
- `scripts/capture_window.ps1` — chụp riêng một cửa sổ.
- `scripts/soak_trend.py run.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor monitor-backend.csv` — xu hướng soak.
- `scripts/recovery_time.py run.jtl --exclude-prefix S0 --exclude-prefix N --baseline A B --peak-thread-prefix "Spike peak"` — thời gian phục hồi Spike.
- `_tools/HW05/plan_builder.py {load|stress|spike} <out.jmx>` — lắp plan (workflow + assertion dùng chung; sinh lại Load phải trùng sha256 `a960d31e…`).
- `_tools/HW05/issue_evidence.py` + `render_png.mjs` — ảnh bằng chứng issue từ dữ liệu (Playwright headless); `_tools/HW05/publish_issues.py {dry-run|push-assets|verify-assets|publish}`.
- `_tools/HW05/run_official.ps1 -Plan <tên plan> -MonitorSec N [-JArgs '…'] [-RunName <thư mục>]` — run chính thức (kiểm nguồn điện, reset trước, 3 monitor, JMeter non-GUI, dashboard lọc `S0`/`N`, `run-info.md`); reset sau gọi riêng. `_tools/HW05/s6_watch.py <dir> <s>` — áp điều kiện dừng S6. `_tools/HW05/summarize_run.py {load|stress|spike} <dir>` — `summary.md`/`summary-data.json`.
- `_tools/HW05/reset_sut.ps1 -Log <file>` — reset SUT có ghi bước (UTF-8 có BOM; không pipe output `start.ps1`).
- **Lưu ý Groovy trên Java 24:** JSR223 Groovy (JMeter 5.6.3) không biên dịch được script phân giải lớp JDK như `JsonSlurper`, `catch (Exception)` → `Unsupported class file major version 68`; lỗi ở PostProcessor làm chết thread. Chỉ dùng thao tác chuỗi/`vars`/phương thức GDK.
- `_tools/HW05/jtl_stats.py`, `_tools/HW05/capture_window.ps1` (P00) đã xóa; ghi chú ở `_tools/HW05/README.md`. Còn lại ở `_tools/HW05/`: `probe_api.py`, `probe_lockout.py`.

## Hardware

- `HW05/evidence/hardware/spec.md`, `dxdiag.txt`, `dxdiag-system.png`. Hostname `LAPTOP-S2UJ5VI8` (khớp HW04; HW03 không có chuỗi hostname dạng text).
- Ryzen 5 5500U 6C/12T, 16 GB, NVMe 512 GB, Windows 11 26200. JMeter và SUT **cùng máy** → giới hạn đo.

## Việc của sinh viên (tích lũy)

- ~~Xác nhận workflow với nhóm~~ — đã xác nhận (theo A, P02a).
- ~~Điền 3 checklist~~ — SV đã điền (3c5aa05).
- ~~Chạy soak 100 VU~~ — SV đã chạy 2026-12-01 09:11–09:27.
- Chọn cách đọc ngưỡng endurance (K7: K4 tương đối vs p95 ≤ 50 ms) trong `review/soak-human-review.md`.
- Push repo: cần Git LFS ở máy push; người clone chạy `git lfs pull`.
- **Điền `review/soak-human-review.md`** (K1–K7; gồm quyết định chạy thêm soak 100 VU và cách lưu `.jtl` 57.7 MB).
- **Chụp ảnh tool + resource monitor cùng khung và report view của 3 plan** theo `evidence/runs/README.md`.
- ~~Đăng bug~~ — đã đăng #44–#46 (chat A).
- ~~Sửa body #44~~ — đã sửa (người dùng đồng ý; 2026-12-01 02:58:45Z); sự kiện cross-reference ở #1–#3 vẫn còn.
- (cũ) **Đọc `review/README.md` rồi điền 3 checklist** (Load, Stress, Spike); quyết định chung (Java, pool, think, neg-login, sample_filter) chọn một lần.
- **Điền `review/spike-human-review.md`** (P1–P8, P-O1, P-O2).
- **Điền `review/stress-human-review.md`** (S1–S8, S-O1…S-O4).
- **Điền `review/load-human-review.md`** (13 quyết định + 6 mục mở H-O1…H-O6) rồi commit — chat B áp dụng ở bước sau.
- Duyệt các đề xuất AI ở P02b (Load 100 VU/120 s/300 s, think 1–3 s, ngưỡng slide p95<800 ms + err<1%, pool 600, Stress giảm think-time).
- Duyệt các đề xuất AI ở P02a (pool 300, login mỗi vòng, ~22% từ khóa không kết quả, reset bằng restart mỗi run).
- Quyết định đăng bug lockout lên `datkrb/SUT_Issue` (chưa đăng).
- Video demo skill trên một nhóm endpoint trọn vẹn (đề §7) — giọng/quay của SV.
- Repo public + push; video ≥ 6 phút giọng thật (tool + resource monitor cùng khung); video demo skill; YouTube; điểm tự đánh giá; review & ký.
- Cắm sạc khi chạy run chính thức.

## Bước tiếp (đề xuất, chờ prompt của A)

- P02 thiết kế Load từng bước với AI (dùng baseline 1 VU + phần cứng làm căn cứ chọn VU/think-time).
- SUT đang chạy (start.ps1 lúc 16:15); DB chứa dữ liệu probe P00 — restart trước run chính thức để có trạng thái sạch.
