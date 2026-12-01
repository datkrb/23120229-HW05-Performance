# Task 2 — Phân loại đề xuất tối ưu của AI (feasible / hallucinated)

Đây là **AI review** do Claude Code (chat B, claude-opus-5-5, P06, 2026-12-01) lập; **không thay human review** (`review/t2-human-review.md`).

Đối tượng là output của **lượt AI 2**: `analysis/ai-raw/T2-2-output.md` (sha256 `2482be64…`), prompt `T2-2-prompt.md`.
- Lượt này được gửi tới **cùng subagent** của lượt 1 qua SendMessage, để nó dựa trên chính phân tích của mình.
- Không sửa SUT và không chạy thử tối ưu nào (ngoài phạm vi P06). Mọi "tác động" ở đây là đánh giá trên mã và dữ liệu đo, chưa được thực nghiệm.

## Thang phân loại

| Nhãn | Nghĩa |
|---|---|
| **Feasible** | Làm được với stack thật (Express 5 + `sqlite3` + một tiến trình Node). Mô tả mã đúng với mã thật. Nhắm đúng vấn đề đã đo được |
| **Feasible, không giải quyết vấn đề đo được** | Làm được, nhưng không nhắm vào suy giảm đã đo (p95 và CPU/req tăng theo số đơn), hoặc dữ liệu không cho thấy vấn đề mà nó định sửa |
| **Hallucinated** | Dựa trên điều sai về mã hoặc stack, hoặc hứa tác động mà dữ liệu và mã cho thấy không có cơ sở |
| **Không kiểm chứng được** | Có thể đúng, nhưng tác động chỉ biết được khi sửa mã rồi đo lại |

Bằng chứng mã trích từ `eshop-sut/backend/` (bản sao `_tools/HW05/work/p06-ai-input/sut/`, sha256 trong `analysis/ai-raw/T2-input-SHA256SUMS.txt`). Số đo lấy từ `analysis/t2-verify/verify.json`.

## Bảng phân loại

| # | Đề xuất của AI | Kiểm mã / stack | Kiểm số liệu | Phân loại |
|---|---|---|---|---|
| O1 | Index `orders(user_id)` + `LIMIT/OFFSET` + chỉ lấy vài cột cho `GET /api/orders/my-orders` | **Đúng.** `server.js` dòng 311–319: `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC`, không `LIMIT`. `database.js` dòng 74–81 tạo `orders` không có index (`id INTEGER PRIMARY KEY` là rowid). Index `(user_id)` trong SQLite có kèm rowid, nên `ORDER BY id DESC` đọc ngược index, không phải sort, tức AI đúng. Assertion của plan cho `06` là "A contains new orderId" (`plans/*.jmx`). Đơn mới nhất nằm đầu trang, nên vẫn đạt nếu `LIMIT` ≥ 1 | Bytes `06` tăng tuyến tính: Soak150 1.322 → 17.765 B/khối 2 phút. Cuối run có ~94 đơn/user (56.503/600), tức ≈ 189 B/đơn, khớp ước lượng "190 B/đơn" của AI. p95 mọi nhãn tăng cùng lúc | **Feasible**, nhắm đúng vấn đề đã đo. Mức "p95 về 20–30 ms ở 390 req/s, trần ~550 req/s" thì **không kiểm chứng được** khi chưa đo lại. Lưu ý: phân trang **đổi hợp đồng API** (AI có nêu); chỉ thêm index thì không giảm được kích thước JSON |
| O2 | SQLite `PRAGMA journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=5000` | **Đúng về stack.** `database.js` dòng 5–11 mở DB không đặt PRAGMA nào, tức đang dùng journal mặc định (DELETE, synchronous FULL). Driver `sqlite3` hỗ trợ PRAGMA | Ở Load hold, `05 checkout` (INSERT) có p50 5 ms, còn các nhãn đọc 1–2 ms. Chênh lệch có thể là chi phí commit, nhưng **chưa đo**. Suy giảm chính đo được nằm ở `06` (đọc) và CPU/req, không ở ghi | **Feasible, không giải quyết vấn đề đo được.** Có thể giảm vài ms cho `05`. Không chạm tới độ trôi p95 khi soak (AI có tự ghi "tác động lên trần CPU nhỏ"). Câu "script reset phải xóa `-wal`/`-shm`" không sát: reset ở đây là khởi động lại backend, và `initDatabase()` DROP/CREATE bảng (`database.js` dòng 13–117), không xóa tệp |
| O3a | Login: chỉ chạy `UPDATE users SET login_attempts = 0…` khi cần | **Đúng.** `server.js` dòng 46–52: mọi lần đăng nhập đúng đều `db.run(UPDATE…)`. Workflow có 2 lần ghi mỗi vòng (UPDATE login + INSERT checkout), bỏ được 1 | — | **Feasible** về giảm số lần ghi |
| O3b | …để "p50 của `01` ở tải thấp ≈ 2 ms như endpoint đọc", "đuôi `01`/`05` giảm 10–30%" | **Sai cơ chế.** `db.run(UPDATE…)` ở dòng 47–50 **không có callback**: `res.json(...)` ở dòng 52 trả về ngay, **không chờ** UPDATE. Vì vậy độ trễ `01` không gồm thời gian UPDATE | Load hold: `01` p50 **đã là 2 ms** (p95 4), bằng các nhãn đọc. Lợi ích hứa hẹn ở tải thấp không thể xảy ra vì đã đạt sẵn | **Hallucinated** (lợi ích độ trễ dựa trên tiền đề sai về mã và số đo). Mức 10–30% dưới tải: không có cơ sở |
| O3c | Index `users(email)` (UNIQUE) | **Đúng:** `database.js` dòng 50–61 không có index/UNIQUE; `/api/register` (dòng 20–30) INSERT không kiểm trùng. UNIQUE đổi hành vi nghiệp vụ (AI có cảnh báo) | 600 user, `01` p50 2 ms. Quét bảng chưa phải vấn đề đo được (AI cũng nói vậy) | **Feasible, không giải quyết vấn đề đo được** (chuẩn bị cho dữ liệu lớn) |
| O3d | Không trả `user` kèm `password` trong response login | **Đúng:** `server.js` dòng 52 `res.json({ message, token, user })`, mà `user` là `SELECT *` có cột `password`. Response trung bình 653,6 B khớp "654 B" của AI | — | **Feasible** — lỗi **bảo mật** thật, tác động hiệu năng không đáng kể |
| O4 | Xóa `userCarts[userId]` sau checkout, giới hạn số item giỏ | **Đúng:** `server.js` dòng 14 `const userCarts = {}`, dòng 293 `push`, checkout (dòng 297–309) không đụng giỏ và không đọc giỏ (`total_amount` lấy từ body) | Private bytes +0,84 MB/phút (Soak150), +0,48 (Soak100); max 119,45 MB. Chưa có heap snapshot để gán cho giỏ (U1) | **Feasible.** Tác động lên bộ nhớ **không kiểm chứng được**. Không nhắm suy giảm độ trễ đo được |
| O5a | Tham số hóa truy vấn search (`LIKE ?`) | **Đúng:** `server.js` dòng 144 ghép chuỗi `` `…LIKE '%${searchQuery}%'` `` → SQL injection thật | — | **Feasible** — lỗi bảo mật, không phải hiệu năng |
| O5b | Cache bảng `products` trong RAM cho `02`/`03` | Làm được (seed 5 sản phẩm). **AI bỏ sót một bẫy:** `server.js` dòng 162 `if (row.id % 2 === 0) row.price = row.price.toString()` sửa trực tiếp object `row`. Nếu cache trả cùng object, lần gọi đầu sẽ đổi kiểu `price` vĩnh viễn trong cache | `02`/`03` ở Load hold p50 2 ms. Dưới tải chúng chậm cùng các nhãn khác (Soak150 p95 136/126) vì cả tiến trình chậm, không vì truy vấn sản phẩm đắt | **Feasible (cần sửa cách cache).** "CPU/req giảm ~10%" thì **không kiểm chứng được**. Không nhắm nguyên nhân chính (`06`) |
| O6 | Node `cluster`/PM2 nhiều worker; chuyển giỏ ra khỏi RAM; tách seed DB | **Đúng về điều kiện tiên quyết:** `userCarts` ở RAM tiến trình (dòng 14). `initDatabase()` được gọi khi nạp module (`database.js` dòng 117) và DROP mọi bảng, nên mỗi worker sẽ xóa DB. SQLite chỉ có một writer. `SECRET_KEY` cố định (dòng 9), nên token dùng chung được giữa các worker. PM2 không có trong `package.json`; module `cluster` có sẵn trong Node | CPU máy trung bình 27–29% (max 55%) ở S4–S6, 24% ở spike (dữ liệu AI không có: `monitor-machine.csv`), nên còn dư core | **Feasible**, thay đổi lớn. Mức "trần ×2–3, điểm gãy > 1.000 req/s" **không kiểm chứng được** |
| O7a | `NODE_ENV=production`, "cải thiện vài %" | Express 5 ở production chủ yếu bật cache view và ẩn stack lỗi. API này không render view, chỉ `res.json` | Không có dữ liệu nào gợi ý | **Hallucinated** (con số "vài %" không có cơ sở với API JSON không có view) |
| O7b | Tắt Vite dev server; đặt JMeter ở máy khác | Hợp lý về vệ sinh đo | CPU máy không bão hòa ở mọi pha (max 78%); JVM JMeter trung bình 20–53% một core. Câu "ở 500 VU JMeter tranh CPU với SUT" **không có bằng chứng** | **Feasible, không giải quyết vấn đề đo được** (cải thiện độ tin cậy phép đo, không cải thiện SUT) |
| O7c | Đưa `SECRET_KEY` ra biến môi trường | Đúng (dòng 9 hard-code) | — | **Feasible** — bảo mật, AI tự ghi "không phải hiệu năng" |
| O7d | Ghi số đơn/kích thước DB làm biến đo; soak 30–60 phút sau khi sửa | Hợp lý | Độ trễ phụ thuộc số đơn (U2) | **Feasible** (đề xuất về phép đo) |

## Tóm tắt

- **Feasible và nhắm đúng vấn đề đo được: 1** (O1: index + phân trang `my-orders`). Đây là ưu tiên 1 của AI.
- **Feasible nhưng không giải quyết vấn đề đo được: 4** (O2 WAL, O3c index email, O7b môi trường đo, O4 giỏ hàng). O4 là bộ nhớ, chưa có bằng chứng.
- **Feasible (bảo mật hoặc phép đo, tác động hiệu năng không đáng kể): 5** (O3a, O3d, O5a, O7c, O7d).
- **Feasible nhưng tác động chưa kiểm chứng được: 2** (O5b cache sản phẩm, kèm bẫy AI bỏ sót; O6 cluster).
- **Hallucinated: 2.**
  - O3b: lợi ích độ trễ login. Tiền đề sai, vì UPDATE không được chờ và `01` p50 đã 2 ms.
  - O7a: `NODE_ENV=production` "vài %".
- **Không đề xuất nào bịa API hay cấu hình không tồn tại** trong stack, ví dụ "connection pool" cho `sqlite3`. AI đọc mã kỹ và trích số dòng đúng ở mọi đề xuất (đã kiểm từng dòng).
- Lỗi của AI nằm ở **ước lượng tác động**, không ở mô tả mã.
- Đề xuất kiểm chứng thực nghiệm (chỉ đề xuất, **không làm** trong P06):
  - Áp O1 trên bản sao SUT, chạy lại Soak 150 VU và Stress với cùng plan.
  - So p95 1/3 đầu và cuối, CPU ms/req theo số đơn (`analyze_orders.py` của AI hoặc `soak_trend.py`).
  - Riêng O3b có thể bác bỏ mà không cần chạy: đọc dòng 47–52 là đủ.
