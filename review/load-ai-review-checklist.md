# Load — AI review theo checklist của skill (P02d)

AI review (Claude Code, chat B, claude-opus-5-5, 2026-11-30) plan `plans/23120229_Load_20261130.jmx` **sau commit fa47735**, theo `_tools/skills/api-performance-testing-jmeter/references/review-checklist.md` (12 mục) và 5 điểm (a)–(e) của prompt P02d. **Không phải human review.** Bằng chứng trỏ theo tên phần tử (`testname`) — mở plan bằng JMeter GUI để thấy cây phần tử; bản `.jmx` là một dòng XML nên không trích số dòng.

Kết quả: **12/12 mục đạt** sau các sửa khách quan đã có (mục 4 không đạt ở bản AI đầu P02c, đạt sau fa47735); 5 điểm (a)–(e): 2 đã sửa, 3 còn mở cho sinh viên. "Đạt" ở các mục mang tính lựa chọn (1, 2, 10) chỉ nghĩa là không vi phạm checklist — **giá trị cụ thể vẫn chờ sinh viên duyệt**.

| # | Mục checklist | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Ramp-up / think-time phi thực tế | Đạt (giá trị chờ SV) | UDV `RAMPUP=${__P(rampup,120)}`; `T think time uniform` `${THINK_MS}`=1000 + `${THINK_JITTER_MS}`=2000 trong TG chính → mỗi request có think 1–3 s; tải dự kiến ≈ 100 × 0.48 ≈ 48 req/s (calibration `evidence/calibration/steps.md`) |
| 2 | VU vượt pool user hoặc phần cứng | Đạt | `VU=100` ≤ `data/users.csv` 600 dòng; calibration 300 VU vẫn 0 lỗi SUT, CPU máy ≤ 14% tb |
| 3 | Thiếu/sai correlation | Đạt | `X token` (`$.token`, default `NO_TOKEN`) → `H Authorization Bearer`; `X pid (random match)` (`$[*].id`, match 0, default `NONE`) + `P fallback pid when no result`; `X name, price`; `X orderId` → `A contains new orderId`. Dry-run P02c lượt 5 (fallback) và P02d pos: 0 lỗi |
| 4 | Assertion yếu | **Không đạt ở bản P02c → Đạt sau fa47735** | Mọi bước có assertion nội dung (bảng ở `design/assertions-listeners.md` §1). P02c: thứ tự JSON Assertion che `failureMessage` (F8) và thiếu guard giá (F9) → sửa P02d; dry-run âm P02d bắt 7/22 lỗi kèm thông điệp |
| 5 | CSV sharing/recycle sai | Đạt | `CSV users (1 per iteration)`, `CSV search keywords`, `CSV orders`: `shareMode.all`, `recycle=true`, `stopThread=false`; `CSV users (setUp only)`: `shareMode.group`, `recycle=false`, `stopThread=true` (setUp đúng 600 mẫu); header dùng làm tên biến; đường dẫn `${DATA}/…` |
| 6 | Lockout / negative login làm bẩn run | Đạt | Workflow không có đăng nhập sai; dữ liệu âm dùng user riêng `p02c_neg_vu*`; reset trước run bằng `_tools/HW05/reset_sut.ps1` (§3.3 `design/workflow.md`) |
| 7 | Listener nặng trong run tải | Đạt | Chỉ `L Aggregate Report` (trong TG chính, `error_logging=false`, không lưu response data); không có View Results Tree trong plan Load |
| 8 | setUp/tearDown lẫn vào số liệu | Đạt cho plan + listener; **mở** cho HTML dashboard | Sampler setUp có tiền tố `S0`; listener ở TG chính (P02c lượt 4: tệp listener 31 mẫu, không `S0`). HTML dashboard gộp `S0` vào Total (F11) → mục mở H-O2 |
| 9 | Đường dẫn tuyệt đối / giá trị máy cục bộ | Đạt | grep không thấy `C:\`, `D:\`, `/d/`; `HOST`, `PORT`, `DATA` qua `${__P()}` |
| 10 | Loại test không khớp hình tải | Đạt (giá trị chờ SV) | Load: ramp dần 120 s, giữ 300 s ở mức đã đo ổn định — khớp AIF tr.7, tr.11 |
| 11 | Tên tệp đúng quy ước | Đạt (một điểm hỏi SV) | `23120229_Load_20261130.jmx` = `{StudentID}_{ScenarioType}_{YYYYMMDD}`, ngày = ngày tạo plan; nếu run chính thức ở ngày khác, sinh viên quyết định giữ hay đổi (H-O3) |
| 12 | XML hỏng / sai phiên bản | Đạt | Chạy non-GUI JMeter 5.6.3 nhiều lượt (P02c 4–7, P02d pos/neg) không lỗi nạp plan; `jmeter.log` 0 ERROR sau sửa |

## Các điểm (a)–(e) theo prompt P02d

| Điểm | Đánh giá | Hành động |
|---|---|---|
| (a) total = 0 khi giá trích hỏng mà đơn vẫn tạo | Lỗ hổng assertion có thật (F9) | **Đã sửa** (AI tự sửa): `A price is integer` ở bước 3; lỗi → `startnextloop` bỏ bước 4–6. Thử dương đạt (giá chuỗi + số); chưa thử âm thật |
| (b) `failureMessage` trống với JSR223 trong CSV | Nguyên nhân thật là thứ tự assertion (JSON Assertion pass trả thông điệp rỗng), không phải bản thân JSR223 (F8) | **Đã sửa** + xác nhận bằng dry-run âm P02d |
| (c) Groovy + Java 24 không ổn định | Máy có: Oracle JDK 24.0.1 (`C:\Program Files\Java\jdk-24`, PATH qua `javapath`), **JetBrains Runtime 21.0.7** kèm IntelliJ IDEA Ultimate 2025.2 (`%LOCALAPPDATA%\Programs\IntelliJ IDEA Ultimate 2025.2\jbr`, chỉ đọc `release` + `-version`). Không có `JAVA_HOME`. JMeter 5.6.3 kèm Groovy 3.0.20 (+ asm-9.6) | **Mở** (H-O1). Phương án: (1) giữ Java 24 — plan hiện tại tránh mọi script cần phân giải lớp JDK, đã chạy ổn; rủi ro: script mới hoặc plan Stress/Spike thêm Groovy có thể lỗi lại và lỗi PostProcessor làm chết thread (F6); (2) chạy JMeter bằng JBR 21 qua `set JM_LAUNCH=<jbr>\bin\java.exe` (jmeter.bat hỗ trợ biến này) — chưa thử; rủi ro: JBR là runtime của IDE, không phải bản JDK dùng chung, phải ghi rõ phiên bản Java trong hardware report và chạy lại calibration/dry-run cho nhất quán |
| (d) BindException cạn cổng client | Calibration: 3/19 188 mẫu, xuất hiện khi tổng ~200 VU; ở mức 100 VU không có | Không sửa plan (Load 100 VU rủi ro thấp). Ghi cho P03 (Stress/Spike); không đổi cấu hình hệ điều hành |
| (e) `startnextloop` làm số mẫu từng label không bằng nhau | Có thật: dry-run P02d pos 6/6/5/5/4/4 (do hết thời lượng giữa vòng) | Không phải lỗi plan; phân tích phải dùng `n` theo label (`jtl_stats.py`), không giả định bằng nhau. Lựa chọn giữ `startnextloop` là quyết định 13 của sinh viên |
