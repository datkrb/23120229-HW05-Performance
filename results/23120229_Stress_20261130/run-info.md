# Run chính thức 23120229_Stress_20261130

Tạo bởi `_tools/HW05/run_official.ps1` (chat B, P04). Thời gian Asia/Saigon (+07:00). Reset sau run: `reset-after.txt` (bước riêng).

- Nguồn điện lúc bắt đầu: PowerLineStatus=Online, Win32_Battery.BatteryStatus=2 (2 = AC), pin 100%
- Backend PID 2916 (khởi động 2026-11-30T21:22:08.8164255+07:00)
- Lệnh JMeter (cwd D:\KI7\testing\HW05): `jmeter.bat -n -t plans\23120229_Stress_20261130.jmx -Jneg_login=1 -l results\23120229_Stress_20261130\23120229_Stress_20261130.jtl -j results\23120229_Stress_20261130\jmeter.log`
- Bắt đầu JMeter: 2026-11-30T21:22:17.5811446+07:00
- Kết thúc JMeter: 2026-11-30T21:29:28.9957488+07:00 (thời lượng 431.4 s), exit code cmd 0
- Console: `summary = 164363 in 00:07:02 =  389.3/s Avg:    96 Min:     0 Max:  1313 Err:     0 (0.00%)`
- Dashboard: `jmeter.bat -g results\23120229_Stress_20261130\23120229_Stress_20261130.jtl -o results\23120229_Stress_20261130\html-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` → index.html tồn tại: True
- Monitor backend: monitoring pid 2916 (node) every 1 s -> D:\KI7\testing\HW05\results\23120229_Stress_20261130\monitor-backend.csv | stopped: duration reached; samples=445
- Monitor JVM JMeter: note: 2 matches (20520, 10736); chose leaf child PID 10736 (parent 20520) | monitoring pid 10736 (java) every 1 s -> D:\KI7\testing\HW05\results\23120229_Stress_20261130\monitor-jmeter-jvm.csv | stopped: process exited; samples=422
- Java: java version "24.0.1" 2025-04-15; JMeter 5.6.3 (D:\KI7\tools\apache-jmeter-5.6.3\bin)
- Nguồn điện lúc kết thúc: PowerLineStatus=Online
