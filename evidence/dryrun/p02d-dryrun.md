# P02d — Dry-run xác nhận sửa khách quan (không phải run nộp)

Plan `plans/23120229_Load_20261130.jmx` sau commit fa47735; JMeter 5.6.3 non-GUI, Java 24.0.1; 2026-11-30 18:25–18:27 (+07:00). Thô: `_tools/HW05/work/p02d-dryrun/`.

| Lượt | Reset | Dữ liệu | Tham số | Kết quả |
|---|---|---|---|---|
| pos | có (`reset-log.txt`, `reset_sut.ps1`: backend PID 20800 khởi động 18:25:08, 5 SP) | `HW05/data` (mặc định `../data`) | 2 VU, ramp 2, 30 s, `-e -o` | 630 mẫu (600 `S0` + 30 workflow, đủ 6 label), **0 lỗi**, `jmeter.log` 0 ERROR; `A price is integer` đạt với giá chuỗi (id 2, 4) và số (id 1, 3, 5) |
| neg | không (user riêng `p02c_neg_vu*`) | `_tools/HW05/work/p02c-dryrun/data-neg` (âm cố ý) | 2 VU, 20 s | 22 mẫu, 7 lỗi; **`failureMessage` có đủ**: search `iPhone` → "search: expected [] for keyword [iPhone] but got a non-empty array"; detail `/999` → "Test failed: text expected to contain /"name":"[^"]+"/" (`neg/failures.txt`) |
| report lọc | — | `pos/dryrun-pos.jtl` | `jmeter -g … -Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` | Total dashboard 630 mẫu (gồm `S0`, p95 14 ms) → 30 mẫu workflow (p95 7.45 ms), không còn label `S0` |

So với P02c (`neg/` lượt 6): cùng dữ liệu âm, trước đây `failureMessage` của search trống.
