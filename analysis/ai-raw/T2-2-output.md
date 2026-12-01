# Đề xuất tối ưu backend EShop (theo thứ tự ưu tiên)

Mình chỉ đọc lại `sut/server.js` và `sut/database.js` trong thư mục input, không sửa mã hay dữ liệu gì. Các số liệu dẫn ra lấy từ lần phân tích trước, nằm trong `D:/KI7/testing/_tools/HW05/work/p06-ai-work/out/`.

**Lưu ý chung:** mọi mức cải thiện dưới đây là **ước lượng** suy ra từ số đo. Chưa có số nào được kiểm chứng; phải đo lại mới biết.

## Bảng tóm tắt

| Ưu tiên | Đề xuất | Chỉ số được cải thiện chính | Độ khó / rủi ro |
|---|---|---|---|
| 1 | Index `orders(user_id)` + phân trang và rút gọn cột cho `my-orders` | Độ trôi khi soak, CPU ms/req, p95 của `06` và toàn hệ thống | Thấp / thấp |
| 2 | SQLite: WAL + `synchronous=NORMAL` + `busy_timeout` | p50/p95 của `05 checkout` và `01 login`, độ nghẽn ghi | Thấp / thấp–TB |
| 3 | Login: bỏ UPDATE thừa, index `users(email)`, không trả password | `01 login`, số lần ghi DB (giảm khoảng một nửa) | Thấp / thấp |
| 4 | Xóa giỏ sau checkout, giới hạn `userCarts` | Bộ nhớ tăng dần khi soak | Thấp / thấp |
| 5 | Cache danh sách sản phẩm trong RAM + tham số hóa truy vấn search | `02`, `03`, hàng đợi DB, lỗi SQL injection | Thấp–TB / thấp |
| 6 | Chạy nhiều tiến trình Node (cluster), chuyển giỏ hàng ra khỏi RAM tiến trình | Trần throughput (~550 → nhiều hơn), điểm gãy | TB–cao / TB–cao |
| 7 | Cấu hình và môi trường đo | Độ tin cậy của số đo, overhead nhỏ | Thấp / không |

---

## 1. Sửa `GET /api/orders/my-orders`: index, phân trang, rút gọn cột (ưu tiên cao nhất)

**Thay đổi gì, ở đâu:**

- `database.js`: sau `CREATE TABLE orders` (dòng 74 trở đi), thêm
  ```sql
  CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
  ```
  `id` là `INTEGER PRIMARY KEY`, tức rowid, nên index trên `user_id` đã ngầm sắp theo `id`. Nhờ vậy `ORDER BY id DESC` không phải sort thêm.
- `server.js`, khoảng dòng 311–319, đổi truy vấn thành:
  ```sql
  SELECT id, total_amount, status, created_at FROM orders
  WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?
  ```
  Đặt mặc định `limit=20`, cho phép `?page=`. Kết quả vẫn trả đơn mới nhất trước, nên assertion "contains new orderId" của plan vẫn đạt.

**Vì sao giúp (gắn với số đo):**

- Truy vấn hiện tại quét toàn bảng `orders` vì không có index, rồi trả **toàn bộ** đơn của user.
- Kích thước phản hồi của `06` tăng tuyến tính theo thời gian:
  - Soak150: 1,36 KB lên 17,8 KB.
  - Soak100: 1,03 KB lên 12,5 KB.
- CPU cho mỗi request (trung bình trên mọi endpoint) tăng theo số đơn tích lũy:
  - Soak150: 1,50 ms (2 nghìn đơn) lên 2,81 ms (53 nghìn đơn).
  - Soak100: 1,61 lên 2,72 ms.
  - Đặt hai run cạnh nhau theo số đơn thì gần như trùng nhau, nên chi phí do dữ liệu quyết định chứ không do tải.
- Phần tăng thêm khoảng 1,3 ms/request trung bình. Vì `06` chỉ chiếm 1/6 số request, mỗi lần gọi `my-orders` tốn thêm khoảng 7–8 ms CPU.
- Đây là nguyên nhân chính khiến Soak150 trượt:
  - p95 từ 20 lên 266 ms, throughput từ 406 xuống 345 req/s, CPU từ 61 lên 97%.
  - Soak100 thì p95 tăng gấp đôi (13 lên 26 ms).
  - Node đơn luồng nên các endpoint khác chậm theo. Ngay cả `04 cart`, vốn chỉ thao tác trong RAM, cũng tăng p95 từ 5 lên 93 ms trong Soak150.

**Kỳ vọng tác động:**

- CPU ms/req giữ quanh 1,5–1,7 ms thay vì tăng lên 2,8 ms. Kích thước `06` không vượt khoảng 4 KB (khoảng 190 B/đơn × 20 đơn).
- Soak150 (~390–400 req/s): p95 nhiều khả năng ổn định ở mức của các phút đầu, khoảng 20–30 ms thay vì 266 ms. Tỉ lệ p95 giữa 1/3 cuối và 1/3 đầu về gần 1 (hiện là khoảng 7 lần).
- Soak100: hết trôi, p95 ổn định khoảng 13–15 ms.
- Trần throughput khi dữ liệu lớn quay lại gần mức của DB nhỏ, khoảng 550 req/s trở lên thay vì khoảng 350 req/s.

**Độ khó / rủi ro:** thấp.

- Index làm mỗi lần INSERT checkout tốn thêm chút ít, không đáng kể.
- Phân trang **đổi hợp đồng API**: frontend đang muốn hiển thị toàn bộ đơn thì cần thêm điều khiển "trang sau".
- Nếu chưa muốn đổi API, chỉ thêm index thì vẫn bỏ được phần quét bảng. Nhưng chi phí serialize JSON vẫn tăng theo số đơn của user, nên chỉ cải thiện được một phần.

---

## 2. Bật WAL và chỉnh chế độ đồng bộ của SQLite

**Thay đổi gì, ở đâu:** `database.js`, trong callback mở DB (dòng 5–11) hoặc đầu `initDatabase()` (dòng 13):

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA busy_timeout = 5000;
```

Có thể thêm `PRAGMA cache_size`, nhưng DB hiện còn nhỏ nên không cần.

**Vì sao giúp:**

- Ở tải thấp (Load hold, CPU chỉ 10%), `05 checkout` (INSERT) có p50 5 ms. Các endpoint chỉ đọc có p50 1–2 ms. Khoảng 3 ms chênh lệch là chi phí commit và fsync của chế độ journal mặc định.
- Mọi truy vấn đi qua **một** kết nối `sqlite3`, nên lần ghi chậm làm các lần đọc phía sau phải chờ.
- Dưới tải, `05` luôn nằm trong nhóm chậm nhất:
  - Soak150: p95 147 ms.
  - Stress S6: p95 830 ms.
- Mỗi vòng workflow 6 bước có 2 lần ghi: UPDATE khi login và INSERT khi checkout.

**Kỳ vọng tác động:**

- p50 của `05` giảm từ 5 xuống khoảng 2–3 ms ở tải thấp.
- Đuôi phân phối (p95/p99) của `01` và `05` giảm ở tải trung bình. Mức giảm chưa dự đoán chắc được.
- Tác động lên trần CPU nhỏ, vì nút cổ chai chính vẫn là luồng JS.

**Độ khó / rủi ro:** thấp đến trung bình.

- Với `synchronous=NORMAL`, nếu máy mất điện hoặc hệ điều hành sập, có thể mất vài giao dịch cuối, nhưng DB không bị hỏng.
- Nếu không chấp nhận được, giữ `FULL` và chỉ bật WAL.
- WAL tạo thêm tệp `-wal` và `-shm`, nên script reset DB phải xóa cả hai.

---

## 3. Tối ưu `POST /api/login`

**Thay đổi gì, ở đâu:** `server.js`, dòng 32–66.

1. Chỉ chạy `UPDATE users SET login_attempts = 0, locked_until = NULL` (dòng 47–50) khi cần, tức khi `user.login_attempts > 0 || user.locked_until`. Hiện mọi lần đăng nhập đúng đều ghi DB.
2. `database.js`: thêm `CREATE UNIQUE INDEX idx_users_email ON users(email)`. Bảng `users` hiện không có index và cũng không có ràng buộc UNIQUE cho email.
   - Index unique sẽ **từ chối email trùng**, vốn đang được chấp nhận. Phải dọn dữ liệu trùng trước (nếu có) và cho `/api/register` trả lỗi phù hợp.
   - Nếu chưa muốn đổi hành vi đó, dùng index thường (không UNIQUE).
3. Dòng 52: không trả nguyên bản ghi `user`, vì nó đang chứa cả `password`. Chỉ trả `id`, `name`, `email`, `role`.

**Vì sao giúp:**

- `01 login` là một trong ba endpoint chậm nhất:
  - Soak150: p95 150 ms.
  - Stress S6: p95 855 ms, p50 423 ms, cao nhất cùng với `05` và `06`.
- Bỏ UPDATE thừa giảm khoảng **một nửa số lần ghi** của workflow (từ 2 xuống 1 lần ghi mỗi vòng).
- Với 600 user, quét toàn bảng còn rẻ. Index chủ yếu để chuẩn bị cho dữ liệu thật lớn hơn.

**Kỳ vọng tác động:**

- p50 của `01` ở tải thấp xấp xỉ bằng các endpoint chỉ đọc (khoảng 2 ms).
- Dưới tải, đuôi phân phối của `01` và `05` giảm nhờ bớt tranh chấp ghi, có thể khoảng 10–30% (ước lượng).
- Phản hồi nhỏ hơn: trung bình hiện 654 B.
- Bỏ được lỗ hổng lộ mật khẩu.

**Độ khó / rủi ro:** thấp. Logic khóa tài khoản (luồng N1–N4 trong Stress) phải được kiểm thử lại để chắc nó vẫn đúng.

---

## 4. Giải phóng giỏ hàng trong RAM (`userCarts`)

**Thay đổi gì, ở đâu:** `server.js`.

- Dòng 14 khai báo `const userCarts = {}`.
- Dòng 290–295: `POST /api/cart` chỉ `push`, không bao giờ xóa.
- Thêm `userCarts[userId] = []` (hoặc `delete userCarts[userId]`) khi checkout thành công (dòng 297–309).
- Giới hạn số item mỗi giỏ, ví dụ ≤ 100.

**Vì sao giúp:**

- Private bytes tăng đều trong soak:
  - Soak150: +0,9 MB/phút (105 lên 118 MB).
  - Soak100: +0,5 MB/phút.
- Tốc độ này tỉ lệ với số lần gọi `04`, khớp với việc giỏ chỉ tăng mà không giảm. Đây là suy luận, chưa có heap snapshot để khẳng định.
- Sau khi ngừng tải, bộ nhớ vẫn cao hơn lúc khởi động khoảng 10–15 MB.
- Giỏ càng lớn thì GC càng phải quét nhiều, góp phần làm đuôi phân phối dài ra.

**Kỳ vọng tác động:**

- Bộ nhớ phẳng khi soak (tăng gần 0 MB/phút).
- Tác động lên độ trễ nhỏ trong 15 phút, nhưng tránh được rủi ro hết bộ nhớ khi chạy nhiều giờ.

**Độ khó / rủi ro:** thấp.

- Checkout hiện không đọc giỏ (`total_amount` lấy từ request), nên xóa giỏ sau checkout không đổi kết quả nghiệp vụ.
- Hướng đúng lâu dài là lưu giỏ vào DB. Việc này cũng cần cho đề xuất 6.

---

## 5. Cache sản phẩm và sửa truy vấn search

**Thay đổi gì, ở đâu:** `server.js`.

- Dòng 141–157 (`GET /api/products`) và 159–165 (`GET /api/products/:id`):
  - Nạp bảng `products` vào RAM; seed chỉ có 5 dòng.
  - Lọc search và tra theo id ngay trong bộ nhớ.
  - Làm mới cache khi `POST/PUT/DELETE /api/products` và `/api/admin/import-products` chạy.
- Dòng 144 đang ghép chuỗi `LIKE '%${searchQuery}%'`, tức **lỗi SQL injection**. Nếu vẫn truy vấn DB thì phải dùng tham số: `WHERE name LIKE ?` với `'%' + q + '%'`.

**Vì sao giúp:**

- `02` và `03` chiếm 1/3 tổng số request. Mỗi request đi một vòng qua threadpool và vào chung hàng đợi của kết nối SQLite duy nhất.
- Bản thân hai truy vấn này rất rẻ (p50 2 ms khi tải thấp). Nhưng dưới tải chúng vẫn chậm do xếp hàng: Soak150 p95 136/126 ms, Stress S6 787/704 ms.

**Kỳ vọng tác động:**

- Giảm khoảng 1/3 số truy vấn DB.
- CPU ms/req có thể giảm vài phần trăm đến khoảng 10% (ước lượng).
- p95 của `02`/`03` dưới tải giảm rõ, vì chúng không còn chờ DB.
- Được lợi thêm về bảo mật.

**Độ khó / rủi ro:** thấp đến trung bình.

- Rủi ro chính là cache cũ nếu quên làm mới ở một đường ghi nào đó.
- Khi chạy nhiều tiến trình (đề xuất 6), mỗi tiến trình có cache riêng, cần cơ chế làm mới chung.

---

## 6. Dùng nhiều nhân CPU: Node cluster

**Thay đổi gì, ở đâu:**

- `server.js`, dòng 570 (`app.listen`): chạy N worker bằng module `cluster` hoặc PM2 (`pm2 start server.js -i 4`).
- **Điều kiện trước:**
  - Chuyển `userCarts` (dòng 14) ra khỏi RAM tiến trình, sang bảng trong SQLite hoặc Redis. Nếu không, mỗi worker giữ một giỏ riêng và workflow 04 → 05 sẽ sai.
  - Bật WAL (đề xuất 2) và `busy_timeout`, vì nhiều tiến trình sẽ ghi cùng một tệp DB.
  - `initDatabase()` (`database.js`, dòng 117) hiện DROP và tạo lại bảng mỗi lần module được nạp. Chạy nhiều worker thì mỗi worker sẽ xóa DB. Phải tách bước seed ra, chỉ chạy một lần trước khi khởi động.

**Vì sao giúp:**

- Điểm bão hòa trùng với lúc `cpu_pct` của Node chạm khoảng 100% của **một** logical CPU:
  - Stress S4 (~546 req/s): CPU 99%.
  - Đỉnh S5: khoảng 690–780 req/s.
  - S6: throughput giảm còn 575 req/s, p95 830 ms.
- Máy có 12 logical CPU nhưng chỉ dùng khoảng 1–1,4.

**Kỳ vọng tác động:**

- Trần throughput có thể tăng khoảng 2–3 lần với 3–4 worker. Không tăng tuyến tính, vì:
  - SQLite chỉ cho một tiến trình ghi tại một thời điểm.
  - JMeter đang chạy chung laptop.
- Điểm gãy dời từ khoảng 575–700 lên trên 1.000 req/s (ước lượng). Phải đo lại bằng Stress.

**Độ khó / rủi ro:** trung bình đến cao.

- Phải đổi kiến trúc trạng thái: giỏ hàng, cache, seed DB.
- Ghi đồng thời vào SQLite có thể gây `SQLITE_BUSY` khi tải cao.
- Nên làm **sau** các đề xuất 1–4. Có thể 1–4 đã đủ để đạt SLO, không cần đến bước này.

Một phương án khác là đổi sang PostgreSQL hoặc MySQL nếu hệ thống cần mở rộng thật sự. Đây là thay đổi lớn, ngoài phạm vi tối ưu nhanh.

---

## 7. Cấu hình và môi trường đo

| Việc | Lý do / số liệu | Tác động | Khó / rủi ro |
|---|---|---|---|
| Chạy với `NODE_ENV=production` | Express bật một số tối ưu và bớt thông tin debug | Nhỏ (vài %) | Không |
| Không chạy frontend Vite dev server trong lúc đo | `context.md` ghi nhận Vite chạy song song; nó chiếm CPU của máy | Số đo sạch hơn | Không |
| Đặt JMeter trên máy khác, hoặc ít nhất đo CPU của JMeter | Ở tải 500 VU, JMeter tranh CPU với SUT; monitor hiện chỉ đo `node` | Biết chính xác trần thật của SUT | Thấp |
| Đưa `SECRET_KEY` (dòng 9) ra biến môi trường | Vấn đề bảo mật, không phải hiệu năng | — | Thấp |
| Ghi lại số đơn hoặc kích thước DB làm biến đo khi soak | Độ trễ phụ thuộc lượng dữ liệu (phần 5 của báo cáo trước) | So sánh trước và sau công bằng hơn | Thấp |
| Soak 30–60 phút sau khi sửa | Soak hiện chỉ 15 phút; ước lượng Soak100 có thể chạm trần CPU sau khoảng 25 phút | Xác nhận SLO 3 (độ trôi ≤ 2 lần) | Thấp |

---

## Kế hoạch kiểm chứng đề xuất

1. Áp dụng đề xuất 1–4, đều là thay đổi nhỏ và ít rủi ro. Chạy lại **Soak 150 VU** và **Stress** với cùng plan, cùng dữ liệu seed.
2. Tiêu chí đạt:
   - Soak150: p95 1/3 cuối ≤ 2 lần 1/3 đầu, p95 cả pha ≤ 50 ms, throughput giảm < 5%.
   - Private bytes tăng ≤ 1 MB/phút.
   - CPU ms/req không tăng theo số đơn. Kiểm bằng `analyze_orders.py`, cột `cpu_ms_per_req` và `bytes06`.
3. Nếu đạt, nâng SLO "cao điểm duy trì" từ 270 lên khoảng 400 req/s. Chỉ cân nhắc đề xuất 5–6 khi cần vượt khoảng 550 req/s.

Các script cũ dùng lại được nguyên trạng để so sánh trước và sau:
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/analyze.py`
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/analyze_orders.py`

Chỉ cần thêm run mới vào dict `RUNS` trong mỗi script.
