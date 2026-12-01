# Bối cảnh môi trường đo (chỉ mô tả sự thật, không kèm kết luận)

## Máy (JMeter và SUT chạy trên cùng một laptop)

- Acer Swift SF314-43; CPU AMD Ryzen 5 5500U, 6 nhân / 12 luồng, xung cơ bản 2.1 GHz; RAM 16 GB; SSD NVMe; Windows 11 Home 64-bit (build 26200).
- Cắm sạc khi chạy.
- JMeter 5.6.3, chạy non-GUI (`jmeter -n`) bằng Oracle Java 24.0.1.
- SUT: backend EShop, Node.js v22.21.0 + Express 5 + driver `sqlite3` (cơ sở dữ liệu SQLite là một tệp), tại `http://localhost:3000`.
- Mã backend được phép đọc: `sut/server.js`, `sut/database.js`, `sut/package.json` (bản sao của `eshop-sut/backend/`).
- Frontend web/admin (Vite dev server) cũng chạy trên máy trong lúc đo, nhưng không nhận tải.
- Trước mỗi run, backend được khởi động lại và cơ sở dữ liệu được đặt lại về dữ liệu seed (5 sản phẩm, không có đơn hàng).

## Workflow và nhãn (label) trong `.jtl`

Mỗi vòng lặp của một virtual user gồm 6 bước. Giữa các bước có think time ngẫu nhiên đều; giá trị xem trong `.jmx`.

1. `01 POST /api/login`
2. `02 GET /api/products?search`
3. `03 GET /api/products/:id`
4. `04 POST /api/cart`
5. `05 POST /api/checkout`
6. `06 GET /api/orders/my-orders`

Các nhãn khác:
- `S0 …`: setUp Thread Group đăng ký pool user trước khi tải chính bắt đầu.
- `N1`–`N4 …`: luồng đăng nhập sai/đúng trên user riêng. Chỉ có trong run Stress (`-Jneg_login=1`).
- Dashboard HTML của JMeter được tạo với bộ lọc `^0[1-6] .*`.

## Các run (theo thứ tự thời gian, giờ +07:00)

| Thư mục | Plan | Lệnh JMeter | Bắt đầu → kết thúc |
|---|---|---|---|
| `23120229_Load_20261130/` | `plans/23120229_Load_20261130.jmx` | `jmeter -n -t <plan> -l <jtl>` | 2026-11-30 21:13:07 → 21:20:18 |
| `23120229_Stress_20261130/` | `plans/23120229_Stress_20261130.jmx` | `jmeter -n -t <plan> -Jneg_login=1 -l <jtl>` | 2026-11-30 21:22:18 → 21:29:29 |
| `23120229_Spike_20261130/` | `plans/23120229_Spike_20261130.jmx` | `jmeter -n -t <plan> -Jneg_login=0 -l <jtl>` | 2026-12-01 07:59:24 → 08:04:41 |
| `23120229_Soak_20261201/` | `plans/23120229_Soak_20261201.jmx` | `jmeter -n -t <plan> -l <jtl>` (mặc định của plan) | 2026-12-01 08:39:32 → 08:54:43 |
| `23120229_Soak_20261201-100vu/` | `plans/23120229_Soak_20261201.jmx` | `jmeter -n -t <plan> -Jvu=100 -l <jtl>` | 2026-12-01 09:11:46 → 09:26:57 |

## Tệp trong mỗi thư mục run

- `<run>.jtl`: CSV của JMeter, có header.
  - `timeStamp` tính bằng epoch ms, là lúc gửi request; `elapsed` tính bằng ms.
  - Các cột khác: `Latency`, `Connect`, `success`, `failureMessage`, `bytes`, `grpThreads`, `allThreads`…
- `monitor-backend.csv`: lấy mẫu mỗi khoảng 1 s cho tiến trình `node` của backend.
  - `cpu_pct` = % của **một** logical CPU, có thể > 100.
  - `cpu_pct_machine` = `cpu_pct` / 12.
  - `working_set_mb`, `private_mb` tính bằng MB; `handles`, `threads`.
