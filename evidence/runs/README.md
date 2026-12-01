# Ảnh minh chứng các run (đề §6 T1 tr.5) — việc sinh viên cần chụp

**Trạng thái:** AI **không chụp được** ảnh "tool cùng resource usage của process backend" trong P04:

- Thử chụp Task Manager trong pha hold của run Load (2026-11-30 21:15:49) bằng `capture_window.ps1` (PrintWindow) → ảnh trắng (Task Manager chạy elevated/WinUI, không chụp được từ tiến trình thường); ảnh đã xóa, không dùng. AI không đóng được Task Manager (Access denied).
- Chụp toàn màn hình bị tránh vì có thể lộ nội dung riêng tư khác trên màn hình (sự cố ở P00).
- Không ghép ảnh rời thành ảnh "cùng khung".

Số liệu tài nguyên thật của mỗi run có trong CSV: `results/<plan>/monitor-backend.csv` (process node), `monitor-jmeter-jvm.csv` (JVM JMeter), `monitor-machine.csv` (CPU/RAM máy).

## Checklist cho sinh viên (chụp khi quay video, có thể chạy lại run thu nhỏ hoặc đầy đủ sau reset)

Với mỗi plan Load / Stress / Spike:

1. Reset SUT: `powershell -NoProfile -ExecutionPolicy Bypass -File D:\KI7\testing\_tools\HW05\reset_sut.ps1 -Log <tệp log>`.
2. Mở **Task Manager** → tab *Details* (hoặc *Processes*) → sắp theo tên, hiện tiến trình `node.exe` của backend (PID ghi trong log reset) với cột CPU, Memory; đặt cạnh **cửa sổ console** chạy JMeter non-GUI (lệnh trong `results/<plan>/run-info.md`; ghi `.jtl` vào thư mục tạm, không ghi đè `results/`).
3. Chụp màn hình (Win+Shift+S) **trong pha tải chính** (Load: sau phút thứ 2; Stress: bậc 5–6, phút 4–6; Spike: 120–180 s), khi màn hình chỉ có 2 cửa sổ này → lưu `evidence/runs/<plan>/tool-and-monitor-<YYYYMMDD-HHMMSS>.png`.
4. **Report view của plan** (listener khác nhau): mở JMeter GUI `D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat` → *File → Open* `plans/<plan>.jmx` → chọn listener (`L Aggregate Report` / `L Summary Report` / `L View Results Tree (errors only)`) → *Browse…* chọn `results/<plan>/<plan>.jtl` → chụp → `evidence/runs/<plan>/listener-<loại>.png`. (VRT chỉ lỗi sẽ trống vì 3 run có 0 lỗi — chụp kèm ghi chú.)
5. Ảnh HTML dashboard: mở `results/<plan>/html-report/index.html` → chụp trang Dashboard và *Charts → Response Times Over Time* → `evidence/runs/<plan>/dashboard-*.png`.
