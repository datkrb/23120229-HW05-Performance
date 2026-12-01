# Soak/endurance — phân tích ngưỡng (số liệu chuẩn từ script, chưa phải Task 2 "AI analysis")

Run chính thức `plans/23120229_Soak_20261201.jmx` (mặc định: 150 VU, ramp 60 s, 900 s, think 200–500 ms), 2026-12-01 08:39:31 → 08:54:42 (+07:00, 911.2 s, exit 0), Java 24.0.1, JMeter 5.6.3, cắm điện. Reset trước `reset-before.txt` (backend PID 24064), sau `reset-after.txt` (PID 22788). Watcher S6 chạy (`s6-watch.log`: 189 lần kiểm, không kích hoạt). Dashboard `html-report/` (lọc `^0[1-6] .*`). Lệnh: `run-info.md`.

`.jtl` raw: 339 748 mẫu (600 `S0` + 339 148 workflow), **57.7 MB** — vượt ngưỡng ~50 MB nên **chưa commit vào git** (giữ trên đĩa, chờ quyết định — xem checkpoint P05).

> **Cập nhật P08 (2026-12-01, chat B):** hai câu "chưa commit vào git" và "chưa chạy" (100 VU) dưới đây đã cũ. `.jtl` này đã được commit qua **Git LFS** (K6, P05b), còn run **100 VU** đã chạy ở `results/23120229_Soak_20261201-100vu/` (K5, sinh viên khởi chạy). Kết luận chung về ngưỡng: `results/soak-threshold.md`. Nội dung gốc bên dưới giữ nguyên để truy vết.

Tái lập:

```
python -I <skill>/scripts/soak_trend.py 23120229_Soak_20261201.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor monitor-backend.csv --md soak-trend.md --json soak-trend.json
```

(pha ổn định [120, 900) s = bỏ ramp 60 s + 60 s làm nóng; t tính từ mẫu workflow đầu; cửa sổ 60 s; ngưỡng ổn định theo `design/soak.md` §4.)

## Kết luận

- **Lỗi:** 0 lỗi SUT, 0 lỗi phía JMeter ở mọi cửa sổ.
- **Mức 150 VU (~404 req/s đầu pha) KHÔNG bền vững trong 15 phút:** trung vị p95 cửa sổ 60 s nửa đầu 38 ms → nửa sau 155.5 ms (> 1.5×); hồi quy p95 **+17.2 ms/phút** (R² 0.876); p95 cửa sổ 26 ms (t = 180 s) → 267 ms (t = 840 s); throughput nửa đầu 402.8 → nửa sau 372.3 req/s (< 95%), cửa sổ cuối 342.9 req/s. Không có lỗi — kiểu suy giảm là **chậm dần**.
- **Max stable RPS (định nghĩa §4):** ở mức này **không xác định** cho 15 phút; ổn định (p95 ≤ 1.5 × 26 ms và error < 1%) chỉ tới **t = 300 s**, req/s trung bình đến đó **408.2 req/s** (~3 phút giữ tải). Cận đã đo: ổn định ở **49.5 req/s** (Load, 5 phút hold, `soak_trend.py` trên run Load: p95 5 → 5 ms, đạt cả 3 điều kiện) và **không** ổn định ở ~388 req/s trung bình (soak này) → ngưỡng bền vững 15 phút nằm giữa hai mức; cần thêm một mức (đề xuất 100 VU ≈ 280 req/s) để thu hẹp — **chưa chạy** (xem checklist K5).
- **Memory ceiling (backend node, PID 24064):** Private Bytes tối đa **119.45 MB** (đầu pha 105.9 → cuối 119.0 MB), độ dốc **+0.84 MB/phút** (R² 0.919); Working Set tối đa **109.0 MB** (+1.09 MB/phút). Tăng chậm, tuyến tính trong 13 phút — **không đủ dữ liệu để gọi là rò rỉ** (giỏ in-memory D2 tăng theo số lần thêm giỏ là nguồn tăng đã biết).
- **CPU:** backend trung bình 87.3% một core (tối đa 128.8%); CPU máy trung bình 19.6% / tối đa 78.4%; RAM trống tối thiểu 3 561 MB; JVM JMeter CPU trung bình 21.8% một core, Private ~1.24 GB phẳng (+1.1 MB/phút) → load generator không phải nút thắt.
- **Ghi nhận đi kèm (dữ liệu, chưa kết luận nguyên nhân — để P06):** suy giảm xảy ra ở **mọi** label (p95 login 45 → 296 ms, search 51 → 256 ms, cart 10 → 93 ms) và song song với dữ liệu tích lũy: số đơn đã tạo ~14 200 (t ≈ 240 s) → ~56 500 (cuối run); response `06 my-orders` trung bình 3.6 KB → 17.8 KB theo từng khoảng 120 s.

Nguồn `23120229_Soak_20261201.jtl`; pha [120, 900) s từ mẫu đầu; cửa sổ 60 s; loại ['S0']; percentile nearest-rank (ms).

- Pha: 302304 mẫu, **387.6 req/s**, p95 135 ms
- p95 trung vị nửa đầu 38.0 ms → nửa sau 155.5 ms (ngưỡng ≤ 1.5×) → KHÔNG đạt; hồi quy 17.203 ms/phút (R² 0.876)
- req/s nửa đầu 402.8 → nửa sau 372.3 (ngưỡng ≥ 0.95×) → KHÔNG đạt
- error SUT < 1.0% ở mọi cửa sổ → đạt
- **Ổn định: KHÔNG**; max stable RPS = None; ổn định tới t = 300.0 s (p95 ref 3 cửa sổ đầu 26 ms); req/s tb tới đó 408.2
- Bộ nhớ process (PID 24064): Private 105.89 → 118.97 MB (max pha 119.45, max run 119.45); độ dốc **0.843 MB/phút** (R² 0.919); Working Set max 109.02 MB, dốc 1.087 MB/phút; CPU 87.3% tb / 128.8% max (một core)

| t_start_s | n | rps | p50 | p95 | p99 | err_sut_pct | err_nonhttp_pct | p95_01 | p95_02 | p95_03 | p95_04 | p95_05 | p95_06 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 120 | 24237 | 403.9 | 8 | 29 | 169 | 0.0 | 0.0 | 45 | 51 | 27 | 10 | 39 | 29 |
| 180 | 24272 | 404.5 | 8 | 26 | 164 | 0.0 | 0.0 | 27 | 26 | 27 | 9 | 30 | 35 |
| 240 | 24975 | 416.2 | 4 | 21 | 179 | 0.0 | 0.0 | 21 | 21 | 25 | 6 | 30 | 23 |
| 300 | 23971 | 399.5 | 11 | 53 | 191 | 0.0 | 0.0 | 49 | 74 | 58 | 16 | 84 | 87 |
| 360 | 23832 | 397.2 | 11 | 47 | 241 | 0.0 | 0.0 | 47 | 72 | 45 | 20 | 90 | 53 |
| 420 | 23728 | 395.5 | 13 | 72 | 228 | 0.0 | 0.0 | 115 | 85 | 94 | 25 | 89 | 87 |
| 480 | 23253 | 387.6 | 17 | 117 | 237 | 0.0 | 0.0 | 128 | 134 | 143 | 42 | 141 | 141 |
| 540 | 23174 | 386.2 | 19 | 119 | 238 | 0.0 | 0.0 | 125 | 137 | 132 | 43 | 136 | 130 |
| 600 | 22988 | 383.1 | 19 | 155 | 260 | 0.0 | 0.0 | 170 | 159 | 154 | 44 | 172 | 191 |
| 660 | 22861 | 381.0 | 22 | 135 | 270 | 0.0 | 0.0 | 143 | 153 | 145 | 52 | 152 | 143 |
| 720 | 22481 | 374.7 | 26 | 157 | 296 | 0.0 | 0.0 | 173 | 176 | 168 | 60 | 166 | 179 |
| 780 | 21958 | 366.0 | 36 | 156 | 281 | 0.0 | 0.0 | 178 | 168 | 169 | 64 | 151 | 175 |
| 840 | 20574 | 342.9 | 36 | 267 | 398 | 0.0 | 0.0 | 296 | 256 | 224 | 93 | 287 | 306 |
