# Run chính thức 23120229_Spike_20261130

Tạo bởi `_tools/HW05/run_official.ps1` (chat B, P04). Thời gian Asia/Saigon (+07:00). Reset sau run: `reset-after.txt` (bước riêng).

- Nguồn điện lúc bắt đầu: PowerLineStatus=Online, Win32_Battery.BatteryStatus=2 (2 = AC), pin 100%
- Backend PID 15108 (khởi động 2026-12-01T07:59:14.6905697+07:00)
- Lệnh JMeter (cwd D:\KI7\testing\HW05): `jmeter.bat -n -t plans\23120229_Spike_20261130.jmx -Jneg_login=0 -l results\23120229_Spike_20261130\23120229_Spike_20261130.jtl -j results\23120229_Spike_20261130\jmeter.log`
- Bắt đầu JMeter: 2026-12-01T07:59:23.9470034+07:00
- Kết thúc JMeter: 2026-12-01T08:04:41.2088598+07:00 (thời lượng 317.3 s), exit code cmd 0
- Console: `summary =  64870 in 00:05:02 =  214.7/s Avg:    83 Min:     1 Max:   878 Err:     0 (0.00%)`
- Dashboard: `jmeter.bat -g results\23120229_Spike_20261130\23120229_Spike_20261130.jtl -o results\23120229_Spike_20261130\html-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` → index.html tồn tại: True
- Monitor backend: monitoring pid 15108 (node) every 1 s -> D:\KI7\testing\HW05\results\23120229_Spike_20261130\monitor-backend.csv | stopped: duration reached; samples=325
- Monitor JVM JMeter: note: 2 matches (19676, 17708); chose leaf child PID 17708 (parent 19676) | monitoring pid 17708 (java) every 1 s -> D:\KI7\testing\HW05\results\23120229_Spike_20261130\monitor-jmeter-jvm.csv | stopped: process exited; samples=307
- Java: java version "24.0.1" 2025-04-15; JMeter 5.6.3 (D:\KI7\tools\apache-jmeter-5.6.3\bin)
- Nguồn điện lúc kết thúc: PowerLineStatus=Online
