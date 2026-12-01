# Run chính thức 23120229_Soak_20261201-100vu (plan 23120229_Soak_20261201)

**Run do SINH VIÊN khởi chạy** (2026-12-01, PowerShell của sinh viên) bằng `_tools/HW05/run_soak_100vu.ps1` do AI (chat B) soạn, vì lệnh chạy của chat B bị bộ phân loại quyền của Claude Code chặn 2 lần (`results/_blocked/P05b-soak-100vu-blocked.md`). Nội dung dưới đây do `_tools/HW05/run_official.ps1` tự sinh; dòng ghi chú này do chat B thêm sau run (P05c).

Tạo bởi `_tools/HW05/run_official.ps1` (chat B, P04). Thời gian Asia/Saigon (+07:00). Reset sau run: `reset-after.txt` (bước riêng).

- Nguồn điện lúc bắt đầu: PowerLineStatus=Online, Win32_Battery.BatteryStatus=2 (2 = AC), pin 100%
- Backend PID 2536 (khởi động 2026-12-01T09:11:38.0197680+07:00)
- Lệnh JMeter (cwd D:\KI7\testing\HW05): `jmeter.bat -n -t plans\23120229_Soak_20261201.jmx -Jvu=100 -l results\23120229_Soak_20261201-100vu\23120229_Soak_20261201-100vu.jtl -j results\23120229_Soak_20261201-100vu\jmeter.log`
- Bắt đầu JMeter: 2026-12-01T09:11:46.2877562+07:00
- Kết thúc JMeter: 2026-12-01T09:26:56.8351426+07:00 (thời lượng 910.5 s), exit code cmd 0
- Console: `summary = 238607 in 00:15:02 =  264.5/s Avg:     9 Min:     0 Max:   272 Err:     0 (0.00%)`
- Dashboard: `jmeter.bat -g results\23120229_Soak_20261201-100vu\23120229_Soak_20261201-100vu.jtl -o results\23120229_Soak_20261201-100vu\html-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` → index.html tồn tại: True
- Monitor backend: monitoring pid 2536 (node) every 1 s -> D:\KI7\testing\HW05\results\23120229_Soak_20261201-100vu\monitor-backend.csv | stopped: duration reached; samples=914
- Monitor JVM JMeter: note: 2 matches (7140, 4820); chose leaf child PID 4820 (parent 7140) | monitoring pid 4820 (java) every 1 s -> D:\KI7\testing\HW05\results\23120229_Soak_20261201-100vu\monitor-jmeter-jvm.csv | stopped: process exited; samples=890
- Java: java version "24.0.1" 2025-04-15; JMeter 5.6.3 (D:\KI7\tools\apache-jmeter-5.6.3\bin)
- Nguồn điện lúc kết thúc: PowerLineStatus=Online
