# Phạm vi, contract thật và trạng thái dùng chung

## 1. Bảng mapping workflow → nhóm endpoint

| # | Request | Nhóm | Requirement/oracle | Dữ liệu vào | Trích ra (correlation) |
|---|---|---|---|---|---|
| 1 | `POST /login` | auth-heavy | FR đăng nhập | CSV credentials | token |
| 2 | `GET /items?search=` | read-heavy | FR tìm kiếm | CSV keyword | id (ngẫu nhiên trong kết quả) |
| 3 | `GET /items/:id` | read-heavy | FR chi tiết | id từ bước 2 | name, price |
| 4 | `POST /cart` | transactional | FR giỏ | id, qty, token | — |
| 5 | `POST /orders` | transactional | FR đặt hàng | payload CSV, token | orderId |
| 6 | `GET /orders/mine` | read (xác nhận ghi) | FR lịch sử | token | kiểm orderId có mặt |

Giải thích ngắn cho mỗi nhóm vì sao workflow phủ nó (đề thường hỏi). Nếu nhóm làm chung SUT, kiểm tra workflow không trùng với thành viên khác.

## 2. Probe contract thật

Trước khi AI viết plan, gọi tay từng request (curl/PowerShell/Python) và lưu:

- method, path, body gửi, header (che `Authorization`), status, content-type, body trả (cắt), thời gian.
- Trường hợp âm tối thiểu: thiếu token → mã gì; id không tồn tại → mã gì; tìm không thấy → `[]` hay 404.
- Cách tạo dữ liệu hàng loạt (vd endpoint register): có validate không, có cho trùng không.

Ghi khác biệt giữa spec/README và thực tế. Đây là đầu vào bắt buộc cho prompt thiết kế — AI không có nó sẽ đoán.

Che token: thay JWT bằng 10 ký tự đầu + `<JWT-REDACTED>` bằng regex `eyJ[\w-]+\.[\w-]+\.[\w-]+`.

## 3. Trạng thái dùng chung và cơ chế chặn

Kiểm từng loại, ghi số liệu đo được:

| Loại | Câu hỏi | Ảnh hưởng plan |
|---|---|---|
| Lockout đăng nhập | Sai mấy lần thì khóa? Khóa bao lâu? Đăng nhập đúng khi đang khóa trả gì? Hết khóa bộ đếm có reset? | Mỗi VU một user; không đăng nhập sai trong workflow chính; negative-login dùng user riêng |
| Rate limit | Có header `Retry-After`/429 không, ngưỡng? | Giới hạn RPS, phân biệt 429 với lỗi thật |
| Token | Hết hạn sau bao lâu? | Login mỗi vòng hay một lần/VU |
| Dữ liệu tích lũy | Giỏ/đơn/log có tăng mãi không, lưu ở đâu (RAM/DB)? | Soak sẽ đo cả tác động này; reset trước mỗi run |
| Seed/reset | Restart có xóa dữ liệu không? | Có cần setUp tạo lại pool user |

**Đo lockout an toàn:** đăng ký user riêng; sai N lần; sau mỗi số lần sai thử đăng nhập **đúng** để biết đã khóa chưa; khi khóa, poll bằng mật khẩu đúng mỗi 5 s đến khi 200 để đo thời gian khóa (nếu đăng nhập đúng khi đang khóa không làm thay đổi bộ đếm — kiểm điều này). Thêm một kịch bản: chờ hết khóa mà không đăng nhập đúng, rồi sai 1 lần — xem có khóa lại ngay không.

So với oracle (SRS) và ghi như bug candidate nếu lệch; kiểm trùng issue đã có trước khi đề xuất đăng (cách viết và kiểm body trước khi đăng: `analysis-and-regression.md` §6).

## 4. Chọn cách reset giữa các run

| Cách | Ưu | Nhược / hệ quả |
|---|---|---|
| Restart backend (seed lại) | Sạch hoàn toàn | Mất user đã đăng ký → setUp Thread Group đăng ký lại; mất dữ liệu RAM |
| Chờ hết hạn khóa + đăng nhập đúng | Không mất dữ liệu | Chậm; phải làm cho từng user bị khóa |
| Pool dữ liệu mới theo run-id (email có hậu tố) | Không cần restart | DB tích lũy dần qua các run → ảnh hưởng so sánh |

Ghi quy trình reset đã dùng cho **từng run**: lệnh, thời điểm, kiểm tra sau reset (vd login 1 user mẫu = 200).

## 5. Baseline 1 VU

Chạy plan workflow với 1 VU × 20–50 vòng, think-time nhỏ, ngay sau reset. Báo p50/p95 từng label bằng `jtl_stats.py`. Dùng để:

- kiểm hạ tầng (CSV, correlation, assertion đều pass),
- làm điểm tham chiếu khi chọn ngưỡng SLO và đọc regression,
- ước lượng throughput tối đa của 1 VU = 1 / (tổng thời gian một vòng gồm think-time).

## 6. Ghi phần cứng

Bảng spec (hostname, CPU core/thread, RAM, ổ đĩa, OS build, phiên bản runtime backend, Java, JMeter) + dxdiag/screenfetch. Ghi rõ load generator có chung máy với SUT không.
