Vai trò: Chat thực hiện. Tiếp tục HW05 (P01). A đã đối soát checkpoint P00 của bạn: **chấp nhận** (commit d95ca80…f47f641; JMeter 5.6.3 checksum khớp; workflow 6 request 200; lockout đo thật 2 lần sai / ~180 s; hardware report hostname `LAPTOP-S2UJ5VI8` khớp HW04; smoke 1 VU 0 lỗi; SUT chỉ đổi `backend/database.sqlite` runtime; log EXEC-P00-001 `partial` có ghi `missing` cụ thể — đúng cách).

Trước khi làm: commit baseline riêng các tệp chưa track do A/đề tạo — `HW05/2026.HW05.Performance Testing_En (1).pdf` và `HW05/docs/assignment-analysis.md`, `HW05/docs/prompt-plan.md`, `HW05/docs/prompts/` (tài liệu điều phối của A, không phải AI log của bạn; message vd. `docs(hw05): add assignment PDF and coordinator docs`). Bug candidate lockout: giữ local, chưa đăng (chờ sinh viên quyết định ở bước bug). Workflow vẫn chờ sinh viên xác nhận với nhóm — không ảnh hưởng bước này.

Bước này (P01 — Agent Skill, §7 đề, 10 điểm): xây Agent Skill tái dùng cho quy trình performance testing + phân tích log, đặt tên theo năng lực, **không theo số HW**: `api-performance-testing-jmeter`. Skill phải dùng được cho **endpoint group khác** sau này (đề §7), nên không hardcode EShop/HW05; ví dụ EShop chỉ để trong phần ví dụ.

Vị trí: nguồn tại `D:/KI7/testing/_tools/skills/api-performance-testing-jmeter/`, bản nộp copy vào `HW05/skills/api-performance-testing-jmeter/`. Dùng `anthropic-skills:skill-creator` nếu có để định dạng đúng (frontmatter `name`, `description` nói rõ khi nào kích hoạt). Tham khảo cấu trúc (không chép nội dung) `_tools/skills/playwright-data-driven-automation/`.

Nội dung skill — quy trình làm được, gắn trang slide đã ghi ở `HW05/docs/slide-notes.md`:
1. Phạm vi: map workflow → endpoint group (auth-heavy/read-heavy/transactional), contract thật (probe), trạng thái dùng chung, cơ chế chặn (lockout, rate limit), reset trạng thái.
2. Thiết kế từng bước với AI (khung prompt mẫu theo thứ tự: workflow + correlation token → CSV data → tham số theo loại test Load/Stress/Spike/Soak có căn cứ baseline và phần cứng → assertion → listener/report view → tên plan theo quy ước truyền vào). Lưu bản AI đầu nguyên văn (`ai-draft/`) trước khi sửa.
3. Checklist human review plan AI: ramp-up/think-time phi thực tế, số VU vượt pool user hoặc phần cứng, thiếu correlation token, assertion yếu (chỉ status code), CSV sharing/recycle sai, lockout/negative login làm bẩn run, listener nặng (View Results Tree) trong run tải, setUp/tearDown lẫn vào số liệu, đường dẫn tuyệt đối. Ghi diff + lý do AI sai (prompt/model/endpoint).
4. Thực thi: non-GUI `jmeter -n -t … -l <jtl> -e -o <html>`; cấu hình lưu `.jtl` đầy đủ; giám sát tài nguyên process backend song song; quy trình reset giữa run có ghi bước; giới hạn khi load generator chung máy SUT.
5. Phân tích có kiểm chứng: số liệu chuẩn từ raw `.jtl` (theo label, loại setUp), cách đọc p50/p90/p95/p99, throughput, error%, theo cửa sổ thời gian; xác định ngưỡng soak (max stable RPS, memory ceiling) với tiêu chí "ổn định" nêu rõ.
6. Review phân tích AI: bảng misinterpretation (AI nói | giá trị đúng từ `.jtl` + lệnh tính | giải thích); phân loại đề xuất tối ưu feasible/hallucinated dựa trên mã/stack thật.
7. Regression p95 cho continuous testing: so baseline vs run mới, ngưỡng % và kiểm nhiễu.

Script trong `scripts/` của skill (tái dùng/tổng quát hóa từ `_tools/HW05/jtl_stats.py`, `capture_window.ps1`; không để bản trùng lệch — sau khi đưa vào skill, cập nhật working-context chỉ dùng bản trong skill):
- `jtl_stats.py`: thống kê theo label + tổng + theo cửa sổ thời gian; tùy chọn loại label theo tiền tố; xuất Markdown/JSON; ghi rõ phương pháp percentile.
- `monitor_process.ps1`: lấy mẫu CPU%/Working Set/Private Bytes/handles của một PID (hoặc process theo cổng lắng nghe) mỗi N giây ra CSV, dừng theo thời lượng hoặc khi PID dừng.
- `p95_regression.py`: so hai `.jtl` (baseline/candidate) theo label, báo p95 delta và cờ regression theo ngưỡng.
- (tùy chọn) template `.jmx` tham số hóa bằng `-J` cho workflow có login + CSV.
Kiểm tra từng script **chạy thật** trên smoke `_tools/HW05/work/smoke/run-1vu/` (và một lượt smoke ngắn có monitor chạy song song), gồm ít nhất một kiểm tra âm tính (vd. regression giả lập bằng hai jtl khác nhau, hoặc PID không tồn tại). Ghi kết quả vào `_tools/HW05/work/p01-skill-check/RESULTS.md`.

Không thiết kế 3 test plan nộp ở bước này. Commit có message rõ (vd. `feat(skill): add api-performance-testing-jmeter skill`). Cập nhật `HW05/working-context.md` và manifest (R skill).
AI log: tiếp tục `HW05/ai-log/execution/chat-b/`, ID `EXEC-P01-…`; prompt này do AI điều phối (chat A) soạn và gửi bằng SendMessage.
Checkpoint: tệp tạo/sửa, kiểm chứng (script chạy thật ra gì, kể cả kiểm tra âm tính), log ID, commit. Dừng sau P01.
