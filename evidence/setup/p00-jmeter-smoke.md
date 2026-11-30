# P00 — Cài JMeter và smoke hạ tầng (1 VU)

Bản ghi trong repo cho bằng chứng ở `_tools/HW05/work/` (ngoài repo). Smoke **không** phải test plan nộp.

## Cài JMeter

- Nguồn: `https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.6.3.zip` + `apache-jmeter-5.6.3.zip.sha512` (tải 2026-11-30 16:15–17:06, +07:00).
- `sha512sum -c apache-jmeter-5.6.3.zip.sha512` → `apache-jmeter-5.6.3.zip: OK`.
- SHA-512: `387fadca903ee0aa30e3f2115fdfedb3898b102e6b9fe7cc3942703094bd2e65b235df2b0c6d0d3248e74c9a7950a36e42625fd74425368342c12e40b0163076` (zip 90 631 635 byte).
- Giải nén: `D:\KI7\tools\apache-jmeter-5.6.3`; zip giữ ở `D:\KI7\tools\_downloads\jmeter-5.6.3\`.
- `jmeter.bat --version` → banner `5.6.3`, Copyright 1999-2024 (đầy đủ: `_tools/HW05/work/jmeter-version.txt`). Chạy bằng Java 24.0.1 trong PATH; có cảnh báo `sun.misc.Unsafe` deprecated từ xstream và log4j "package scanning" — không ảnh hưởng chạy. Không cài plugin.

## Smoke 1 VU

Plan `_tools/HW05/work/smoke/p00_infra_smoke.jmx` (setUp đăng ký user CSV → 6 request workflow, CSV `users.csv` + `keywords.csv`, JSON extractor token/pid/orderId, assertion status/JSON/nội dung). Lệnh (tại `_tools/HW05/work/smoke`):

```
jmeter.bat -n -t p00_infra_smoke.jmx -Jdatadir=data -Jloops=20 -Jthreads=1 -Jthink=200 -l run-1vu\p00_smoke_1vu.jtl -j run-1vu\jmeter.log -e -o run-1vu\dashboard
```

Console: `summary = 122 in 00:00:27 = 4.6/s Avg: 5 Min: 3 Max: 45 Err: 0 (0.00%)`. Kết quả: `_tools/HW05/work/smoke/run-1vu/` (`p00_smoke_1vu.jtl`, `dashboard/index.html`, `jmeter.log`, `baseline-1vu.md`). Bảng dưới tính bằng `_tools/HW05/jtl_stats.py` từ raw `.jtl` (từ P01 thay bằng `_tools/skills/api-performance-testing-jmeter/scripts/jtl_stats.py`, cho cùng số liệu — xem `_tools/HW05/work/p01-skill-check/RESULTS.md` T1).

## Baseline 1 VU (ms, nearest-rank, loại sampler setUp `S0`)

| label | n | err% | avg | min | p50 | p90 | p95 | p99 | max | rps |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 20 | 0.0 | 4.8 | 3 | 4 | 6 | 7 | 8 | 8 | 0.8 |
| 02 GET /api/products?search | 20 | 0.0 | 4.1 | 3 | 4 | 5 | 5 | 6 | 6 | 0.8 |
| 03 GET /api/products/:id | 20 | 0.0 | 4.0 | 3 | 4 | 5 | 6 | 7 | 7 | 0.8 |
| 04 POST /api/cart | 20 | 0.0 | 4.3 | 3 | 4 | 6 | 7 | 7 | 7 | 0.8 |
| 05 POST /api/checkout | 20 | 0.0 | 8.4 | 6 | 9 | 10 | 10 | 11 | 11 | 0.8 |
| 06 GET /api/orders/my-orders | 20 | 0.0 | 4.4 | 3 | 4 | 5 | 5 | 6 | 6 | 0.8 |
| TOTAL | 120 | 0.0 | 5.0 | 3 | 4 | 8 | 9 | 10 | 11 | 4.61 |

## Đối chiếu HTML dashboard (`dashboard/statistics.json`)

| label | p95 script | p95 dashboard | ghi chú |
|---|---|---|---|
| 01 login | 7 | 7.95 | dashboard nội suy percentile → số lẻ ở mẫu nhỏ |
| 05 checkout | 10 | 10.95 | |
| TOTAL | 9 (120 sample) | 9.0 (122 sample, **gồm** 2 sample setUp) | Total dashboard gồm setUp → p99 37.18 ms, avg 5.3 |

Lưu ý cho các bước sau: khi đối chiếu số (Task 2) phải nêu rõ thuật toán percentile và việc có/không gồm sampler setUp. Baseline chỉ có 20 mẫu/label, 1 VU, think 200 ms; SUT và JMeter cùng máy.
