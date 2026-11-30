## Checkpoint P02d — AI review Load và checklist human review (chat B)

**Kết quả:** AI review theo checklist của skill cho kết quả **12/12 mục đạt** sau 2 sửa khách quan. Ở bản P02c, mục 4 (assertion) không đạt. Sửa ở commit `fa47735`, kèm dry-run xác nhận lại. Đã lập bảng 11 lỗi AI thật (F1–F11) và checklist 13 quyết định cộng 6 mục mở cho sinh viên; cột quyết định của sinh viên **để trống**. Chưa chạy run Load chính thức. Phần review trong tài liệu là AI tự kiểm, không phải human review.

### Sửa khách quan (AI tự sửa, không phải human review), commit `fa47735`
1. **(b) `failureMessage` trống:** nguyên nhân thật là thứ tự assertion. Một JSON Assertion pass trả thông điệp rỗng (không phải null), và JMeter ghi thông điệp không-null đầu tiên vào CSV, nên thông điệp fail phía sau bị che. **Sửa:** đưa JSON Assertion xuống cuối, mỗi sampler tối đa một cái; `A has name` đổi sang Response Assertion.
2. **(a) Khoảng hở total = 0:** thêm `A price is integer` (Response Assertion, regex `"price":"?[0-9]+"?[,}]`) ở bước 3, trước khi tính total.

### Dry-run P02d (`evidence/dryrun/p02d-dryrun.md`)
- **Reset:** dùng `reset_sut.ps1`; backend PID 20800 khởi động lúc 18:25:08, có 5 sản phẩm.
- **Dương** (2 VU × 30 s): 630 mẫu, **0 lỗi**, 0 ERROR trong log. Guard giá đạt với cả giá dạng chuỗi (id 2, 4) lẫn dạng số (id 1, 3, 5).
- **Âm** (cùng dữ liệu âm của P02c): 7/22 lỗi, **thông điệp hiện đủ trong `.jtl` CSV**, gồm "search: expected [] for keyword [iPhone]…" và "Test failed: text expected to contain /"name":…/".
- **Guard giá chưa thử âm thật**, vì SUT không có giá nào không phải số và không được sửa SUT.
- **Report lọc:** `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` đưa Total của dashboard từ 630 mẫu (gồm setUp, p95 14 ms) về 30 mẫu workflow (p95 7.45 ms). Việc áp dụng chờ sinh viên quyết định (H-O2).

### Kiểm JDK (chỉ đọc, không cài)
- Oracle JDK 24.0.1 tại `C:\Program Files\Java\jdk-24`, qua PATH `javapath`; không có `JAVA_HOME`.
- **JetBrains Runtime 21.0.7** đi kèm IntelliJ IDEA Ultimate 2025.2: `…\Programs\IntelliJ IDEA Ultimate 2025.2\jbr`.
- JMeter 5.6.3 kèm Groovy 3.0.20 và asm-9.6; `jmeter.bat` cho chọn java qua biến `JM_LAUNCH`.
- Phương án cho run chính thức (H-O1, chờ sinh viên chọn):
  - **Giữ Java 24:** đã chạy ổn, nhưng script Groovy mới có thể lỗi lại.
  - **Dùng JBR 21 qua `JM_LAUNCH`:** chưa thử; nếu chọn thì phải chạy lại calibration, dry-run và cập nhật hardware report.

### Điểm (c)–(e)
- (c) Java: xem mục trên, đang mở ở H-O1.
- (d) BindException: chỉ gặp khi tổng tải khoảng 200 VU; Load 100 VU rủi ro thấp, để theo dõi ở P03.
- (e) `startnextloop`: số mẫu từng label không bằng nhau là có thật (dry-run 6/6/5/5/4/4). Khi phân tích phải dùng `n` theo từng label.

### Tệp
- **`review/load-ai-findings.md`:** 11 dòng F1–F11, gồm:
  - sai tên bước
  - pool 300 quá nhỏ
  - monitor bám nhầm JVM
  - pipe `start.ps1` gây treo
  - 2 lỗi Groovy/Java 24
  - PS1 thiếu BOM
  - thứ tự assertion
  - khoảng hở total
  - sai giờ trong log
  - dashboard gộp setUp
- `review/load-ai-review-checklist.md`
- **`review/load-human-review.md`:** checklist cho sinh viên.
- `evidence/dryrun/{p02d-dryrun.md, p02d-diff-p02c-to-plan.txt}`
- `plans/23120229_Load_20261130.jmx`, `design/assertions-listeners.md` (Lịch sử chỉnh sửa), `working-context.md`
- `_tools/HW05/plan_builder.py`, `_tools/HW05/work/p02d-dryrun/`
- AI log: `P02d-prompt.txt` (trùng `docs/prompts/P02d-LOAD-REVIEW.md`), `checkpoint-P02d.md`, record `EXEC-P02d-001`

### Commit
- `fa47735` fix
- `38294e4` review
- commit AI log `EXEC-P02d-001`

### Trạng thái SUT
Backend PID 20800, khởi động lại lúc 18:25:08. DB có 600 user pool, 5 user âm và các đơn của dry-run; cần reset trước run chính thức.

### Việc của sinh viên
Mở plan bằng JMeter GUI, đọc thiết kế và evidence, rồi điền `HW05/review/load-human-review.md` gồm 13 quyết định và H-O1 đến H-O6, sau đó commit. Chat thực hiện sẽ áp dụng các quyết định đó ở bước sau.

Dừng sau P02d, chờ prompt tiếp theo.
