## Checkpoint P07 — Task 3: Continuous Performance Testing

### Mô hình (`design/continuous-perf-testing.md`)

- **Trigger:** polling read-only bằng `git ls-remote` mỗi 15 phút, theo dõi `main` và `refs/pull/*` của `ttbhanh/eshop-sut`. Không dùng webhook vì không có quyền trên repo này. Có SHA mới thì `git diff --name-only` trong clone riêng của runner.
- **Gating:** RUN khi diff chạm runtime closure (các tệp `require` từ `server.js`, hiện là `server.js` + `database.js`), `backend/package*.json` hoặc cấu hình chạy.
  - `database.sqlite` bị SKIP vì backend DROP và seed lại DB khi khởi động. Các tệp khác cũng SKIP, có ghi lý do.
  - Nếu danh sách tệp không đầy đủ thì RUN thận trọng.
- **Mức test:**

  | Mức | Khi nào | Thời gian |
  |---|---|---|
  | L1 smoke | Mỗi thay đổi | ~4 phút |
  | L2 Load | Nightly, chỉ khi `main` đổi | ~7,5 phút |
  | L3 Stress + Spike | Hằng tuần, hoặc khi deps/DB đổi | ~13 phút |
  | L4 Soak + độ dốc | Trước release | ~16 phút |

- **Gate p95:** `p95_regression.py` theo label, so cùng pha. Baseline là trung vị 3 run đã chấp nhận, cộng một baseline neo theo release. REGRESSION khi > 20% **và** > 10 ms, với ≥ 200 mẫu/label. L4 gate thêm theo độ dốc.
- **Xác nhận:** reset rồi chạy lại L1; chỉ báo khi 2/2 REGRESSION cùng label, nếu không thì ghi `flaky`. Issue tạo ở repo của mình; không bao giờ tự nâng baseline khi có regression.

### Nhiễu đo từ dữ liệu có sẵn

p95 theo label 01–06 (ms), ba run cùng hình tải ~50 req/s và không đổi code:

| Run | p95 |
|---|---|
| Calibration bậc 100 VU | 9/8/7/5/10/8 |
| Load giữ tải | 4/3/3/2/6/3 |
| Spike nền | 7/6/6/3/9/6 |

- Lệch giữa các run lên tới **+5 ms**.
- CI bootstrap trong một run không chứa 0 dù code không đổi, nên bootstrap không đo được nhiễu giữa các run.
- Dữ liệu tích lũy (cùng code, cùng tải) gây trôi:

  | Cặp | p95 06 | Gắn cờ |
  |---|---|---|
  | D1: Stress bậc 1 → pha hạ tải | 5 → 12 ms | Ngưỡng 5 ms: có |
  | D2: Soak 100 VU, 2 phút đầu → 2 phút cuối | 13 → 33 ms | Ngưỡng 10 ms: có, 5 label |

### Demo (`_tools/HW05/cpt_simulate.py` → `_tools/HW05/work/p07-cpt-demo/RESULTS.md`, bản sao ở `evidence/cpt-demo/`)

**(a) Gating** trên 2 commit local và 14 PR công khai (danh sách tệp lấy bằng GET API, không token, không lưu tên tác giả):

| | Bản AI đầu | Bản cuối |
|---|---|---|
| Số RUN / 16 thay đổi | **15** | **10** |

- Bản cuối RUN: `85af3ba`, PR 1, 5, 6, 7, 8, 9, 24; PR 26, 27 chạy thận trọng vì API cắt danh sách ở 100 tệp.
- Bản cuối SKIP: `2f9bf2b`, PR 2, 3, 4, 10, 25.

**(b) Gate p95** trên 8 cặp `.jtl` thật, exit code theo từng bộ ngưỡng:

| Cặp | Chỉ % (20%) | 20% + 5 ms (bản đầu) | 20% + 10 ms (chọn) |
|---|---|---|---|
| Nhiễu N1, N3, N4 | 1 (cả 6 label) | 0 (N1 biên 0) | 0 |
| Nhiễu N2 | 0 | 0 | 0 |
| D1 | 1 | 1 | 0 |
| D2 | 1 | 1 | 1 (cần reset và so cùng pha) |
| Đối chứng dương R1 (quá tải) | 1 | 1 | 1 |
| Đối chứng dương R2 (checkout ×3) | 1 | 1 | 1 |

### Flow chart

- Mermaid nằm trong `design/continuous-perf-testing.md`, **chưa render cục bộ**: máy không có mermaid-cli, Graphviz hay matplotlib, và P07 không cho cài thêm.
- PNG `design/cpt-flow.png` (kèm `.svg`) vẽ cùng nội dung bằng `_tools/HW05/cpt_flow_svg.py` và chụp bằng Playwright có sẵn. Đã xem ảnh: đủ 17 nút, có nhánh INVALID, xác nhận và flaky.

### Trade-off (§7)

| Khía cạnh | Số liệu |
|---|---|
| Chi phí máy | ~2 L1/tháng theo lịch sử, ≈ 8–16 phút/tháng; nightly không gating ≈ 225 phút/tháng |
| False alarm | Chỉ %: 3/3 cặp nhiễu bị gắn cờ; 20% + 10 ms: 0/4 cặp nhiễu, 2/2 đối chứng dương bị bắt |
| Đổi lại | Không thấy regression < 10 ms; L1 không thấy suy giảm theo dữ liệu, nên cần L4 |

Ngoài ra §7 bàn thêm: độ trễ phản hồi (≤ ~25 phút), tính đại diện (laptop chỉ để so tương đối), bảo trì baseline, bảo mật (chỉ tự động `main`, runner không có credential).

### Review

- **Lỗi bản AI đầu:** H1–H7 (`review/cpt-ai-findings.md`). Gồm gating quá rộng, sàn 5 ms, `min-samples` 20, gộp `ls-remote` với hạn mức REST, thiếu baseline neo, thiếu gate soak, flow chart thiếu bước kiểm run hợp lệ.
- **Checklist cho sinh viên:** `review/t3-human-review.md`.

**Log:** EXEC-P07-001.

**Commit:** `10b4c6b` (bản AI đầu), `29d55a0` (demo), `69d95f9` (design), `c4b5a3f` (review), cộng commit log.
