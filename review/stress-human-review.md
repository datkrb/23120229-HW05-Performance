# Stress — Checklist human review cho sinh viên (23120229)

Lập bởi AI (Claude Code, chat B thực hiện) ngày 2026-11-30, bước P03a. **Các cột "Quyết định SV" và "Ghi chú SV" để trống cho sinh viên điền** — AI không điền thay. Sau khi sinh viên điền và commit, chat thực hiện áp dụng vào `plans/23120229_Stress_20261130.jmx` (qua `_tools/HW05/plan_builder.py` hoặc tham số `-J`) và ghi lịch sử chỉnh sửa. Mọi tham số Stress đã là `${__P(...)}` nên phần lớn quyết định chỉ đổi giá trị mặc định/tham số chạy, không đổi cấu trúc. Các quyết định chung với Load (Java H-O1, lọc dashboard H-O2, ngày trong tên H-O3, pool 600) ở `review/load-human-review.md`.

## Cần mở và kiểm gì

1. **JMeter GUI:** mở `HW05\plans\23120229_Stress_20261130.jmx` → xem Test Plan (User Defined Variables `S1..S6`, `STEP_S`, `THINK_*`, `NEG_*`), 2 setUp Thread Group, 6 Thread Group `Stress step k` (delay/duration dạng `${__jexl3(...)}`), Thread Group `Neg login - lockout probe`, listener `L Summary Report`. Không Run trong GUI cho run chính thức.
2. **Thiết kế:** `design/stress.md` (mô hình bậc, công thức req/s, tiêu chí knee/gãy/phục hồi, điều kiện dừng sớm, lockout + quy trình reset).
3. **Bằng chứng:** `evidence/dryrun/p03a-dryrun.md`, `evidence/dryrun/p03a-check-steps.txt` (lịch bậc theo thread), `evidence/dryrun/p03a-reset-after-lockout.txt`; dashboard dry-run `_tools/HW05/work/p03a-dryrun/pos/dashboard/index.html`.
4. **AI review:** `review/stress-ai-review.md` (10/12 đạt, 2 mở), `review/stress-spike-ai-findings.md`.
5. **So bản AI đầu:** `ai-draft/stress/` (P03a-1, P03a-2, `.ai-draft.jmx`).

Cột "Quyết định SV": `Chấp nhận`, `Sửa thành …` hoặc `Bỏ`.

## A. Quyết định Stress (đề xuất AI)

| # | Quyết định | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| S1 | Think-time Stress | Uniform 200 + [0, 300) ms (≈ 2.81 req/s mỗi VU) | Giữ think 2 s cần ~940 VU (> pool, laptop); dry-run đo 2.7–2.85 req/s/VU | Khác "người dùng thật" của Load; tải chủ yếu đến từ tốc độ, không từ số người | Chấp nhận | Giữ 200 + [0, 300) ms để tạo áp lực RPS đủ lớn trong giới hạn phần cứng laptop. |
| S2 | Các bậc VU | 50 → 100 → 150 → 200 → 300 → 400 (thêm 50,50,50,50,100,100), 60 s/bậc, ramp 10 s/bậc | Ước lượng yêu cầu 140 → 1 124 req/s vượt năng lực ngoại suy ~470 req/s ở bậc 4 | Năng lực thật khác ngoại suy → knee có thể ngoài dải; laptop có thể là nút thắt ở bậc 5–6 | Chấp nhận | Giữ 6 bậc 50 → 100 → 150 → 200 → 300 → 400, 60 s/bậc, ramp 10 s/bậc. |
| S3 | Pha hạ tải | 60 s về 50 VU (bậc 1 chạy tiếp) | AIF tr.12 kiểm phục hồi | Không thấy hành vi khi tải về 0 | Chấp nhận | Giữ pha hạ tải 60 s về 50 VU để quan sát khả năng phục hồi. |
| S4 | Hiện thực bậc | 6 Thread Group chuẩn có delay/duration (`__jexl3`), không plugin | Đã chạy đúng lịch ở dry-run | Workflow lặp 6 lần trong XML (sửa qua builder) | Chấp nhận | Giữ 6 Thread Group chuẩn không plugin để dễ chạy CLI và không phụ thuộc plugin ngoài. |
| S5 | Tiêu chí knee / điểm gãy / phục hồi | Knee: p95 ≥ 2× bậc trước hoặc throughput tăng < 50% mức tăng VU. Gãy: error ≥ 1% (AIF tr.11) hoặc p95 ≥ 800 ms (AIF tr.9). Phục hồi: p95 (10 s) ≤ 2× bậc 1 và error 0 | Khái niệm AIF tr.12, tr.14, tr.15; ngưỡng 2×/50% là đề xuất AI | Ngưỡng đề xuất có thể quá chặt/lỏng | Chấp nhận | Ngưỡng knee (2×/50%) do AI đề xuất, em chấp nhận vì đủ nhạy để nhận diện điểm bão hòa sớm trên đồ thị, kết hợp ngưỡng gãy error ≥ 1% / p95 ≥ 800 ms tham khảo slide AIF. |
| S6 | Điều kiện dừng sớm | CPU máy ≥ 95% ≥ 30 s; RAM trống < 1 000 MB; error ≥ 50% trong 30 s; chạy pin → `stoptest.cmd` | An toàn laptop, tránh đo nhầm nút thắt JMeter | Dừng sớm làm mất các bậc cao | Chấp nhận | Giữ ngưỡng dừng sớm để bảo vệ laptop và tránh đo nhầm nút thắt client. |
| S7 | Neg-login (lockout probe) | **Có**, mặc định tắt trong tệp, **bật khi run Stress chính thức** (`-Jneg_login=1`, 2 thread, 10 user riêng) | Đề tr.5 yêu cầu reset lockout giữa run; dry-run: lockout thật (N3 = 403 sau 2 lần sai) + reset có ghi bước | Thêm ~0.8 req/s ghi DB; TOTAL của listener/dashboard có mẫu `N` (phải lọc) | Chấp nhận | Bật khi chạy Stress chính thức (-Jneg_login=1) để lấy minh chứng lockout và reset; tách riêng khỏi chỉ số dashboard chính. |
| S8 | Listener | `L Summary Report` duy nhất, ở cấp Test Plan | Phân bổ P02c (Load = Aggregate, Spike = VRT chỉ lỗi) | Nhận cả `S0`/`N` vào TOTAL | Chấp nhận | Giữ Summary Report ở cấp Test Plan đúng phân bổ; chạy chính thức bằng CLI non-GUI. |

## B. Mục AI review còn mở

| # | Mục | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| S-O1 | Phần cứng ở đỉnh 400 VU chưa đo | Chạy run Stress chính thức với giám sát CPU máy + backend + JVM JMeter (tìm PID theo `ApacheJMeter.jar`, sửa F3); dừng theo S6 nếu cần | `review/stress-ai-review.md` mục 2 | Nếu JMeter bão hòa trước backend, "điểm gãy" đo được là của laptop | Chấp nhận | Giám sát CPU/RAM máy, backend và đúng PID JVM JMeter ở bậc 300–400 VU; dừng theo S6 nếu nghẽn client. |
| S-O2 | Lọc `S0`/`N` khỏi dashboard | `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` khi tạo dashboard | Giống H-O2 Load; mục 8 | Dashboard không còn mẫu lockout (vẫn có trong `.jtl`, phân tích riêng) | Chấp nhận | Áp dụng sample_filter=^0[1-6] .* khi tạo HTML dashboard chính thức; phân tích S0/N riêng từ .jtl. |
| S-O3 | Nếu không thấy knee tới 400 VU | Tăng `-Js5/-Js6` (vd đỉnh 600 = pool) hoặc giảm think; quyết định sau run | Năng lực ~470 req/s là ngoại suy | Thêm một run Stress (reset lại trước đó) | Chấp nhận | Chạy tới 400 VU trước; nếu chưa thấy knee và tài nguyên còn dư mới tăng -Js5/-Js6 ở lượt chạy bổ sung. |
| S-O4 | Lỗi phía JMeter (BindException) | Tách `Non HTTP response code` khỏi lỗi SUT khi tính error%; không sửa cấu hình hệ điều hành | Calibration: xuất hiện ở ~200 VU | Error% "của SUT" có thể bị đánh giá sai nếu không tách | Chấp nhận | Tách riêng lỗi Non HTTP response code (như BindException) khỏi lỗi SUT khi tính error%. |

## C. Ký xác nhận

| Mục | Sinh viên điền |
|---|---|
| Đã mở plan Stress bằng JMeter GUI | Có |
| Đã đọc thiết kế, dry-run, AI review | Có |
| Lỗi AI bổ sung (nếu có) đã ghi vào `review/stress-spike-ai-findings.md` | Không có |
| Người review / ngày | Nguyễn Hà Đạt / 2026-11-30 |
