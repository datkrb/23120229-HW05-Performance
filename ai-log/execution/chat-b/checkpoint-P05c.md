## Checkpoint P05c — Phân tích soak 100 VU và chuẩn bị đăng 3 issue (chat B)

**Kết quả:** (A) đã phân tích run soak 100 VU do **sinh viên khởi chạy** và lập bảng so sánh với 150 VU. Theo định nghĩa K4, **max stable RPS trong 15 phút chưa chứng minh được ở cả hai mức**. (B) đã chuẩn bị đủ 3 issue và chạy dry-run đạt; **tôi không push, không đăng**, việc đăng do chat A thực hiện. Số liệu ở đây là số chuẩn từ script, chưa phải "AI analysis" của Task 2.

### A. Soak 100 VU so với 150 VU (`results/soak-threshold.md`)
- Thư mục run 100 VU đủ tệp: `run-info.md`, `.jtl`, `html-report`, 3 monitor, `reset-before.txt`, `reset-after.txt`, `s6-watch.log` (watcher kiểm 189 lần, không kích hoạt).
- Tôi đã thêm vào `run-info.md` ghi chú rằng run do sinh viên khởi chạy bằng script AI soạn, vì lệnh của AI bị chặn.

| Chỉ số | 100 VU | 150 VU |
|---|---|---|
| req/s trung bình pha | 273.2 | 387.6 |
| req/s nửa đầu → nửa sau | 274.6 → 272.2 (đạt) | 402.8 → 372.3 (không đạt) |
| p95 trung vị nửa đầu → nửa sau | 15.5 → 25.5 ms (**1.65×, không đạt**) | 38 → 155.5 ms (không đạt) |
| Độ dốc p95 | +1.42 ms/phút (R² 0.90) | +17.2 ms/phút (R² 0.88) |
| p95 cửa sổ đầu → lớn nhất | 14 → 32 ms | 29 → 267 ms |
| Lỗi SUT / JMeter | 0 / 0 | 0 / 0 |
| Ổn định đến | t = 480 s, 274.6 req/s | t = 300 s, 408.2 req/s |
| Private Bytes max, độ dốc | 113.05 MB, +0.48 MB/phút | **119.45 MB**, +0.84 MB/phút |
| CPU backend trung bình / max (% một core) | 59.0 / 120.1 | 87.3 / 128.8 |
| Số đơn tích lũy; bytes `06` | 9.6k → 39.6k; 2.5 → 12.5 KB | 14.2k → 56.5k; 3.6 → 17.8 KB |

**Kết luận:**
- **Max stable RPS 15 phút (theo K4):** chưa chứng minh ở cả hai mức đã chạy.
- **Cận đã đo:**
  - ~274.6 req/s ổn định khoảng 6 phút;
  - ~408 req/s ổn định khoảng 3 phút;
  - 49.5 req/s ổn định (pha hold của Load).
- **Memory ceiling:** 119.45 MB (run 150 VU); run 100 VU là 113.05 MB.
- **Hai cách đọc ngưỡng, chờ sinh viên chọn ở K7:**
  - Theo K4 (tương đối, 1.5×): 100 VU không đạt.
  - Theo ngưỡng tuyệt đối p95 ≤ 50 ms (Load #8): 100 VU giữ p95 ≤ 32 ms suốt 15 phút ở 273 req/s.
  - Tôi không đổi tiêu chí.
- **Ghi nhận (dữ liệu, chưa kết luận nguyên nhân):** ở cả hai mức, p95 của **mọi** label tăng song song với số đơn tích lũy và kích thước response của `06 my-orders`.

**Đã cập nhật checklist:** K5 thêm "SV đã tự chạy 2026-12-01 09:11–09:27". K7 có đề xuất kết luận mới; cột của sinh viên để trống.

**Commit phần A:**
- `f80fd6d` `.jtl` 100 VU qua LFS; quy tắc `results/23120229_Soak_*/*.jtl` áp dụng (oid `f3038338…`).
- `51d1dcd` kết quả, `soak-threshold.md`, checklist, ảnh của sinh viên.

### B. Chuẩn bị đăng 3 issue (sinh viên đồng ý "Đăng cả 3")
| ID | Tiêu đề | Severity / Priority |
|---|---|---|
| BC-P04-1 | [HW05][FR-02] Khóa tài khoản sau 2 lần đăng nhập sai và khóa ~180 giây (SRS: ≥ 3 lần, 30 giây) | Serious / Medium |
| BC-P04-2 | [HW05][FR-11][Perf] GET /api/orders/my-orders trả toàn bộ đơn không phân trang — response và p95 tăng dần theo số đơn | Moderate / Low (performance observation; không có NFR) |
| BC-P04-3 | [HW05][Perf] Vượt ~300 VU throughput giảm 681.9 → 585.2 req/s, p95 806 ms (không lỗi, backend chạm trần 1 core CPU) | Minor / Low (performance observation) |

- **Body:** `docs/issue-bodies/BC-P04-{1,2,3}.md`, theo mẫu HW04. Có marker, môi trường, bước tái hiện hoặc kịch bản tải, mục Expected (theo SRS, hoặc ghi rõ "không có NFR"), mục Actual có số liệu kèm dòng `.jtl`, và link ảnh. BC-P04-2 đã bổ sung số liệu soak.
- **5 ảnh** trong `evidence/issues/`, **render từ dữ liệu thật**, không chụp desktop:
  - `.jtl` lockout và thời gian khóa (từ probe P00);
  - bytes và p95 của my-orders ở cả 2 mức soak;
  - các bậc Stress;
  - dashboard JMeter Response Times Over Time.

  Ảnh được sinh bằng `_tools/HW05/issue_evidence.py` và `render_png.mjs` (Playwright headless). Tôi đã xem lại từng ảnh và sửa một ảnh (trục y; dashboard thiếu chú thích).
- **Nhánh evidence local:** `hw05-23120229-evidence` @ `a9e52d8ea666e59bef97f4d5fef2c5358cdef6ce`, chỉ thêm 5 PNG vào `evidence/HW05_23120229/`. URL ảnh trong body gắn với commit này, **chưa push**.
- **`_tools/HW05/publish_issues.py`:** gồm các lệnh `dry-run`, `push-assets`, `verify-assets`, `publish`. Script dùng lại logic và `gh_api.py` của HW04, idempotent nhờ marker, có đọc lại sau khi đăng, token chỉ nằm trong bộ nhớ.
- **Dry-run đã chạy** (`docs/issue-bodies/dry-run-output.txt`): body, ảnh và commit khớp nhau; 0 marker đã tồn tại trong 43 issue hiện có; sẽ tạo 3 issue mới.
- **Lệnh chat A chạy** (từ `D:/KI7/testing`):
  1. `python -I _tools/HW05/publish_issues.py dry-run`
  2. `push-assets`
  3. `verify-assets`
  4. `publish`

  Sau đó điền URL vào `docs/github-issues.md`.
- **Commit phần B:** `4bc781f`.

### Khác
- Commit `a4d705d`: prompt P05c của chat A.
- **Lưu prompt:** `P05c-prompt.txt` được chép từ `docs/prompts/P05c-SOAK100-ANALYSIS-BUGPREP.md` (bỏ CR); **không** diff byte-với-byte với tin nhắn nhận được.

### Trạng thái SUT
Backend PID 9912, khởi động lại sau run 100 VU lúc 09:27, DB sạch. P05c không chạy tải nào.

### AI log
`EXEC-P05c-001` (partial).

Dừng sau P05c.
