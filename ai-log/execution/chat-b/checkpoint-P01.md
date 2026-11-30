## Checkpoint P01: Agent Skill `api-performance-testing-jmeter` (chat B)

**Kết quả:** skill đã xong ở nguồn `_tools/skills/api-performance-testing-jmeter/`. Bản nộp nằm ở `HW05/skills/api-performance-testing-jmeter/` và trùng khớp với nguồn (`diff -r` không khác). 4 script và template `.jmx` đã chạy thật, có cả kiểm tra âm tính. Kiểm tra lần đầu bắt được một lỗi xử lý đầu vào; tôi đã sửa và chạy lại. Commit: `3c63959` (tài liệu của A + PDF đề), `c2e62cf` (skill). Mã SUT không đổi (`server.js`/`database.js` cùng sha256, git status như P00).

### Tệp tạo/sửa
- **Skill** gồm:
  - `SKILL.md`: frontmatter `name`/`description` (description 892 ký tự, không có `<>`) và quy trình 7 bước gắn trang slide.
  - `references/` 5 tệp: `scoping-and-state.md`, `prompt-templates.md` (P-1…P-7 theo thứ tự đề yêu cầu), `review-checklist.md` (12 mục + bảng "vì sao AI sai"), `execution.md`, `analysis-and-regression.md`.
  - `assets/workflow-template.jmx`: setUp đăng ký → login lấy token → GET có Bearer; tham số hóa hoàn toàn bằng `-J`.
  - `scripts/`: `jtl_stats.py`, `p95_regression.py`, `monitor_process.ps1`, `capture_window.ps1`.
- **HW05:** `skills/…` (bản nộp), `working-context.md` (thêm mục "Skill và script"; chỉ dùng bản trong skill), `submission-manifest.md` (R20 in-progress). Thêm ghi chú P01 vào `evidence/hardware/spec.md` và `evidence/setup/p00-jmeter-smoke.md`, không sửa số liệu lịch sử.
- **`_tools/HW05/`:** xóa `jtl_stats.py` và `capture_window.ps1` để tránh bản trùng lệch; thêm `README.md` ghi việc chuyển (kèm sha256 bản cũ). Kết quả kiểm tra ở `work/p01-skill-check/`, gồm `RESULTS.md`, `t-python.log`, các bảng `.md/.json`, `synthetic-candidate.jtl`, `run-template*/`, `m3-ping.csv`, `c1-dxdiag.png`.
- **AI log:** `P01-prompt.txt` (nội dung trùng `docs/prompts/P01-SKILL.md`), `checkpoint-P01.md`, record `EXEC-P01-001`.

### Kiểm chứng (chạy thật 17:12–17:20; chi tiết trong `_tools/HW05/work/p01-skill-check/RESULTS.md`)
- **T1 `jtl_stats.py`** trên smoke P00: 6 label + TOTAL trùng khớp từng số với baseline P00 (checkout p95 10, TOTAL p95 9, 4.61 req/s). Có thêm bảng theo cửa sổ 5 s, kèm `.md`/`.json`.
- **T2 (âm tính):**
  - Lần chạy đầu với tệp không tồn tại ra traceback, exit 1, và stderr tiếng Việt lỗi mã hóa. Đã sửa: lỗi đầu vào giờ trả exit 2 và in stderr UTF-8.
  - Chạy lại: tệp không tồn tại, tệp không phải `.jtl` (`jmeter.log`), và trường hợp loại hết label đều trả exit 2 với thông báo rõ.
- **T3 `p95_regression.py`:** so smoke với chính nó → tất cả OK, exit 0.
- **T4 (âm tính, candidate giả lập** do script tạo: checkout ×3, search +1 ms):
  - checkout 10→30 ms: **REGRESSION**, exit 1.
  - search 5→6 ms (+20%): **OK** vì dưới ngưỡng 5 ms tuyệt đối.
- **T4b/T4c/T4d:**
  - Đảo chiều so sánh → **IMPROVED**.
  - `--min-samples 50` → **INSUFFICIENT**.
  - Candidate không tồn tại → exit 2.
- **M1–M4 `monitor_process.ps1`:**
  - PID 999999 → exit 2. Cổng 65011 không có listener → exit 2.
  - Theo dõi `ping` → tự dừng khi process thoát (5 mẫu).
  - Chạy song song với J1, tự tìm PID 10188 (`node`) qua cổng 3000; dừng sau 45 mẫu. CPU 0–6.2% của một core, working set 43.6–47.3 MB, private 59.6–63.7 MB.
- **J1–J3 template `.jmx`:**
  - J1 (2 VU × 25 s): 120 sample, 0 lỗi; 2 sample setUp `S0`, được loại đúng khi chạy `jtl_stats`; có dashboard.
  - J2 (`setup_users=0`): setUp không chạy vòng nào.
  - J3 (`read_expect` sai): 3/7 sample fail dù status 200, chứng tỏ assertion nội dung bắt được lỗi mà status code không bắt.
- **C1/C2 `capture_window.ps1`:** chụp được riêng cửa sổ dxdiag. PID không tồn tại → lỗi, exit khác 0.

### Giới hạn
- Kiểm tra chỉ ở tải nhẹ (1–2 VU); chưa thử `jtl_stats.py` với `.jtl` rất lớn (script đọc toàn bộ vào RAM).
- Regression T4 dùng dữ liệu giả lập, có ghi rõ trong RESULTS.
- Không chạy vòng eval/subagent của skill-creator, vì prompt cấm tạo subagent. Không chạy `quick_validate.py` được vì thiếu thư viện `yaml` (tôi không cài); đã tự kiểm tay các quy tắc của nó (khóa frontmatter, kebab-case, độ dài description ≤1024, không có `<>`).
- SUT vẫn chạy, DB có thêm user `p01tpl0x@perf.test`. Cần restart trước run chính thức.

### Việc cần sinh viên
- Video demo skill trên một nhóm endpoint trọn vẹn (đề §7), sẽ làm sau khi có plan thật.
- Xác nhận workflow với nhóm.
- Quyết định có đăng bug lockout hay không.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P01-001` (partial).

Dừng sau P01, chờ prompt tiếp theo.
