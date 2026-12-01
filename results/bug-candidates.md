# Bug / performance issue candidates từ các run chính thức (P04)

Lập bởi AI (Claude Code, chat B) ngày 2026-12-01 từ raw `.jtl` của 3 run chính thức. **Chưa đăng issue** (đăng GitHub Issues cần sinh viên quyết định). Kiểm trùng bằng cách đọc 43 issue hiện có ở `datkrb/SUT_Issue` (REST API, 2026-12-01 ~08:00; bản sao `_tools/HW05/work/sut-issues/issues-raw-p04.json`): không có issue nào về lockout, hiệu năng, phân trang hay throughput (các kết quả khớp từ khóa "tải"/"khóa" — #13, #23, #24, #32 — là lỗi giao diện khác).

Số dòng `.jtl` tính cả dòng header (dòng 1). Không có lỗi 5xx, timeout, crash hay lỗi chức năng của workflow trong cả 3 run (lỗi SUT = 0, lỗi phía JMeter = 0).

| # | Loại | Mô tả | Bằng chứng | Oracle | Trùng? | Đề xuất |
|---|---|---|---|---|---|---|
| BC-P04-1 | Lỗi chức năng (FR-02), tái hiện dưới tải | Tài khoản bị khóa sau **2** lần đăng nhập sai (lần sai #3 đã nhận 403); khóa ~180 s (đo P00) | Stress `.jtl` dòng 1042: `N3 POST /api/login (wrong #3)` 403 lúc 2026-11-30 21:22:35.356, thread `Neg login … 7-1` (trước đó N1, N2 của cùng thread là 401); phân bố N3: 403 × 81/81 (`results/23120229_Stress_20261130/summary.md` mục Lockout); đo độc lập P00 `_tools/HW05/work/lockout-probe/bug-candidate-lockout.md` | SRS FR-02: "+1 mỗi lần sai, ≥ 3 lần → khóa 30 giây" | Không trùng | Gộp với bug candidate lockout P00 thành một issue (FR-02) nếu sinh viên đăng |
| BC-P04-2 | Performance issue (khuyến khích báo) | `GET /api/orders/my-orders` trả **toàn bộ** đơn của user, không phân trang → response tăng theo số đơn tích lũy; dưới tải cao thời gian phản hồi tăng mạnh nhất trong 6 bước | Stress: bytes trung bình `06` theo bậc 592 → 3 933 → 5 943 → 7 842 byte (bậc 1, 4, 5, 6), lớn nhất 9 118 byte (dòng 163739, 21:29:23.143); p95 `06` theo bậc 5 → 32 → 432 → 883 ms (bảng bậc trong `summary.md`) — cao nhất trong các label ở bậc 6; mẫu `06` đầu tiên ≥ 800 ms: dòng 122213 (21:27:27.523, 943 ms, 6 747 byte) | SRS FR-11 **không** yêu cầu phân trang/giới hạn → không phải vi phạm SRS; là rủi ro hiệu năng (dữ liệu tăng → latency tăng) | Không trùng | Báo như performance issue kèm số liệu; nêu rõ không có NFR trong SRS |
| BC-P04-3 | Performance observation (năng lực) | Vượt ~300 VU (think 200–500 ms) throughput không tăng mà **giảm** (681.9 → 585.2 req/s), p95 tổng 344 → 806 ms; CPU backend ~100–120% một core (Node.js một luồng sự kiện) | Stress `summary.md` bảng theo bậc (bậc 5, 6); `monitor-backend.csv` | Không có NFR hiệu năng trong SRS; ngưỡng p95 800 ms là ví dụ slide (AIF tr.9) | Không trùng | Ghi trong báo cáo (Task 1/Task 2); chỉ đăng issue nếu sinh viên muốn báo perf issue |

Không ghi nhận: sai khác tìm kiếm chữ hoa có dấu (D7) — không dùng trong tải (quyết định SV #5); giỏ hàng không xóa sau checkout (issue #15 đã có) — không assert trong tải.

## Cập nhật P05c (2026-12-01)

- Sinh viên đồng ý đăng cả 3 (qua chat A). Nội dung issue: `docs/issue-bodies/BC-P04-{1,2,3}.md`; trạng thái đăng: `docs/github-issues.md` (chat A đăng).
- **BC-P04-2** bổ sung số liệu soak (chỉ dữ liệu, nguyên nhân chưa xác định): bytes trung bình `06 my-orders` 2 927 → 17 770 (150 VU) và 2 099 → 12 517 (100 VU) trong 15 phút, song song số đơn tích lũy 10 142 → 56 503 và 6 862 → 39 641; p95 `06` 29 → 306 ms (150 VU) và 14 → 30 ms (100 VU); p95 mọi label cũng tăng (`results/soak-threshold.md`).
- **BC-P04-3**: không đổi; soak cho thấy ở 150 VU (~404 req/s) throughput còn giảm theo thời gian (404 → 343 req/s), ở 100 VU giữ ~273 req/s.

## Đã đăng (2026-12-01, chat A chạy; chat B không đăng)

| # | Issue |
|---|---|
| BC-P04-1 | https://github.com/datkrb/SUT_Issue/issues/44 |
| BC-P04-2 | https://github.com/datkrb/SUT_Issue/issues/45 |
| BC-P04-3 | https://github.com/datkrb/SUT_Issue/issues/46 |

Chi tiết và ảnh trang công khai: `docs/github-issues.md`, `evidence/issues/issue-4{4,5,6}.png`. Lưu ý: body #44 ban đầu tạo liên kết nhầm tới #1–#3; đã sửa body 2026-12-01 02:58:45Z (sự kiện cross-reference cũ vẫn còn) — `docs/github-issues.md`.
