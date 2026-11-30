# P03a-1 — Mô hình tải Stress (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B thực hiện, model claude-opus-5-5) tạo 2026-11-30 ~19:10–19:20 (+07:00), lượt 1 của prompt P03a. **Đề xuất AI chờ sinh viên duyệt**; mọi tham số sẽ để dạng `${__P(...)}` trong plan. Bản làm việc: `HW05/design/stress.md`.
>
> Căn cứ: calibration P02b (`evidence/calibration/steps.md`), tham số Load (`design/load-parameters.md`), workflow/CSV/State & reset (`design/workflow.md`), assertion (`design/assertions-listeners.md`), hardware (`evidence/hardware/spec.md`), slide (`docs/slide-notes.md`, trang vật lý; AIF = `EN.Performance & Stress Testing AI-First (Redesigned).pdf`, S11.2 = `S11.2_Performance Testing.pdf`).

## 1. Mục tiêu

- Đẩy tải **vượt điểm uốn (knee)** để tìm **điểm gãy** và **cách hệ thống hỏng** (xuống cấp từ từ hay sập), rồi **hạ tải** để xem có **phục hồi** không — S11.2 tr.20 ("extreme workloads… identify the breaking point"), AIF tr.12 ("go past the knee — increase load until errors climb; observe the failure mode; check recovery"), AIF tr.7 (Stress: "past peak, keep climbing, no safe hold, watch breaking point").
- Cùng workflow 6 bước, cùng CSV, assertion, State & reset như Load (đề §6 T1 tr.4).

## 2. Think-time cho Stress (giảm so với Load) — lý giải bằng số

Mô hình closed (mỗi VU lặp một phiên 6 request, timer trước mỗi request):

- Thông lượng mỗi VU khi chưa bão hòa: `X_VU ≈ 6 / (6 × (Z + S))` req/s = `1 / (Z + S)`, với `Z` = think trung bình, `S` = thời gian phục vụ trung bình một request.
- Kiểm chứng với calibration P02b (Z = 2.0 s, S ≈ 0.0056 s — avg toàn run 5.6 ms): công thức cho 0.499 req/s/VU; đo được 0.488 (25 VU), 0.498 (100 VU), 0.475 (300 VU) → công thức sai ≤ 5% (đo thấp hơn do ramp và vòng bị cắt).
- Với think Load (2 s), muốn chạm năng lực ngoại suy ~470 req/s (P02b §1.3: CPU backend ≈ 0.21% một core mỗi req/s ở 142.5 req/s → 100% một core ≈ 470 req/s; **chưa kiểm chứng**) cần ~940 VU → vượt pool 600, nhiều thread JMeter trên laptop và đã thấy BindException ở ~200 VU.
- **Đề xuất think Stress:** Uniform Random Timer **200 + [0, 300) ms** (Z ≈ 0.35 s). → `X_VU ≈ 1 / (0.35 + 0.006) ≈ 2.81 req/s/VU`. Lý do: vẫn có nghỉ giữa các request (không phải bắn liên tục — AIF tr.43 cảnh báo mô hình không think-time), nhưng cho phép vượt năng lực ước lượng với ≤ 400 VU (≤ pool 600). Đây là thay đổi so với Load và là **quyết định chờ sinh viên** (P02b quyết định 10).

## 3. Hình dạng bậc

| Pha | Thời điểm (s) | VU tổng | VU thêm | Ramp | req/s yêu cầu ước lượng `VU × 2.81` | Ghi chú |
|---|---|---|---|---|---|---|
| Bậc 1 | 0–60 | 50 | 50 | 10 s | ~140 | ≈ mức 300 VU của calibration (142.5 req/s, đã đo ổn định) → điểm tham chiếu |
| Bậc 2 | 60–120 | 100 | +50 | 10 s | ~281 | |
| Bậc 3 | 120–180 | 150 | +50 | 10 s | ~421 | gần năng lực ngoại suy ~470 req/s |
| Bậc 4 | 180–240 | 200 | +50 | 10 s | ~562 | > năng lực ước lượng → kỳ vọng knee giữa bậc 3 và 4 |
| Bậc 5 | 240–300 | 300 | +100 | 10 s | ~843 | quá tải rõ |
| Bậc 6 | 300–360 | 400 | +100 | 10 s | ~1 124 | đỉnh; 400 ≤ pool 600 |
| Hạ tải (phục hồi) | 360–420 | 50 | −350 | tức thời (bậc 2–6 hết thời lượng) | ~140 | xem p95/error về mức bậc 1 không và mất bao lâu |

- Tổng 420 s (7 phút) + setUp đăng ký 600 user (~2 s). Mỗi bậc 60 s: 10 s ramp + 50 s ổn định; đọc số trong cửa sổ [bắt đầu bậc + 15 s, +60 s) như calibration.
- **Khi đã bão hòa** (closed model, định luật Little): thông lượng không vượt được năng lực `X_max`; thời gian phản hồi mỗi request tăng `R ≈ N / X_max − Z`. Với X_max ≈ 470 req/s (giả thuyết): bậc 5 (300 VU) R ≈ 300/470 − 0.35 ≈ 0.29 s; bậc 6 (400 VU) R ≈ 0.50 s. → **Kỳ vọng điểm gãy biểu hiện bằng latency tăng và throughput đứng, không chắc có lỗi** (Node.js một luồng xếp hàng request; driver `sqlite3` dùng một kết nối nên ghi được tuần tự hóa). Lỗi chỉ xuất hiện nếu vượt `response_timeout` 10 s hoặc lỗi phía JMeter (BindException). Đây là dự đoán để đối chiếu, không phải kết luận.

Tham số (sẽ là `${__P}` trong plan): `step_s=60`, `step_ramp=10`, `s1..s6 = 50,50,50,50,100,100` (VU thêm mỗi bậc), `think_ms=200`, `think_jitter_ms=300`.

## 4. Hiện thực bậc không dùng plugin

**Chọn: nhiều Thread Group chuẩn có delay** (như calibration P02b, đã chạy thật 5 bậc):

- TG bậc k (k = 1..6): `num_threads = s_k`, `ramp = step_ramp`, `delay = (k−1) × step_s`, `duration = (7 − k) × step_s` với k ≥ 2 (dừng ở cuối bậc 6), TG bậc 1: `duration = 7 × step_s` (chạy tiếp pha hạ tải). Biểu thức tính bằng `${__jexl3(...)}` (không dùng Groovy — tránh F5/F6).
- Ưu: không plugin; đã chứng minh trên máy này; lịch bậc tường minh và đổi bằng `-J`; pha hạ tải có sẵn (các TG trên dừng).
- Nhược: workflow lặp 6 lần trong XML (sửa phải sửa đồng bộ — giảm bằng cách sinh từ `_tools/HW05/plan_builder.py`); listener chỉ có thể đặt ở cấp Test Plan nếu muốn **một** listener nhận mọi bậc → listener nhận cả mẫu setUp `S0` (tách bằng label); hạ tải về bậc 1 chứ không về 0; khi JMeter dừng một TG, các vòng dở bị cắt (số mẫu label lệch — như P02d (e)).
- Phương án khác đã cân nhắc: (a) **một Thread Group 400 VU + Flow Control Action tạm dừng theo số thứ tự thread** (`__threadNum`) để tạo bậc và If Controller theo `__time` để dừng nhóm thread → một bản workflow, listener trong TG; nhược: logic thời gian phức tạp, khó kiểm, dễ sai lịch. (b) **Ultimate/Stepping Thread Group** (plugin) — không được phép cài. (c) **Chạy 6 run riêng** mỗi mức VU — mất tính liên tục và không quan sát được phục hồi.

## 5. Điều kiện dừng sớm / an toàn cho laptop

Theo dõi song song (`monitor_process.ps1` cho backend, `typeperf` CPU/RAM máy, và JVM JMeter tìm theo dòng lệnh chứa `ApacheJMeter.jar` — sửa F3). Dừng run bằng `D:\KI7\tools\apache-jmeter-5.6.3\bin\stoptest.cmd` (dừng có kiểm soát, vẫn ghi `.jtl`) nếu:

- CPU tổng máy ≥ 95% liên tục ≥ 30 s (load generator không còn đo đúng);
- RAM trống < 1 000 MB;
- error% ≥ 50% trong 30 s liên tiếp (đã đủ thấy kiểu hỏng, tiếp tục chỉ làm bẩn dữ liệu);
- laptop chuyển sang pin hoặc nhiệt độ quá cao (sinh viên quan sát).

Ghi lý do và thời điểm dừng nếu xảy ra. JMeter mặc định heap 1 GB (`jmeter.bat`), đủ cho 400 thread với listener Summary Report.

## 6. Tiêu chí xác định knee / điểm gãy / phục hồi

Tính theo từng bậc trong cửa sổ [bắt đầu + 15 s, +60 s), loại `S0` (và label tiêu cực nếu có), bằng `jtl_stats.py --window` + bảng bậc như `calib_steps.py`.

| Khái niệm | Tiêu chí | Nguồn |
|---|---|---|
| Knee (điểm uốn) | Bậc đầu tiên mà **p95 tăng ≥ 2× so với bậc trước** hoặc **throughput tăng < 50% so với mức tăng VU** (vd VU +50% mà req/s tăng < 25%) | Khái niệm từ AIF tr.14 ("knee — where latency turns up sharply"), AIF tr.15 (xem response time vs concurrency); **ngưỡng 2× và 50% là đề xuất AI** |
| Điểm gãy (vượt mức chấp nhận) | Bậc đầu tiên có **error% ≥ 1%** hoặc **p95 của bất kỳ label ≥ 800 ms** | Error < 1% từ AIF tr.11; p95 < 800 ms từ AIF tr.9 (cùng ngưỡng Load P02b); SRS không có NFR |
| Kiểu hỏng | Phân loại: (i) chỉ chậm dần, throughput đứng; (ii) lỗi timeout/5xx tăng; (iii) lỗi phía JMeter (`Non HTTP response code`); (iv) process backend chết | AIF tr.12 ("graceful degradation vs hard crash") |
| Max stable load | Bậc cao nhất trước điểm gãy và trước knee; báo VU + req/s đo được | AIF tr.14 ("record the max stable load") |
| Phục hồi | Sau khi hạ tải: thời gian đến khi p95 (cửa sổ 10 s) ≤ 2× p95 bậc 1 và error% = 0; backend còn sống, Private Bytes có giảm | AIF tr.12 ("does it come back when load drops?"); ngưỡng 2× là đề xuất AI |

## 7. AI tự kiểm (không phải human review)

- Ước lượng req/s dựa trên công thức đã kiểm với calibration (sai ≤ 5%) nhưng **năng lực ~470 req/s là ngoại suy tuyến tính chưa kiểm**; nếu sai, knee có thể ở bậc khác — đó chính là thứ run Stress sẽ đo.
- 400 VU × 2.81 req/s ~ 1 100 req/s yêu cầu từ một laptop: JMeter có thể trở thành nút thắt trước backend → bắt buộc theo dõi CPU máy và JVM JMeter.
- BindException đã thấy ở ~200 VU (think 2 s); Stress có tốc độ kết nối cao hơn nhiều → rủi ro tăng; nếu xuất hiện phải tách khỏi lỗi SUT.
- Quyết định chờ sinh viên: (S1) think 200–500 ms; (S2) 6 bậc 50→400 VU, 60 s/bậc; (S3) pha hạ tải 60 s về 50 VU; (S4) hiện thực bằng nhiều TG; (S5) tiêu chí knee/gãy/phục hồi; (S6) điều kiện dừng sớm.
