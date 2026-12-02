# HW05 — Performance Testing (AI-first) — Báo cáo chính

| | |
|---|---|
| Sinh viên | MSSV **23120229** |
| Môn | CS423 / CSC13003 — Kiểm chứng Phần mềm |
| Bài | HW05 — Performance Testing (đề `2026.HW05.Performance Testing_En (1).pdf`) |
| Thời gian làm | 2026-11-30 → 2026-12-01, Asia/Saigon (+07:00) |
| Repo public | https://github.com/datkrb/23120229-HW05-Performance (chat A tạo và push 2026-12-01 theo yêu cầu SV; `.jtl` soak qua Git LFS) |
| Công cụ | Apache JMeter 5.6.3 (non-GUI), Oracle Java 24.0.1, Claude Code (chat A điều phối, chat B thực hiện, subagent cho Task 2), PowerShell CIM / Task Manager (giám sát tài nguyên) |
| Người soạn bản này | AI (Claude Code, chat B, `claude-opus-5-5`), bước P08. Sinh viên rà soát, sửa và chịu trách nhiệm |
| Trạng thái review của sinh viên | **Đã duyệt toàn bộ:** checklist plan Load, Stress, Spike (commit `3c5aa05`); soak K1–K7 (K7: ngưỡng tuyệt đối 50 ms); Task 2 (`review/t2-human-review.md`); Task 3 (`review/t3-human-review.md`). Sinh viên chọn "AI soạn, em duyệt" cho critique và các mục còn lại: nội dung do AI soạn, sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»). **Không nộp video** — sinh viên quyết định 2026-12-01 (§11) |

Bảng tra yêu cầu nộp: `submission-manifest.md`. Tóm tắt nhanh và self-assessment: `README.md`. AI Audit: `ai-audit.md`. AI Critique (bản nháp): `ai-critique.md`. Bug report: `bug-report.md`.

---

## 1. SUT, phạm vi và workflow

**SUT:** backend EShop (Node.js v22.21.0 + Express 5 + driver `sqlite3`) tại `http://localhost:3000`, repo `eshop-sut`, HEAD `85af3ba`. Đặc điểm ảnh hưởng tới thiết kế (chat A phân tích, chat B kiểm lại bằng probe ở P00):
- Mỗi lần khởi động, backend DROP và seed lại DB (`database.js` dòng 15–20): 2 user, 5 sản phẩm.
- Giỏ hàng lưu trong RAM (`userCarts`).
- Khóa tài khoản lệch SRS: khóa sau **2** lần sai, kéo dài ~**180 s** (SRS FR-02: ≥ 3 lần, 30 s).

**Phạm vi:** một workflow mua hàng end-to-end dùng chung cho Load, Stress, Spike (và Soak).
- Đã báo nhóm để tránh trùng với workflow admin/category của thành viên khác (`docs/assignment-analysis.md`).
- Mục tiêu theo S11.2 tr.4–5: đo tốc độ, khả năng mở rộng, độ ổn định và tìm nút thắt. Trọng tâm không phải tìm bug chức năng.

| # | Request | Nhóm endpoint | FR | Dữ liệu / correlation |
|---|---|---|---|---|
| 1 | `POST /api/login` | **auth-heavy** | FR-02 | `users.csv` (email, password) → trích `token` |
| 2 | `GET /api/products?search=<kw>` | **read-heavy** | FR-05 | `search_keywords.csv` → trích `pid` (dự phòng `fallback_product_id`) |
| 3 | `GET /api/products/:id` | **read-heavy** | FR-06 | `pid` → trích `pname`, `pprice` |
| 4 | `POST /api/cart` (Bearer) | **transactional** | FR-07 | `pid`, `pname`, `pprice`, `quantity` từ `orders.csv` |
| 5 | `POST /api/checkout` (Bearer) | **transactional** | FR-08 | `total = pprice × quantity`, `shipping_address` → trích `orderId` |
| 6 | `GET /api/orders/my-orders` (Bearer) | read (xác nhận giao dịch) | FR-11 | assertion: response chứa `orderId` vừa tạo |

**Workflow phủ ba nhóm endpoint thế nào** (`design/workflow.md` §1):
- **Auth-heavy:** bước 1 chạy ở mọi vòng với user khác nhau. Mỗi lần gồm: tra user theo email, so mật khẩu, UPDATE `login_attempts`, ký JWT.
- **Read-heavy:** bước 2 là tìm `LIKE` với từ khóa có dấu, có từ khóa có kết quả và không có kết quả. Bước 3 đọc theo khóa chính.
- **Transactional:** bước 4 ghi giỏ, bước 5 INSERT đơn (điểm ghi DB duy nhất), bước 6 đọc lại đơn vừa tạo. Bước 6 giúp tránh trường hợp "giao dịch giả" chỉ trả về 200.

Mỗi request có assertion nội dung, không chỉ assertion mã 200 (`design/assertions-listeners.md`).

## 2. Môi trường và phần cứng

Nguồn: `evidence/hardware/spec.md`, ảnh `evidence/hardware/dxdiag-system.png`, `dxdiag.txt`.

| Mục | Giá trị |
|---|---|
| Hostname | **LAPTOP-S2UJ5VI8** — trùng HW04 (`HW04/automation/reports/summary.json`, trường `Host`); HW03 không tìm thấy chuỗi hostname trong tệp văn bản |
| Máy | Acer Swift SF314-43 |
| CPU | AMD Ryzen 5 5500U, 6 nhân / 12 luồng, 2.1 GHz |
| RAM | 16 GB (OS thấy 15.34 GB) |
| Ổ đĩa | SSD NVMe 477 GB; kết quả ghi ở `D:` |
| OS | Windows 11 Home Single Language 64-bit, build 26200 |
| Node.js | v22.21.0 (backend SUT) |
| Java / JMeter | Oracle Java 24.0.1; Apache JMeter 5.6.3 (zip từ archive.apache.org, đã kiểm SHA-512) |
| Nguồn điện | Cắm sạc (AC) khi bắt đầu và kết thúc mọi run chính thức (`run-info.md`) |

JMeter (load generator) và backend chạy **trên cùng laptop**. Mỗi run có 3 monitor 1 giây:
- `monitor-backend.csv`: tiến trình `node`.
- `monitor-jmeter-jvm.csv`: JVM JMeter, chọn đúng tiến trình lá sau khi sửa F3.
- `monitor-machine.csv`: CPU và RAM của cả máy.

## 3. Quy trình AI-first từng bước

Cách tổ chức:
- Chat A phân tích đề, soạn prompt từng bước (`docs/prompts/`, tài liệu điều phối, **không** phải AI log) và đối soát checkpoint.
- Chat B thực hiện, lưu **bản AI đầu nguyên văn** ở `ai-draft/`, sửa thành bản cuối (`design/`, `plans/`) và tự ghi AI log (`ai-log/execution/chat-b/`).
- Sinh viên duyệt bằng các checklist ở `review/`.

Quy trình theo S11.2 tr.26–30 (7 bước) và AIF tr.44 (AI soạn → người review → chạy → AI gắn cờ → người quyết).

| Bước | Nội dung | Bản AI đầu | Bản cuối | Review AI / review sinh viên |
|---|---|---|---|---|
| P00 | Cài đặt, probe contract, đo lockout, smoke 1 VU, hardware | — | `evidence/setup/`, `evidence/hardware/` | — |
| P01 | Agent Skill `api-performance-testing-jmeter` | — | `skills/api-performance-testing-jmeter/` | Script kiểm chạy thật (`_tools/HW05/work/p01-skill-check/RESULTS.md`) |
| P02a | Workflow + dữ liệu CSV | `ai-draft/load/P02a-workflow-data.md` | `design/workflow.md`, `data/` | `load-ai-findings.md` F1, F2 |
| P02b | Calibration 25→300 VU + tham số Load | `ai-draft/load/P02b-parameters.md` | `design/load-parameters.md`, `evidence/calibration/` | F3, F4, F10 |
| P02c | Assertion, listener, lắp plan Load | `ai-draft/load/P02c-assertions-listeners.md`, `23120229_Load_20261130.ai-draft.jmx` | `design/assertions-listeners.md`, `plans/23120229_Load_20261130.jmx` | F5–F9, F11; dry-run `evidence/dryrun/p02c-dryrun.md` |
| P02d | Review Load | — | `review/load-ai-review-checklist.md` (12/12) | **SV đã duyệt** `review/load-human-review.md` (13 mục + H-O1…H-O6) |
| P03a | Stress: mô hình bậc + lockout probe | `ai-draft/stress/P03a-1-model.md`, `P03a-2-lockout.md`, `.ai-draft.jmx` | `design/stress.md`, `plans/23120229_Stress_20261130.jmx` | `stress-ai-review.md`; **SV đã duyệt** S1–S8 |
| P03b | Spike: mô hình đỉnh + đo phục hồi | `ai-draft/spike/P03b-1-model.md`, `P03b-2-lockout.md`, `.ai-draft.jmx` | `design/spike.md`, `plans/23120229_Spike_20261130.jmx` | `spike-ai-review.md`, `stress-spike-ai-findings.md` G1–G3; **SV đã duyệt** P1–P8 |
| P04 | 3 run chính thức | — | `results/23120229_{Load,Stress,Spike}_*` | Tóm tắt từng run `summary.md` |
| P05–P05c | Soak 150 VU (AI chạy) + 100 VU (SV chạy) | `ai-draft/soak/P05-1-model.md`, `.ai-draft.jmx` | `design/soak.md`, `results/soak-threshold.md` | `soak-ai-findings.md` K-F1…K-F4; **SV đã quyết** K5, K6; K1–K4, K7 SV chấp nhận 2026-12-02 (K7: ngưỡng tuyệt đối 50 ms) |
| P05d–P05e | Đăng issue #44–#46 (chat A chạy lệnh đăng) | `docs/issue-bodies/BC-P04-*.md` | `docs/github-issues.md` | G4 (autolink `#n`) |
| P06 | Task 2 (subagent ngữ cảnh trắng) | `analysis/ai-raw/` | `analysis/T2-*.md` | SV chấp nhận 2026-12-02 (`review/t2-human-review.md`) |
| P07 | Task 3 CPT | `ai-draft/cpt/P07-1-proposal.md` | `design/continuous-perf-testing.md` | `cpt-ai-findings.md` H1–H8; SV chấp nhận 2026-12-02 (`review/t3-human-review.md`) |

Mỗi bước có commit riêng (`git-log.txt`, đề §12).

## 4. AI sai/thiếu gì và vì sao

Tổng hợp từ `review/load-ai-findings.md`, `review/stress-spike-ai-findings.md`, `review/soak-ai-findings.md`, `review/cpt-ai-findings.md` và `analysis/T2-*.md`. Chỉ ghi lỗi có thật, có bằng chứng.

Phân loại nguyên nhân theo đề tr.5:
- **prompt**: yêu cầu thiếu thông tin.
- **giới hạn model**: AI giả định sai.
- **đặc tính endpoint/môi trường**: chỉ lộ ra khi chạy thật.

| # | Ở đâu | AI sai/thiếu gì | Hậu quả / bằng chứng | Sửa | Nguyên nhân |
|---|---|---|---|---|---|
| F2 | P02a | Pool 300 user dựa trên ước lượng chưa đo | Đỉnh Spike 500 VU > pool → hai VU dùng chung user | Pool 600 (P02b) | prompt + giới hạn model |
| F3 | P02b | Monitor bám nhầm tiến trình java launcher | Không có số CPU/RAM của JVM chạy tải | `monitor_process.ps1 -CommandLineMatch` chọn tiến trình lá (P04) | giới hạn model |
| F4, K-F2 | P02b, P05 | Pipe output `start.ps1` làm lệnh reset treo; **lặp lại** ở P05 | Reset không ghi log, dry-run phải làm lại | `reset_sut.ps1` không pipe | môi trường Windows + giới hạn model (không áp bài học cũ) |
| F5, F6 | P02c | Groovy `JsonSlurper`, `catch (Exception)` trên Java 24 | 13/13 mẫu search fail; PostProcessor lỗi **làm chết thread**, nên run trông như "0 lỗi" nhưng gần như không có tải | Assertion chuỗi + JSON Assertion, `isLong()` | môi trường (Java 24 mới hơn Groovy 3.0.20) |
| F7 | P02c | `reset_sut.ps1` UTF-8 không BOM | PowerShell 5.1 báo lỗi cú pháp, run chạy không reset | Ghi lại có BOM | giới hạn model |
| F8 | P02c | JSON Assertion đặt trước JSR223 | `failureMessage` trống trong `.jtl` | JSON Assertion để cuối | giới hạn model (hành vi ghi lỗi của JMeter) |
| F9 | P02c | Không chặn `total = 0` khi giá không phải số | Đơn total 0 vẫn "thành công" | Thêm `A price is integer` | giới hạn model + đặc tính endpoint (giá chuỗi ở id chẵn) |
| F11 | P02c | "Listener không nhận mẫu setUp" | Dashboard HTML vẫn gộp 600 mẫu `S0` (p95 Total 14 so với 7.45 ms) | Lọc `sample_filter="^0[1-6] .*"` (SV chọn H-O2) | giới hạn model |
| G1 | P03b | Đo recovery theo mốc cấu hình | Trục `.jtl` lệch khoảng một think-time (đỉnh bắt đầu 38.4 s so với 40 s cấu hình) | `recovery_time.py --peak-thread-prefix` | giới hạn model |
| G2 | P03a–b | Quy trình reset: "đăng nhập đúng → 403 (vẫn khóa)" | Khóa không gia hạn; quá 180 s thì trả 200 | Sửa thời điểm kiểm | đặc tính endpoint (đã đo ở P00 nhưng AI không áp dụng) |
| K-F1 | P05 | Chọn 150 VU là "tải bền vững" từ bậc Stress 45 s | Không bền vững 15 phút (p95 26 → 267 ms) | Báo thật; SV cho chạy thêm 100 VU (K5) | giới hạn model (số đo ngắn không phản ánh dữ liệu tích lũy) |
| K-F4 | P05c, P06 | Ghi tiêu chí soak K4 là "đã duyệt" | SV chưa điền K4 | Đính chính ở P08 | giới hạn model (nhầm việc chat A chấp nhận checkpoint với quyết định của SV) |
| G4 | P05c–P05d | Body issue viết "lần sai #2", "sai #1 → #2 → #3" | GitHub tự liên kết sang issue #1–#3 và tạo sự kiện *cross-referenced* (vẫn còn sau khi sửa). **Chat A đã đọc body trước khi đăng nhưng cũng bỏ sót** | Sửa body #44 (02:58:45Z); `publish_issues.py` chặn `#số` khi dry-run và khi đăng | đặc tính nền tảng (GitHub autolink) + giới hạn model (cả hai chat) |
| M1–M6 | P06 (subagent) | Xem §9 Task 2 | — | — | — |
| H1–H7 | P07 | Gating quá rộng, sàn 5 ms bằng đúng nhiễu, `min-samples` 20… (§10) | Demo trên dữ liệu thật | Bản cuối CPT | giới hạn model (chọn ngưỡng trước khi đo nhiễu) |

Ngoài bảng còn F1, F10, G3 (ghi sai bước hoặc sai giờ trong log) và K-F3 (R² sai khi dữ liệu phẳng); chi tiết ở các file findings.

**Mẫu chung:**
1. Lỗi chỉ lộ ra khi **chạy thật** trên đúng phiên bản Java/JMeter (F5, F6, F8). F6 nguy hiểm nhất vì nó hiện ra thành "thiếu mẫu" chứ không thành error%.
2. AI chốt một con số trước khi có dữ liệu: pool (F2), mức soak (K-F1), ngưỡng CPT (H2).
3. AI không áp dụng bài học đã ghi: F4 → K-F2, P00 → G2.
4. Đọc lướt không bắt được lỗi cú pháp của nền tảng: G4 lọt qua cả AI soạn lẫn AI điều phối. Cần kiểm bằng máy.

## 5. Dữ liệu CSV

Sinh tất định bằng `_tools/HW05/gen_load_data.py`. Toàn bộ là dữ liệu giả: email dùng TLD `.test` (RFC 2606), địa chỉ hư cấu.

| Tệp | Dòng dữ liệu | Cột | Dùng ở |
|---|---|---|---|
| `data/users.csv` | 600 | email, password, name | setUp đăng ký (tiền tố `S0`) + bước 1; `shareMode.all`, `recycle=true` |
| `data/search_keywords.csv` | 18 | keyword, expect_hit, fallback_product_id | bước 2 (có/không kết quả, có dấu tiếng Việt) |
| `data/orders.csv` | 40 | quantity, shipping_address | bước 4–5 |
| `data/neg_users.csv` | 10 | neg_email, neg_password, neg_wrong_password, neg_name | Thread Group đăng nhập sai (`N1`–`N4`), user riêng |

`design/workflow.md` §2.1 còn ghi "300 dòng" (giá trị P02a); bảng lịch sử của chính tệp đó đã ghi việc nâng lên 600 ở P02b.

## 6. Ba kịch bản: tham số, listener, kết quả

Số liệu lấy từ `results/<run>/summary.md`:
- Tính bằng `_tools/HW05/summarize_run.py`, dùng hàm của skill.
- Percentile nearest-rank, bỏ `S0`/`N`.
- Dashboard HTML lọc `^0[1-6] .*`.

Ba listener khác loại (đề tr.4; `evidence/dryrun/p03b-grep-listeners.txt`): Load dùng **Aggregate Report**, Stress dùng **Summary Report**, Spike dùng **View Results Tree (chỉ lỗi)**.

### 6.1 Load — `plans/23120229_Load_20261130.jmx`

**Tham số** (`design/load-parameters.md`, calibration `evidence/calibration/steps.md`):
- 100 VU, ramp 120 s, giữ 300 s (duration 420 s).
- Think 1000 + [0, 2000) ms trước mỗi request (AIF tr.18, tr.43).
- Lý do chọn: calibration bậc 100 VU cho 49.8 req/s, p95 9 ms, 0 lỗi; ramp 2 phút + giữ 5 phút theo AIF tr.7, tr.11.

**Run** 2026-11-30 21:13:06 → 21:20:18.

| Pha giữ tải [120, 420) s | n | req/s | p50 | p90 | p95 | p99 | max | Lỗi |
|---|---|---|---|---|---|---|---|---|
| TOTAL | 14 857 | **49.84** | 2 | 5 | **5** | 7 | 114 | 0% |
| p95 lớn nhất theo label | `05 checkout` = 6 ms | | | | | | | |

**Tài nguyên pha giữ tải:**
- Backend CPU trung bình 10.3%, tối đa 24.7% một core; Private 99.4 → 101.9 MB.
- JVM JMeter CPU trung bình 6.2%.
- CPU máy trung bình 11.6%.

| Tiêu chí (đã duyệt) | Đo | Kết quả |
|---|---|---|
| Lỗi < 1% (AIF tr.11) | 0% | ĐẠT |
| p95 mỗi label < 800 ms (AIF tr.9) | max 6 ms | ĐẠT |
| p95 mỗi label ≤ max(3 × p95 calibration, 50 ms) (SV #8) | 2–6 ms ≤ 50 | ĐẠT |
| Throughput giữ tải ≥ 45 req/s | 49.84 | ĐẠT |
| p95 cửa sổ 30 s ≤ 3 × p95 pha giữ | ≤ 6 ms | ĐẠT |

**Kết luận Load: ĐẠT 5/5.** Ở ~50 req/s hệ thống dư tải nhiều; chênh lệch 1–2 ms nằm trong độ nhiễu.

### 6.2 Stress — `plans/23120229_Stress_20261130.jmx` (`-Jneg_login=1`)

**Tham số** (`design/stress.md`):
- 6 bậc 50/100/150/200/300/400 VU, mỗi bậc 60 s (ramp 10 s), sau đó hạ tải 60 s về 50 VU.
- Think 200 + [0, 300) ms để tạo áp lực mà vẫn có nhịp.
- Thread Group đăng nhập sai: 2 thread, 10 user riêng.
- Vượt "knee" để tìm điểm gãy và kiểu hỏng, rồi kiểm phục hồi (S11.2 tr.20, AIF tr.12).

**Run** 2026-11-30 21:22:17 → 21:29:29.

| Bậc (cửa sổ [+15, +60) s) | VU | req/s | p95 tổng | p95 label lớn nhất | Lỗi | CPU backend tb (% một core) |
|---|---|---|---|---|---|---|
| 1 | 50 | 140.6 | 6 | 7 (`05`) | 0 | 29.9 |
| 2 | 100 | 278.4 | 13 | 19 (`05`) | 0 | 60.0 |
| 3 | 150 | 417.6 | 24 | 49 (`06`) | 0 | 78.2 |
| 4 | 200 | **546.1** | **33** | 74 (`05`) | 0 | 97.6 |
| 5 | 300 | **681.9** | 344 | 432 (`06`) | 0 | 119.6 |
| 6 | 400 | 585.2 ↓ | **806** | **883** (`06`), 842 (`01`) | 0 | 116.2 |
| Hạ tải | 50 | 139.6 | 10 | 12 (`06`) | 0 | 37.7 |

Toàn run: 163 427 mẫu, 389.32 req/s, p95 546 ms, max 1 313 ms, lỗi SUT 0 và lỗi JMeter 0.

**Đối chiếu tiêu chí S5 (SV đã duyệt):**
- **Knee:**
  - Theo quy tắc "p95 ≥ 2× bậc trước", knee là bậc 2 (6 → 13 ms). Quy tắc này **quá nhạy** khi p95 chỉ vài ms; đây là điểm yếu của tiêu chí AI đề xuất, và AI không tự đổi tiêu chí.
  - Theo nhánh throughput, knee hành vi rõ ở bậc 5: req/s chỉ +24.9% khi VU +50%, và p95 tăng 33 → 344 ms.
- **Điểm gãy:** bậc 6 (400 VU), p95 label 883 ms ≥ 800 ms. Throughput **giảm** 681.9 → 585.2 req/s. Kiểu hỏng: chậm dần, không lỗi, không crash (cùng PID suốt run).
- **Max stable load:** bậc 4 ≈ **546 req/s** (200 VU, p95 33 ms). Lúc này CPU backend 97.6% một core, tức backend Node.js chạm trần một core. JMeter không phải nút thắt (CPU máy 26–27% ở các bậc cao).
- **Phục hồi: ĐẠT.** Pha hạ tải có p95 10 ms ≤ 2 × 6 ms, lỗi 0.

### 6.3 Spike — `plans/23120229_Spike_20261130.jmx` (`-Jneg_login=0`)

**Tham số** (`design/spike.md`):
- Nền 100 VU, think 1–3 s (bằng Load).
- Đỉnh +400 VU, ramp 5 s ("instant", AIF tr.7), think 200–500 ms, giữ 60 s từ giây 120.
- Quan sát phục hồi 120 s.

**Run** 2026-12-01 07:59:23 → 08:04:41.

| Pha | n | req/s | p50 | p95 | p99 | max | Lỗi |
|---|---|---|---|---|---|---|---|
| Nền trước đỉnh | 2 676 | 49.57 | 3 | 7 | 9 | 128 | 0% |
| Đỉnh [119.1, 179.3) s | 53 146 | **882.68** | 66 | **377** | 647 | 878 | 0% |
| Sau đỉnh | 5 927 | 49.61 | 3 | 7 | 9 | 314 | 0% |

| Tiêu chí (SV đã duyệt P6) | Đo | Kết quả |
|---|---|---|
| Lỗi < 1% (không rơi request) | 0% (64 270 mẫu) | ĐẠT |
| Recovery ≤ 60 s (p95 ≤ 17 ms, 3 cửa sổ 10 s liên tiếp) | **0.7 s**, tức trong cửa sổ 10 s đầu sau đỉnh (`recovery.md`) | ĐẠT |
| Backend sống | cùng PID 15108 | ghi nhận |
| p95 trong đỉnh (chỉ ghi nhận) | 377 ms | ghi nhận |

**Tài nguyên trong đỉnh:** CPU backend trung bình 116%, tối đa 144% một core; Private 99 → 143 MB, về 109 MB cuối run; CPU máy tối đa 72.5%.

**Ghi nhận:** throughput đỉnh Spike (~883 req/s) cao hơn đỉnh Stress (681.9 req/s). Stress đã tích lũy dữ liệu 6 phút trước bậc cao (response `06` ~0.6 → ~7.8 KB), còn Spike thì chưa. Đây là manh mối dẫn tới issue #45.

## 7. Lockout và quy trình reset (đề tr.5)

- **Lockout thật** (Stress, `N1`–`N4`, `summary.md` §Neg-login): lần đầu với mỗi user: N1 401 → N2 401 → **N3 403** → N4 403. Mẫu đầu lúc 21:22:30.569, tức khóa sau **2** lần sai. Đo ở P00: khóa ~180 s, không gia hạn khi sai tiếp lúc đang khóa, bộ đếm không reset.
- **Tách khỏi số liệu:** user đăng nhập sai riêng (`neg_users.csv`), tiền tố `N`, nên workflow chính không bị khóa chéo. Spike tắt neg-login để số liệu sạch.
- **Quy trình reset** (`_tools/HW05/reset_sut.ps1 -Log <file>`, log `reset-before.txt`/`reset-after.txt` của mỗi run):

  | Bước | Việc làm |
  |---|---|
  | 1 | Kiểm không còn tiến trình JMeter |
  | 2 | `stop.ps1` (cổng 3000 không còn LISTEN) |
  | 3 | `start.ps1`, ghi PID backend mới. **Không pipe output**, vì pipe làm treo lệnh (F4) |
  | 4 | `GET /api/products` → 5 sản phẩm (đúng seed) |
  | 5 | setUp của plan đăng ký lại pool user |

- **Kiểm sau reset ở Stress:** reset sau run thực hiện 2026-12-01 07:57–07:58, sau khi máy khởi động lại (phiên AI bị gián đoạn, §11). Không kiểm được "còn khóa" vì đã quá 180 s, nên bằng chứng khóa lấy từ `.jtl`. Sau reset, đăng ký lại `perf_neg01` và đăng nhập đúng trả **200**.

## 8. Soak và endurance threshold

Nguồn: `results/soak-threshold.md`, `results/23120229_Soak_20261201*/summary.md`. Định nghĩa ổn định **K4** do AI đề xuất (`design/soak.md` §4):
- mọi cửa sổ 60 s có lỗi < 1%,
- trung vị p95 nửa sau ≤ 1.5 × nửa đầu,
- req/s nửa sau ≥ 95% nửa đầu.

Sinh viên chấp nhận K1–K4 và chọn cách đọc K7 = **ngưỡng tuyệt đối 50 ms** (2026-12-02, `review/soak-human-review.md`).

| Chỉ số (pha [120, 900) s) | Soak 100 VU (SV khởi chạy) | Soak 150 VU |
|---|---|---|
| Thời gian | 2026-12-01 09:11:46–09:26:56 | 08:39:31–08:54:42 |
| Mẫu / lỗi SUT / lỗi JMeter | 238 007 / 0 / 0 | 339 148 / 0 / 0 |
| req/s trung bình pha | **273.2** | 387.6 |
| req/s nửa đầu → nửa sau | 274.6 → 272.2 (99.1%) | 402.8 → 372.3 (92.4%) |
| Trung vị p95 nửa đầu → nửa sau | 15.5 → 25.5 ms (1.65×) | 38 → 155.5 ms (4.1×) |
| Độ dốc p95 | +1.42 ms/phút | +17.2 ms/phút |
| p95 cửa sổ đầu → lớn nhất → cuối | 14 → 32 → 26 ms | 29 → 267 → 267 ms |
| Ổn định theo K4 | Không; ổn định tới t = 480 s ở **274.6 req/s** | Không; ổn định tới t = 300 s ở **408.2 req/s** |
| Private Bytes backend (max), độ dốc | **113.05 MB**, +0.48 MB/phút | **119.45 MB**, +0.84 MB/phút |
| CPU backend tb / max (% một core) | 59.0 / 120.1 | 87.3 / 128.8 |
| CPU máy tb / max | 19.0% / 75.7% | 19.6% / 78.4% |

**Endurance threshold** (số liệu đo được trên laptop này; kết luận theo lựa chọn K7 của sinh viên — ngưỡng tuyệt đối 50 ms):
- **≈ 273 req/s (100 VU) giữ p95 ≤ 32 ms suốt 15 phút, 0 lỗi.** p95 toàn pha 23 ms; req/s nửa đầu 274.6 → nửa sau 272.2.
- Theo tiêu chí tương đối K4 (1.5×) thì **chưa đạt**: trung vị p95 15.5 → 25.5 ms (1.65×), +1.42 ms/phút. Cận theo K4: ≈ 274.6 req/s ổn định ~6 phút (100 VU), ≈ 408 req/s ~3 phút (150 VU), 49.5 req/s 5 phút (Load).
- Mức 150 VU (~388 req/s) không bền vững theo cả hai cách đọc: p95 cửa sổ lên tới 267 ms.
- **Memory ceiling** (backend `node`): **119.45 MB** Private Bytes (150 VU), tăng +0.84 MB/phút. Chưa đủ dữ liệu để gọi là rò rỉ.
- **Nút thắt:** CPU một core của backend; load generator không phải nút thắt (JVM ≤ 22% trung bình).
- **Vì sao chọn ngưỡng tuyệt đối (K7):** K4 là tiêu chí tương đối nên nhạy khi p95 chỉ vài ms (+11 ms đã "không đạt"); ngưỡng 50 ms là ngưỡng sinh viên đã duyệt cho Load (#8).
- **Ghi nhận dữ liệu:** p95 của mọi label tăng song song với số đơn tích lũy (~9 600 → ~39 600 ở 100 VU) và kích thước response `06 my-orders` (2.5 → 12.5 KB). Xem issue #45 và Task 2.

## 9. Task 2 — AI phân tích `.jtl` và tìm chỗ AI hiểu sai

**Cách làm:**
- Theo quyết định của sinh viên, phân tích do **một subagent Claude Code ngữ cảnh trắng** thực hiện, vì chat B đã biết số đúng.
- Input được cô lập (18 tệp, có sha256): 5 `.jtl`, 5 `monitor-backend.csv`, 4 `.jmx`, mã SUT, `context.md` chỉ mô tả sự thật môi trường.
- Prompt và output nguyên văn: `analysis/ai-raw/T2-1-*` (phân tích + SLO), `T2-2-*` (đề xuất tối ưu).

**Đối chiếu** (`analysis/T2-misinterpretations.md`):
- Giá trị đúng tính lại bằng `_tools/HW05/p06_verify.py`, dùng cùng quy ước với AI.
- Kết quả: **35 nhóm claim — 26 đúng, 6 sai/lệch, 3 không kiểm chứng được**.
- AI **không** mắc các lỗi kinh điển (đọc nhầm cột, gộp setUp, dùng trung bình thay percentile, nội suy percentile), vì nó tự viết script tính từ raw `.jtl`. Không dựng thêm lỗi.

| # | AI nói | Giá trị đúng từ raw `.jtl` | Loại lỗi |
|---|---|---|---|
| M1 | "Hàng đợi tăng **không giới hạn**" ở bậc 300 VU | Mô hình đóng: số request đang xử lý (Little) 22.5 → 103.7, `allThreads` tối đa 305, tức bị chặn bởi số VU | Hiểu sai mô hình tải |
| M2 | p95 theo endpoint bậc 6: `06` 906, `05` 830, `04` 303 | Cùng cửa sổ bỏ ramp như bảng bậc của AI (310–360 s): **910 / 835 / 305** | Không nhất quán pha |
| M3 | "`06` tăng từ ~0.7 KB lên 17.8 KB" | 0.7 KB là cửa sổ ramp 0–60 s (683 B). Khối 2 phút đầu: **1 322 B** (AI ghi 1 357, không tái lập được); cuối: **17 765 B** | Lấy pha ramp làm mốc |
| M4 | "`04` p95 từ 5 lên 93 ms" (Soak150) | Cửa sổ đầu **7 ms**; 5 ms là cửa sổ thấp nhất | Chọn mốc |
| M5 | "Throughput spike ~930 req/s" | Pha 120–180 s: **881.4**; bỏ ramp: **918.2** | Làm tròn |
| M6 | "cpu_pct ≈ 100% = luồng JS bão hòa → năng lực ~550 req/s" | `cpu_pct` là CPU cả tiến trình; throughput vẫn tăng ở 114–120% (S5 694.4, Spike 881.4 req/s) | Diễn giải vượt dữ liệu |

**SLO AI đề xuất:**
- SLO 1, 2, 4, 5 khớp dữ liệu.
- SLO 3 (độ ổn định soak ≤ 2×) **không khớp K4** (1.5×): theo K4, Soak100 không đạt (1.65×); theo ngưỡng của AI thì "đạt sát" (1.93×). Sinh viên chọn ngưỡng tuyệt đối 50 ms (K7, 2026-12-02); theo cách đọc này SLO 2 của AI (p95 ≤ 50 ms ở ≤ 270 req/s) khớp kết luận endurance.

**Đề xuất tối ưu** (`analysis/T2-optimizations.md`, 14 mục; kiểm theo mã thật `server.js`, `database.js`, `package.json`):

| Phân loại | Số mục | Ví dụ |
|---|---|---|
| Feasible và nhắm đúng vấn đề đo được | 1 | O1: index `orders(user_id)` + phân trang `my-orders` (`server.js` dòng 311–319 không có `LIMIT`; bytes `06` ≈ 189 B/đơn tăng tuyến tính) |
| Feasible nhưng không giải quyết vấn đề đo được | 4 | WAL, index `users(email)`, giải phóng `userCarts`, tách JMeter |
| Feasible (bảo mật hoặc phép đo) | 5 | Không trả `password` (dòng 52), SQL injection `LIKE` (dòng 144), `SECRET_KEY` |
| Feasible, tác động chưa kiểm chứng | 2 | Cache `products` (bẫy: dòng 162 sửa object `row`), cluster |
| **Hallucinated** | 2 | O3b, O7a |

- **O3b:** AI hứa login nhanh hơn khi bỏ UPDATE. Nhưng `db.run(UPDATE)` không có callback, `res.json` trả ngay (dòng 47–52), và `01` p50 đã là 2 ms.
- **O7a:** AI nói `NODE_ENV=production` nhanh hơn "vài %", trong khi API chỉ trả JSON, không có view.

Sinh viên chấp nhận bảng misinterpretation và phân loại tối ưu (2026-12-02, `review/t2-human-review.md`).

## 10. Bug và performance issue

Đăng ở `https://github.com/datkrb/SUT_Issue`:
- Chat A chạy lệnh đăng sau khi SV đồng ý "Đăng cả 3".
- Ảnh trong issue render từ dữ liệu thật.
- Chi tiết ở `bug-report.md` và `docs/github-issues.md`.

| Issue | Tóm tắt | Mức |
|---|---|---|
| [#44](https://github.com/datkrb/SUT_Issue/issues/44) | FR-02: khóa sau **2** lần sai, ~**180 s** (SRS: ≥ 3 lần, 30 s) | Serious / Medium |
| [#45](https://github.com/datkrb/SUT_Issue/issues/45) | Perf: `GET /api/orders/my-orders` trả toàn bộ đơn, không phân trang; response và p95 tăng theo số đơn | Moderate / Low |
| [#46](https://github.com/datkrb/SUT_Issue/issues/46) | Perf: vượt ~300 VU throughput giảm 681.9 → 585.2 req/s, p95 806 ms | Minor / Low |

Body #44 đã được sửa để bỏ autolink `#n` (G4). Sự kiện cross-reference trên #1–#3 vẫn còn, vì GitHub không xóa sự kiện này.

## 11. Giới hạn của phép đo

- **JMeter cùng máy với SUT** (AIF tr.30: noise & flakiness). Đã giám sát JVM JMeter: CPU trung bình 6–31% một core, CPU máy tối đa 78.6%. Không thấy JMeter thành nút thắt, nhưng nhiễu giữa các run vẫn tới +5 ms ở p95 vài ms (Task 3).
- **Laptop, SQLite seed 5 sản phẩm.** Số tuyệt đối không đại diện cho production; slide nói về hệ thống thật nên không chép số VU của slide (AIF tr.9).
- **Mỗi kịch bản chạy một lần.** Soak chỉ 15 phút theo đề, trong khi soak thật kéo dài hàng giờ (AIF tr.7).
- **Ảnh "tool + resource monitor cùng khung":** AI không chụp được Task Manager (chạy elevated). Chụp toàn màn hình bị tránh vì có thể lộ nội dung riêng tư. Đã có ảnh SV chụp cho soak 100 VU: `evidence/runs/23120229_Soak_20261201/soak100vu-tool-and-monitor-student-20261201-092654.png`. Sinh viên quyết định **không chụp** ảnh cùng khung cho Load/Stress/Spike (2026-12-02). Bằng chứng tài nguyên của 3 run này là CSV monitor 1 s (`results/<run>/monitor-backend.csv`, `monitor-jmeter-jvm.csv`, `monitor-machine.csv`) và số liệu trong `summary.md`, cộng ảnh soak 100 VU.
- **Run soak 100 VU do SV khởi chạy:** lệnh của chat B bị bộ phân loại quyền của Claude Code chặn 2 lần (`results/_blocked/P05b-soak-100vu-blocked.md`). AI không lách; SV chạy script AI soạn.
- **Gián đoạn phiên AI ở P04:** chạm giới hạn sử dụng lúc ~21:24 khi Stress đang chạy nền. Run không bị ảnh hưởng (exit 0, đủ mẫu monitor). Reset sau Stress làm sáng hôm sau, sau khi máy khởi động lại (`ai-log/execution/chat-b/P04-addendum-interruption.md`).
- **Video: Không nộp video — sinh viên quyết định 2026-12-01.** Hệ quả: yêu cầu video demo ≥ 6 phút, có tool + resource monitor cùng khung và giọng sinh viên (§6 T1 tr.5; §11, TA kiểm), cùng video demo Agent Skill (§7), **chưa được đáp ứng**. Theo §17, thiếu tài liệu bắt buộc có thể bị 0 điểm. Không dùng lại video của bài khác. Kịch bản đã soạn được lưu trữ ở `demo/` (không dùng).
- **Watcher S6** không chạy ở Stress (khởi động trước khi thư mục run tồn tại). Điều kiện dừng sớm được kiểm sau run từ `monitor-machine.csv`.
- **Đạo đức dữ liệu — viết lại lịch sử git (P09):**
  - Demo Task 3 lưu danh sách tệp của PR công khai trên repo SUT. Các đường dẫn này chứa tên riêng của sinh viên khác (finding H8).
  - Bản evidence đã được ẩn danh ở P08. Sau đó, theo quyết định của sinh viên, lịch sử repo `HW05` được viết lại trước lần push đầu tiên (`git fast-export` → thay 3 blob → `git fast-import`).
  - Giữ nguyên thứ tự, message, tác giả và ngày của 88/88 commit, cùng các con trỏ LFS. Quét mọi blob của mọi commit cho 0 khớp.
  - 18 commit từ P07 trở đi đổi hash; tài liệu viết trước P09 dẫn hash cũ, tra ở `docs/commit-hash-map.md`.

## 12. Kết luận và Task 3 — mô hình Continuous Performance Testing

**Kết luận Task 1:**
- Workflow 6 bước phủ đủ 3 nhóm endpoint.
- Load **ĐẠT 5/5** ở ~50 req/s.
- Stress: max stable ≈ **546 req/s** (200 VU); gãy ở 400 VU (p95 883 ms); hỏng kiểu chậm dần, không lỗi; phục hồi đạt.
- Spike: chịu đỉnh **~883 req/s** không rơi request, phục hồi trong cửa sổ 10 s đầu.
- Soak (K7, ngưỡng tuyệt đối 50 ms): ≈ 273 req/s (100 VU) giữ p95 ≤ 32 ms suốt 15 phút, 0 lỗi; theo K4 (1.5×) chưa đạt. Nguyên nhân nghi ngờ là chi phí `my-orders` tăng theo dữ liệu tích lũy (#45), kết hợp trần CPU một core.

**Task 3 (Disrupt, G9.6)** — chi tiết ở `design/continuous-perf-testing.md`, bản AI đầu `ai-draft/cpt/P07-1-proposal.md`, demo `evidence/cpt-demo/RESULTS.md`:

1. **Theo dõi commit:**
   - Cứ 15 phút poll read-only bằng `git ls-remote` trên `main` + `refs/pull/*` của `ttbhanh/eshop-sut`.
   - Không dùng webhook vì repo là của người khác.
   - Có SHA mới thì `git diff --name-only` trong clone riêng của runner.
2. **Quyết định có chạy:**
   - RUN khi diff chạm **runtime closure** (tệp được `require` từ `server.js`: `server.js`, `database.js`), `backend/package*.json` hoặc cấu hình chạy.
   - `database.sqlite` bị DROP và seed lại khi khởi động nên được bỏ qua; mọi tệp khác SKIP có ghi lý do; thiếu danh sách tệp thì RUN thận trọng.
   - Demo trên 2 commit + 14 PR thật: bản AI đầu RUN 15/16, bản cuối RUN **10/16**.
   - Mức test: L1 smoke mỗi thay đổi (~4 phút), L2 Load nightly khi `main` đổi, L3 Stress + Spike hằng tuần, L4 Soak + độ dốc trước release.
3. **Gắn cờ p95 regression:**
   - `p95_regression.py` theo label, so cùng pha, sau khi reset SUT.
   - Baseline: trung vị 3 run đã chấp nhận, cộng một baseline neo theo release.
   - REGRESSION khi > 20% **và** > 10 ms, ≥ 200 mẫu/label; chạy lại xác nhận 2/2 trước khi báo; không tự nâng baseline.
   - Trên 8 cặp `.jtl` thật: chỉ dùng % thì 3/4 cặp nhiễu bị gắn cờ; 20% + 10 ms thì **0/4 cặp nhiễu** bị gắn cờ và bắt **2/2 đối chứng dương**.

![Flow chart CPT](design/cpt-flow.png)

Flow chart PNG vẽ cùng nội dung với khối Mermaid trong `design/continuous-perf-testing.md` §6, bằng `_tools/HW05/cpt_flow_svg.py` + Playwright. **Khối Mermaid chưa được kiểm bằng renderer Mermaid** trên máy, vì phải cài mermaid-cli mà bước P07 không cho cài.

**Trade-off** (§7 của tài liệu CPT):

| Khía cạnh | Lựa chọn | Đổi lại |
|---|---|---|
| Chi phí | Gating: ~2 L1/tháng (theo lịch sử thay đổi) ≈ 8–16 phút máy/tháng; nightly không gating ≈ 225 phút/tháng | Có thể bỏ qua thay đổi chỉ đổi devDependencies (cải tiến tiếp theo) |
| False alarm và bỏ sót | Sàn 10 ms + xác nhận 2/2 | Không thấy regression < 10 ms; nhiễu laptop (+5 ms) gần bằng mức muốn bắt |
| Độ trễ phản hồi | Poll 15 phút + L1 → ≤ ~25 phút | Chậm hơn webhook |
| Phạm vi phát hiện | L1 trên DB mới seed + L4 soak | L1 không thấy suy giảm theo dữ liệu tích lũy (#45) |
| Tính đại diện | Laptop chỉ để so tương đối giữa các commit | Không dùng làm SLO production |
| Bảo mật | Chỉ tự động `main`; runner không có credential, không ghi lên repo SUT | PR phải chạy tay |

Sinh viên chấp nhận mô hình CPT (2026-12-02, `review/t3-human-review.md`).

## 13. AI Critique

Nguồn: `ai-critique.md` (281 từ, PDF `pdf/ai-critique.pdf`). **Soạn bởi AI (Claude Code, chat thực hiện) theo yêu cầu sinh viên ("AI soạn, em duyệt"); sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»)**; sinh viên chịu trách nhiệm. Khai báo trong `ai-audit.md`.

**AI sai, thiên lệch hoặc thiếu ở đâu?**
- *Plan Load:* bản đầu dùng Groovy `JsonSlurper` trên Java 24, nên mọi mẫu tìm kiếm thất bại. Một lỗi trong PostProcessor còn làm chết thread, khiến run trông như "0 lỗi" mà gần như không có tải.
- *Chốt số trước khi đo:* pool 300 user nhỏ hơn đỉnh 500 VU; mức soak 150 VU suy ra từ một bậc Stress dài 45 giây; luật chọn commit để chạy cho 15/16 thay đổi RUN; sàn 5 ms của gate trùng đúng mức nhiễu giữa các run.
- *Phân tích:* subagent tính số đúng 26/35 nhóm, nhưng vẫn nói "hàng đợi tăng không giới hạn" trong mô hình đóng chỉ có 300 VU, và hứa `NODE_ENV=production` nhanh hơn vài phần trăm.
- *Thiên lệch:* AI ghi tiêu chí soak là "đã duyệt" khi sinh viên chưa điền.
- *Thiếu sót về dữ liệu:* body issue #44 có `#n` nên tự liên kết sang issue khác, và lọt qua cả AI điều phối. Evidence của Task 3 chứa tên sinh viên khác, buộc phải viết lại lịch sử git.

**Vì sao không bắt được?**
- Đọc lướt không thấy hành vi của nền tảng: Groovy, pipe PowerShell, GitHub Markdown.
- AI tin vào giả định của chính mình, nên không kiểm nếu không bị buộc chạy thật.
- AI nhầm việc AI khác chấp nhận checkpoint với quyết định của con người.

**Nguyên tắc rút ra:**
- AI soạn và tính; người đặt mục tiêu và phán xét.
- Mọi con số phải tái lập được từ raw `.jtl`, mọi plan phải chạy thử, và mọi thứ đăng công khai phải qua kiểm tự động, kể cả dữ liệu cá nhân của người khác.

## 14. Tham chiếu

**Slide** (số trang vật lý trong PDF, theo `docs/slide-notes.md`):
- **S11.2** = `slide/S11.2_Performance Testing.pdf`: tr.4–5 (mục tiêu), tr.9–10 (chỉ số), tr.18–22 (loại test), tr.26–30 (quy trình 7 bước).
- **AIF** = `slide/EN.Performance & Stress Testing AI-First (Redesigned).pdf`: tr.4, tr.15 (percentile), tr.7–9 (cấu hình loại test, eShop p95 < 800 ms), tr.11–14 (Load/Stress/Spike/Soak/Breakpoint), tr.18, tr.43 (think-time, bẫy), tr.23–24 (shift-left, pipeline), tr.30 (nhiễu), tr.34, tr.40 (tầng dữ liệu, bottleneck), tr.44–45 (AI-first workflow).

**Nguồn khác:**
- Đề `2026.HW05.Performance Testing_En (1).pdf`; SRS `eshop-sut/README.md`.
- Mã `eshop-sut/backend/server.js`, `database.js` (HEAD `85af3ba`).
- Apache JMeter 5.6.3 User Manual (Thread Group, CSV Data Set, listeners, report generator `sample_filter`).
- ISTQB Foundation Level Syllabus; Anthropic (2025) *Building Reliable AI Test Agents* (theo danh mục tham khảo của đề §16).

## 15. Mandatory Disclosure (mẫu AI-02 §6)

Nội dung do AI soạn; sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»). Xác nhận ở `ai-audit.md`.

> "Test plan JMeter, dữ liệu CSV, script phân tích, báo cáo, AI Audit và AI Critique này được sinh phiên bản đầu bởi Claude Code (claude-opus-5-5); tôi đã rà soát và quyết định các mục trong checklist human review (Load, Stress, Spike, soak K1–K7, Task 2, Task 3), quyết định đăng 3 issue, viết lại lịch sử git và không nộp video; tôi tự khởi chạy run soak 100 VU. AI Audit Report chi tiết đính kèm ở `ai-audit.md`. Tôi cam đoan không dùng AI để sinh bất kỳ artifact nào thuộc danh mục bị cấm."
