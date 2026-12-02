# HW05 — Performance Testing (AI-first) — 23120229

Báo cáo chính: `report.md` (PDF: `pdf/`). AI Audit: `ai-audit.md`. AI Critique: `ai-critique.md` — **AI soạn theo yêu cầu sinh viên ("AI soạn, em duyệt"), chờ SV xác nhận**. Việc còn chờ sinh viên: `docs/pending-student.md`. Bug report: `bug-report.md`. Git log: `git-log.txt`. Danh mục yêu cầu nộp: `submission-manifest.md`.

## Self-assessment (đề §15)

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1 — Load testing | 30 | |
| 2 | Task 1 — Stress testing | 20 | |
| 3 | Task 1 — Spike testing | 20 | |
| 4 | Task 2 — AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | |
| 6 | Agent Skills | 10 | |
| | **Total** | **100** | |

[CHỜ SV: điền cột Self-Assessed Grade; tổng điểm dùng cho tên ZIP `23120229_HW05_AI_Performance_<grade>.zip`]

### Gợi ý điểm của AI (chỉ để tham khảo — **không** phải điểm tự đánh giá; cột Self-Assessed ở trên vẫn để trống)

| Tiêu chí | Tối đa | Gợi ý AI | Lý do |
|---|---|---|---|
| Load | 30 | 24 | Plan, tham số, CSV, assertion, listener, run, `.jtl`, dashboard, review của SV đầy đủ, ĐẠT 5/5. Trừ: không có video (§6 T1, §11); chưa có ảnh tool + monitor cùng khung cho Load |
| Stress | 20 | 16 | Đủ bậc, điểm gãy, kiểu hỏng, phục hồi, lockout + reset, issue #46. Trừ: không video, chưa có ảnh cùng khung |
| Spike | 20 | 16 | Đỉnh 883 req/s, recovery có số, 0 lỗi. Trừ: không video, chưa có ảnh cùng khung |
| Task 2 | 10 | 9 | Subagent ngữ cảnh trắng, 35 nhóm claim có giá trị đúng từ `.jtl`, phân loại 14 đề xuất. Trừ: SV chưa duyệt checklist T2 |
| Task 3 | 10 | 9 | Mô hình có demo trên dữ liệu thật, flow chart, trade-off có số. Trừ: khối Mermaid chưa kiểm bằng renderer; SV chưa duyệt T3 |
| Agent Skill | 10 | 5 | Skill có script đã kiểm, tái dùng qua P02–P07. Trừ nặng: thiếu video demo end-to-end trên một nhóm endpoint (§7) |
| **Tổng** | **100** | **79** | Rủi ro lớn hơn: §17 "missing any required document results in 0 points" — video là tài liệu bắt buộc theo §14 |


## Test summary

**SUT:** EShop backend (Express + SQLite), `eshop-sut` HEAD `85af3ba`, `http://localhost:3000`, chạy cùng laptop với JMeter (hostname **LAPTOP-S2UJ5VI8**, Ryzen 5 5500U 6C/12T, 16 GB).

**Nhóm endpoint đã phủ:** cả 3 nhóm, trong cùng một workflow 6 bước, data-driven bằng 4 tệp CSV.
- **Auth-heavy:** `POST /api/login`.
- **Read-heavy:** `GET /api/products?search`, `GET /api/products/:id`.
- **Transactional:** `POST /api/cart`, `POST /api/checkout`, xác nhận bằng `GET /api/orders/my-orders`.

**Các kịch bản đã chạy** (lỗi đều 0%):

| Kịch bản | Plan | Listener | Tải | Kết quả chính |
|---|---|---|---|---|
| Load | `plans/23120229_Load_20261130.jmx` | Aggregate Report | 100 VU, think 1–3 s, giữ 5 phút | **ĐẠT 5/5**: 49.84 req/s, p95 5 ms |
| Stress | `plans/23120229_Stress_20261130.jmx` | Summary Report | 50 → 400 VU, 6 bậc, think 0.2–0.5 s, có lockout probe | Max stable ≈ **546 req/s** (200 VU); gãy ở 400 VU (p95 label 883 ms, req/s 681.9 → 585.2); phục hồi ĐẠT |
| Spike | `plans/23120229_Spike_20261130.jmx` | View Results Tree (chỉ lỗi) | nền 100 VU + 400 VU trong 5 s, giữ 60 s | Đỉnh **~883 req/s**, p95 377 ms; recovery **0.7 s** (cửa sổ 10 s đầu) |
| Soak 150 VU | `plans/23120229_Soak_20261201.jmx` | — (`.jtl` + dashboard) | 15 phút | Không bền vững: p95 26 → 267 ms, +17.2 ms/phút |
| Soak 100 VU | cùng plan, `-Jvu=100` (sinh viên khởi chạy) | — | 15 phút | 273.2 req/s; p95 15.5 → 25.5 ms (1.65×), +1.42 ms/phút |

Raw `.jtl` và dashboard HTML ở `results/<plan>/`. Bằng chứng tài nguyên ở `results/<plan>/monitor-*.csv`. Hardware ở `evidence/hardware/`.

**Endurance threshold** (`results/soak-threshold.md`):
- Max stable RPS 15 phút theo tiêu chí K4 **chưa chứng minh được**. Cận đã đo:
  - **≈ 274.6 req/s ổn định ~6 phút** (100 VU);
  - **≈ 408 req/s ổn định ~3 phút** (150 VU);
  - **49.5 req/s ổn định 5 phút** (Load).
- Theo ngưỡng tuyệt đối 50 ms, mức 100 VU giữ p95 ≤ 32 ms suốt 15 phút ở 273 req/s.
- **Memory ceiling:** backend `node` **119.45 MB** Private Bytes (+0.84 MB/phút).
- Cách đọc cuối cùng (K4 tương đối hay ngưỡng tuyệt đối) do sinh viên chọn ở `review/soak-human-review.md` K7; hai cách đọc trình bày trung tính ở `report.md` §8

**Bug / performance issue:** **3**, đều đăng ở `datkrb/SUT_Issue` (`bug-report.md`):
- [#44](https://github.com/datkrb/SUT_Issue/issues/44): lockout FR-02 (khóa sau 2 lần sai, 180 s).
- [#45](https://github.com/datkrb/SUT_Issue/issues/45): perf, `my-orders` không phân trang.
- [#46](https://github.com/datkrb/SUT_Issue/issues/46): perf, throughput giảm khi vượt ~300 VU.

**Task 2:** subagent ngữ cảnh trắng phân tích `.jtl` (`analysis/`). Kết quả đối chiếu: 35 nhóm claim — 26 đúng, 6 sai/lệch (có giá trị đúng từ `.jtl`), 3 không kiểm chứng được. Trong 14 đề xuất tối ưu có 2 hallucinated.

**Task 3:** mô hình CPT ở `design/continuous-perf-testing.md`, flow chart `design/cpt-flow.png`. Demo trên commit/PR và `.jtl` thật: `evidence/cpt-demo/`.

**Agent Skill:** `skills/api-performance-testing-jmeter/`.

**Link (sinh viên điền):**
- Video demo kịch bản (YouTube unlisted, ≥ 6 phút): **Không nộp video — sinh viên quyết định 2026-12-01.** Yêu cầu §6 T1/§11 chưa đáp ứng (xem `report.md` §11)
- Video demo Agent Skill: **Không nộp video — sinh viên quyết định 2026-12-01.** Yêu cầu demo §7 chưa đáp ứng
- Repo GitHub public (plan + data): **https://github.com/datkrb/23120229-HW05-Performance** — chat A tạo và push ngày 2026-12-01 theo yêu cầu của sinh viên (kèm Git LFS cho 2 `.jtl` soak)

## Tái lập

Yêu cầu: Apache JMeter 5.6.3 (`D:\KI7\tools\apache-jmeter-5.6.3`), Java (đã dùng 24.0.1), SUT chạy ở `:3000`, Python 3.9+, Git LFS.

```
git lfs install
git lfs pull                     # tải 2 .jtl soak (Git LFS)
```

Reset SUT trước mỗi run:

```
powershell -NoProfile -ExecutionPolicy Bypass -File _tools/HW05/reset_sut.ps1 -Log reset.txt
```

Chạy từ thư mục `HW05` (ghi `.jtl` vào thư mục tạm để không đè `results/`):

```
jmeter -n -t plans/23120229_Load_20261130.jmx -l tmp/load.jtl
jmeter -n -t plans/23120229_Stress_20261130.jmx -Jneg_login=1 -l tmp/stress.jtl
jmeter -n -t plans/23120229_Spike_20261130.jmx -Jneg_login=0 -l tmp/spike.jtl
jmeter -n -t plans/23120229_Soak_20261201.jmx [-Jvu=100] -l tmp/soak.jtl
jmeter -g tmp/load.jtl -o tmp/load-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"
```

Tính số liệu bằng skill:

```
python skills/api-performance-testing-jmeter/scripts/jtl_stats.py tmp/load.jtl --exclude-prefix S0 --exclude-prefix N --from-s 120 --to-s 420
python skills/api-performance-testing-jmeter/scripts/soak_trend.py tmp/soak.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60
python skills/api-performance-testing-jmeter/scripts/p95_regression.py baseline.jtl candidate.jtl --threshold-pct 20 --min-abs-ms 10 --min-samples 200
```

Lệnh chính xác của từng run chính thức: `results/<plan>/run-info.md`.
