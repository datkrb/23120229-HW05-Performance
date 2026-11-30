# Hardware report — máy chạy JMeter và SUT

Thu thập ngày 2026-11-30 16:17 (Asia/Saigon, +07:00) bằng PowerShell CIM (`Win32_ComputerSystem`, `Win32_Processor`, `Win32_PhysicalMemory`, `Get-PhysicalDisk`, `Get-Volume`) và `dxdiag /t`. Ảnh chụp: [`dxdiag-system.png`](dxdiag-system.png) (tab System, chụp riêng cửa sổ bằng PrintWindow qua `_tools/HW05/capture_window.ps1` — từ P01 chuyển (chỉ đổi dòng chú thích) vào `_tools/skills/api-performance-testing-jmeter/scripts/capture_window.ps1`); bản text đầy đủ: [`dxdiag.txt`](dxdiag.txt).

| Mục | Giá trị | Nguồn |
|---|---|---|
| Hostname | **LAPTOP-S2UJ5VI8** | `$env:COMPUTERNAME`; dxdiag "Machine name" / "Computer Name" |
| Máy | Acer Swift SF314-43, BIOS V1.16 | CIM, dxdiag |
| CPU | AMD Ryzen 5 5500U with Radeon Graphics, 6 core / 12 thread, base 2.1 GHz | CIM `Win32_Processor` |
| RAM | 16 GB vật lý (2 × 8 GB @ 4266 MHz); OS thấy 15.34 GB | CIM; dxdiag "Memory: 16384MB RAM" |
| Ổ đĩa | KINGSTON OM8PDP3512B-AA1, SSD NVMe 477 GB; `C:` NTFS 276 GB (trống 11 GB), `D:` NTFS 150 GB (trống 109 GB) | `Get-PhysicalDisk`, `Get-Volume` |
| GPU | AMD Radeon(TM) Graphics (tích hợp) | CIM |
| OS | Windows 11 Home Single Language 64-bit, 10.0.26200 (build 26200) | CIM, dxdiag |
| Power plan | Acer (GUID c6248ef2-…) | `powercfg /getactivescheme` |
| Node.js (backend SUT) | v22.21.0 | `node -v` |
| Java (chạy JMeter) | Oracle Java 24.0.1 (build 24.0.1+9-30) | `java -version` |
| JMeter | Apache JMeter **5.6.3** tại `D:\KI7\tools\apache-jmeter-5.6.3` (binary zip archive.apache.org, SHA-512 khớp), chạy bằng Java 24.0.1 trong PATH | `jmeter.bat --version` (2026-11-30 17:07) |
| SUT | EShop backend Express + SQLite tại `http://localhost:3000` (cùng máy với JMeter); web `:5173`, admin `:5174` cũng chạy do `start.ps1` | `eshop-sut/start.ps1` |

## Đối chiếu hostname với các HW trước (đề §11)

- **HW04**: trùng `LAPTOP-S2UJ5VI8` — trường `"Host"` trong báo cáo Playwright `HW04/automation/reports/summary.json` (vd dòng 28) và các `HW04/automation/reports/fr*-*/results.json`; bản nộp `HW04-submission/23120229_HW04_AI_Automation_100/automation/reports/summary.json`; AI log HW04 (`HW04/ai-log/execution/chat-b/checkpoint-P10-task2-screen.md` dòng 7 ghi `hostname` = LAPTOP-S2UJ5VI8).
- **HW03**: không tìm thấy chuỗi hostname trong tệp văn bản của `HW03/`, `HW03-submission/`, `HW03_BAI_NOP/` (tìm bằng grep ngày 2026-11-30). Chưa kiểm ảnh chụp HW03; nếu cần, sinh viên tự đối chiếu.

## Hạn chế đo

- JMeter (load generator) và backend SUT chạy **cùng một laptop** → hai bên tranh CPU/RAM; ngưỡng đo được là ngưỡng của cấu hình "cùng máy", không phải năng lực riêng của backend.
- Ổ `C:` chỉ còn ~11 GB trống; kết quả `.jtl`/report đặt ở `D:`.
- Laptop chạy bằng power plan của Acer; sinh viên nên cắm sạc khi chạy run chính thức để tránh hạ xung (chưa kiểm trạng thái pin).
