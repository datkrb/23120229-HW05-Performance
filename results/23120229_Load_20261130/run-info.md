# Run chính thức 23120229_Load_20261130

Tạo bởi `_tools/HW05/run_official.ps1` (chat B, P04). Thời gian Asia/Saigon (+07:00). Reset sau run: `reset-after.txt` (bước riêng). (Dòng này được sửa sau run: bản gốc bị PowerShell hiểu backtick thành ký tự điều khiển.)
eset-after.txt (bước riêng).

- Nguồn điện lúc bắt đầu: PowerLineStatus=Online, Win32_Battery.BatteryStatus=2 (2 = AC), pin 100%
- Backend PID 12128 (khởi động 2026-11-30T21:12:57.9066073+07:00)
- Lệnh JMeter (cwd D:\KI7\testing\HW05): `jmeter.bat -n -t plans\23120229_Load_20261130.jmx  -l results\23120229_Load_20261130\23120229_Load_20261130.jtl -j results\23120229_Load_20261130\jmeter.log`
- Bắt đầu JMeter: 2026-11-30T21:13:06.9347705+07:00
- Kết thúc JMeter: 2026-11-30T21:20:18.2110434+07:00 (thời lượng 431.3 s), exit code cmd 0
- Console: `summary =  18525 in 00:07:02 =   43.9/s Avg:     2 Min:     0 Max:   114 Err:     0 (0.00%)`
- Dashboard: `jmeter.bat -g results\23120229_Load_20261130\23120229_Load_20261130.jtl -o results\23120229_Load_20261130\html-report -Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` → index.html tồn tại: True
- Monitor backend: monitoring pid 12128 (node) every 1 s -> D:\KI7\testing\HW05\results\23120229_Load_20261130\monitor-backend.csv | stopped: duration reached; samples=446
- Monitor JVM JMeter: note: 2 matches (6476, 22828); chose leaf child PID 22828 (parent 6476) | monitoring pid 22828 (java) every 1 s -> D:\KI7\testing\HW05\results\23120229_Load_20261130\monitor-jmeter-jvm.csv | stopped: process exited; samples=422
- Java: java version "24.0.1" 2025-04-15; JMeter 5.6.3 (D:\KI7\tools\apache-jmeter-5.6.3\bin)
- Nguồn điện lúc kết thúc: PowerLineStatus=Online
