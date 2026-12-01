# Spike — tóm tắt sơ bộ (số liệu chuẩn từ script, chưa phải Task 2 "AI analysis")

Run chính thức `plans/23120229_Spike_20261130.jmx` với `-Jneg_login=0` (mặc định: nền 100 VU think 1–3 s; đỉnh +400 VU ramp 5 s, think 200–500 ms, giữ 60 s từ 120 s; quan sát phục hồi 120 s), 2026-12-01 07:59:23 → 08:04:41 (+07:00), Java 24.0.1, JMeter 5.6.3, cắm điện. Reset trước `reset-before.txt` (backend PID 15108), sau `reset-after.txt` (PID 7156). Watcher S6 chạy (`s6-watch.log`: 69 lần kiểm, không kích hoạt). Dashboard `html-report/` (lọc `^0[1-6] .*`). Lệnh: `run-info.md`.

Tái lập: `python -I _tools/HW05/summarize_run.py spike HW05/results/23120229_Spike_20261130` (gọi `recovery_time.py` của skill: baseline [60, 114) s, mốc đỉnh từ dữ liệu thread "Spike peak").

## Kết luận (theo P5/P6 sinh viên đã duyệt)

- **Không rơi request:** 64 270 mẫu workflow, lỗi SUT 0, lỗi phía JMeter 0 → **ĐẠT** (< 1%).
- **Phục hồi:** baseline p95 7 ms → ngưỡng ≤ 17 ms; đỉnh theo dữ liệu [119.1, 179.3) s; cửa sổ 10 s đầu tiên sau đỉnh (t = 180) đã p95 8 ms, error 0 và 3 cửa sổ liên tiếp đạt → **recovery 0.7 s, tức trong cửa sổ 10 s đầu tiên** (độ phân giải = 10 s) → **ĐẠT** (≤ 60 s). Cửa sổ [180, 190) còn p99 298 ms do request dở của VU đỉnh hoàn tất.
- **Backend sống:** cùng PID 15108 suốt run (325 mẫu monitor).
- **Trong đỉnh (ghi nhận):** ~883 req/s (cửa sổ 10 s: 808–946), p95 377 ms, p99 647 ms, max 878 ms; CPU backend trung bình 116% một core (tối đa 144%), Private Bytes 99 → 143 MB, về 109 MB cuối run; JVM JMeter 537 thread, Working Set tối đa 890 MB; CPU máy tối đa 72.5%, RAM trống tối thiểu 4 346 MB.
- **Ghi nhận khi so với Stress (không kết luận nguyên nhân ở bước này):** throughput đỉnh Spike (~883 req/s, 500 VU) cao hơn đỉnh Stress (681.9 req/s ở 300 VU). Hai run khác nhau ở: Stress tích lũy dữ liệu 6 phút trước bậc cao — response `06 my-orders` tăng từ ~0.6 KB (bậc 1) lên ~7.8 KB (bậc 6) vì user trong pool được dùng lại và đơn cộng dồn (rủi ro D6), còn Spike ở đỉnh chỉ ~2 KB; ngoài ra Spike chạy sau khi máy khởi động lại. Phân tích sâu để P06.

## Số liệu chuẩn (spike)

Nguồn `23120229_Spike_20261130.jtl` (11,746,208 byte): 64,870 mẫu = 600 `S0` + 0 `N` + 64,270 workflow; t0 = mẫu workflow đầu (2026-12-01T07:59:40.825000+07:00), kéo dài 298.8 s. Lỗi workflow: SUT 0, phía JMeter (`Non HTTP response code`) 0. Percentile nearest-rank, ms.

### Toàn run (loại `S0`, `N`)

| label | n | err_pct | err_sut_pct | err_nonhttp_pct | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 10883 | 0.0 | 0.0 | 0.0 | 95.9 | 1 | 59 | 204 | 391 | 654 | 877 | 36.43 |
| 02 GET /api/products?search | 10827 | 0.0 | 0.0 | 0.0 | 82.0 | 1 | 48 | 151 | 347 | 630 | 878 | 36.53 |
| 03 GET /api/products/:id | 10775 | 0.0 | 0.0 | 0.0 | 79.7 | 1 | 48 | 147 | 320 | 639 | 865 | 36.63 |
| 04 POST /api/cart | 10692 | 0.0 | 0.0 | 0.0 | 39.1 | 1 | 26 | 72 | 133 | 314 | 530 | 36.54 |
| 05 POST /api/checkout | 10607 | 0.0 | 0.0 | 0.0 | 102.9 | 3 | 74 | 190 | 392 | 662 | 857 | 36.56 |
| 06 GET /api/orders/my-orders | 10486 | 0.0 | 0.0 | 0.0 | 103.4 | 1 | 74 | 218 | 410 | 659 | 844 | 36.48 |
| TOTAL | 64270 | 0.0 | 0.0 | 0.0 | 83.8 | 1 | 50 | 158 | 346 | 630 | 878 | 215.11 |

### Cửa sổ 10 s

| t_start_s | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | max_threads |
|---|---|---|---|---|---|---|---|---|
| 0 | 93 | 9.3 | 3 | 7 | 9 | 0.0 | 0.0 | 38 |
| 10 | 246 | 24.6 | 3 | 7 | 9 | 0.0 | 0.0 | 72 |
| 20 | 430 | 43.0 | 3 | 6 | 8 | 0.0 | 0.0 | 100 |
| 30 | 496 | 49.6 | 3 | 7 | 10 | 0.0 | 0.0 | 100 |
| 40 | 503 | 50.3 | 3 | 6 | 7 | 0.0 | 0.0 | 100 |
| 50 | 495 | 49.5 | 3 | 6 | 9 | 0.0 | 0.0 | 100 |
| 60 | 492 | 49.2 | 3 | 7 | 13 | 0.0 | 0.0 | 100 |
| 70 | 489 | 48.9 | 3 | 7 | 10 | 0.0 | 0.0 | 100 |
| 80 | 497 | 49.7 | 3 | 7 | 10 | 0.0 | 0.0 | 100 |
| 90 | 499 | 49.9 | 2 | 7 | 9 | 0.0 | 0.0 | 100 |
| 100 | 501 | 50.1 | 3 | 6 | 8 | 0.0 | 0.0 | 100 |
| 110 | 615 | 61.5 | 3 | 7 | 9 | 0.0 | 0.0 | 190 |
| 120 | 8081 | 808.1 | 46 | 305 | 361 | 0.0 | 0.0 | 500 |
| 130 | 9464 | 946.4 | 57 | 474 | 780 | 0.0 | 0.0 | 500 |
| 140 | 9208 | 920.8 | 59 | 382 | 630 | 0.0 | 0.0 | 500 |
| 150 | 9187 | 918.7 | 76 | 386 | 508 | 0.0 | 0.0 | 500 |
| 160 | 8766 | 876.6 | 74 | 470 | 690 | 0.0 | 0.0 | 500 |
| 170 | 8317 | 831.7 | 78 | 387 | 548 | 0.0 | 0.0 | 500 |
| 180 | 492 | 49.2 | 3 | 8 | 298 | 0.0 | 0.0 | 100 |
| 190 | 502 | 50.2 | 3 | 7 | 9 | 0.0 | 0.0 | 100 |
| 200 | 496 | 49.6 | 3 | 7 | 9 | 0.0 | 0.0 | 100 |
| 210 | 489 | 48.9 | 3 | 7 | 9 | 0.0 | 0.0 | 100 |
| 220 | 500 | 50.0 | 3 | 7 | 9 | 0.0 | 0.0 | 100 |
| 230 | 495 | 49.5 | 3 | 7 | 8 | 0.0 | 0.0 | 100 |
| 240 | 494 | 49.4 | 3 | 6 | 9 | 0.0 | 0.0 | 100 |
| 250 | 500 | 50.0 | 3 | 6 | 9 | 0.0 | 0.0 | 100 |
| 260 | 505 | 50.5 | 3 | 7 | 9 | 0.0 | 0.0 | 100 |
| 270 | 489 | 48.9 | 3 | 7 | 8 | 0.0 | 0.0 | 100 |
| 280 | 492 | 49.2 | 3 | 6 | 8 | 0.0 | 0.0 | 100 |
| 290 | 437 | 43.7 | 3 | 7 | 10 | 0.0 | 0.0 | 100 |

### Recovery (`recovery.md`)

```
python -I recovery_time.py 23120229_Spike_20261130.jtl --exclude-prefix S0 --exclude-prefix N --baseline 60 114 --peak-thread-prefix "Spike peak" --window 10
```

Nguồn `.\23120229_Spike_20261130.jtl`; loại ['S0', 'N']; cửa sổ 10 s; percentile nearest-rank; t tính từ mẫu đầu tiên còn lại.

- Baseline [60, 114) s: n=2676, p95=7 ms, error=0.0%
- Ngưỡng phục hồi: p95 ≤ 17 ms (max(2×p95_base, p95_base+10)), error ≤ 1%; cần 3 cửa sổ liên tiếp
- Đỉnh (theo dữ liệu thread 'Spike peak'): [119.1, 179.3) s; p95 trong đỉnh = 377 ms; bắt đầu suy giảm = 120
- **Recovery time = 0.7 s** (phục hồi tại t = 180; độ phân giải = cửa sổ 10 s)

### Theo pha

| pha | n | err_pct | err_sut_pct | err_nonhttp_pct | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nền trước đỉnh | 2676 | 0.0 | 0.0 | 0.0 | 3.4 | 1 | 3 | 6 | 7 | 9 | 128 | 49.57 |
| đỉnh | 53146 | 0.0 | 0.0 | 0.0 | 100.5 | 1 | 66 | 184 | 377 | 647 | 878 | 882.68 |
| sau đỉnh | 5927 | 0.0 | 0.0 | 0.0 | 3.8 | 1 | 3 | 6 | 7 | 9 | 314 | 49.61 |

### Tài nguyên (toàn run)

```json
{
 "backend": {
  "samples": 325,
  "pid": "15108",
  "cpu_pct_1core_avg": 30.2,
  "cpu_pct_1core_max": 144.1,
  "working_set_mb_max": 131.73,
  "private_mb_first": 53.72,
  "private_mb_last": 109.1,
  "private_mb_max": 143.18,
  "threads_max": 16
 },
 "jmeter_jvm": {
  "samples": 307,
  "pid": "17708",
  "cpu_pct_1core_avg": 22.1,
  "cpu_pct_1core_max": 289.0,
  "working_set_mb_max": 889.83,
  "private_mb_first": 1139.43,
  "private_mb_last": 1229.17,
  "private_mb_max": 1307.15,
  "threads_max": 540
 },
 "machine": {
  "samples": 329,
  "cpu_total_avg": 11.7,
  "cpu_total_max": 72.5,
  "available_mb_min": 4346.0
 }
}
```

### Đối chiếu tiêu chí

| Tiêu chí | Giá trị đo | Kết quả |
|---|---|---|
| Error SUT toàn run < 1% (P6, AIF tr.11/13) | 0.000% (JMeter 0.000%) | ĐẠT |
| Recovery ≤ 60 s (P6, đề xuất AI SV chấp nhận) | 0.7 s | ĐẠT |
| Backend không chết (cùng PID suốt run) | PID 15108, 325 mẫu monitor | ghi nhận |
| p95 trong đỉnh (chỉ ghi nhận, P6) | 377 ms | ghi nhận |
