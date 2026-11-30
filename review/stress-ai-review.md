# Stress — AI review theo checklist của skill (P03a lượt 4)

AI review (Claude Code, chat B, claude-opus-5-5, 2026-11-30) plan `plans/23120229_Stress_20261130.jmx` (= bản AI đầu, commit 6c5c7f6) theo `_tools/skills/api-performance-testing-jmeter/references/review-checklist.md`. **Không phải human review.** Bằng chứng trỏ theo tên phần tử (`testname`) và `evidence/dryrun/p03a-dryrun.md`.

Kết quả: **10/12 mục đạt, 2 mục mở** (mục 2 — phần cứng ở đỉnh 400 VU chưa đo; mục 8 — listener/dashboard cấp Test Plan nhận cả mẫu `S0`/`N`). Không có mục "không đạt" cần AI tự sửa; dry-run không lộ lỗi plan. "Đạt" ở các mục lựa chọn (1, 10) không thay quyết định của sinh viên.

| # | Mục checklist | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Ramp-up / think-time phi thực tế | Đạt (giá trị chờ SV) | `STEP_RAMP=10` mỗi bậc; think `THINK_MS=200` + `THINK_JITTER_MS=300` — cố ý thấp hơn Load để đẩy vượt năng lực với ≤ 400 VU; công thức `1/(Z+S)` = 2.81 req/s/VU khớp dry-run 2.7–2.85 |
| 2 | VU vượt pool user hoặc phần cứng | **Mở** | Pool: đỉnh 400 ≤ 600 (`data/users.csv`) — đạt. Phần cứng: chưa đo ở 400 VU × ~2.8 req/s yêu cầu (~1 100 req/s); calibration chỉ tới 300 VU × 0.48 req/s; BindException đã thấy ở ~200 VU (think 2 s). Có điều kiện dừng sớm (`design/stress.md` [P03a-1] §5) |
| 3 | Thiếu/sai correlation | Đạt | Workflow giống Load (token/pid/orderId, fallback pid); dry-run pos 2 768 mẫu workflow 0 lỗi |
| 4 | Assertion yếu | Đạt | Giống Load sau sửa P02d; neg-login: `A 401 or 403 (never 200)` (Ignore Status) và `A 403 locked`; âm `neg-search` (154 lỗi bị bắt) và `neg-login` (N1 trả 200 → 28 lỗi bị bắt), có `failureMessage` |
| 5 | CSV sharing/recycle sai | Đạt | 6 TG bậc mỗi TG có `CSV users/keywords/orders` `shareMode.all` → cùng con trỏ toàn plan (không trùng user giữa VU khi VU ≤ pool); neg: `CSV neg users` `shareMode.group`; setUp tách riêng, `stopThread=true` |
| 6 | Lockout / negative login làm bẩn run | Đạt | Workflow không đăng nhập sai; neg-login tách pool (`data/neg_users.csv`, 0 email trùng với `users.csv` — kiểm bằng script), tiền tố label `N`, mặc định tắt; quy trình reset sau lockout đã chạy và ghi (`evidence/dryrun/p03a-reset-after-lockout.txt`) |
| 7 | Listener nặng trong run tải | Đạt | Chỉ `L Summary Report` (O(số label)); không Aggregate/VRT trong plan Stress |
| 8 | setUp/tearDown lẫn vào số liệu | **Mở** | Sampler setUp `S0`, neg `N` — tách được bằng `jtl_stats.py --exclude-prefix S0 --exclude-prefix N`. Nhưng Summary Report ở cấp Test Plan và HTML dashboard đều gộp `S0`/`N` vào TOTAL → cần `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` khi tạo dashboard (giống H-O2 của Load) |
| 9 | Đường dẫn tuyệt đối | Đạt | grep 0 kết quả; `${DATA}` tương đối |
| 10 | Hình tải khớp loại test | Đạt (giá trị chờ SV) | 6 bậc tăng dần vượt năng lực ước lượng + pha hạ tải; lịch xác nhận ở dry-run (`evidence/dryrun/p03a-check-steps.txt`) — AIF tr.7, tr.12 |
| 11 | Tên tệp đúng quy ước | Đạt | `23120229_Stress_20261130.jmx` (ngày tạo plan; cùng câu hỏi H-O3 của Load) |
| 12 | XML / chạy được | Đạt | Non-GUI JMeter 5.6.3 Java 24: 4 lượt, log 0 ERROR; TG có 0 thread (`-Js2=0`) chạy bình thường; Load builder sinh lại trùng sha256 |

## Điểm thêm của Stress

| Điểm | Đánh giá |
|---|---|
| Lịch bậc bằng `__jexl3` trong trường Thread Group | Chạy đúng (bậc bắt đầu ≈ (k−1)×`STEP_S`, dừng đúng lúc) — không dùng Groovy |
| Hạ tải chỉ về bậc 1 (50 VU), không về 0 | Thiết kế có chủ đích để đo phục hồi dưới tải nền; nếu SV muốn phục hồi về 0 cần thêm pha trống |
| Vòng dở bị cắt khi TG dừng | Số mẫu label lệch (dry-run: label 01 có 467 mẫu, label 06 có 455) — đọc theo `n` từng label |
| Năng lực ~470 req/s là ngoại suy | Chưa kiểm; run Stress chính thức là nơi kiểm. Nếu năng lực cao hơn nhiều, có thể không thấy knee ở 400 VU → cần tăng bậc (`-Js5`, `-Js6`) hoặc giảm think — quyết định SV |
| Lỗi phía JMeter (BindException) | Rủi ro cao hơn Load; khi phân tích tách `Non HTTP response code` khỏi lỗi SUT |
