# Run chính thức 23120229_Soak_20261201

Tạo bởi `_tools/HW05/run_official.ps1` (chat B, P04). Thời gian Asia/Saigon (+07:00). Reset sau run: `reset-after.txt` (bước riêng).

- Nguồn điện lúc bắt đầu: PowerLineStatus=Online, Win32_Battery.BatteryStatus=2 (2 = AC), pin 100%
- Backend PID 24064 (khởi động 2026-12-01T08:39:23.2234364+07:00)
- Lệnh JMeter (cwd D:\KI7\testing\HW05): `jmeter.bat -n -t plans\23120229_Soak_20261201.jmx  -l results\23120229_Soak_20261201\23120229_Soak_20261201.jtl -j results\23120229_Soak_20261201\jmeter.log`
- Bắt đầu JMeter: 2026-12-01T08:39:31.7165395+07:00
- Kết thúc JMeter: 2026-12-01T08:54:42.8994469+07:00 (thời lượng 911.2 s), exit code cmd 0
- Console: `summary = 339748 in 00:15:02 =  376.5/s Avg:    27 Min:     0 Max:   567 Err:     0 (0.00%)`
- Dashboard: `jmeter.bat -g results\23120229_Soak_20261201\23120229_Soak_20261201.jtl -o results\23120229_Soak_20261201\html-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` → index.html tồn tại: True
- Monitor backend: monitoring pid 24064 (node) every 1 s -> D:\KI7\testing\HW05\results\23120229_Soak_20261201\monitor-backend.csv | stopped: duration reached; samples=912
- Monitor JVM JMeter: note: 2 matches (14920, 11308); chose leaf child PID 11308 (parent 14920) | monitoring pid 11308 (java) every 1 s -> D:\KI7\testing\HW05\results\23120229_Soak_20261201\monitor-jmeter-jvm.csv | stopped: process exited; samples=889
- Java: java version "24.0.1" 2025-04-15; JMeter 5.6.3 (D:\KI7\tools\apache-jmeter-5.6.3\bin)
- Nguồn điện lúc kết thúc: PowerLineStatus=Online
