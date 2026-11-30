Nguồn `pos/dryrun-pos.jtl`; loại ['S0', 'N']; cửa sổ 10 s; percentile nearest-rank; t tính từ mẫu đầu tiên còn lại.

- Baseline [20, 38) s: n=36, p95=7 ms, error=0.0%
- Ngưỡng phục hồi: p95 ≤ 17 ms (max(2×p95_base, p95_base+10)), error ≤ 1%; cần 3 cửa sổ liên tiếp
- Đỉnh (theo dữ liệu thread 'Spike peak'): [38.4, 67.9) s; p95 trong đỉnh = 7 ms; bắt đầu suy giảm = None
- **Recovery time = 2.1 s** (phục hồi tại t = 70; độ phân giải = cửa sổ 10 s)

| t_start_s | n | p95 | err% | req/s | đạt ngưỡng |
|---|---|---|---|---|---|
| 0 | 18 | 8 | 0.0 | 1.8 | ✓ |
| 10 | 20 | 7 | 0.0 | 2.0 | ✓ |
| 20 | 18 | 7 | 0.0 | 1.8 | ✓ |
| 30 | 51 | 7 | 0.0 | 5.1 | ✓ |
| 40 | 349 | 7 | 0.0 | 34.9 | ✓ |
| 50 | 350 | 7 | 0.0 | 35.0 | ✓ |
| 60 | 290 | 7 | 0.0 | 29.0 | ✓ |
| 70 | 19 | 8 | 0.0 | 1.9 | ✓ |
| 80 | 20 | 6 | 0.0 | 2.0 | ✓ |
| 90 | 18 | 7 | 0.0 | 1.8 | ✓ |
| 100 | 21 | 7 | 0.0 | 2.1 | ✓ |
| 110 | 15 | 5 | 0.0 | 1.5 | ✓ |
