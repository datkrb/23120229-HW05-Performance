## Checkpoint P00 — HW05 intake + setup (chat B)

**Kết quả chính:** JMeter 5.6.3 đã cài, SHA-512 khớp. Workflow 6 request đều trả 200. Lockout đo thật **lệch SRS**: khóa sau 2 lần sai, khóa ~180 s, và chưa reset bộ đếm khi hết khóa. Smoke 1 VU: 122 sample, 0 lỗi. Repo local `HW05/` có 4 commit cho P00 và 1 commit AI log. Mã SUT không bị sửa.

### Tệp tạo/sửa
- Repo `HW05/` (branch `main`): `.gitignore`, `submission-manifest.md` (31 yêu cầu + 8 điểm đối chiếu với phân tích A), `docs/slide-notes.md`, `evidence/hardware/{spec.md, dxdiag.txt, dxdiag-system.png}`, `evidence/setup/p00-jmeter-smoke.md`, `working-context.md`, `ai-log/execution/chat-b/{P00-prompt.txt, checkpoint-P00.md, prompt_log.jsonl, prompt_log.md}`.
- `_tools/HW05/`: `probe_api.py`, `probe_lockout.py`, `jtl_stats.py`, `capture_window.ps1`. Trong `work/` có:
  - `sources/`: text trích từ đề và slide
  - `sut-baseline/`: trạng thái git SUT trước và sau
  - `api-probe/`, `lockout-probe/`: kết quả probe và `bug-candidate-lockout.md`
  - `sut-issues/issues-raw.json`, `jmeter-version.txt`
  - `smoke/`: plan tạm, CSV, `run-1vu/` gồm `.jtl`, dashboard và `baseline-1vu.md`
- `D:/KI7/tools/apache-jmeter-5.6.3/`; tệp zip và `.sha512` nằm ở `D:/KI7/tools/_downloads/jmeter-5.6.3/`.

### Kiểm chứng
- `sha512sum -c` cho kết quả `apache-jmeter-5.6.3.zip: OK`. `jmeter.bat --version` hiện banner 5.6.3 và chạy được với Java 24.0.1.
- `start.ps1` (không dùng `-Mobile`): `GET :3000/api/products` trả 200. `probe_api.py` với `test@eshop.com`:
  - login, search, detail, cart, checkout (`orderId`) và my-orders đều trả 200.
  - `POST /api/register` trả 200 và `id`. API cho đăng ký trùng email và nhận mật khẩu yếu. Không có token thì trả 401.
  - JWT đã được che trong evidence.
- Git của SUT trước và sau chỉ khác hash `backend/database.sqlite` (dữ liệu runtime). Các thay đổi khác đã có sẵn từ trước HW05.
- Hostname `LAPTOP-S2UJ5VI8` khớp với evidence HW04 (`"Host"` trong `HW04/automation/reports/summary.json`). Không tìm thấy hostname dạng text trong HW03.
- Ảnh dxdiag chụp riêng cửa sổ bằng PrintWindow. Lần chụp đầu bằng CopyFromScreen dính nội dung khác trên màn hình người dùng nên đã xóa ngay; tệp đó không vào repo.

### Lockout (4 user tự đăng ký, 16:17–16:23)
SRS quy định cộng 1 mỗi lần sai, khóa 30 s khi sai ≥3 lần. Kết quả thật:
- Sai 1 lần rồi nhập đúng: 200.
- Sai 2 lần rồi nhập đúng: **403**.
- Sai 4 lần liên tiếp: 401, 401, **403**, 403.
- Mở khóa tại **+180.6 s**; lần poll cuối còn 403 là +175.5 s.
- Khóa hết hạn nhưng chưa đăng nhập đúng: chỉ cần sai thêm 1 lần là **khóa lại ngay**.

Không trùng với 43 issue ở `datkrb/SUT_Issue` (đọc qua REST API, không đăng gì). Có 3 cách reset:
- Restart backend: seed lại DB, mất user đã đăng ký nên cần setUp đăng ký lại.
- Chờ ≥181 s rồi đăng nhập đúng một lần.
- Dùng pool email mới cho mỗi run.

### Baseline 1 VU (p95, ms, nearest-rank)
| Request | login | search | detail | cart | checkout | my-orders | tổng |
|---|---|---|---|---|---|---|---|
| p95 (ms) | 7 | 5 | 6 | 7 | 10 | 5 | 9 |

Throughput khoảng 4.6 req/s với think time 200 ms. Dashboard nội suy percentile (login 7.95) và tính cả setUp vào Total.

### Giới hạn / blocker
- Tải từ archive.apache.org mất khoảng 50 phút (~30 KB/s).
- JMeter và SUT chạy cùng máy.
- SUT vẫn đang chạy và DB còn dữ liệu probe; cần restart trước run chính thức.
- Tài liệu của A (`docs/assignment-analysis.md`, `prompt-plan.md`, `prompts/`) và PDF đề chưa được commit, để A quyết định.

### Việc cần sinh viên
- Xác nhận workflow với nhóm.
- Quyết định có đăng bug lockout hay không.
- Push repo public, quay video có giọng thật, upload YouTube, tự đánh giá điểm.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` và `.md`, record `EXEC-P00-001` (partial: thiếu transcript tool và giờ nhận prompt chính xác).

Dừng sau P00, chờ prompt tiếp theo.
