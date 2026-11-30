Vai trò: Chat thực hiện. Tiếp tục HW05 (P02a). A đã đối soát P01: **chấp nhận** (skill `api-performance-testing-jmeter` nguồn = bản nộp, 18 kiểm tra script chạy thật gồm âm tính, lỗi tìm thấy đã sửa và ghi lại; commit c2e62cf, dd1db85). Workflow đã được sinh viên xác nhận không trùng nhóm.

Ghi chú phương pháp (đề §2, §6 T1 tr.4: "drive an AI tool step by step, not with a single generic prompt"): thiết kế Load được chia thành nhiều prompt riêng (P02a → P02b → P02c → P02d). Mỗi prompt là một lượt AI thiết kế; mỗi lượt lưu **bản AI đầu nguyên văn** vào `HW05/ai-draft/load/` trước mọi chỉnh sửa, ghi log record riêng. Không làm trước bước của prompt sau. Bạn là AI thiết kế; việc review của bạn là AI review, không thay human review của sinh viên — đánh dấu rõ.

Dùng skill `api-performance-testing-jmeter` (`_tools/skills/api-performance-testing-jmeter/SKILL.md`, `references/scoping-and-state.md`, `references/prompt-templates.md`).

Bước này (P02a — workflow + correlation + dữ liệu CSV, chưa chọn tham số tải, chưa viết `.jmx`):
1. Đặc tả workflow cuối cùng cho cả 3 kịch bản (bảng: bước | method + path | nhóm endpoint | FR + trích SRS | input | correlation/extractor | điều kiện thành công theo SRS và theo contract đã probe ở P00). Giải thích ngắn workflow phủ từng nhóm endpoint auth-heavy/read-heavy/transactional thế nào (đề §6 T1 yêu cầu "briefly justify").
2. Thiết kế dữ liệu CSV trong `HW05/data/`: tối thiểu `users.csv` (pool user riêng, số dòng đủ cho số VU tối đa dự kiến của Stress/Spike — nêu con số dự kiến và lý do, sẽ chốt ở P02b), `search_keywords.csv` (từ khóa có/không kết quả, có dấu tiếng Việt; **không** cố ý đưa ký tự SQL như `'`), dữ liệu đơn hàng/sản phẩm nếu cần (product id lấy động từ kết quả search hay từ CSV — chọn và lý giải). Ghi cột, sharing mode/recycle/stop-on-EOF dự kiến cho từng tệp.
3. Cơ chế tạo pool user mỗi run (setUp Thread Group `POST /api/register` hoặc script seed), cách tránh lockout chéo (mỗi VU một user, không đăng nhập sai trong workflow chính), quy trình reset giữa run (theo kết quả đo P00) — ghi thành mục "State & reset" sẽ dùng chung cho Load/Stress/Spike.
4. Liệt kê rủi ro dữ liệu đã biết từ P00 (register cho trùng email, giỏ in-memory không xóa sau checkout, `/api/products/:id` không tồn tại trả 200 `{}`, `price` chuỗi ở id chẵn) và ảnh hưởng tới assertion/kết quả.

Artifact: `HW05/ai-draft/load/P02a-workflow-data.md` (nguyên văn output thiết kế của bạn), `HW05/design/workflow.md` (bản làm việc, ban đầu = bản AI), `HW05/data/*.csv`. Chưa tạo `.jmx`.
Tiêu chí: mọi path/body khớp contract đã probe; số dòng CSV có lý do; không có dữ liệu thật/riêng tư; ghi rõ phần nào là đề xuất AI chờ sinh viên duyệt.
Commit: `design(load): workflow and CSV data (AI draft P02a)`.
AI log: `HW05/ai-log/execution/chat-b/`, ID `EXEC-P02a-…`; prompt này do AI điều phối (chat A) soạn và gửi bằng SendMessage.
Checkpoint: tệp tạo/sửa, bảng workflow tóm tắt, số dòng mỗi CSV, log ID, commit. Dừng sau P02a.
