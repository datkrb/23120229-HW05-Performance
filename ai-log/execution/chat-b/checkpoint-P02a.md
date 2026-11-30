## Checkpoint P02a — Load: workflow + correlation + CSV (bản AI, chat B)

**Kết quả:** đã có bản thiết kế AI đầu cho workflow (dùng chung cho Load, Stress và Spike), CSV, mục State & reset và các rủi ro dữ liệu. Mọi path và body đã đối chiếu với probe thật: P00, cộng thêm probe search và contract chạy ở P02a. Chưa chọn tham số tải, chưa có `.jmx`. Commit `151cf0c` `design(load): workflow and CSV data (AI draft P02a)`. Phần review trong tài liệu là **AI tự kiểm**, không thay human review. Các quyết định còn chờ sinh viên duyệt.

### Tệp tạo/sửa
- `HW05/ai-draft/load/P02a-workflow-data.md`: bản AI đầu, nguyên văn (sha256 `97d58bfc…88e8`).
- `HW05/design/workflow.md`: bản làm việc, ban đầu trùng bản AI, có thêm mục "Lịch sử chỉnh sửa".
- `HW05/data/users.csv` (300 dòng), `search_keywords.csv` (18 dòng), `orders.csv` (40 dòng). Tất cả là dữ liệu giả: email `.test`, địa chỉ "Kho thử nghiệm số NN"; không có ký tự `'`.
- `HW05/working-context.md`: thêm dòng trạng thái P02a.
- `_tools/HW05/gen_load_data.py`: sinh CSV tất định.
- `_tools/HW05/work/p02a-search-probe.txt`: 17 từ khóa đã probe.
- `_tools/HW05/work/p02a-contract-check.txt`: đăng ký user riêng, login, detail id 2 (price là chuỗi), cart với price chuỗi lẫn số đều 200, checkout, my-orders chứa orderId. JWT đã che.
- AI log: `P02a-prompt.txt` (trùng `docs/prompts/P02a-LOAD-WORKFLOW-DATA.md`), `checkpoint-P02a.md`, record `EXEC-P02a-001`.

### Workflow tóm tắt
Mỗi vòng là một phiên mua hàng và lấy một user mới từ pool.

| # | Request | Nhóm | Extractor | Assertion dự kiến |
|---|---|---|---|---|
| 1 | `POST /api/login` | auth-heavy | `token` ← `$.token` | 200 + có token |
| 2 | `GET /api/products?search=${keyword}` | read-heavy | `pid` ← `$[*].id` (lấy ngẫu nhiên); không có kết quả thì dùng `fallback_product_id` | 200, mảng JSON |
| 3 | `GET /api/products/${pid}` | read-heavy | `pname`, `pprice` | `$.id == pid` (bắt trường hợp 200 `{}`) |
| 4 | `POST /api/cart` (Bearer) | transactional | — | "Added to cart" |
| 5 | `POST /api/checkout` (Bearer), `total = price × quantity` | transactional | `orderId` | có `$.orderId` |
| 6 | `GET /api/orders/my-orders` (Bearer) | read, xác nhận giao dịch | — | body chứa `"id":${orderId},` |

### Số dòng CSV và lý do
| Tệp | Số dòng | Lý do |
|---|---|---|
| `users.csv` | 300 | Dự kiến Stress tối đa ~250 VU và đỉnh Spike ~150–200 VU; 300 ≈ 1.2 × 250 để pool ≥ số VU đồng thời. Sẽ chốt ở P02b; nếu cần, sinh lại bằng `--users N`. Cấu hình `shareMode.all`, `recycle=true`. |
| `search_keywords.csv` | 18 | 14 từ khóa có kết quả (có dấu: `Tai nghe`, `Bàn phím`, `phím cơ`) và 4 không có kết quả (~22%). |
| `orders.csv` | 40 | `quantity` 1–3, địa chỉ hư cấu không có dấu phẩy. |

### State & reset
- **Tạo user:** setUp Thread Group gọi `POST /api/register` cho 300 user (label `S0`, được loại khi phân tích).
- **Tránh lockout:** workflow không có đăng nhập sai; mỗi VU dùng một user tại một thời điểm.
- **Reset trước mỗi run:** `stop.ps1` → `start.ps1` (DB seed lại), kiểm `GET /api/products` trả 5 sản phẩm, rồi để setUp đăng ký lại; ghi từng bước.
- **Dự phòng:** chờ ≥181 s rồi đăng nhập đúng một lần, hoặc dùng pool email gắn run-id.

### Rủi ro đã ghi (D1–D8)
- Register cho trùng email.
- Giỏ in-memory tăng mãi, ảnh hưởng số đo bộ nhớ khi soak.
- Product không tồn tại vẫn trả 200 `{}`.
- `price` dạng chuỗi ở id chẵn.
- Backend nhận `total_amount` từ client.
- Payload my-orders lớn dần theo số đơn.
- `LIKE` phân biệt hoa/thường với chữ có dấu (`BÀN PHÍM` trả `[]`): mới phát hiện ở P02a, chưa đủ oracle để coi là bug.
- Login trả mật khẩu trong response.

### Quyết định chờ sinh viên duyệt
1. Pool 300 user.
2. Đăng nhập ở mọi vòng.
3. Khoảng 22% từ khóa không có kết quả.
4. Reset bằng restart trước mỗi run.
5. Không dùng từ khóa chữ hoa có dấu.

### Giới hạn
- Cơ chế fallback `pid`, cách tính `total` và hành vi `shareMode.all` khi số VU vượt pool mới là thiết kế, chưa chạy trong JMeter (để P02d).
- DB SUT đang chạy có thêm user `perf_check_p02a@loadtest.test` (ngoài pool); reset trước run chính thức.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P02a-001` (partial).

Dừng sau P02a, chờ prompt tiếp theo.
