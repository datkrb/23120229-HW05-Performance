# Thực thi non-GUI, giám sát tài nguyên, reset

## Lệnh chạy

```
jmeter -n -t <plan>.jmx \
  -l <out>/<run>.jtl -j <out>/<run>.log \
  -e -o <out>/<run>-dashboard \
  -Jhost=localhost -Jport=3000 [-Jthreads=.. -Jduration=..]
```

- Windows: `jmeter.bat`. Thư mục dashboard phải **chưa tồn tại** (JMeter từ chối ghi đè) — tạo thư mục run mới mỗi lần, không xóa run cũ.
- Tạo lại dashboard từ `.jtl` có sẵn: `jmeter -g <run>.jtl -o <new-dir>`.
- `.jtl` dạng CSV với header. Cấu hình mặc định JMeter 5.6 đã lưu đủ `timeStamp, elapsed, label, responseCode, responseMessage, threadName, dataType, success, failureMessage, bytes, sentBytes, grpThreads, allThreads, URL, Latency, IdleTime, Connect`. Không tắt các trường này; nếu muốn chắc chắn, truyền `-Jjmeter.save.saveservice.output_format=csv` và giữ mặc định còn lại.
- Đặt tên run có loại test + thời điểm (vd `load-20261201-1405`); ghi lệnh đầy đủ, giờ bắt đầu/kết thúc, dòng `summary =` của console vào log chạy.
- Đề yêu cầu "tool cùng khung với resource monitor" (video/ảnh) thì có thể chạy GUI chỉ để quan sát; số liệu chính thức vẫn lấy từ run non-GUI hoặc từ `.jtl` của run quay video.

## Giám sát tài nguyên process backend (song song)

```
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/monitor_process.ps1 -Port 3000 -IntervalSec 1 -DurationSec <run+30> -Out <out>/<run>-backend.csv
```

- Khởi động monitor **trước** JMeter vài giây, cho chạy quá thời lượng run để thấy giai đoạn phục hồi.
- CSV gồm: `timestamp, elapsed_s, pid, process, cpu_pct, cpu_pct_machine, working_set_mb, private_mb, handles, threads`. `cpu_pct` là % của **một** core (có thể > 100 trên máy nhiều core); `cpu_pct_machine` = chia cho số logical CPU.
- JVM của JMeter: `monitor_process.ps1 -CommandLineMatch 'ApacheJMeter.jar' -WaitSec 60 -Out <run>-jmeter.csv` (khởi động trước hoặc ngay sau JMeter). Trên Windows, `java.exe` trong PATH có thể là launcher (`javapath`) sinh JVM thật làm tiến trình con — script chọn tiến trình lá; đừng lấy tiến trình java đầu tiên.
- Muốn có ảnh: mở Task Manager (tab Details, lọc process backend) cạnh JMeter/terminal rồi chụp cửa sổ bằng `scripts/capture_window.ps1 -ProcessId <pid> -Out x.png`; hoặc để người làm bài chụp/quay.

## Reset giữa các run

Theo cách đã chọn ở scoping. Ví dụ quy trình restart + seed lại:

1. Dừng JMeter (chắc không còn thread).
2. Dừng backend (`stop` script), chờ cổng đóng.
3. Khởi động lại, chờ `GET /health hoặc endpoint list` = 200.
4. (Plan có setUp) — setUp sẽ tạo lại pool user; hoặc chạy script seed.
5. Kiểm: 1 login mẫu = 200, dữ liệu tích lũy về 0.
6. Ghi lệnh + giờ của mỗi bước vào log reset của run.

Khi run cố ý gây lockout (Stress/Spike đông user), ghi số user bị 403 lúc kết thúc run (từ `.jtl`: `responseCode=403` theo label login) và bước reset đã làm.

## Giới hạn khi load generator chung máy SUT

- JMeter (JVM) và backend tranh CPU/RAM → latency đo được gồm cả thời gian chờ CPU của JMeter; throughput tối đa bị chặn bởi máy.
- Theo dõi CPU tổng của máy; nếu gần 100% thì điểm gãy là của **máy**, không phải riêng backend — ghi rõ trong báo cáo.
- Giảm nhiễu: tắt ứng dụng nặng, cắm sạc, cùng power plan, chạy lặp ít nhất 2 lần cho baseline/regression.
