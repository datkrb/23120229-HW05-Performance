# Stress — tóm tắt sơ bộ (số liệu chuẩn từ script, chưa phải Task 2 "AI analysis")

Run chính thức `plans/23120229_Stress_20261130.jmx` với `-Jneg_login=1` (các tham số khác mặc định: 6 bậc 50→400 VU × 60 s + hạ tải 60 s về 50 VU, think 200–500 ms), 2026-11-30 21:22:17 → 21:29:29 (+07:00), Java 24.0.1, JMeter 5.6.3, cắm điện. Reset trước `reset-before.txt` (backend PID 2916); sau `reset-after.txt` — **thực hiện 2026-12-01 07:57–07:58**, sau khi máy khởi động lại lúc 07:55 (chat B tạm dừng trước khi kịp reset; ghi rõ trong log). Dashboard `html-report/` (lọc `^0[1-6] .*`). Lệnh: `run-info.md`.

Tái lập: `python -I _tools/HW05/summarize_run.py stress HW05/results/23120229_Stress_20261130` (dùng `jtl_stats`/hàm của skill; bậc = cửa sổ [bắt đầu bậc + 15 s, + 60 s) tính từ mẫu workflow đầu).

## Kết luận (theo tiêu chí S5/S6 sinh viên đã duyệt)

- **Không có lỗi** ở mọi bậc: 163 427 mẫu workflow, lỗi SUT 0, lỗi phía JMeter (`Non HTTP response code`) 0 — kể cả ở 400 VU. Kiểu hỏng quan sát được: **chậm dần, throughput đứng rồi giảm**, không lỗi/không crash (backend cùng PID 2916 suốt run, 445 mẫu monitor).
- **Knee theo quy tắc S5:** bậc 2 (100 VU) — p95 tổng 6 → 13 ms (≥ 2×) dù req/s tăng tuyến tính (+98% khi VU +100%). Quy tắc "p95 ≥ 2× bậc trước" quá nhạy khi p95 chỉ vài ms (chênh 7 ms) — **ghi nhận là điểm yếu của tiêu chí AI đề xuất**, không tự đổi tiêu chí. Theo nhánh throughput của cùng quy tắc: bậc 5 (300 VU) req/s chỉ +24.9% khi VU +50% (< 25%), p95 33 → 344 ms (10×) → đây là **điểm uốn rõ về hành vi**. Bậc 6 (400 VU) req/s giảm 681.9 → 585.2.
- **Điểm gãy (error ≥ 1% hoặc p95 label ≥ 800 ms):** bậc 6 (400 VU) — p95 label lớn nhất 883 ms (`06 my-orders`), 842 ms (`01 login`), p95 tổng 806 ms; error 0%.
- **Max stable load (trước knee hành vi, p95 ≤ 50 ms):** bậc 4 (200 VU) ≈ **546 req/s**, p95 tổng 33 ms, CPU backend trung bình 97.6% một core → backend Node.js (một luồng) chạm trần một core quanh mức này. Ngoại suy P02b (~470 req/s) thấp hơn thực đo ~16%.
- **Phục hồi:** ĐẠT — pha hạ tải (50 VU) p95 10 ms ≤ 2 × 6 ms (bậc 1), error 0.
- **S6 (dừng sớm):** không điều kiện nào xảy ra — CPU máy tối đa 78.6% (0 mẫu liên tiếp ≥ 95%), RAM trống tối thiểu 1 805 MB, error 0. (Watcher tự động `s6_watch.py` **không chạy** ở run này vì khởi động trước khi thư mục run tồn tại; đối chiếu S6 làm sau run từ `monitor-machine.csv`.)
- **Load generator:** JVM JMeter (PID 10736) CPU trung bình 30.5% một core, tối đa 348.6%, 443 thread, Working Set tối đa 899 MB; CPU máy trung bình ở các bậc cao 26–27% → JMeter chưa là nút thắt; nút thắt là CPU một core của backend.
- **Bộ nhớ backend:** Private Bytes 53.8 MB đầu → tối đa 149.1 MB ở bậc 6 → 69.7 MB cuối (sau hạ tải, có GC).

## Lockout và reset (đề tr.5)

- Neg-login bật (2 thread, 10 user `perf_neg01..10`): 326 mẫu `N`, mọi mẫu `success=true` theo assertion. Lần đầu mỗi user: N1 401 → N2 401 → **N3 403** → N4 403 (mẫu đầu 21:22:30.569) → khóa sau **2** lần sai (SRS FR-02: 3 lần, 30 s) — khớp bug candidate P00. Phân bố mã: N1 401×22/403×60, N2 401×10/403×72, N3 403×81, N4 403×81.
- Reset sau run (`reset-after.txt`): không kiểm được "còn khóa" bằng đăng nhập đúng (quá 180 s và backend dừng do máy khởi động lại) → bằng chứng lockout lấy từ `.jtl` như trên; `reset_sut.ps1` (backend PID 11848, 2026-12-01 07:58:02, 5 sản phẩm) → đăng ký lại `perf_neg01` → đăng nhập đúng **200**.

## Số liệu chuẩn (stress)

Nguồn `23120229_Stress_20261130.jtl` (29,298,184 byte): 164,363 mẫu = 610 `S0` + 326 `N` + 163,427 workflow; t0 = mẫu workflow đầu (2026-11-30T21:22:27.784000+07:00), kéo dài 419.8 s. Lỗi workflow: SUT 0, phía JMeter (`Non HTTP response code`) 0. Percentile nearest-rank, ms.

### Toàn run (loại `S0`, `N`)

| label | n | err_pct | err_sut_pct | err_nonhttp_pct | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 27391 | 0.0 | 0.0 | 0.0 | 117.0 | 1 | 10 | 453 | 607 | 861 | 1309 | 65.26 |
| 02 GET /api/products?search | 27279 | 0.0 | 0.0 | 0.0 | 88.1 | 0 | 9 | 313 | 491 | 792 | 1286 | 65.05 |
| 03 GET /api/products/:id | 27222 | 0.0 | 0.0 | 0.0 | 81.4 | 0 | 9 | 287 | 463 | 713 | 1307 | 65.11 |
| 04 POST /api/cart | 27201 | 0.0 | 0.0 | 0.0 | 37.4 | 0 | 3 | 136 | 208 | 315 | 638 | 65.1 |
| 05 POST /api/checkout | 27186 | 0.0 | 0.0 | 0.0 | 121.7 | 3 | 12 | 471 | 608 | 834 | 1313 | 65.1 |
| 06 GET /api/orders/my-orders | 27148 | 0.0 | 0.0 | 0.0 | 135.8 | 1 | 11 | 531 | 694 | 908 | 1304 | 65.07 |
| TOTAL | 163427 | 0.0 | 0.0 | 0.0 | 96.9 | 0 | 9 | 370 | 546 | 825 | 1313 | 389.32 |

### Theo bậc (cửa sổ [bắt đầu bậc + 15 s, + 60 s))

| bậc | window | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | p95_01 | p95_02 | p95_03 | p95_04 | p95_05 | p95_06 | backend_cpu_avg | backend_private_max | jvm_cpu_avg | machine_cpu_avg | machine_cpu_max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (50 VU) | 15–60 | 6329 | 140.6 | 2 | 6 | 21 | 0.0 | 0.0 | 5 | 5 | 4 | 3 | 7 | 5 | 29.9 | 102.62 | 29.3 | 15.3 | 27.7 |
| 2 (100 VU) | 75–120 | 12528 | 278.4 | 3 | 13 | 131 | 0.0 | 0.0 | 12 | 12 | 13 | 5 | 19 | 14 | 60.0 | 104.58 | 20.5 | 33.0 | 78.6 |
| 3 (150 VU) | 135–180 | 18793 | 417.6 | 3 | 24 | 168 | 0.0 | 0.0 | 26 | 28 | 39 | 6 | 29 | 49 | 78.2 | 106.56 | 27.5 | 26.0 | 42.5 |
| 4 (200 VU) | 195–240 | 24574 | 546.1 | 5 | 33 | 313 | 0.0 | 0.0 | 55 | 46 | 61 | 9 | 74 | 32 | 97.6 | 114.56 | 33.4 | 26.4 | 42.5 |
| 5 (300 VU) | 255–300 | 30686 | 681.9 | 41 | 344 | 613 | 0.0 | 0.0 | 347 | 337 | 355 | 161 | 414 | 432 | 119.6 | 140.84 | 37.8 | 27.1 | 49.6 |
| 6 (400 VU) | 315–360 | 26333 | 585.2 | 259 | 806 | 914 | 0.0 | 0.0 | 842 | 764 | 692 | 299 | 806 | 883 | 116.2 | 148.04 | 31.2 | 26.8 | 54.7 |
| hạ tải (50 VU) | 375–420 | 6280 | 139.6 | 3 | 10 | 68 | 0.0 | 0.0 | 8 | 7 | 8 | 3 | 11 | 12 | 37.7 | 147.48 | 8.5 | 15.7 | 33.0 |

### Cửa sổ 10 s

| t_start_s | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | max_threads |
|---|---|---|---|---|---|---|---|---|
| 0 | 733 | 73.3 | 3 | 7 | 91 | 0.0 | 0.0 | 52 |
| 10 | 1420 | 142.0 | 2 | 6 | 61 | 0.0 | 0.0 | 52 |
| 20 | 1408 | 140.8 | 2 | 6 | 10 | 0.0 | 0.0 | 52 |
| 30 | 1401 | 140.1 | 2 | 6 | 9 | 0.0 | 0.0 | 52 |
| 40 | 1406 | 140.6 | 2 | 6 | 28 | 0.0 | 0.0 | 52 |
| 50 | 1407 | 140.7 | 2 | 6 | 9 | 0.0 | 0.0 | 54 |
| 60 | 2141 | 214.1 | 2 | 7 | 41 | 0.0 | 0.0 | 102 |
| 70 | 2804 | 280.4 | 2 | 8 | 102 | 0.0 | 0.0 | 102 |
| 80 | 2794 | 279.4 | 3 | 12 | 144 | 0.0 | 0.0 | 102 |
| 90 | 2797 | 279.7 | 3 | 12 | 94 | 0.0 | 0.0 | 102 |
| 100 | 2744 | 274.4 | 3 | 17 | 228 | 0.0 | 0.0 | 102 |
| 110 | 2810 | 281.0 | 3 | 13 | 83 | 0.0 | 0.0 | 103 |
| 120 | 3551 | 355.1 | 3 | 8 | 24 | 0.0 | 0.0 | 152 |
| 130 | 4187 | 418.7 | 3 | 12 | 133 | 0.0 | 0.0 | 152 |
| 140 | 4177 | 417.7 | 3 | 17 | 160 | 0.0 | 0.0 | 152 |
| 150 | 4203 | 420.3 | 3 | 11 | 179 | 0.0 | 0.0 | 152 |
| 160 | 4140 | 414.0 | 4 | 34 | 204 | 0.0 | 0.0 | 152 |
| 170 | 4160 | 416.0 | 4 | 56 | 175 | 0.0 | 0.0 | 153 |
| 180 | 4821 | 482.1 | 5 | 46 | 234 | 0.0 | 0.0 | 202 |
| 190 | 5402 | 540.2 | 6 | 70 | 313 | 0.0 | 0.0 | 202 |
| 200 | 5561 | 556.1 | 7 | 47 | 589 | 0.0 | 0.0 | 202 |
| 210 | 5314 | 531.4 | 4 | 18 | 188 | 0.0 | 0.0 | 202 |
| 220 | 5550 | 555.0 | 5 | 20 | 206 | 0.0 | 0.0 | 202 |
| 230 | 5466 | 546.6 | 5 | 93 | 242 | 0.0 | 0.0 | 203 |
| 240 | 6450 | 645.0 | 9 | 268 | 434 | 0.0 | 0.0 | 302 |
| 250 | 7674 | 767.4 | 22 | 135 | 431 | 0.0 | 0.0 | 302 |
| 260 | 7834 | 783.4 | 25 | 78 | 307 | 0.0 | 0.0 | 302 |
| 270 | 7134 | 713.4 | 42 | 276 | 468 | 0.0 | 0.0 | 302 |
| 280 | 6355 | 635.5 | 77 | 311 | 666 | 0.0 | 0.0 | 302 |
| 290 | 5631 | 563.1 | 157 | 534 | 967 | 0.0 | 0.0 | 312 |
| 300 | 4969 | 496.9 | 331 | 530 | 763 | 0.0 | 0.0 | 402 |
| 310 | 5005 | 500.5 | 407 | 1012 | 1229 | 0.0 | 0.0 | 402 |
| 320 | 6215 | 621.5 | 245 | 625 | 715 | 0.0 | 0.0 | 402 |
| 330 | 5898 | 589.8 | 262 | 756 | 874 | 0.0 | 0.0 | 402 |
| 340 | 6008 | 600.8 | 205 | 835 | 940 | 0.0 | 0.0 | 402 |
| 350 | 5523 | 552.3 | 284 | 887 | 956 | 0.0 | 0.0 | 402 |
| 360 | 1333 | 133.3 | 3 | 64 | 328 | 0.0 | 0.0 | 135 |
| 370 | 1425 | 142.5 | 3 | 10 | 29 | 0.0 | 0.0 | 52 |
| 380 | 1381 | 138.1 | 3 | 10 | 60 | 0.0 | 0.0 | 52 |
| 390 | 1414 | 141.4 | 3 | 10 | 56 | 0.0 | 0.0 | 52 |
| 400 | 1401 | 140.1 | 3 | 10 | 73 | 0.0 | 0.0 | 52 |
| 410 | 1380 | 138.0 | 2 | 9 | 39 | 0.0 | 0.0 | 52 |

### Neg-login (lockout)

| label | n | codes | success_false |
|---|---|---|---|
| N1 POST /api/login (wrong #1) | 82 | {'401': 22, '403': 60} | 0 |
| N2 POST /api/login (wrong #2) | 82 | {'401': 10, '403': 72} | 0 |
| N3 POST /api/login (wrong #3) | 81 | {'403': 81} | 0 |
| N4 POST /api/login (correct after 3 wrong) | 81 | {'403': 81} | 0 |

8 mẫu N đầu tiên (thời điểm, thread, label, mã):

- 2026-11-30T21:22:30.569+07:00 Neg login - lockout probe (only if neg_login=1) 7-1 N1 401
- 2026-11-30T21:22:31.294+07:00 Neg login - lockout probe (only if neg_login=1) 7-2 N1 401
- 2026-11-30T21:22:32.718+07:00 Neg login - lockout probe (only if neg_login=1) 7-1 N2 401
- 2026-11-30T21:22:34.075+07:00 Neg login - lockout probe (only if neg_login=1) 7-2 N2 401
- 2026-11-30T21:22:35.356+07:00 Neg login - lockout probe (only if neg_login=1) 7-1 N3 403
- 2026-11-30T21:22:36.223+07:00 Neg login - lockout probe (only if neg_login=1) 7-2 N3 403
- 2026-11-30T21:22:37.663+07:00 Neg login - lockout probe (only if neg_login=1) 7-1 N4 403
- 2026-11-30T21:22:39.005+07:00 Neg login - lockout probe (only if neg_login=1) 7-2 N4 403

### Tài nguyên (toàn run)

```json
{
 "backend": {
  "samples": 445,
  "pid": "2916",
  "cpu_pct_1core_avg": 71.1,
  "cpu_pct_1core_max": 143.7,
  "working_set_mb_max": 138.61,
  "private_mb_first": 53.76,
  "private_mb_last": 69.67,
  "private_mb_max": 149.14,
  "threads_max": 16
 },
 "jmeter_jvm": {
  "samples": 422,
  "pid": "10736",
  "cpu_pct_1core_avg": 30.5,
  "cpu_pct_1core_max": 348.6,
  "working_set_mb_max": 899.35,
  "private_mb_first": 1164.46,
  "private_mb_last": 1228.95,
  "private_mb_max": 1306.72,
  "threads_max": 443
 },
 "machine": {
  "samples": 449,
  "cpu_total_avg": 24.5,
  "cpu_total_max": 78.6,
  "available_mb_min": 1805.0
 }
}
```

### Đối chiếu tiêu chí

| Tiêu chí | Giá trị đo | Kết quả |
|---|---|---|
| Knee: bậc đầu có p95 ≥ 2× bậc trước hoặc req/s tăng < 50% mức tăng VU (S5) | p95 6→13 ms, req/s 140.6→278.4 (+98% khi VU +100%) | ghi nhận |
| Điểm gãy: bậc đầu có error ≥ 1% hoặc p95 label ≥ 800 ms (S5) | 6 (400 VU): error SUT 0.0% + JMeter 0.0%, p95 label lớn nhất 883 ms | ghi nhận |
| Phục hồi: pha hạ tải p95 ≤ 2× bậc 1 và error SUT = 0 (S5) | p95 hạ tải 10 ms vs bậc 1 6 ms, error SUT 0.0% | ĐẠT |
