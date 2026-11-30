# Load — tóm tắt sơ bộ (số liệu chuẩn từ script, chưa phải Task 2 "AI analysis")

Run chính thức `plans/23120229_Load_20261130.jmx`, 2026-11-30 21:13:06 → 21:20:18 (+07:00), mặc định plan (100 VU, ramp 120 s, duration 420 s, think 1–3 s), Java 24.0.1, JMeter 5.6.3, cắm điện. Reset trước `reset-before.txt` (backend PID 12128), sau `reset-after.txt` (PID 13928). Chi tiết lệnh: `run-info.md`. Dashboard `html-report/index.html` (lọc `^0[1-6] .*`).

Tái lập số liệu:

```
python -I _tools/HW05/summarize_run.py load HW05/results/23120229_Load_20261130
python -I <skill>/scripts/jtl_stats.py 23120229_Load_20261130.jtl --exclude-prefix S0 --exclude-prefix N --from-s 120 --to-s 420 --split-errors --window 30
```

**Kết luận: ĐẠT** cả 5 tiêu chí đã duyệt (error SUT 0%; p95 lớn nhất pha hold 6 ms < 800 ms và ≤ ngưỡng tương đối 50 ms của SV #8; throughput hold 49.84 req/s ≥ 45; p95 các cửa sổ 30 s ≤ 6 ms ≤ 3 × 5 ms). Không có lỗi phía JMeter. Tài nguyên pha hold: backend CPU trung bình 10.3% / tối đa 24.7% một core, Private Bytes 99.4 → 101.9 MB; JVM JMeter CPU trung bình 6.2% một core, Working Set tối đa 698 MB; CPU máy trung bình 11.6% / tối đa 32.5%, RAM trống tối thiểu 3 233 MB → load generator không phải nút thắt ở mức này. Giới hạn: một lần chạy; JMeter chung máy; p95 ở mức vài ms nên chênh lệch 1–2 ms nằm trong độ nhiễu.

## Số liệu chuẩn (load)

Nguồn `23120229_Load_20261130.jtl` (2,876,866 byte): 18,525 mẫu = 600 `S0` + 0 `N` + 17,925 workflow; t0 = mẫu workflow đầu (2026-11-30T21:13:18.693000+07:00), kéo dài 418.2 s. Lỗi workflow: SUT 0, phía JMeter (`Non HTTP response code`) 0. Percentile nearest-rank, ms.

### Toàn run (loại `S0`, `N`)

| label | n | err_pct | err_sut_pct | err_nonhttp_pct | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 3029 | 0.0 | 0.0 | 0.0 | 2.4 | 1 | 2 | 3 | 4 | 6 | 42 | 7.25 |
| 02 GET /api/products?search | 3012 | 0.0 | 0.0 | 0.0 | 1.8 | 0 | 2 | 3 | 3 | 5 | 21 | 7.23 |
| 03 GET /api/products/:id | 2996 | 0.0 | 0.0 | 0.0 | 1.8 | 1 | 2 | 3 | 3 | 5 | 50 | 7.24 |
| 04 POST /api/cart | 2979 | 0.0 | 0.0 | 0.0 | 1.5 | 0 | 1 | 2 | 2 | 3 | 4 | 7.25 |
| 05 POST /api/checkout | 2963 | 0.0 | 0.0 | 0.0 | 5.1 | 3 | 5 | 6 | 7 | 8 | 114 | 7.24 |
| 06 GET /api/orders/my-orders | 2946 | 0.0 | 0.0 | 0.0 | 2.3 | 1 | 2 | 3 | 3 | 5 | 110 | 7.23 |
| TOTAL | 17925 | 0.0 | 0.0 | 0.0 | 2.5 | 0 | 2 | 5 | 5 | 7 | 114 | 42.87 |

### Pha giữ tải [120, 420) s

| label | n | err_pct | err_sut_pct | err_nonhttp_pct | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2475 | 0.0 | 0.0 | 0.0 | 2.3 | 1 | 2 | 3 | 4 | 6 | 42 | 8.31 |
| 02 GET /api/products?search | 2478 | 0.0 | 0.0 | 0.0 | 1.8 | 0 | 2 | 3 | 3 | 5 | 21 | 8.32 |
| 03 GET /api/products/:id | 2477 | 0.0 | 0.0 | 0.0 | 1.8 | 1 | 2 | 2 | 3 | 5 | 50 | 8.31 |
| 04 POST /api/cart | 2473 | 0.0 | 0.0 | 0.0 | 1.5 | 0 | 1 | 2 | 2 | 3 | 4 | 8.31 |
| 05 POST /api/checkout | 2475 | 0.0 | 0.0 | 0.0 | 5.1 | 3 | 5 | 6 | 6 | 9 | 114 | 8.31 |
| 06 GET /api/orders/my-orders | 2479 | 0.0 | 0.0 | 0.0 | 2.2 | 1 | 2 | 3 | 3 | 5 | 110 | 8.32 |
| TOTAL | 14857 | 0.0 | 0.0 | 0.0 | 2.5 | 0 | 2 | 5 | 5 | 7 | 114 | 49.84 |

### Cửa sổ 30 s trong pha giữ tải

| t_start_s | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | max_threads |
|---|---|---|---|---|---|---|---|---|
| 120 | 1493 | 49.8 | 2 | 5 | 7 | 0.0 | 0.0 | 100 |
| 150 | 1490 | 49.7 | 2 | 5 | 6 | 0.0 | 0.0 | 100 |
| 180 | 1506 | 50.2 | 2 | 5 | 6 | 0.0 | 0.0 | 100 |
| 210 | 1498 | 49.9 | 2 | 5 | 6 | 0.0 | 0.0 | 100 |
| 240 | 1496 | 49.9 | 2 | 5 | 6 | 0.0 | 0.0 | 100 |
| 270 | 1500 | 50.0 | 2 | 5 | 7 | 0.0 | 0.0 | 100 |
| 300 | 1482 | 49.4 | 2 | 5 | 7 | 0.0 | 0.0 | 100 |
| 330 | 1487 | 49.6 | 2 | 5 | 7 | 0.0 | 0.0 | 100 |
| 360 | 1497 | 49.9 | 2 | 6 | 7 | 0.0 | 0.0 | 100 |
| 390 | 1408 | 46.9 | 2 | 5 | 6 | 0.0 | 0.0 | 100 |

### Tài nguyên (toàn run)

```json
{
 "backend": {
  "samples": 446,
  "pid": "12128",
  "cpu_pct_1core_avg": 9.0,
  "cpu_pct_1core_max": 117.7,
  "working_set_mb_max": 86.5,
  "private_mb_first": 54.16,
  "private_mb_last": 101.89,
  "private_mb_max": 101.89,
  "threads_max": 16
 },
 "jmeter_jvm": {
  "samples": 422,
  "pid": "22828",
  "cpu_pct_1core_avg": 9.2,
  "cpu_pct_1core_max": 230.0,
  "working_set_mb_max": 698.45,
  "private_mb_first": 1163.42,
  "private_mb_last": 1212.25,
  "private_mb_max": 1258.38,
  "threads_max": 140
 },
 "machine": {
  "samples": 449,
  "cpu_total_avg": 12.6,
  "cpu_total_max": 78.6,
  "available_mb_min": 2679.0
 }
}
```

### Đối chiếu tiêu chí

| Tiêu chí | Giá trị đo | Kết quả |
|---|---|---|
| Error SUT toàn run < 1% (AIF tr.11) | 0.000% | ĐẠT |
| p95 mỗi label pha hold < 800 ms (AIF tr.9) | lớn nhất 05 POST /api/checkout = 6 ms | ĐẠT |
| p95 mỗi label ≤ max(3 × p95_calibration, 50 ms) — quyết định SV #8 | 01 4≤50; 02 3≤50; 03 3≤50; 04 2≤50; 05 6≤50; 06 3≤50 | ĐẠT |
| Throughput pha hold ≥ 45 req/s (đề xuất AI, SV chấp nhận) | 49.84 req/s | ĐẠT |
| Ổn định: p95 mỗi cửa sổ 30 s ≤ 3 × p95 pha hold | p95 hold 5 ms, cửa sổ lớn nhất 6 ms | ĐẠT |
