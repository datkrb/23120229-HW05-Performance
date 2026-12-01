<!-- Bản làm việc Soak. Ban đầu = bản AI ai-draft/soak/P05-1-model.md (2026-12-01). Chỉnh sửa ghi ở 'Lịch sử chỉnh sửa'. -->

# P05-1 — Mô hình soak/endurance (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B, claude-opus-5-5) tạo 2026-12-01 ~08:35–08:45 (+07:00) theo prompt P05. **Đề xuất AI chờ sinh viên duyệt** (`review/soak-human-review.md`). Bản làm việc: `HW05/design/soak.md`.
>
> Căn cứ: số liệu thật run Stress (`results/23120229_Stress_20261130/summary.md`), Load, Spike; slide (`docs/slide-notes.md`: AIF tr.5, tr.7, tr.13 soak; tr.14 max stable load); đề §6 T1 tr.5.

## 1. Mục tiêu

Đề §6 T1 tr.5: chạy soak ngắn (~10–15 phút) ở **tải bền vững** để tìm ngưỡng phần cứng bằng số cụ thể: **max stable RPS** và **memory ceiling**. Slide: soak = tải vừa giữ lâu, bắt rò rỉ bộ nhớ/drift, "assert: metrics flat over time, no creep" (AIF tr.13); max stable load (AIF tr.14).

## 2. Chọn mức tải từ số Stress thật

| Bậc Stress | VU | req/s | p95 tổng | CPU backend tb (% một core) | Nhận xét |
|---|---|---|---|---|---|
| 3 | 150 | 417.6 | 24 ms | 78.2 | còn dư CPU |
| 4 | 200 | 546.1 | 33 ms | 97.6 | chạm trần một core; mức ổn định cao nhất trước knee hành vi |
| 5 | 300 | 681.9 | 344 ms | 119.6 | knee hành vi (req/s +24.9% khi VU +50%, p95 ×10) |
| 6 | 400 | 585.2 | 806 ms | 116.2 | throughput giảm, gãy theo S5 |

**Đề xuất: 150 VU, think 200 + [0, 300) ms (như Stress)** → ước lượng ~418 req/s ≈ **76% của 546 req/s** (bậc ổn định cao nhất) và CPU backend ~78% một core. Lý do: soak đo **độ bền ở tải bền vững**, không đo trần — chọn mức dưới vùng bão hòa (bậc 4 đã ~98% CPU, không còn dư cho biến động/GC trong 15 phút). Giữ think như Stress để mức req/s so được trực tiếp với số bậc đã đo.

Rủi ro dự đoán (cần đo, không giả định là lỗi): với ~418 req/s ≈ 70 phiên/s, 15 phút tạo ~63 000 đơn trên pool 600 user → ~105 đơn/user → response `06 my-orders` lớn dần (D6; ở Stress đã thấy 0.6 → 7.8 KB) và giỏ in-memory tăng ~63 000 dòng (D2) → **có thể xuất hiện xu hướng tăng p95 và bộ nhớ** ngay cả khi CPU còn dư. Đó chính là điều soak cần phát hiện.

## 3. Thời lượng và hình tải

- Ramp **60 s** (0 → 150 VU), giữ **840 s** → tổng **900 s (15 phút)** + setUp đăng ký 600 user (~2 s). Một Thread Group chuẩn (`${VU}`, `${RAMPUP}`, `${DURATION}`), cùng workflow/CSV/assertion của Load/Stress/Spike; `startnextloop` khi lỗi.
- Listener: **không thêm** (đề chỉ yêu cầu 3 loại cho Load/Stress/Spike; soak dùng `.jtl` + HTML dashboard lọc `S0`/`N`). Neg-login không có trong plan soak.

## 4. Định nghĩa đo được

Phân tích pha ổn định **[120, 900) s** (bỏ 60 s ramp + 60 s làm nóng), cửa sổ **60 s** (13 cửa sổ), loại `S0`, tách lỗi SUT / `Non HTTP response code`. Script: `soak_trend.py` (bổ sung vào skill).

| Đại lượng | Định nghĩa | Nguồn ngưỡng |
|---|---|---|
| Error | error SUT < 1% ở **mọi** cửa sổ 60 s | AIF tr.11 |
| Xu hướng p95 | (a) trung vị p95 cửa sổ nửa sau ≤ 1.5 × trung vị nửa đầu; (b) báo kèm độ dốc hồi quy tuyến tính p95 theo thời gian (ms/phút) và R² | đề xuất AI (AIF tr.13 "no creep") |
| Ổn định throughput | req/s trung bình nửa sau ≥ 95% nửa đầu | đề xuất AI |
| **Max stable RPS** | Nếu cả 3 điều kiện trên đạt: = req/s trung bình pha ổn định (báo kèm p95, CPU). Nếu không đạt: báo **thời gian ổn định** (cửa sổ cuối cùng mà p95 ≤ 1.5 × trung vị 3 cửa sổ đầu và error < 1%) và req/s trong khoảng đó — kèm ghi rõ mức tải chưa bền vững | đề xuất AI |
| **Memory ceiling** | Private Bytes và Working Set **tối đa** của process backend (node) trong run, giá trị đầu/cuối pha ổn định, **độ dốc hồi quy MB/phút** trên pha ổn định; ghi rõ nguồn tăng dự kiến D2/D6 | đề xuất AI (AIF tr.13, tr.16) |
| CPU | CPU backend (% một core) và CPU máy: trung bình/tối đa; JVM JMeter để loại trừ load generator là nút thắt | — |

**Giới hạn diễn giải:** một run soak chỉ cho **"ổn định (hoặc không) ở mức 150 VU / ~418 req/s trong 15 phút"**; không suy ra ngưỡng tuyệt đối. Ngưỡng sát hơn cần thêm mức khác (vd 200 VU ~546 req/s nếu 150 VU ổn định; 100 VU ~280 req/s nếu không) — **đề xuất cho sinh viên, không tự chạy thêm** trong P05. 15 phút ngắn hơn soak thực tế (giờ/ngày, AIF tr.7).

## 5. Quy trình chạy (như P04)

Kiểm nguồn AC → `reset_sut.ps1` (log) → monitor backend (cổng 3000), JVM JMeter (`ApacheJMeter.jar`), máy (typeperf) + watcher S6 → `jmeter -n` → dashboard `-g` lọc `^0[1-6] .*` → reset sau (log). Dry-run ≤ 1 phút thu nhỏ trước.

## 6. Quyết định chờ sinh viên

(K1) 150 VU, think 200–500 ms (~418 req/s); (K2) 15 phút (ramp 60 s + 840 s); (K3) không listener trong plan soak; (K4) định nghĩa ổn định (1.5× nửa sau/nửa đầu, ≥ 95% req/s, error < 1%/cửa sổ) và cách báo max stable RPS / memory ceiling; (K5) có chạy thêm mức khác sau khi xem kết quả hay không.

## Plan đã lắp

`plans/23120229_Soak_20261201.jmx` (= bản AI đầu `ai-draft/soak/23120229_Soak_20261201.ai-draft.jmx`, sha256 `24e41010…99b5`, commit c4a47f3): UDV `VU=150`, `RAMPUP=60`, `DURATION=900`, `THINK_MS=200`, `THINK_JITTER_MS=300` (+ `HOST`, `PORT`, `DATA`, `SETUP_THREADS`); setUp đăng ký 600 user; một Thread Group workflow 6 bước; không listener. Dry-run (4 VU × 40 s, sau reset): 1 035 mẫu, 0 lỗi (`_tools/HW05/work/p05-dryrun/`).

## Lịch sử chỉnh sửa

| Ngày | Người/AI | Thay đổi | Lý do |
|---|---|---|---|
| 2026-12-01 | AI (chat B, P05) | Tạo từ bản AI đầu, chưa sửa | — |
