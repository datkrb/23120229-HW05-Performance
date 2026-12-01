# Ngưỡng endurance — so sánh soak 100 VU và 150 VU

Số liệu chuẩn từ script `soak_trend.py` của skill `api-performance-testing-jmeter` (chưa phải Task 2 "AI analysis"). Lập bởi AI (chat B) ngày 2026-12-01, P05c. Định nghĩa ổn định K4 (`design/soak.md` §4): mọi cửa sổ 60 s có error SUT < 1%, **và** trung vị p95 nửa sau ≤ 1.5 × nửa đầu, **và** req/s nửa sau ≥ 95% nửa đầu. Pha phân tích [120, 900) s; cùng plan `plans/23120229_Soak_20261201.jmx`, think 200–500 ms, reset trước mỗi run.

## Bảng so sánh

| Chỉ số | Soak 100 VU (`results/23120229_Soak_20261201-100vu/`) | Soak 150 VU (`results/23120229_Soak_20261201/`) |
|---|---|---|
| Khởi chạy | Sinh viên, 2026-12-01 09:11:46–09:26:56 (script AI soạn) | Chat B, 2026-12-01 08:39:31–08:54:42 |
| Mẫu workflow / lỗi SUT / lỗi JMeter | 238 007 / 0 / 0 | 339 148 / 0 / 0 |
| req/s trung bình pha | **273.2** | 387.6 |
| req/s nửa đầu → nửa sau | 274.6 → 272.2 (99.1%, đạt) | 402.8 → 372.3 (92.4%, **không đạt**) |
| p95 cửa sổ đầu → lớn nhất → cuối | 14 → 32 → 26 ms | 29 → 267 → 267 ms |
| Trung vị p95 nửa đầu → nửa sau | 15.5 → 25.5 ms (1.65×, **không đạt**) | 38 → 155.5 ms (4.1×, **không đạt**) |
| Độ dốc p95 (hồi quy) | +1.42 ms/phút (R² 0.903) | +17.2 ms/phút (R² 0.876) |
| p95 toàn pha | 23 ms | 135 ms |
| Ổn định theo K4 | **Không** — tới t = 480 s (274.6 req/s) | **Không** — tới t = 300 s (408.2 req/s) |
| Private Bytes backend: đầu → cuối pha, max | 103.4 → 111.7 MB, max **113.05 MB** | 105.9 → 119.0 MB, max **119.45 MB** |
| Độ dốc Private / Working Set | +0.48 / +0.62 MB/phút | +0.84 / +1.09 MB/phút |
| CPU backend tb / max (% một core) | 59.0 / 120.1 | 87.3 / 128.8 |
| CPU máy tb / max; RAM trống min | 19.0% / 75.7%; 3 046 MB | 19.6% / 78.4%; 3 561 MB |
| JVM JMeter CPU tb | 15.7% | 21.8% |
| Số đơn tích lũy (cuối khoảng 120 s) | 9 603 → 15 081 → 20 600 → 26 029 → 31 445 → 36 890 → 39 641 | 14 185 → 22 338 → 30 272 → 38 011 → 45 650 → 53 056 → 56 503 |
| Bytes `06 my-orders` tb theo khoảng 120 s | 2 529 → 4 270 → 6 021 → 7 763 → 9 487 → 11 217 → 12 517 | 3 570 → 6 152 → 8 714 → 11 204 → 13 650 → 16 049 → 17 769 |

## Kết luận (theo K4 — định nghĩa AI đề xuất, **sinh viên chưa duyệt**)

> **Đính chính P08 (2026-12-01, chat B):** tiêu đề bản P05c ghi "theo K4, đã duyệt" là **sai**. Ô K4 (và K1–K3, K7) trong `review/soak-human-review.md` vẫn trống; sinh viên mới quyết định K5, K6. Kết luận dưới đây vẫn đúng **theo định nghĩa K4**, nhưng chờ sinh viên chọn ở K4/K7.

- **Max stable RPS 15 phút theo K4: chưa chứng minh được ở cả hai mức đã chạy.** Cả 100 VU và 150 VU đều không đạt điều kiện xu hướng p95; 150 VU còn không đạt điều kiện throughput.
- **Cận đã đo:**
  - **≈ 274.6 req/s ổn định ~6 phút** (100 VU, tới t = 480 s); **≈ 408 req/s ổn định ~3 phút** (150 VU, tới t = 300 s).
  - **49.5 req/s ổn định 5 phút** (Load, cùng tiêu chí trên pha hold).
  - Ở 100 VU, sau 15 phút throughput vẫn giữ 272–277 req/s, error 0, p95 ≤ 32 ms — suy giảm chỉ ở mức +1.4 ms/phút; ở 150 VU suy giảm nhanh (+17.2 ms/phút) và throughput giảm 7.6%.
- **Memory ceiling (backend node):** cao nhất **119.45 MB Private Bytes** (150 VU; 100 VU: 113.05 MB), độ dốc +0.84 MB/phút (150 VU) / +0.48 MB/phút (100 VU). Tăng chậm, tỉ lệ với tải; trong 15 phút chưa đủ để kết luận rò rỉ.
- **Nút thắt:** CPU một core của backend (Node.js); load generator không phải nút thắt (CPU máy ≤ 78%, JVM ≤ 22% tb).
- **Ghi nhận (dữ liệu, chưa kết luận nguyên nhân):** ở cả hai mức, p95 của **mọi** label tăng theo thời gian, song song với số đơn tích lũy và kích thước response `06 my-orders`. Ở cùng một số đơn tích lũy (~38–40 nghìn: 100 VU cuối run, 150 VU khoảng t ≈ 600 s), p95 cửa sổ là 26–32 ms (100 VU) vs 155 ms (150 VU) → tải đồng thời và dữ liệu tích lũy cùng góp phần; chưa tách được bằng dữ liệu hiện có. Phân tích nguyên nhân để Task 2 (P06).

## Đọc khác cần sinh viên quyết định (K7)

Tiêu chí K4 là tương đối (1.5×) nên nhạy khi p95 nhỏ: ở 100 VU p95 chỉ tăng từ ~15 lên ~26 ms (+11 ms) đã "không đạt". Nếu sinh viên muốn kết luận theo ngưỡng tuyệt đối đã duyệt cho Load (#8: p95 ≤ 50 ms) thì 100 VU **giữ p95 ≤ 32 ms suốt 15 phút ở 273 req/s**. AI **không** đổi tiêu chí; hai cách đọc được trình bày để sinh viên chọn ở `review/soak-human-review.md` K7.

## Tái lập

```
python -I <skill>/scripts/soak_trend.py results/23120229_Soak_20261201-100vu/23120229_Soak_20261201-100vu.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor results/23120229_Soak_20261201-100vu/monitor-backend.csv
python -I <skill>/scripts/soak_trend.py results/23120229_Soak_20261201/23120229_Soak_20261201.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor results/23120229_Soak_20261201/monitor-backend.csv
```

(`.jtl` soak qua Git LFS — clone xong chạy `git lfs pull`.) Số đơn tích lũy = số mẫu `05 POST /api/checkout` thành công trước mốc; bytes `06` = cột `bytes` của `.jtl`.
