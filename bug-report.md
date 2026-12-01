# Bug report — HW05 Performance Testing (23120229)

3 issue thật được đăng ở **https://github.com/datkrb/SUT_Issue**:
- Chat A chạy lệnh đăng ngày 2026-12-01 (`created_at` 02:51:22–02:51:33Z), sau khi sinh viên đồng ý "Đăng cả 3". Chat B soạn body và chạy dry-run.
- Trước khi đăng, đã đối chiếu với 43 issue có sẵn: không trùng (`results/bug-candidates.md`).
- Ảnh trong issue render từ dữ liệu thật và gắn theo commit cố định: nhánh `hw05-23120229-evidence`, commit `a9e52d8ea666e59bef97f4d5fef2c5358cdef6ce`.
- Ảnh trang issue công khai: chụp bằng Chromium headless, không đăng nhập (`evidence/issues/`).

Body đầy đủ: `docs/issue-bodies/BC-P04-*.md`. Quy trình đăng và biên nhận: `docs/github-issues.md`. Môi trường chung: `eshop-sut` HEAD `85af3ba`, Windows 11 (LAPTOP-S2UJ5VI8), JMeter 5.6.3 / Java 24.0.1.

| # | Issue | Loại | Severity / Priority |
|---|---|---|---|
| 1 | [#44](https://github.com/datkrb/SUT_Issue/issues/44) BC-P04-1 | Lỗi chức năng FR-02 (tái hiện dưới tải) | Serious / Medium |
| 2 | [#45](https://github.com/datkrb/SUT_Issue/issues/45) BC-P04-2 | Performance issue FR-11 | Moderate / Low |
| 3 | [#46](https://github.com/datkrb/SUT_Issue/issues/46) BC-P04-3 | Performance observation (năng lực) | Minor / Low |

---

## 1. #44 — Khóa tài khoản sau 2 lần đăng nhập sai, khóa ~180 giây (SRS: ≥ 3 lần, 30 giây)

**Function:** FR-02, `POST /api/login`.

**Bước tái hiện (API):**

| Bước | Request | Kết quả |
|---|---|---|
| 1 | Đăng ký user mới | 200 |
| 2 | Đăng nhập sai | 401 |
| 3 | Đăng nhập sai lần 2 | 401 |
| 4 | Đăng nhập **đúng** | **403** "Tài khoản đã bị khóa…" |
| 5 | Lặp bước 4 mỗi 5 s | 403 tới +175.5 s; **200 tại +180.6 s** |

**Expected (SRS FR-02):** bộ đếm +1 mỗi lần sai; khóa 30 s khi sai ≥ 3 lần liên tiếp. Vì vậy bước 4 phải trả 200.

**Actual:**
- Khóa ngay sau 2 lần sai, kéo dài ~180 s.
- Hết khóa mà chưa đăng nhập đúng thì chỉ 1 lần sai nữa là bị khóa lại ngay.

**Bằng chứng dưới tải:**
- Stress `.jtl` dòng 1042: `N3` (lần sai thứ 3) trả 403 lúc 21:22:35.356.
- Phân bố `N3`: 403 × 81/81 (`results/23120229_Stress_20261130/summary.md`).
- Probe độc lập P00: `_tools/HW05/work/lockout-probe/`.

**Ảnh:**
- `evidence/issues/HW05-BC1-1-jtl-lockout.png`
- `evidence/issues/HW05-BC1-2-lock-duration.png`
- Trang issue trước khi sửa body: `evidence/issues/issue-44.png`; sau khi sửa: `issue-44-after-fix.png`.

**Ghi chú:** body ban đầu có `#n` bị GitHub tự liên kết sang #1–#3. Body đã được sửa (02:58:45Z); sự kiện cross-reference trên #1–#3 vẫn còn (`docs/github-issues.md`).

## 2. #45 — `GET /api/orders/my-orders` trả toàn bộ đơn, không phân trang

**Function:** FR-11. Mã: `server.js` dòng 311–319, `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC`, không `LIMIT`, không có index `orders(user_id)`.

**Quan sát:**
- Pool 600 user được dùng lại, nên số đơn mỗi user tăng dần, kéo theo response `06` lớn dần.
- Stress: bytes trung bình `06` theo bậc 592 → 3 933 → 5 943 → 7 842 byte (bậc 1, 4, 5, 6); p95 `06` 5 → 32 → 432 → **883 ms**, cao nhất trong các label ở bậc 6.
- Soak 150 VU: response `06` 3.6 → 17.8 KB; p95 mọi label tăng +17.2 ms/phút.
- Soak 100 VU: 2.5 → 12.5 KB; +1.42 ms/phút (`results/soak-threshold.md`).

**Expected:** SRS không yêu cầu phân trang. Báo như performance issue (đề khuyến khích): chi phí mỗi request tăng theo dữ liệu tích lũy. Nguyên nhân mới là tương quan, chưa thực nghiệm sửa (`analysis/T2-optimizations.md` O1).

**Ảnh:**
- `evidence/issues/HW05-BC2-1-myorders-bytes-p95.png`
- `evidence/issues/issue-45.png`

## 3. #46 — Vượt ~300 VU throughput giảm 681.9 → 585.2 req/s, p95 806 ms

**Kịch bản:** Stress 6 bậc, think 200–500 ms.

| Bậc | VU | req/s | p95 tổng |
|---|---|---|---|
| 5 | 300 | 681.9 | 344 ms |
| 6 | 400 | **585.2** | **806 ms** (label lớn nhất 883 ms) |

- Lỗi 0%, không crash.
- CPU backend ~116–120% một core. JMeter không phải nút thắt (CPU máy 26–27%).

**Expected:** không có NFR hiệu năng trong SRS. Ngưỡng p95 < 800 ms lấy theo ví dụ eShop của slide (AIF tr.9).

**Ảnh:**
- `evidence/issues/HW05-BC3-1-stress-steps.png`
- `evidence/issues/HW05-BC3-2-stress-dashboard-response-times-over-time.png`
- `evidence/issues/issue-46.png`

---

**Không đăng thêm:**
- Giỏ không bị xóa sau checkout: issue #15 đã có.
- Tìm kiếm chữ hoa có dấu: không dùng trong tải.

Không có lỗi 5xx, timeout hay crash trong mọi run.
