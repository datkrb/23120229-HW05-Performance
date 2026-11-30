# Spike — Checklist human review cho sinh viên (23120229)

Lập bởi AI (Claude Code, chat B thực hiện) ngày 2026-11-30, bước P03b. **Các cột "Quyết định SV" và "Ghi chú SV" để trống cho sinh viên điền** — AI không điền thay. Sau khi sinh viên điền và commit, chat thực hiện áp dụng vào `plans/23120229_Spike_20261130.jmx` (builder hoặc tham số `-J`) và ghi lịch sử chỉnh sửa. Quyết định chung cho cả 3 plan: xem `review/README.md`.

## Cần mở và kiểm gì

1. **JMeter GUI:** mở `HW05\plans\23120229_Spike_20261130.jmx` → Test Plan (`BASE_*`, `PEAK_*`, `SPIKE_*`, `RECOVERY_S`, `NEG_*`), 2 setUp, TG `Spike base load (whole run)`, TG `Spike peak (…)`, TG `Neg login - lockout probe`, listener `L View Results Tree (errors only)` (ô "Log/Display Only: Errors" được chọn). Không Run trong GUI cho run chính thức.
2. **Thiết kế:** `design/spike.md` (hình tải, think đỉnh, recovery, pass/fail, lockout, lịch sử sửa).
3. **Bằng chứng:** `evidence/dryrun/p03b-dryrun.md`, `p03b-check-steps.txt`, `p03b-check-vrt.txt`, `p03b-recovery.md`, `p03b-reset-before.txt`, `p03b-reset-after.txt`, `p03b-grep-listeners.txt`; dashboard dry-run `_tools/HW05/work/p03b-dryrun/pos/dashboard/index.html`.
4. **AI review:** `review/spike-ai-review.md` (11/12 đạt, 1 mở), `review/stress-spike-ai-findings.md` (G1–G3).
5. **So bản AI đầu:** `ai-draft/spike/`.

Cột "Quyết định SV": `Chấp nhận`, `Sửa thành …` hoặc `Bỏ`.

## A. Quyết định Spike (đề xuất AI)

| # | Quyết định | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| P1 | Tải nền | 100 VU, ramp 30 s, think Load 1–3 s (~48 req/s) | = Load (P02b); calibration 100 VU ổn định | Nền phụ thuộc quyết định Load #6–7 | | |
| P2 | Đỉnh | +400 VU (tổng 500), ramp 5 s, giữ 60 s, bắt đầu ở 120 s | AIF tr.7 ("instant (10s), short burst"); pool 600 | ~80 login/s trong 5 s đầu đỉnh; laptop có thể là nút thắt | | |
| P3 | Think ở đỉnh | 200 + [0, 300) ms (= Stress) → ~1 170 req/s yêu cầu ≈ 2.5× năng lực ngoại suy | Giữ think Load ở đỉnh chỉ ~240 req/s (~51% năng lực) → không có gì để phục hồi | Đỉnh "người dùng bấm liên tục" khác hành vi nền; nếu năng lực thật cao hơn nhiều thì vẫn không quá tải | | |
| P4 | Một đỉnh, quan sát phục hồi 120 s | Có | Đo phục hồi sạch; lặp lại bằng run mới | Không thấy hành vi khi có nhiều đỉnh liên tiếp | | |
| P5 | Định nghĩa recovery | Baseline cửa sổ nền ổn định trước đỉnh; ngưỡng p95 ≤ max(2× p95_base, p95_base + 10 ms) và error ≤ err_base + 1 pp; 3 cửa sổ 10 s liên tiếp; mốc đỉnh lấy từ dữ liệu (`--peak-thread-prefix`) | AIF tr.13 "quick recovery"; ngưỡng là đề xuất AI | Ngưỡng 2× có thể quá lỏng nếu p95 nền rất nhỏ (đã thêm +10 ms) | | |
| P6 | Pass/fail | error < 1% (AIF tr.11/13); recovery ≤ 60 s (đề xuất AI); backend không chết; p95 đỉnh chỉ ghi nhận | SRS không có NFR | 60 s là con số AI chọn | | |
| P7 | Neg-login ở Spike | Lắp sẵn, **đề xuất tắt** (Stress đã đủ chứng minh lockout) | Số liệu phục hồi sạch hơn | Không có bằng chứng lockout dưới đột biến | | |
| P8 | Listener | `L View Results Tree (errors only)` duy nhất | Phân bổ P02c; dry-run chứng minh chỉ giữ lỗi | Không thấy mẫu thành công trong listener (vẫn có trong `.jtl`) | | |

## B. Mục AI review còn mở

| # | Mục | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| P-O1 | Laptop khi tạo 400 thread trong 5 s | Chạy run thật với giám sát CPU máy, backend và JVM JMeter (PID theo `ApacheJMeter.jar`); dừng sớm theo điều kiện của Stress | `review/spike-ai-review.md` mục 2 | Lỗi phía JMeter (BindException) làm error% sai — phải tách | | |
| P-O2 | Cửa sổ recovery 10 s | Giữ 10 s; cân nhắc 5 s nếu đủ mẫu | Độ phân giải recovery = cửa sổ | Cửa sổ nhỏ → p95 nhiễu | | |

## C. Ký xác nhận

| Mục | Sinh viên điền |
|---|---|
| Đã mở plan Spike bằng JMeter GUI | |
| Đã đọc thiết kế, dry-run, AI review | |
| Lỗi AI bổ sung (nếu có) đã ghi vào `review/stress-spike-ai-findings.md` | |
| Người review / ngày | |
