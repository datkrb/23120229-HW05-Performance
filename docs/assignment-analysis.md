# HW05 — Phân tích đề (chat A phân tích/điều phối)

Ngày 2026-11-30, Asia/Saigon (+07:00). Tài liệu điều phối của chat A; **không phải AI log**. AI log chỉ của chat B thực hiện.

## Nguồn đã đọc

- `HW05/2026.HW05.Performance Testing_En (1).pdf` (9 trang, đọc toàn văn).
- `eshop-sut/README.md` FR-02, FR-05, FR-06; `eshop-sut/LOCAL_SETUP.md`; `eshop-sut/backend/server.js` (route `/api/login`, `/api/products`, `/api/cart`, `/api/checkout`, `/api/orders/my-orders`), `backend/database.js` (seed).
- Mẫu điều phối HW04: `HW04/docs/prompt-plan.md`, `HW04/docs/prompts/P00-INTAKE-SETUP.md`, `HW04/working-context.md`.
- Slide liên quan (chat B phải mở và trích trang khi dùng): `slide/S11.2_Performance Testing.pdf`, `slide/EN.Performance & Stress Testing AI-First (Redesigned).pdf`. Chat A mới định tuyến theo tên tệp, chưa đọc nội dung.

## Môi trường đã kiểm tra (2026-11-30)

- Java 24.0.1 có sẵn; **chưa có JMeter/k6**. Người dùng cho phép chat B tải Apache JMeter 5.6.3 binary zip từ archive.apache.org về `D:/KI7/tools/` (kiểm SHA-512).
- Hostname `LAPTOP-S2UJ5VI8` (đề §11 yêu cầu hostname khớp các HW trước — chat B đối chiếu với evidence HW03/HW04).
- Student ID `23120229`; GitHub `datkrb`; Issues SUT `datkrb/SUT_Issue` (quyền đăng issue phải được người dùng cho phép lại ở HW05).
- SUT: backend Express + SQLite `:3000`; `start.ps1` DROP + seed mỗi lần khởi động (chỉ 2 user, 5 sản phẩm).

## Phạm vi workflow (đề §5, Task 1)

Người dùng cho biết một thành viên nhóm đã chọn: *Admin login → xem danh mục → tạo → cập nhật → xóa danh mục* (Pool C, FR-12/FR-14). Đề xuất của chúng ta không dùng endpoint admin/category nào → không trùng. **Người dùng xác nhận đã báo nhóm, không trùng (2026-11-30).**

Workflow đề xuất (cùng một workflow cho cả Load/Stress/Spike):

| # | Request | Nhóm endpoint | FR | Dữ liệu CSV |
|---|---|---|---|---|
| 1 | `POST /api/login` | auth-heavy | FR-02 | `users.csv` (email, password) |
| 2 | `GET /api/products?search=<kw>` | read-heavy | FR-05 | `search_keywords.csv` |
| 3 | `GET /api/products/:id` | read-heavy | FR-06 | id lấy từ kết quả bước 2 (JSON extractor) hoặc `products.csv` |
| 4 | `POST /api/cart` (Bearer) | transactional | FR-07 | product_id, quantity |
| 5 | `POST /api/checkout` (Bearer) | transactional | FR-08 | `orders.csv` (shipping_address, …) |
| 6 | `GET /api/orders/my-orders` (Bearer) | read (xác nhận giao dịch) | FR-11 | — |

Tin nhắn gợi ý gửi nhóm: *"HW05 mình chọn workflow user: Login → tìm kiếm sản phẩm → xem chi tiết → thêm giỏ → checkout → xem lịch sử đơn (API /api/login, /api/products, /api/products/:id, /api/cart, /api/checkout, /api/orders/my-orders). Không đụng admin/category. Ai trùng báo mình nhé."*

## Điểm kỹ thuật quan trọng từ mã SUT (chat B kiểm lại, không coi là oracle)

- **Lockout lệch SRS**: SRS FR-02 tăng bộ đếm 1/lần sai, khóa 30 s sau ≥3 lần; code tăng **+2** và khóa **180 s** → khóa sau 2 lần sai. Ảnh hưởng thiết kế negative-login và quy trình reset giữa các run. Đây có thể đã là issue cũ trong `datkrb/SUT_Issue` — kiểm trùng trước khi báo.
- **Reset lockout**: không có API admin mở khóa; cách khả thi: restart backend (`stop.ps1`/`start.ps1` → DB seed lại, mất user đã đăng ký) hoặc chờ hết `locked_until`. Do đó CSV user phải được tạo lại bằng **setUp Thread Group** (`POST /api/register`) đầu mỗi run hoặc script seed riêng. Ghi quy trình reset là yêu cầu bắt buộc của đề.
- Chỉ có 2 user seed → cần pool user riêng (ví dụ ≥ số VU tối đa) để tránh tranh chấp/lockout chéo; không dùng `admin@eshop.com`.
- `GET /api/products?search=` ghép chuỗi SQL trực tiếp → từ khóa CSV có ký tự `'` sẽ gây 500 (lỗi bảo mật/chức năng — không phải mục tiêu HW05; chỉ ghi nhận nếu xuất hiện thật trong run, tránh cố ý biến bài perf thành SQLi).
- Giỏ hàng lưu **in-memory** (`userCarts`) không giới hạn → bộ nhớ tăng theo số lần add-to-cart; ứng viên quan sát memory ceiling khi soak.
- Checkout tin `total_amount` từ client, không xóa giỏ → assertion nên kiểm `orderId` trả về, không kiểm tổng tiền theo server.
- SQLite một file, `sqlite3` driver mặc định → ứng viên nghẽn ghi khi stress; đề gợi ý đánh giá đề xuất "SQLite WAL / index / connection pool" ở Task 2 (connection pool với SQLite là ví dụ dễ "hallucinated").

## Bản đồ yêu cầu

| Yêu cầu | Nguồn | Sản phẩm | Loại | Trạng thái |
|---|---|---|---|---|
| 3 test plan Load/Stress/Spike, cùng workflow, phủ 3 nhóm endpoint, AI thiết kế từng bước | §6 T1, tr.4 | `.jmx` ×3 + snapshot bản AI đầu | bắt buộc | planned |
| Tham số think-time/ramp-up/VU có lý giải | §6 T1 | report | bắt buộc | planned |
| Data-driven CSV | §6 T1 | `data/*.csv` | bắt buộc | planned |
| 3 listener khác loại (VRT/Summary/Aggregate…) | §6 T1 | trong `.jmx` | bắt buộc | planned |
| Tên `23120229_{Load|Stress|Spike}_{YYYYMMDD}` | §6, §11 | tên tệp `.jmx` | bắt buộc, TA kiểm | planned |
| Review/fix plan AI + vì sao AI sai | §6 T1 tr.4–5 | report + diff | bắt buộc | planned |
| Chạy 3 kịch bản; mỗi run ảnh tool + resource monitor của backend; hardware report (dxdiag + bảng spec); reset lockout có ghi bước | §6 T1 tr.5 | `evidence/` | bắt buộc | planned; ảnh "cùng khung" có thể cần SV |
| 3 `.jtl` raw đầy đủ + 3 HTML report folder | §6, §11, §14 | `results/` | bắt buộc | planned |
| Soak 10–15 phút, ngưỡng (max stable RPS, memory ceiling) | §6 T1 tr.5 | `.jtl` soak + số liệu | bắt buộc | planned |
| Video YouTube unlisted ≥6 phút, tool + monitor cùng khung, giọng Việt của SV | §6, §11 | link | bắt buộc | **SV tự quay/upload**; AI soạn kịch bản |
| GitHub Issues cho bug thật | §6 T1 | `bug-report.md` + issue | bắt buộc nếu có bug | chờ quyền đăng |
| Task 2: AI phân tích `.jtl` + ngưỡng; SV review, trích giá trị đúng từ raw jtl; phân loại đề xuất tối ưu feasible/hallucinated | §6 T2 | `analysis/` | bắt buộc (10đ) | planned |
| Task 3: mô hình CPT (watch commit → quyết định chạy → flag p95 regression), flow chart, trade-off | §6 T3 | mục kết luận | bắt buộc (10đ) | planned |
| Agent Skill + video demo trên một nhóm endpoint | §7 | skill + link | khuyến khích (10đ) | planned; tên theo năng lực, không theo HW |
| AI Audit Report, AI Critique 200–300 từ (MD + PDF) | §9, §10 | `ai-audit.md`, `ai-critique.md` | bắt buộc | planned |
| Commit mỗi bước + git log text | §12 | `git-log.txt` | bắt buộc | planned |
| README self-assessment + test summary; ZIP `23120229_HW05_AI_Performance_<grade>.zip` | §14 | ZIP | bắt buộc | planned |

Rubric §15: Load 30 · Stress 20 · Spike 20 · Task 2 10 · Task 3 10 · Agent Skill 10. Không áp rubric HW02–HW04.

## Skill chuyên môn

Chưa có skill performance trong `_tools/skills/`. Sẽ xây skill năng lực **`api-performance-testing-jmeter`** (thiết kế plan JMeter data-driven, chạy non-GUI, reset trạng thái, phân tích `.jtl` có kiểm chứng số liệu, so sánh p95 baseline) tại `_tools/skills/`, bản nộp copy vào `HW05/skills/`. Skill này cũng cung cấp script tính số liệu chuẩn từ `.jtl` dùng làm "giá trị đúng" ở Task 2.

## Giới hạn / việc của sinh viên

- Video demo (giọng thật), upload YouTube, review & ký, chọn điểm tự đánh giá: sinh viên.
- Ảnh "tool + resource monitor cùng khung": chat B có thể chụp màn hình desktop khi JMeter GUI/HTML report và Task Manager cùng mở, nhưng nếu không làm được tự động thì để SV chụp theo checklist.
- Số liệu ngưỡng phụ thuộc máy thật; JMeter và SUT chạy cùng máy → phải ghi rõ hạn chế đo (load generator tranh CPU với backend).
- Task 2: "AI phân tích" phải là output thật của một lượt AI riêng (snapshot nguyên văn); không được dựng sẵn lỗi cho AI để có cái "bắt". Nếu AI không đọc sai chỉ số nào thì báo thật.
