<!-- Bản làm việc. Ban đầu = bản AI ai-draft/load/P02b-parameters.md (2026-11-30). Chỉnh sửa sau review ghi ở 'Lịch sử chỉnh sửa'. -->

# P02b — Tham số tải cho Load (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B thực hiện, model claude-opus-5-5) tạo ngày 2026-11-30 ~18:05–18:15 (+07:00) theo prompt P02b. **Đề xuất AI chờ sinh viên duyệt**; mục "AI review" là AI tự kiểm, không phải human review. Bản làm việc: `HW05/design/load-parameters.md`. Chưa viết `.jmx` nộp (P02c).
>
> Căn cứ: calibration chạy thật P02b (`_tools/HW05/work/p02b-calibration/`), baseline 1 VU P00 (`HW05/evidence/setup/p00-jmeter-smoke.md`), hardware (`HW05/evidence/hardware/spec.md`), workflow P02a (`HW05/design/workflow.md`), slide (`HW05/docs/slide-notes.md`: S11.2 = `S11.2_Performance Testing.pdf`, AIF = `EN.Performance & Stress Testing AI-First (Redesigned).pdf`, trang vật lý).

## 1. Calibration (đo thật, không phải run nộp)

### 1.1 Thiết lập

- Reset trước khi chạy theo `design/workflow.md` §3.3, có ghi bước ở `run/reset-log.txt`: 17:57:10 không còn JMeter → 17:57:13 `stop.ps1`, cổng 3000 đóng → `start.ps1` (backend PID 17540 khởi động lại, DB seed lại) → `GET /api/products` = 5 sản phẩm → 17:59:12 bắt đầu JMeter. (Lệnh bọc `start.ps1` bị treo do bắt output qua pipe; server đã chạy, lệnh bọc được dừng — ghi trong reset-log.)
- Plan tạm `p02b_calibration.jmx` (sinh bởi `gen_calib_jmx.py`, không theo quy ước tên nộp), đúng workflow P02a 6 bước, CSV `HW05/data/` (pool 300 lúc chạy), setUp đăng ký 300 user (5 thread, 300 mẫu `S0`, 0 lỗi), extractor + fallback pid + tính total bằng JSR223 Groovy, assertion như P02a.
- Bậc VU bằng 5 Thread Group chuẩn có delay (không plugin): tổng **25 → 50 → 100 → 200 → 300 VU**, mỗi bậc 60 s, ramp 10 s mỗi bậc; tổng 300 s.
- Think-time như dự kiến của Load: Uniform Random Timer 1000 ms + [0, 2000) ms trước mỗi sampler (trung bình 2 s).
- Giám sát song song: `monitor_process.ps1 -Port 3000 -IntervalSec 2` (backend node PID 17540), `typeperf` CPU tổng máy + RAM trống mỗi 2 s. (Monitor tiến trình JMeter bám nhầm tiến trình java launcher — loại bỏ, xem §5.)
- Kết quả: 19 188 mẫu workflow (+300 setUp) trong 5 phút, `run/calibration.jtl`, `run/dashboard/`, `run/steps.md` (bảng dưới, `calib_steps.py`), `run/stats-window30.md` (`jtl_stats.py --window 30`).

### 1.2 Bảng theo bậc

Mỗi bậc tính trong cửa sổ [bắt đầu bậc + 15 s, + 60 s) (bỏ ramp 10 s + 5 s ổn định); ms, p95 nearest-rank; CPU backend là % của **một** core (Node.js chạy một luồng sự kiện).

| Bậc | VU | req/s | err% | p95 tổng | p95 login | p95 search | p95 detail | p95 cart | p95 checkout | p95 my-orders | CPU backend avg/max | Private MB backend max | CPU máy avg/max | RAM trống min (MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 25 | 12.2 | 0.00 | 8 | 6 | 6 | 5 | 5 | 10 | 6 | 5.1 / 16.3 | 68.1 | 5.5 / 16.5 | 5085 |
| 2 | 50 | 24.8 | 0.00 | 8 | 7 | 6 | 6 | 5 | 10 | 6 | 5.8 / 17.1 | 96.1 | 3.8 / 10.3 | 4972 |
| 3 | 100 | 49.8 | 0.00 | 9 | 9 | 8 | 7 | 5 | 10 | 8 | 12.2 / 31.6 | 98.8 | 4.7 / 9.6 | 4895 |
| 4 | 200 | 99.1 | 0.07 | 10 | 10 | 9 | 9 | 5 | 12 | 9 | 18.2 / 58.7 | 101.6 | 8.2 / 19.6 | 4697 |
| 5 | 300 | 142.5 | 0.00 | 11 | 11 | 11 | 11 | 7 | 13 | 11 | 30.4 / 78.5 | 102.8 | 14.1 / 49.6 | 4506 |

Toàn run: 3 lỗi / 19 188 (0.02%), đều là `Non HTTP response code: java.net.BindException … Address already in use` phía **JMeter** (cạn cổng client của Windows), ở bậc 3–4 — không phải phản hồi lỗi của SUT. Backend Private Bytes 53.0 MB lúc đầu, max 102.8 MB, 59.2 MB cuối run (có GC thu hồi).

### 1.3 Đọc kết quả

- Throughput tăng **tuyến tính** theo VU: ≈ 0.48 req/s mỗi VU (12.2/25 … 142.5/300), khớp mô hình closed: 6 request / (6 × 2.0 s think + ~0.04 s phục vụ) ≈ 0.5 req/s/VU.
- p95 tổng chỉ tăng 8 → 11 ms; không label nào bẻ cong; error do SUT = 0. **Chưa thấy điểm gãy (knee) đến 300 VU / ~143 req/s** (AIF tr.14: knee là nơi latency bẻ cong).
- Tài nguyên: CPU backend trung bình tăng xấp xỉ tuyến tính theo req/s (≈ 0.2 % một core mỗi req/s ở bậc 5); CPU tổng máy ≤ 14% trung bình → JMeter chung máy chưa là nút thắt ở mức này.
- Ngoại suy thô (chưa kiểm chứng): nếu CPU backend tăng tuyến tính, một core bão hòa ở khoảng **450–500 req/s** (≈ 950–1000 VU với think-time trên). Đây chỉ là giả thuyết cho Stress; điểm gãy thật phải đo ở P03.

## 2. Tham số Load đề xuất

Mục tiêu Load (S11.2 tr.18: chạy dưới tải người dùng dự kiến; AIF tr.5, tr.7, tr.11: ramp dần tới tải dự kiến, giữ, theo dõi p95 + error rate).

| Tham số | Đề xuất | Lý do / nguồn |
|---|---|---|
| Số VU | **100** | SRS không có số người dùng dự kiến → chọn mức "bình thường" đã đo trực tiếp ở bậc 3 (49.8 req/s, p95 9 ms, 0 lỗi). Bằng khoảng 1/3 mức 300 VU đã đo ổn định và ~10% năng lực ngoại suy (~1000 VU) → còn khoảng dư cho Stress/Spike. Bằng 1/6 pool user (600) → không trùng user giữa VU. |
| Ramp-up | **120 s** (≈ 0.83 VU/s) | AIF tr.7, tr.8, tr.11: Load ramp "gradual (2m)"; tránh dồn tải tức thời vốn là đặc trưng Spike. Calibration cho thấy ramp 10 s/bậc vẫn ổn nên 120 s an toàn. |
| Giữ tải (hold) | **300 s** sau ramp | AIF tr.8, tr.11: ví dụ hold 5 phút ở tải mục tiêu. Ở 50 req/s, 300 s cho ≈ 15 000 mẫu (~2 500/label) → p95/p99 theo label đủ tin cậy. Soak 10–15 phút là run riêng (đề §6 tr.5, P05). |
| Thời lượng / vòng lặp | Thread Group scheduler **duration = 420 s** (120 + 300), loops = vô hạn (-1), delay 0 | Closed model, mỗi VU lặp phiên mua hàng đến hết thời lượng. Thread Group chuẩn không có ramp-down; JMeter dừng thread khi hết duration (vòng đang dở bị cắt — tính khi đọc số). |
| Think-time | **Uniform Random Timer 1000 + [0, 2000) ms** (trung bình 2 s, 1–3 s) đặt ở mức Thread Group → áp trước mỗi request | AIF tr.18, tr.43: người dùng thật có thời gian đọc/thao tác, không bắn liên tục. 1–3 s giữa các bước của một SPA (xem kết quả, bấm sản phẩm, chọn số lượng, xác nhận) là giả định hợp lý; phân phối đều tránh đồng bộ hóa các VU. Đây là giả định của AI (không có dữ liệu người dùng thật) → chờ sinh viên duyệt. |
| Pacing | **Không** dùng pacing riêng | Think-time đã định nhịp; tải mục tiêu xác định bằng VU × 0.48 req/s (đo được). Thêm pacing làm khó so sánh với calibration. |
| Tải mục tiêu | ≈ **48–50 req/s** (≈ 8 phiên mua/giây, ≈ 8 đơn/giây) | Từ calibration bậc 3 (49.8 req/s) và công thức closed model. |
| setUp | Đăng ký pool 600 user (5 thread, loại khỏi số liệu bằng tiền tố `S0`) | P02a §3.1; pool sinh lại 600 ở P02b (§3). |

### 2.1 Tiêu chí pass/fail sơ bộ của Load

SRS (`eshop-sut/README.md`) **không có yêu cầu phi chức năng về hiệu năng** → mọi ngưỡng dưới đây là ngưỡng tham khảo từ slide hoặc đề xuất AI, cần sinh viên duyệt:

| Tiêu chí | Ngưỡng | Nguồn |
|---|---|---|
| Error rate toàn run (loại `S0`) | < **1%** | Slide AIF tr.11 (ví dụ Load: `http_req_failed rate<0.01`) |
| p95 mỗi label | < **800 ms** | Slide AIF tr.9 (kịch bản eShop Load: "keep p95 < 800 ms"); chặt hơn ví dụ p95 < 2 s ở AIF tr.11 và ≤ 4 s ở S11.2 tr.7 |
| Throughput giữ tải | ≥ **45 req/s** (≥ 90% của 50 req/s mục tiêu) trong pha hold | Đề xuất AI: xác nhận tải thật sự được tạo ra (closed model, nếu SUT chậm thì throughput tụt) |
| Ổn định trong hold | p95 mỗi cửa sổ 30 s không vượt 3× p95 của cả pha hold; không có xu hướng tăng đều | Đề xuất AI (AIF tr.15: xem xu hướng theo thời gian, không một con số) |
| Lỗi phía load generator | Tách riêng (`Non HTTP response code`) và báo; không tính là lỗi SUT nếu < 0.1% | Đề xuất AI từ quan sát calibration |
| Tham chiếu regression | p95 mỗi label so với calibration bậc 3 (5–10 ms) bằng `p95_regression.py` | Đề xuất AI (AIF tr.17 baseline) — để thông tin, không làm tiêu chí fail |

## 3. Đỉnh sơ bộ Stress / Spike (để chốt pool; chi tiết ở P03)

| Kịch bản | Đề xuất sơ bộ | Lý do |
|---|---|---|
| Stress | Tăng bậc tới khi gãy, **đỉnh ~400 VU** với think-time **giảm** (vd 200–500 ms) | Với think-time Load (2 s), cần ~1000 VU mới gần bão hòa CPU backend (ngoại suy §1.3) — vượt pool và tăng rủi ro cạn cổng client (đã thấy BindException ở 200 VU). Giảm think-time tăng tốc độ đến (≈ 2.5–3 req/s/VU) → 400 VU tương ứng ~1 000 req/s, vượt năng lực ngoại suy ~2× → đủ để tìm điểm gãy (AIF tr.12: "go past the knee"). Đổi think-time phải được lý giải lại ở P03. |
| Spike | Nền **100 VU** (= Load) → **500 VU** trong ~10 s, giữ ~60 s, về nền 100 VU, quan sát phục hồi | AIF tr.7, tr.13: nhảy tức thời, burst ngắn, đo thời gian phục hồi. Hệ số 5× (thấp hơn ví dụ 20× ở AIF tr.9) do giới hạn pool/laptop. Với think-time Load, 500 VU ≈ 240 req/s — dưới năng lực ngoại suy; có thể giảm think-time ở pha đỉnh nếu muốn đột biến gây áp lực thật (P03 quyết định). |
| **Pool user** | **600** = 1.2 × 500 (đỉnh Spike, lớn nhất) | Pool ≥ số VU đồng thời tối đa (P02a §3.2). Đã sinh lại: `python -I _tools/HW05/gen_load_data.py HW05/data --users 600` → `users.csv` 600 dòng (300 dòng đầu không đổi vì sinh tất định). |

## 4. Giới hạn đo

- **JMeter chung máy với SUT** (Ryzen 5 5500U 6C/12T, 16 GB): hai bên tranh CPU/RAM. Ở calibration CPU máy ≤ 14% trung bình nên chưa ảnh hưởng, nhưng Stress/Spike mức cao sẽ bị ảnh hưởng; latency đo được gồm cả thời gian chờ CPU phía JMeter.
- **Cạn cổng client của Windows** (BindException) đã xuất hiện với 3/19 188 mẫu; sẽ tăng ở Stress. Không đổi cấu hình hệ điều hành (ngoài phạm vi được phép); báo cáo riêng là lỗi load generator.
- **Pin/sạc:** chưa kiểm trạng thái nguồn khi calibration; power plan Acer có thể hạ xung khi chạy pin → sinh viên cắm sạc khi chạy run chính thức.
- **Dữ liệu tích lũy trong một run:** giỏ in-memory không xóa (D2) — 100 VU × ~0.08 vòng/s × 420 s ≈ 3 300 dòng giỏ; my-orders lớn dần theo số đơn của user (D6) — mỗi user được dùng lại sau mỗi 600 vòng của pool → ở Load mỗi user chỉ ~5–6 đơn, ảnh hưởng nhỏ; ở soak/Stress lớn hơn. Private Bytes backend dao động 53–103 MB trong calibration, chưa thấy xu hướng tăng đều trong 5 phút.
- Calibration 45 s/bậc, một lần chạy → chưa đánh giá nhiễu giữa các lần chạy.
- Tiến trình JMeter không có số CPU/bộ nhớ riêng (monitor bám nhầm launcher); chỉ có CPU tổng máy.

## 5. AI review (tự kiểm của AI, không thay human review)

- Mọi con số §2–§3 dẫn về: calibration §1.2 (VU, req/s, p95, CPU), công thức closed model, pool, slide trang cụ thể, hoặc ghi rõ "đề xuất AI".
- Điểm yếu tự nhận: (1) "tải dự kiến 100 VU" không có nguồn nghiệp vụ — chỉ là lựa chọn trong vùng đo ổn định; (2) ngoại suy năng lực ~1000 VU dựa trên giả định CPU tuyến tính và một core; (3) monitor JMeter hỏng nên không chứng minh trực tiếp JMeter không phải nút thắt (chỉ gián tiếp qua CPU máy); (4) think-time 1–3 s là giả định.
- Quyết định chờ sinh viên duyệt (thêm vào 5 quyết định P02a): (6) Load 100 VU / ramp 120 s / hold 300 s; (7) think-time uniform 1–3 s; (8) tiêu chí p95 < 800 ms + error < 1% lấy từ slide; (9) pool 600; (10) Stress giảm think-time.

## Lịch sử chỉnh sửa

| Ngày | Người/AI | Thay đổi | Lý do |
|---|---|---|---|
| 2026-11-30 | AI (chat B, P02b) | Tạo từ bản AI đầu, chưa sửa | — |
| 2026-11-30 | **Theo quyết định của sinh viên** (`review/load-human-review.md` #8, commit 3c5aa05), AI ghi lại | §2.1 tiêu chí Load: **bổ sung ngưỡng tương đối** — p95 mỗi label ≤ max(3 × p95_calibration của label đó, 50 ms), bên cạnh trần cứng p95 < 800 ms (AIF tr.9) và error < 1% (AIF tr.11). p95_calibration = bậc 100 VU của calibration P02b (`evidence/calibration/steps.md`): login 9, search 8, detail 7, cart 5, checkout 10, my-orders 8 ms → ngưỡng tương đối mọi label = **50 ms** (vì 3 × p95 ≤ 30 ms). Không đổi `plans/*.jmx` (tiêu chí phân tích) | Sinh viên: 800 ms quá rộng so với p95 ~9–10 ms ở calibration; ngưỡng tương đối phát hiện được suy giảm thật |
| 2026-11-30 | **Theo quyết định của sinh viên** (H-O1) | Run chính thức dùng Oracle Java 24.0.1; chỉ đổi sang JBR 21 nếu phát sinh lỗi Groovy mới khi chạy thật | `review/load-human-review.md` H-O1 |
