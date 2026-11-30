# Calibration P02b (hỗ trợ thiết kế Load — không phải run nộp)

Bản sao tóm tắt trong repo; dữ liệu thô ở `_tools/HW05/work/p02b-calibration/` (ngoài repo): `p02b_calibration.jmx` + `gen_calib_jmx.py`, `run/calibration.jtl` (19 488 dòng), `run/dashboard/`, `run/backend-monitor.csv`, `run/machine-cpu.csv`, `run/jmeter-console.txt`, `run/jmeter.log`, `calib_steps.py`.

- `reset-log.txt` — các bước reset SUT trước calibration (2026-11-30 17:57–17:59).
- `steps.md` — bảng theo bậc 25/50/100/200/300 VU (`calib_steps.py`).
- `stats-window30.md` — `jtl_stats.py --exclude-prefix S0 --window 30` (skill `api-performance-testing-jmeter`).

`run/jmeter-monitor.csv` không dùng: bám nhầm tiến trình java launcher, không phải JVM chạy tải.
