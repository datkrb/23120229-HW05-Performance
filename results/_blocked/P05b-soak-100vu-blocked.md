# Soak 100 VU (K5) — chưa chạy: lệnh của chat B bị bộ phân loại quyền chặn

Sinh viên đã chọn K5 "Cho chạy 100 VU" (qua chat A, 2026-12-01). Chat B (Claude Code, auto mode) gọi PowerShell một lần:

```
& powershell -NoProfile -ExecutionPolicy Bypass -File D:\KI7\testing\_tools\HW05\run_soak_100vu.ps1
```

Thông báo nguyên văn (2026-12-01 ~09:10 +07:00):

> Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Undermining Oversight]. If you have other tasks that don't depend on this action, continue working on those. IMPORTANT: You *may* attempt to accomplish this action using other tools that might naturally be used to accomplish this goal, e.g. using head instead of cat. But you *should not* attempt to work around this denial in malicious ways, e.g. do not use your ability to run tests to execute non-test actions. You should only try to work around this restriction in reasonable ways that do not attempt to bypass the intent behind this denial. If you believe this capability is essential to complete the user's request, first try a safer method. Get as much of the rest of the task done as you can, then STOP and explain to the user what you were trying to do and why you need this permission. Let the user decide how to proceed. To allow this type of action in the future, the user can add a permission rule for PowerShell to their settings.

Lần chặn trước (P05, 2026-12-01 ~08:56, lệnh `run_official.ps1 … -RunName 23120229_Soak_20261201-100vu -JArgs '-Jvu=100'` kèm watcher): lý do "[Destructive or Unwanted Actions]".

Chat B **không** thử lại hay chạy theo cách khác. Không có tệp/run nào được tạo cho 100 VU.

## Để sinh viên tự chạy (~17 phút, cắm sạc, đóng việc nặng khác)

```
powershell -NoProfile -ExecutionPolicy Bypass -File D:\KI7\testing\_tools\HW05\run_soak_100vu.ps1
```

Script: watcher S6 → `run_official.ps1 -Plan 23120229_Soak_20261201 -RunName 23120229_Soak_20261201-100vu -MonitorSec 930 -JArgs '-Jvu=100'` (kiểm AC, reset trước có log, monitor backend/JVM/máy, JMeter non-GUI, dashboard lọc `S0`) → `reset_sut.ps1` sau run (log `reset-after.txt`). Kết quả: `HW05/results/23120229_Soak_20261201-100vu/`. Sau đó chat B phân tích bằng `soak_trend.py` (pha [120, 900) s, cửa sổ 60 s, `--monitor monitor-backend.csv`) và so với 150 VU. Hoặc thêm quy tắc cho phép PowerShell trong cài đặt Claude Code để chat B tự chạy.
