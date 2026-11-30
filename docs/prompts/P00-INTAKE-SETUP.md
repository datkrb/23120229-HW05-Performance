Vai trò: Chat thực hiện.
Dùng skill software-testing-ai-first (`D:/KI7/testing/_tools/skills/software-testing-ai-first/SKILL.md`) cho HW05 — Performance Testing môn Kiểm thử phần mềm. Một chat khác phụ trách phân tích/điều phối; bạn thực hiện bước này và tự ghi AI log của chính chat bạn. Trao đổi tiếng Việt. Không tạo chat/session/subagent khác để chuyển việc.

Workspace: `D:/KI7/testing` (đọc `AGENTS.md`). Thư mục bài: `D:/KI7/testing/HW05`. Script phụ trợ đặt ở `D:/KI7/testing/_tools/HW05/`, output tạm ở `_tools/HW05/work/`.

Nguồn cần đọc:
- Đề: `HW05/2026.HW05.Performance Testing_En (1).pdf` (toàn bộ 9 trang) và phân tích của chat A: `HW05/docs/assignment-analysis.md` (đối chiếu lại với đề và mã, không tin mù quáng).
- Quy định chung: `___2026.Homework.Policies.md`.
- Slide: `slide/S11.2_Performance Testing.pdf` và `slide/EN.Performance & Stress Testing AI-First (Redesigned).pdf` — đọc và ghi lại các trang về loại test (load/stress/spike/soak), chỉ số (p90/p95, throughput, error rate), quy trình AI-first, để các bước sau trích dẫn đúng trang vật lý.
- SRS/SUT: `eshop-sut/README.md` FR-02, FR-05, FR-06, FR-07, FR-08, FR-11; `eshop-sut/api_specification.md`; `eshop-sut/LOCAL_SETUP.md`, `start.ps1`, `stop.ps1`; `eshop-sut/backend/server.js` chỉ để biết contract/trạng thái (oracle là SRS).
- Mẫu log: `_tools/skills/software-testing-ai-first/references/templates.md`, `two-chat-workflow.md`; helper `_tools/skills/software-testing-ai-first/scripts/append_ai_log.py`.
- Tham khảo cấu trúc (không sao chép nội dung/kết quả): `HW04/README.md`, `HW04/working-context.md`.

Phạm vi đã chốt (workflow chờ sinh viên xác nhận với nhóm, vẫn làm P00 được vì chỉ là setup):
- Student ID `23120229`. Công cụ JMeter (Java 24 có sẵn).
- Workflow end-to-end duy nhất cho cả Load/Stress/Spike: `POST /api/login` (auth-heavy) → `GET /api/products?search=` → `GET /api/products/:id` (read-heavy) → `POST /api/cart` → `POST /api/checkout` (transactional) → `GET /api/orders/my-orders`. Không dùng endpoint admin/category (đã có bạn cùng nhóm chọn).
- Người dùng **đã cho phép** tải Apache JMeter 5.6.3 binary zip từ `https://archive.apache.org/dist/jmeter/binaries/` về `D:/KI7/tools/` (kiểm SHA-512 với tệp `.sha512` cùng nguồn trước khi giải nén). Không cài plugin hay tải gì khác nếu chưa hỏi.
- **Không**: tạo repo GitHub, push, đăng issue, upload YouTube, sửa mã SUT.

Bước này (P00 — intake + setup; chưa thiết kế 3 test plan):
1. Intake: tạo `HW05/submission-manifest.md` (yêu cầu | nguồn §/trang | sản phẩm | bắt buộc/khuyến khích | trạng thái), ghi sai lệch nếu thấy phân tích A sai; tạo `HW05/docs/slide-notes.md` ghi trang slide đã đọc và ý chính dùng cho bài.
2. Git repo local tại `HW05/` (branch `main`), `.gitignore` hợp lý (không ignore `.jtl`/HTML report chính thức sau này; ignore thư mục scratch). Không đụng repo SUT; ghi baseline `git status` của `eshop-sut` trước/sau vào `_tools/HW05/work/`.
3. Tải + kiểm SHA-512 + giải nén JMeter 5.6.3; xác minh `jmeter.bat --version` (hoặc `-v`) chạy với Java 24; ghi đường dẫn và phiên bản.
4. Khởi động SUT bằng `eshop-sut/start.ps1` (không `-Mobile`); kiểm `:3000` trả 200; chạy tay một lượt workflow 6 request bằng curl/PowerShell với `test@eshop.com` để xác nhận contract thật (body/response của login, cart, checkout, my-orders); kiểm `POST /api/register` để biết cách tạo pool user cho CSV. Che token khi lưu evidence.
5. Xác nhận thực nghiệm cơ chế lockout và cách reset: dùng **một user tự đăng ký riêng** (không dùng tài khoản seed), đăng nhập sai liên tiếp, ghi số lần sai đến khi bị 403 và thời gian khóa quan sát được; so với SRS FR-02 (+1/lần, ≥3 lần, 30 s). Ghi các cách reset khả thi (restart backend → seed lại; chờ hết hạn) và hệ quả (mất user đã đăng ký → cần setUp tạo lại). Ghi như bug candidate, kiểm trùng với issue đã có ở `datkrb/SUT_Issue` bằng cách đọc (không đăng).
6. Hardware report: thu thập spec (CPU, số core/thread, RAM, ổ đĩa, OS build, hostname, phiên bản Node/Java/JMeter) vào `HW05/evidence/hardware/spec.md` dạng bảng; xuất `dxdiag /t` ra text; đối chiếu hostname với evidence HW03/HW04 (ghi nơi tìm thấy). Ảnh chụp màn hình dxdiag: nếu tự chụp được thì lưu PNG, nếu không thì ghi vào checklist việc sinh viên.
7. Smoke JMeter: một plan tạm (không theo quy ước tên, đặt ở `_tools/HW05/work/`) chạy workflow 1 VU × vài vòng ở chế độ non-GUI, sinh `.jtl` + HTML dashboard tạm, để chứng minh hạ tầng chạy được và có số baseline 1 VU (p95 từng request). Đây không tính là test plan nộp.
8. Tạo `HW05/working-context.md` (vai trò hai chat, phạm vi, trạng thái, hạ tầng, lockout, bước tiếp).
9. Commit từng bước có message rõ (vd `chore(hw05): init repo and manifest`, `chore(hw05): hardware report`, `test(smoke): jmeter infra smoke`).

Artifact: `HW05/submission-manifest.md`, `HW05/docs/slide-notes.md`, `HW05/evidence/hardware/`, `HW05/working-context.md`, `_tools/HW05/work/` (smoke, baseline SUT, lockout probe), `HW05/ai-log/execution/chat-b/`.
Tiêu chí kiểm tra: JMeter đúng phiên bản, checksum khớp; workflow 6 request trả mã thành công thật; quan sát lockout có số liệu thật; spec có hostname; smoke `.jtl` + dashboard tồn tại; git log có commit; SUT không bị sửa.
AI log: `HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ Markdown do helper sinh), ID `EXEC-P00-001`…; lưu prompt nhận nguyên văn (prompt này do AI điều phối — Claude Code chat A — soạn và gửi bằng công cụ tạo session theo yêu cầu sinh viên), output nguyên văn của bạn, công cụ/model nếu biết, thời gian Asia/Saigon thật; phần không capture được ghi `partial` + `missing`.
Checkpoint: trả danh sách tệp tạo/sửa, lệnh kiểm chứng + kết quả, kết quả lockout, baseline 1 VU, giới hạn/blocker, việc cần sinh viên, log ID/path, commit hash. Dừng sau P00, chờ prompt tiếp theo.
