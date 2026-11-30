## Checkpoint P02c — assertion, listener và plan Load (bản AI, chat B)

**Kết quả:** đã lắp plan `HW05/plans/23120229_Load_20261130.jmx` đúng quy ước tên. Bản AI đầu nguyên văn ở `ai-draft/load/23120229_Load_20261130.ai-draft.jmx` (sha256 `ea96205d…d0aa`), commit `0e4dce7` trước mọi chỉnh sửa. Dry-run phát hiện **2 lỗi thật của plan**, cùng một gốc: Groovy kèm JMeter 5.6.3 chạy trên Java 24 không biên dịch được script khi phải phân giải lớp JDK. AI đã tự sửa ở commit `c425919` (đây không phải human review). Sau khi sửa, dry-run dương 0 lỗi, dry-run âm bắt đúng lỗi. Chưa chạy run Load chính thức. Mọi đề xuất chờ sinh viên duyệt.

### Assertion (tóm tắt)
| Label | Assertion |
|---|---|
| 01 login | status 200; `$.token` khớp regex `eyJ.+` (JSON Assertion) |
| 02 search | status 200; `A valid JSON` (`$`); JSR223: body là mảng, khớp `expect_hit` (1 → không rỗng, 0 → `[]`) |
| 03 detail | status 200; `$.id == ${pid}` (bắt trường hợp 200 `{}`, D3); `$.name` tồn tại |
| 04 cart | status 200; chứa `"message":"Added to cart"` |
| 05 checkout | status 200; `$.orderId` khớp `\d+` |
| 06 my-orders | status 200; chứa `"id":${orderId},` |
| S0 register | status 200 + "User registered successfully" |

**Không dùng Duration Assertion.** Ngưỡng p95 < 800 ms là chỉ số tổng hợp cả phân phối; assertion theo từng mẫu sẽ trộn "chậm" vào "lỗi". Chống treo bằng `response_timeout` 10 s và `connect_timeout` 5 s.

### Phân bổ listener (ba plan, không lặp loại)
- **Load:** Aggregate Report (có p90/p95/p99 theo label, khớp tiêu chí Load).
- **Stress:** Summary Report (nhẹ nhất cho plan nhiều mẫu nhất).
- **Spike:** View Results Tree chỉ ghi lỗi (`error_logging=true`), để xem lỗi xảy ra ở đỉnh.

Cấu hình chung cho cả ba:
- Listener đặt trong Thread Group chính, nên không nhận mẫu setUp.
- `filename=${__P(listener_file,)}`, mặc định không ghi tệp riêng.
- Không lưu response data, nên không lưu mật khẩu trả về từ login (D8).

### Cấu trúc plan
- User Defined Variables `${__P(...)}`: `HOST`, `PORT`, `DATA=../data` (tương đối với thư mục chứa `.jmx`), `SETUP_THREADS=5`, `VU=100`, `RAMPUP=120`, `DURATION=420`, `THINK_MS=1000`, `THINK_JITTER_MS=2000`.
- setUp đăng ký 600 user, CSV `shareMode.group`, dừng khi hết dòng.
- Thread Group chính: lỗi thì `startnextloop`; CSV `shareMode.all`; Uniform Random Timer; extractor; Groovy fallback pid và tính total.
- Không có đường dẫn tuyệt đối (đã grep). Plan được sinh bằng `_tools/HW05/plan_builder.py load`.

### Dry-run (`HW05/evidence/dryrun/p02c-dryrun.md`, dữ liệu thô ở `_tools/HW05/work/p02c-dryrun/`)
1. **Lượt 1** (đã reset): 13/13 mẫu search fail với `GroovyBugError … Unsupported class file major version 68` (JSR223 dùng `JsonSlurper`). **Sửa:** chuyển sang kiểm bằng chuỗi, thêm JSON Assertion `$`.
2. **Lượt 2** (đã reset): `catch (Exception)` trong script tính total gặp cùng lỗi. Lỗi ở PostProcessor **làm chết thread**, nên mỗi VU chỉ chạy được 1 vòng. **Sửa:** dùng `isLong()`/`isInteger()`, không còn try/catch.
3. **Lượt 3:** `reset_sut.ps1` lỗi cú pháp (lưu UTF-8 không BOM, PowerShell 5.1 đọc sai) nên **không reset được**. Plan vẫn chạy đủ 30 s, 0 lỗi, nhưng không coi là kết quả sạch. Đã thêm BOM cho script.
4. **Lượt 4 — dương** (đã reset bằng `reset_sut.ps1`, không truyền `-Jdata`): **631 mẫu, 0 lỗi**, đủ 6 label; `jmeter.log` 0 ERROR; có dashboard; tệp listener Aggregate chỉ chứa 31 mẫu workflow.
5. **Lượt 5 — dương, nhánh fallback** (chỉ dùng 4 từ khóa không có kết quả): 24 mẫu, 0 lỗi; fallback pid dẫn tới detail id 1/3/4, các bước sau đều đạt.
6. **Lượt 6 — âm** (dữ liệu cố ý sai: `iPhone,0,1` và `đồng hồ,0,999`): 6/21 lỗi. Search iPhone fail; detail `/999` trả 200 `{}` và fail ở `No results for path: $['id']` (D3). Status 200 không bắt được các lỗi này, assertion nội dung thì bắt được.
7. **Lượt 7** (`.jtl` dạng XML): xác nhận đúng assertion `A array and matches expect_hit` fail, kèm thông điệp. **Giới hạn:** với JSR223 Assertion, cột `failureMessage` của `.jtl` CSV để trống.

**Diff từ bản AI đầu sang plan** (41 dòng, `evidence/dryrun/p02c-diff-aidraft-to-plan.txt`): thêm `A valid JSON`, thay script assertion search, thay script tính total. Lịch sử chỉnh sửa ghi trong `design/assertions-listeners.md`.

### Tệp tạo/sửa
- `HW05/plans/23120229_Load_20261130.jmx`
- `HW05/ai-draft/load/{P02c-assertions-listeners.md, 23120229_Load_20261130.ai-draft.jmx}`
- `HW05/design/assertions-listeners.md`
- `HW05/evidence/dryrun/`
- `HW05/working-context.md`
- `_tools/HW05/plan_builder.py`, `_tools/HW05/reset_sut.ps1`, `_tools/HW05/work/p02c-dryrun/`
- AI log: `P02c-prompt.txt` (trùng `docs/prompts/P02c-LOAD-JMX.md`), `checkpoint-P02c.md`

### Commit
- `0e4dce7` bản AI đầu
- `c425919` sửa Groovy/Java 24
- `b1dc65e` evidence dry-run và working-context
- commit AI log `EXEC-P02c-001`

### Trạng thái SUT
Backend PID 13100, khởi động lại lúc 18:17:57. DB có 600 user pool từ lượt 4, cộng 10 user `p02c_*` và các đơn của dry-run. Cần reset trước run chính thức.

### Ghi chú
- Bài học Groovy/Java 24 nên được bổ sung vào checklist của skill `api-performance-testing-jmeter`. Prompt không giao việc này nên tôi chưa sửa skill.
- Đính chính record `EXEC-P02b-001`: thời điểm kết thúc P02b ghi "~18:15" là sai; P02b thực tế kết thúc trước 18:08:41, lúc P02c bắt đầu.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P02c-001` (partial).

Dừng sau P02c, chờ prompt tiếp theo.
