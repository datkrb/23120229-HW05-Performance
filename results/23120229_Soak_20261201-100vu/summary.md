# Soak 100 VU — phân tích (số liệu chuẩn từ script, chưa phải Task 2 "AI analysis")

Run `plans/23120229_Soak_20261201.jmx` với `-Jvu=100` (ramp 60 s, 900 s, think 200–500 ms), **do sinh viên khởi chạy** bằng `_tools/HW05/run_soak_100vu.ps1` (AI soạn; lệnh AI bị chặn — `results/_blocked/P05b-soak-100vu-blocked.md`), 2026-12-01 09:11:46 → 09:26:56 (+07:00, 910.5 s, exit 0), cắm điện. Reset trước (backend PID 2536) / sau (PID 9912) có log; watcher S6 189 lần kiểm, không kích hoạt. `.jtl` 238 607 mẫu (600 `S0` + 238 007 workflow), 40.2 MB (Git LFS). Dashboard `html-report/` lọc `^0[1-6] .*`.

Tái lập: `python -I <skill>/scripts/soak_trend.py 23120229_Soak_20261201-100vu.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor monitor-backend.csv`

## Kết luận theo định nghĩa K4

- Lỗi SUT 0, lỗi JMeter 0 ở mọi cửa sổ → **đạt**.
- req/s nửa đầu 274.6 → nửa sau 272.2 (99.1%) → **đạt** (≥ 95%).
- Trung vị p95 nửa đầu 15.5 ms → nửa sau 25.5 ms (**1.65×** > 1.5×) → **không đạt**; hồi quy **+1.42 ms/phút** (R² 0.903); p95 cửa sổ 14 ms (t = 120 s) → 32 ms (t = 780 s) → 26 ms (t = 840 s).
- **Ổn định theo K4: KHÔNG** (do điều kiện p95). Ổn định tới **t = 480 s** (p95 ≤ 1.5 × 14 ms), req/s trung bình tới đó **274.6 req/s** (~6 phút giữ tải).
- Giá trị tuyệt đối vẫn thấp: p95 toàn pha 23 ms, mọi cửa sổ ≤ 32 ms (< 800 ms slide AIF tr.9; < 50 ms ngưỡng tương đối Load #8 của SV).
- **Bộ nhớ backend:** Private 103.4 → 111.7 MB, max **113.05 MB**, dốc **+0.48 MB/phút** (R² 0.779); Working Set max 98.8 MB (+0.62 MB/phút). **CPU backend** tb 59.0% / max 120.1% một core; CPU máy tb 19.0% / max 75.7%; RAM trống min 3 046 MB; JVM JMeter CPU tb 15.7%, Private phẳng (~1.23 GB).
- Ghi nhận (dữ liệu, chưa kết luận nguyên nhân): p95 tăng ở mọi label (login 15 → 34 ms ở t = 780 s), song song với số đơn tích lũy ~9 600 → ~39 600 và bytes `06 my-orders` 2.5 → 12.5 KB.

So sánh với 150 VU và kết luận chung: `results/soak-threshold.md`.

Nguồn `23120229_Soak_20261201-100vu.jtl`; pha [120, 900) s từ mẫu đầu; cửa sổ 60 s; loại ['S0']; percentile nearest-rank (ms).

- Pha: 213122 mẫu, **273.2 req/s**, p95 23 ms
- p95 trung vị nửa đầu 15.5 ms → nửa sau 25.5 ms (ngưỡng ≤ 1.5×) → KHÔNG đạt; hồi quy 1.418 ms/phút (R² 0.903)
- req/s nửa đầu 274.6 → nửa sau 272.2 (ngưỡng ≥ 0.95×) → đạt
- error SUT < 1.0% ở mọi cửa sổ → đạt
- **Ổn định: KHÔNG**; max stable RPS = None; ổn định tới t = 480.0 s (p95 ref 3 cửa sổ đầu 14 ms); req/s tb tới đó 274.6
- Bộ nhớ process (PID 2536): Private 103.43 → 111.71 MB (max pha 113.05, max run 113.05); độ dốc **0.48 MB/phút** (R² 0.779); Working Set max 98.83 MB, dốc 0.616 MB/phút; CPU 59.0% tb / 120.1% max (một core)

| t_start_s | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | p95_01 | p95_02 | p95_03 | p95_04 | p95_05 | p95_06 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 120 | 16424 | 273.7 | 6 | 14 | 53 | 0.0 | 0.0 | 15 | 13 | 14 | 5 | 16 | 14 |
| 180 | 16471 | 274.5 | 6 | 14 | 84 | 0.0 | 0.0 | 15 | 13 | 15 | 5 | 16 | 14 |
| 240 | 16414 | 273.6 | 6 | 15 | 69 | 0.0 | 0.0 | 15 | 14 | 14 | 6 | 17 | 15 |
| 300 | 16434 | 273.9 | 6 | 16 | 69 | 0.0 | 0.0 | 17 | 15 | 15 | 6 | 19 | 17 |
| 360 | 16516 | 275.3 | 5 | 17 | 98 | 0.0 | 0.0 | 18 | 17 | 17 | 6 | 21 | 18 |
| 420 | 16604 | 276.7 | 4 | 21 | 93 | 0.0 | 0.0 | 22 | 21 | 21 | 7 | 24 | 23 |
| 480 | 16278 | 271.3 | 8 | 23 | 88 | 0.0 | 0.0 | 22 | 20 | 22 | 7 | 26 | 27 |
| 540 | 16312 | 271.9 | 8 | 24 | 84 | 0.0 | 0.0 | 26 | 23 | 22 | 8 | 27 | 29 |
| 600 | 16273 | 271.2 | 8 | 24 | 102 | 0.0 | 0.0 | 24 | 22 | 24 | 8 | 24 | 28 |
| 660 | 16229 | 270.5 | 9 | 25 | 72 | 0.0 | 0.0 | 25 | 24 | 24 | 9 | 26 | 29 |
| 720 | 16277 | 271.3 | 9 | 28 | 77 | 0.0 | 0.0 | 27 | 24 | 28 | 10 | 32 | 32 |
| 780 | 16406 | 273.4 | 7 | 32 | 110 | 0.0 | 0.0 | 34 | 32 | 34 | 11 | 36 | 36 |
| 840 | 16484 | 274.7 | 6 | 26 | 98 | 0.0 | 0.0 | 26 | 24 | 27 | 8 | 27 | 30 |
