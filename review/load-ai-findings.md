# Load — AI sai/thiếu gì (tổng hợp P02a–P02d)

Tổng hợp do AI (Claude Code, chat B thực hiện, claude-opus-5-5) lập ngày 2026-11-30 ở bước P02d, **chỉ từ lỗi có thật** trong lịch sử chỉnh sửa (`design/*.md`), evidence (`evidence/`, `_tools/HW05/work/`) và đối soát của chat điều phối. Đây là **AI tự rà soát**, không phải human review; sinh viên đối chiếu, sửa/bổ sung và chịu trách nhiệm (đề §6 T1 tr.4–5). Phần quyết định của sinh viên ở `review/load-human-review.md`.

Phân loại nguyên nhân: **prompt** (thiếu thông tin/ràng buộc trong yêu cầu), **giới hạn model** (AI giả định sai, thiếu kiến thức cụ thể về công cụ), **đặc tính endpoint/môi trường** (hành vi SUT hoặc máy chỉ lộ ra khi chạy thật).

## 1. Bảng phát hiện

| # | Bước | Bản AI đầu nói/làm gì | Vấn đề | Bằng chứng | Đã sửa ở đâu / chưa | Nguyên nhân |
|---|---|---|---|---|---|---|
| F1 | P02a | Ghi "cài ở P02d" cho fallback pid / tính total (§1 bước 2, D4, §5) | Sai bước: lắp `.jmx` thuộc P02c, P02d là review | Đối soát của chat điều phối sau P02a; `ai-draft/load/P02a-workflow-data.md` | Sửa trong `design/workflow.md` (Lịch sử chỉnh sửa, P02b); bản `ai-draft` giữ nguyên | Giới hạn model (tự suy diễn kế hoạch các bước, không có danh sách bước trong prompt P02a) |
| F2 | P02a | Pool `users.csv` 300 dòng, dựa trên ước lượng "Stress ~250 VU, Spike 150–200 VU" chưa đo | Ước lượng thấp: sau calibration P02b, đỉnh Spike sơ bộ 500 VU → pool 300 không đủ (VU > pool → hai VU dùng chung user) | `ai-draft/load/P02a-workflow-data.md` §2.1; `ai-draft/load/P02b-parameters.md` §3 | Sinh lại 600 dòng ở P02b (`gen_load_data.py --users 600`), ghi ở `design/workflow.md` | Prompt (P02a yêu cầu chốt cỡ pool trước khi có số đo) + giới hạn model (ước lượng không có dữ liệu) |
| F3 | P02b | Bám monitor tài nguyên JMeter vào tiến trình `java.exe` đầu tiên có dòng lệnh chứa tên plan | Bám nhầm tiến trình java launcher (~9.8 MB, 1–3 thread) → không có số CPU/RAM của JVM chạy tải | `_tools/HW05/work/p02b-calibration/run/jmeter-monitor.csv`; `evidence/calibration/README.md` | **Chưa sửa** (dữ liệu bị loại, chỉ dùng CPU tổng máy). Cần cách tìm PID đúng trước run chính thức | Giới hạn model (giả định sai về cách `jmeter.bat` khởi chạy JVM) |
| F4 | P02b–P02c | Gọi `start.ps1` qua pipe (`2>&1 \| Out-String`, `\| Out-Null`) trong lệnh reset | Lệnh bọc treo vì tiến trình con (node) giữ handle của pipe; reset trước dry-run 2 chỉ ghi được log bù | `evidence/calibration/reset-log.txt`; `_tools/HW05/work/p02c-dryrun/reset-log-2.txt` | Sửa: `_tools/HW05/reset_sut.ps1` (không pipe output `start.ps1`), dùng từ P02c lượt 4 | Đặc tính môi trường (Windows/PowerShell + tiến trình nền) + giới hạn model |
| F5 | P02c | JSR223 Assertion bước search dùng `groovy.json.JsonSlurper` | Trên Java 24, Groovy 3.0.20 kèm JMeter 5.6.3 không biên dịch được: `Unsupported class file major version 68` → 13/13 mẫu search fail | `_tools/HW05/work/p02c-dryrun/pos-1-groovy-fail/`; `evidence/dryrun/p02c-dryrun.md` lượt 1 | Sửa c425919: kiểm bằng chuỗi + JSON Assertion | Đặc tính môi trường (Java 24 mới hơn Groovy hỗ trợ) + giới hạn model (không kiểm tương thích phiên bản) |
| F6 | P02c | Hậu xử lý tính total dùng `try { … } catch (Exception ex)` | Cùng lỗi Groovy/Java 24; lỗi ở PostProcessor **làm chết thread** → mỗi VU chỉ chạy 1 vòng, run trông như "0 lỗi" nhưng gần như không có tải | `pos-2-groovy-thread-death/jmeter.log` ("Uncaught exception in thread"); `evidence/dryrun/p02c-dryrun.md` lượt 2 | Sửa c425919: `isLong()`/`isInteger()`, bỏ try/catch | Như F5; thêm: AI không lường rằng lỗi script có thể ẩn dưới dạng "ít mẫu" thay vì "lỗi" |
| F7 | P02c | Lưu `reset_sut.ps1` dạng UTF-8 không BOM có tiếng Việt | Windows PowerShell 5.1 đọc sai → lỗi cú pháp → dry-run lượt 3 chạy **không reset** (setUp đăng ký trùng, D1) | `_tools/HW05/work/p02c-dryrun/pos-3/NOTE.txt`; `evidence/dryrun/p02c-dryrun.md` lượt 3 | Sửa: ghi lại UTF-8 có BOM; lượt 3 không dùng làm kết quả | Giới hạn model (mã hóa mặc định của PowerShell 5.1) |
| F8 | P02c | Khi sửa F5, thêm JSON Assertion `A valid JSON` **trước** JSR223 Assertion; bước 3 có hai JSON Assertion liên tiếp | JSON Assertion pass trả thông điệp rỗng (không null); JMeter ghi thông điệp không-null đầu tiên vào CSV → `failureMessage` trống cho lỗi search → khó phân tích lỗi trong `.jtl` | `_tools/HW05/work/p02c-dryrun/neg/` (CSV trống) vs `neg-xml/neg.xml` (có thông điệp) | Sửa fa47735 (P02d): JSON Assertion để cuối, tối đa một mỗi sampler; xác nhận `_tools/HW05/work/p02d-dryrun/neg/failures.txt` | Giới hạn model (không biết hành vi ghi `failureMessage` của JMeter) |
| F9 | P02c | Tính `total = price × quantity`, giá không phải số → total 0 nhưng không có assertion nào chặn; AI tự ghi nhận ở P02c §4 điểm 5 | Lỗ hổng assertion: đơn vẫn được tạo với total 0, run trông như thành công | `ai-draft/load/P02c-assertions-listeners.md` §4 | Sửa fa47735 (P02d): thêm `A price is integer` ở bước 3. **Chưa** thử âm thật (SUT không có giá không phải số; không sửa SUT) | Giới hạn model (thiết kế guard sau, không trước) + đặc tính endpoint (D4: giá chuỗi ở id chẵn) |
| F10 | P02b (ghi log) | Record `EXEC-P02b-001` ghi P02b kết thúc "~18:15" | Sai: P02b kết thúc trước 18:08:41 (lúc P02c bắt đầu) | `_tools/HW05/work/p02c-start-time.txt`; record `EXEC-P02c-001` mục `missing` | Đính chính trong `EXEC-P02c-001`; không sửa record cũ | Giới hạn model (ước lượng thời gian thay vì đọc đồng hồ) |
| F11 | P02c | Thiết kế nói listener "không nhận mẫu setUp" | Đúng cho listener trong plan, nhưng **HTML dashboard** (`-e -o`) vẫn gộp 600 mẫu `S0` vào Total (p95 Total 14 ms thay vì 7.45 ms ở dry-run) | `_tools/HW05/work/p02d-dryrun/pos/dashboard/statistics.json` vs `dashboard-filtered/` | **Chưa áp dụng** — có phương án `-Jjmeter.reportgenerator.sample_filter`, chờ sinh viên chọn (H-O2) | Giới hạn model (đánh giá phạm vi listener nhưng quên report generator) |

**Cập nhật P04 (2026-11-30):** F3 đã sửa trong skill (`monitor_process.ps1 -CommandLineMatch 'ApacheJMeter.jar'`, chọn tiến trình lá). Nguyên nhân gốc đo được: `java.exe` trong PATH là launcher `Oracle\Java\javapath` sinh JVM thật `jdk-24in\java.exe` làm tiến trình con — `_tools/HW05/work/p04-skill-check/RESULTS.md`.

## 2. Những điểm đã kiểm và **không** thấy lỗi (để tránh đếm thừa)

- Contract path/body cả 6 bước khớp probe P00/P02a (login, search có dấu tiếng Việt, detail id chẵn giá chuỗi, cart nhận giá chuỗi/số, checkout, my-orders chứa orderId).
- Correlation token/pid/orderId và fallback pid hoạt động (dry-run P02c lượt 4–5, P02d pos).
- Đường dẫn CSV tương đối `../data` được JMeter giải theo thư mục `.jmx` (chạy từ `D:\KI7\testing` không truyền `-Jdata`).
- Không có đăng nhập sai trong workflow chính; dữ liệu âm dùng user riêng.

## 3. Ghi chú về cách AI "bỏ sót"

- F5, F6, F8 cùng kiểu: lỗi chỉ lộ ra khi **chạy thật** trên đúng phiên bản Java/JMeter của máy; không thấy khi đọc `.jmx`. Riêng F6 nguy hiểm vì không hiện thành error% mà thành **thiếu mẫu**.
- F2, F9 là lỗi quy trình: AI chốt một giá trị (pool, cách tính total) trước khi có số đo/guard, rồi phải quay lại sửa.
- F3, F4, F7 là lỗi môi trường Windows mà AI giả định theo thói quen Linux/PowerShell 7.
