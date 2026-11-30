# P02c — Dry-run kiểm cấu trúc plan Load (không phải run nộp)

Plan `plans/23120229_Load_20261130.jmx`, JMeter 5.6.3 non-GUI, Java 24.0.1, 2026-11-30 18:11–18:21 (+07:00). Dữ liệu thô: `_tools/HW05/work/p02c-dryrun/` (ngoài repo).

| Lượt | Thư mục | Reset trước | Dữ liệu | Tham số | Kết quả | Kết luận |
|---|---|---|---|---|---|---|
| 1 | `pos-1-groovy-fail/` | có (`reset-log-1.txt`) | `HW05/data` (mặc định `../data`) | 2 VU, ramp 2, 30 s | 627 mẫu, 13 lỗi: 13/13 search fail `GroovyBugError … Unsupported class file major version 68` (JSR223 Assertion dùng `JsonSlurper`) | **Lỗi plan** → sửa bước 2 |
| 2 | `pos-2-groovy-thread-death/` | có (`reset-log-2.txt`, bước 1–3 ghi bù vì lệnh bọc treo) | như trên | như trên | 604 mẫu, 0 lỗi nhưng chỉ 4 mẫu workflow; log: `Uncaught exception in thread … GroovyBugError` ở `P total` (`catch (Exception)`) → thread chết | **Lỗi plan** → sửa bước 3 |
| 3 | `pos-3/` | **không** (`reset_sut.ps1` lỗi cú pháp do UTF-8 không BOM trên PS 5.1) | như trên | như trên | 629 mẫu, 0 lỗi, đủ 30 s | Plan chạy được; không dùng làm kết quả sạch (setUp đăng ký trùng — D1) |
| 4 | `pos-4/` | có (`reset-log-4.txt`, `_tools/HW05/reset_sut.ps1`) | như trên, không truyền `-Jdata` (kiểm đường dẫn tương đối) | 2 VU, ramp 2, 30 s, `-Jlistener_file` | **631 mẫu, 0 lỗi** (600 `S0` + 31 workflow đủ 6 label); `jmeter.log` 0 ERROR; dashboard tạo được; tệp listener Aggregate chỉ có 31 mẫu workflow (không nhận setUp) | **Dương: đạt** |
| 5 | `pos-miss/` | không (user riêng `p02c_pos_miss_vu*`) | chỉ 4 từ khóa không kết quả | 2 VU, 20 s | 24 mẫu, 0 lỗi; search trả `[]` đúng `expect_hit=0`; fallback pid → detail id 1/3/4 → cart/checkout/my-orders đạt | **Dương (nhánh fallback): đạt** |
| 6 | `neg/` | không (user riêng `p02c_neg_vu*`) | **âm cố ý**: `iPhone,0,1` (sai expect_hit), `đồng hồ,0,999` (fallback id không tồn tại) | 2 VU, 20 s | 21 mẫu, 6 lỗi (28.57%): search `iPhone` fail; detail `/api/products/999` (200 `{}`) fail `No results for path: $['id']` | **Âm: assertion nội dung bắt lỗi mà status 200 bỏ sót** |
| 7 | `neg-xml/` | không | như 6 | 1 VU, 8 s, `.jtl` dạng XML + assertion_results=all | Search `iPhone`: `[A status 200]` pass, `[A valid JSON]` pass, `[A array and matches expect_hit]` **fail** "search: expected [] for keyword [iPhone] but got a non-empty array" | Xác nhận đúng assertion fail; CSV `.jtl` để trống `failureMessage` với JSR223 Assertion (giới hạn ghi nhận) |

Diff bản AI đầu → plan: `p02c-diff-aidraft-to-plan.txt` (41 dòng; thêm `A valid JSON`, thay script search assertion, thay script total).
