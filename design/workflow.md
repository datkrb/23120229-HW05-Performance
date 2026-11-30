<!-- Bản làm việc. Ban đầu = bản AI ai-draft/load/P02a-workflow-data.md (2026-11-30). Mọi chỉnh sửa sau review ghi ở mục 'Lịch sử chỉnh sửa' cuối tệp. -->

# P02a — Workflow, correlation và dữ liệu CSV (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B thực hiện, model claude-opus-5-5) tạo ngày 2026-11-30 ~17:50–18:00 (+07:00) theo prompt P02a. Đây là **đề xuất AI chờ sinh viên duyệt**; mọi nhận xét "AI review" bên dưới là AI tự kiểm, **không** phải human review. Bản làm việc tương ứng: `HW05/design/workflow.md`. Chưa chọn tham số tải, chưa viết `.jmx` (thuộc P02b–P02d).
>
> Căn cứ: SRS `eshop-sut/README.md` FR-02/05/06/07/08/11; contract đã probe ở P00 (`_tools/HW05/work/api-probe/workflow-probe.md`), probe bổ sung P02a (`_tools/HW05/work/p02a-search-probe.txt`, `_tools/HW05/work/p02a-contract-check.txt`); lockout đo ở P00 (`_tools/HW05/work/lockout-probe/`). Skill: `api-performance-testing-jmeter` (`references/scoping-and-state.md`, `references/prompt-templates.md` P-1, P-2).

## 1. Workflow end-to-end (dùng chung cho Load, Stress, Spike)

Một **vòng lặp (iteration) = một phiên mua hàng** của một người dùng: đăng nhập → tìm → xem chi tiết → thêm giỏ → thanh toán → xem lịch sử đơn. Mỗi vòng lấy một dòng `users.csv` mới (xem §2.1) và đăng nhập lại, nên login được đo ở mọi vòng (auth-heavy).

| # | Method + path | Nhóm endpoint | FR + trích SRS (README) | Input | Correlation / extractor | Thành công theo SRS | Thành công theo contract probe |
|---|---|---|---|---|---|---|---|
| 1 | `POST /api/login` body `{"email":"${email}","password":"${password}"}` | **auth-heavy** | FR-02: "Đăng nhập thành công trả về JWT Token… gửi kèm… header `Authorization: Bearer <token>`" | `users.csv`: `email`, `password` | JSON Extractor `token` ← `$.token`, default `NO_TOKEN` | Trả JWT | 200, `{"message":"Login successful","token":…,"user":{…}}` |
| 2 | `GET /api/products?search=${keyword}` (tham số URL-encode) | **read-heavy** | FR-05: "Thanh tìm kiếm tìm theo tên sản phẩm"; "Khi không có kết quả… empty state" | `search_keywords.csv`: `keyword`, `expect_hit`, `fallback_product_id` | JSON Extractor `pid` ← `$[*].id`, match no `0` (ngẫu nhiên trong kết quả), default `NONE`; nếu `NONE` thì dùng `fallback_product_id` (cài ở P02c, vd JSR223/`__groovy`) | Trả danh sách SP có tên chứa từ khóa; rỗng nếu không có | 200, mảng JSON; không có kết quả → `[]` |
| 3 | `GET /api/products/${pid}` | **read-heavy** | FR-06: "Hiển thị đầy đủ: Ảnh lớn, Tên, Giá, Mô tả, Danh mục" | `pid` từ bước 2 | JSON Extractor `pname` ← `$.name`, `pprice` ← `$.price` | Trả chi tiết SP đúng id | 200, object có `id`,`name`,`price`,`description`,`imageUrl`,`category_id`; **id chẵn `price` là chuỗi**; id không tồn tại → **200 `{}`** |
| 4 | `POST /api/cart` + `Authorization: Bearer ${token}`, body `{"id":${pid},"name":"${pname}","price":${pprice},"quantity":${quantity}}` | **transactional** | FR-07: "Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới" | `pid`,`pname`,`pprice` (bước 3), `quantity` (`orders.csv`) | — | Thêm vào giỏ của user | 200 `{"message":"Added to cart"}`; không token → 401 |
| 5 | `POST /api/checkout` + Bearer, body `{"total_amount":${total},"shipping_address":"${shipping_address}"}` với `total = pprice × quantity` | **transactional** | FR-08: "Chỉ người dùng đã đăng nhập…"; "Backend phải tự tính lại tổng tiền…"; "Sau thanh toán thành công, giỏ hàng được xóa" | `orders.csv`: `shipping_address`; `total` tính ở JMeter | JSON Extractor `orderId` ← `$.orderId`, default `NO_ORDER` | Tạo đơn, tổng do backend tính, giỏ bị xóa | 200 `{"message":"Checkout successful","orderId":N}` |
| 6 | `GET /api/orders/my-orders` + Bearer | read (xác nhận giao dịch) | FR-11: "Người dùng chỉ xem được đơn hàng của chính mình" | `token` | — | Danh sách đơn của chính user, gồm đơn vừa tạo | 200, mảng đơn sắp `id DESC`, có phần tử `"id":${orderId},` |

Lưu ý body bước 4: `${pprice}` không đặt trong nháy kép. Với id chẵn JSON Extractor trả chuỗi số (vd `28000000`), chèn vào body thành số; probe P02a xác nhận backend nhận cả `"28000000"` lẫn `28000000` (200).

### Cách workflow phủ từng nhóm endpoint (đề §6 T1 "briefly justify")

- **Auth-heavy:** bước 1 chạy ở **mọi vòng** với user khác nhau từ pool → tải đăng nhập liên tục (truy vấn user theo email + so mật khẩu + cập nhật `login_attempts` + ký JWT), đồng thời chịu ràng buộc lockout FR-02 (đã xử lý ở §3).
- **Read-heavy:** bước 2 (tìm kiếm `LIKE` trên bảng sản phẩm, hỗn hợp từ khóa có/không kết quả, có dấu tiếng Việt) và bước 3 (đọc theo khóa chính); bước 6 cũng là đọc nhưng phụ thuộc giao dịch.
- **Transactional:** bước 4 (ghi giỏ in-memory) và bước 5 (INSERT đơn vào SQLite — điểm ghi duy nhất vào DB); bước 6 xác nhận giao dịch đã ghi thật (đọc lại đơn vừa tạo), tránh đo "giao dịch giả" chỉ trả 200.

## 2. Dữ liệu CSV (`HW05/data/`)

Sinh tất định bằng `_tools/HW05/gen_load_data.py` (tái lập được). Toàn bộ là dữ liệu giả: email dùng TLD dành riêng `.test` (RFC 2606), địa chỉ hư cấu "Kho thử nghiệm số NN"; không có dữ liệu thật/riêng tư. Không có ký tự `'` hay ký tự SQL nào (`grep -c "'"` = 0 cả 3 tệp).

### 2.1 `users.csv` — 300 dòng dữ liệu (+ header)

| Cột | Ví dụ | Ghi chú |
|---|---|---|
| `email` | `perf_vu001@loadtest.test` | `perf_vu001…perf_vu300` |
| `password` | `PerfVu001!a` | mỗi user một mật khẩu, thỏa chính sách FR-01 (dù SUT không kiểm) |
| `name` | `Perf VU 001` | dùng cho register |

- **Số dòng 300 — lý do (con số VU chốt ở P02b):** dự kiến VU tối đa ~250 cho Stress (leo bậc tới khi lỗi/latency bẻ cong trên laptop 6C/12T chạy chung JMeter) và ~150–200 cho đỉnh Spike. Pool phải **≥ số VU đồng thời tối đa** để hai VU không giữ cùng một user cùng lúc (§3); 300 ≈ 1.2 × 250, có biên. Nếu P02b chọn đỉnh cao hơn, sinh lại bằng `--users N`.
- **CSV Data Set Config:** `shareMode.all` (mọi thread dùng chung một con trỏ → mỗi lần đọc là dòng kế tiếp, không thread nào trùng dòng của thread khác trong cùng "vòng" pool), `recycle=true` (vòng lặp dài hơn 300 lần đọc vẫn chạy), `stopThread=false`, `ignoreFirstLine=false` + `variableNames` trống (lấy tên cột từ header), đường dẫn tương đối `${DATA}/users.csv`.
- Cùng tệp được **setUp Thread Group** đọc để đăng ký (CSV Data Set riêng trong setUp, `recycle=false`, `stopThread=true` → đăng ký đúng 300 user rồi dừng).

### 2.2 `search_keywords.csv` — 18 dòng

| Cột | Ý nghĩa |
|---|---|
| `keyword` | từ khóa |
| `expect_hit` | `1` nếu tên SP seed chứa từ khóa (SRS FR-05 kỳ vọng có kết quả), `0` nếu không |
| `fallback_product_id` | id SP (1–5) dùng cho bước 3 khi tìm không ra kết quả, để phiên mua vẫn tiếp tục |

- 14 từ khóa có kết quả (đã probe P02a, 200 + id thật): `iPhone`→[1], `Samsung`→[2], `MacBook`→[3], `AirPods`→[4], `Keychron`→[5], `Pro`→[1,3,4], `Galaxy`→[2], `M3`→[3], `Tai nghe`→[4], `Bàn phím`→[5], `phím cơ`→[5], `iphone`→[1], `airpods`→[4], `S24`→[2]. Có dấu tiếng Việt: `Tai nghe`, `Bàn phím`, `phím cơ`; chữ thường ASCII để phủ tìm không phân biệt hoa thường.
- 4 từ khóa không có kết quả (~22%): `đồng hồ`, `tủ lạnh`, `máy giặt`, `Laptop gaming` → `[]` (phủ nhánh empty state).
- **Không đưa** `BÀN PHÍM` (chữ hoa có dấu): probe trả `[]` trong khi `bàn phím` trả [5] — SQLite `LIKE` chỉ không phân biệt hoa thường với ASCII. SRS không nói rõ yêu cầu hoa/thường nên chưa đủ oracle để coi là bug; ghi nhận, không dùng trong tải.
- Cấu hình: `shareMode.all`, `recycle=true`, `stopThread=false`.

### 2.3 `orders.csv` — 40 dòng

| Cột | Ví dụ |
|---|---|
| `quantity` | 1, 2, 3 (lặp) |
| `shipping_address` | `Kho thử nghiệm số 01 - Đường Mẫu - Quận 2 - TP.HCM` |

- Không có dấu phẩy trong giá trị → không cần `quotedData`. Cấu hình `shareMode.all`, `recycle=true`, `stopThread=false`.

### 2.4 Product id: lấy động từ kết quả search (chọn), CSV chỉ làm dự phòng

Lý do: (a) phản ánh hành vi thật (người dùng bấm vào một kết quả vừa tìm), (b) tạo correlation thật giữa bước 2 và 3 — đề yêu cầu workflow end-to-end, (c) phân bố id theo từ khóa (vd `Pro` trả 3 SP) thay vì đều. CSV `fallback_product_id` chỉ dùng khi từ khóa không có kết quả, để không mất các bước transactional của vòng đó. Không cần `products.csv` riêng.

## 3. State & reset (dùng chung Load / Stress / Spike)

### 3.1 Tạo pool user mỗi run

- **setUp Thread Group** (chạy trước Thread Group chính): 1–5 thread, đọc `users.csv`, gọi `POST /api/register` với `{"name":"${name}","email":"${email}","password":"${password}"}`; label có tiền tố `S0 ` để loại khỏi số liệu (`jtl_stats.py --exclude-prefix S0`). Assertion 200 + `"User registered successfully"`.
- Chọn setUp thay vì script seed vì: plan tự chứa (TA chạy lại được chỉ với JMeter), và backend DROP + seed lại khi restart nên mọi run đều cần đăng ký lại.
- Tiền điều kiện: backend **vừa restart** (§3.3). Nếu chạy setUp trên DB chưa reset, register vẫn trả 200 và **tạo bản ghi trùng email** (bug #41 đã có); login lấy bản ghi đầu → cùng mật khẩu nên vẫn đúng, nhưng bảng users phình ra → phải ghi chú nếu xảy ra.

### 3.2 Tránh lockout chéo

- Workflow chính **không có đăng nhập sai**. Lockout (P00: khóa sau 2 lần sai, ~180 s, không reset bộ đếm khi hết hạn) chỉ bị kích hoạt bởi mật khẩu sai; mọi dòng `users.csv` có mật khẩu đúng đã đăng ký ở setUp.
- **Mỗi VU một user tại một thời điểm:** `shareMode.all` + pool 300 ≥ VU tối đa → trong thời gian một vòng của VU A, số dòng được phát cho các VU khác ≈ số VU còn lại < 300, nên A không bị trùng user với VU khác đang chạy. (Nếu VU > pool, hai VU sẽ dùng chung user → chung giỏ/đơn; vẫn không gây lockout vì mật khẩu đúng, nhưng làm bẩn trạng thái.)
- Lỗi login bất thường trong run (vd 403 do một user đã bị khóa từ trước) được nhận diện qua `responseCode=403` ở label `01 POST /api/login`; không có retry đăng nhập (retry với sai thông tin sẽ làm khóa thêm).
- Kịch bản negative-login (nếu sinh viên muốn thêm) phải dùng **user riêng ngoài pool**, Thread Group riêng, không tính vào số liệu workflow.

### 3.3 Quy trình reset giữa các run (theo đo P00)

Áp dụng trước **mỗi** run Load/Stress/Spike (và soak):

1. Dừng JMeter (đảm bảo không còn thread).
2. `powershell -NoProfile -ExecutionPolicy Bypass -File eshop-sut/stop.ps1`; xác nhận cổng 3000 không còn LISTEN.
3. `powershell -NoProfile -ExecutionPolicy Bypass -File eshop-sut/start.ps1` → backend DROP + seed lại (2 user seed, 5 SP, 0 đơn); xóa toàn bộ lock, user đăng ký, đơn, và giỏ in-memory.
4. Kiểm: `GET /api/products` = 200 và 5 sản phẩm.
5. Chạy plan; setUp đăng ký lại 300 user.
6. Ghi lệnh + thời điểm từng bước vào log reset của run.

Phương án dự phòng khi không được restart: chờ ≥181 s rồi đăng nhập **đúng** một lần cho từng user bị khóa (đếm từ `.jtl` các user nhận 403), hoặc dùng pool email mới theo run-id (thêm hậu tố vào `email` bằng `${__P(run_id)}`). Không dùng mặc định vì DB tích lũy dữ liệu giữa các run làm sai lệch so sánh.

## 4. Rủi ro dữ liệu đã biết (P00) và ảnh hưởng

| # | Rủi ro (quan sát thật) | Ảnh hưởng | Xử lý trong thiết kế |
|---|---|---|---|
| D1 | `POST /api/register` cho **trùng email** (issue #41) và không validate mật khẩu | setUp chạy lặp trên DB cũ tạo user trùng; assertion 200 ở register không phát hiện | Luôn reset (§3.3) trước run; ghi số dòng `S0` trong `.jtl` (= 300) |
| D2 | **Giỏ in-memory không xóa sau checkout** (issue #15) và thêm cùng SP tạo dòng mới (issue #22) | Mỗi vòng giỏ của user dài thêm → bộ nhớ process backend tăng tuyến tính theo số vòng; `GET /api/cart` (không có trong workflow) sẽ chậm dần | Không assert trạng thái giỏ sau checkout trong workflow tải (là lỗi chức năng đã báo); theo dõi Private Bytes khi soak — tăng bộ nhớ có thể do lỗi này, phải nêu khi phân tích |
| D3 | `GET /api/products/:id` **không tồn tại trả 200 `{}`** | Assertion chỉ status sẽ cho qua; correlation hỏng (`pid=NONE`) không bị phát hiện, bước 4–5 gửi body rác | Assertion bước 3 kiểm `$.id == ${pid}` và `$.name` tồn tại; JSON Extractor default `NONE` + fallback từ CSV |
| D4 | **`price` là chuỗi ở id chẵn** (2, 4) | JSON Assertion so kiểu số sẽ fail sai; tính `total` bằng hàm số cần chuyển kiểu | Không assert kiểu `price`; chỉ assert giá trị khớp regex `^\d+$` sau khi trích; tính `total` bằng `__jexl3`/`__groovy` có ép kiểu (P02c) |
| D5 | Backend **nhận `total_amount` từ client** (issue #5), SRS FR-08 yêu cầu backend tự tính | Tổng đơn trong DB là số JMeter gửi; không phản ánh bug khi chạy tải | Gửi tổng đúng (`price × quantity`) để dữ liệu nhất quán; không coi đây là mục tiêu perf |
| D6 | `GET /api/orders/my-orders` trả **mọi đơn của user** | User được dùng lại qua nhiều vòng (pool 300 recycle) → payload lớn dần theo số đơn → latency bước 6 có thể tăng theo thời gian chạy, không phải do tải tức thời | Khi phân tích, đối chiếu `bytes` của bước 6 theo thời gian; nêu rõ trong Stress/soak |
| D7 | Search `LIKE` không phân biệt hoa/thường với chữ có dấu | Từ khóa hoa có dấu trả `[]` | Không dùng trong CSV (§2.2); ghi nhận |
| D8 | Login trả `user.password` plaintext (đã ghi ở HW04) | Response login chứa mật khẩu pool trong `.jtl`/View Results Tree nếu lưu response | Mật khẩu là dữ liệu giả; không lưu response body trong run tải (P02c listener) |

## 5. AI review (tự kiểm của AI, không thay human review)

- Mọi path/body trong §1 đã đối chiếu với probe P00 + P02a (register/login/detail id chẵn/cart chuỗi và số/checkout/my-orders chứa orderId) — khớp.
- Chưa kiểm: cơ chế fallback `pid` và tính `total` trong JMeter (sẽ kiểm khi lắp `.jmx` ở P02c); hành vi `shareMode.all` khi số VU > pool chỉ là lập luận, chưa đo.
- Quyết định chờ sinh viên duyệt: (1) pool 300 user; (2) đăng nhập mỗi vòng (thay vì một lần/VU); (3) tỉ lệ ~22% từ khóa không kết quả; (4) reset bằng restart trước mỗi run; (5) không đưa từ khóa chữ hoa có dấu.

## Lịch sử chỉnh sửa

| Ngày | Người/AI | Thay đổi | Lý do |
|---|---|---|---|
| 2026-11-30 | AI (chat B, P02a) | Tạo từ bản AI đầu, chưa sửa | — |
| 2026-11-30 | AI (chat B, P02b) | §1 bước 2, D4, §5: "P02d" → "P02c" ở các chú thích lắp `.jmx` (fallback pid, tính total) | A đối soát P02a: lắp `.jmx` thuộc P02c, P02d là review; bản `ai-draft/` giữ nguyên |
| 2026-11-30 | AI (chat B, P02b) | Pool `users.csv` 300 → **600** dòng (sinh lại bằng `gen_load_data.py --users 600`; 300 dòng đầu không đổi). Các con số "300" ở §2.1/§3.2 của bản này là giá trị P02a, xem `design/load-parameters.md` §3 | Đỉnh Spike sơ bộ 500 VU (P02b §3) |
