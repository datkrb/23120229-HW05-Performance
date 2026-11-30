# HW05 — Ghi chú slide (trang vật lý)

Chat B (thực hiện) đọc toàn văn ngày 2026-11-30 (Asia/Saigon) bằng trích text PyMuPDF; bản text lưu ở `../_tools/HW05/work/sources/`. "Trang" dưới đây là **số trang vật lý trong PDF** (trùng số ở chân slide của cả hai bộ). Các bước sau trích dẫn theo dạng `S11.2 tr.X` / `AIF tr.X`.

- **S11.2** = `slide/S11.2_Performance Testing.pdf` (31 trang, CSC13003).
- **AIF** = `slide/EN.Performance & Stress Testing AI-First (Redesigned).pdf` (51 trang).

## 1. Khái niệm và mục tiêu

| Nguồn | Ý chính | Dùng cho |
|---|---|---|
| S11.2 tr.4 | Performance testing là kiểm thử phi chức năng, bảo đảm ứng dụng chạy đúng dưới tải dự kiến. | Mở đầu report |
| S11.2 tr.5 | Mục tiêu chính không phải tìm bug mà loại bỏ nút thắt; tập trung speed, scalability, stability. | Phạm vi / mục tiêu |
| S11.2 tr.6 | Vấn đề thường gặp: thời gian tải lâu, response time kém, khả năng mở rộng kém, bottleneck. | Phân tích kết quả |
| S11.2 tr.7 | Ví dụ test case hiệu năng (response time ≤ 4 s với N user, max user trước khi crash, CPU/memory ở peak). | Tiêu chí test |
| AIF tr.2 | "Performance is a requirement" — mục tiêu đo được (vd p95 < 2 s), không phải tính từ. | Tiêu chí pass/fail |

## 2. Chỉ số

| Nguồn | Ý chính | Dùng cho |
|---|---|---|
| S11.2 tr.9 | CPU utilization, memory utilization, response time, average load time, throughput (giao dịch/giây). | Bảng chỉ số |
| S11.2 tr.10 | Average latency/wait time, bandwidth, requests per second, **error rate** (% request lỗi), transactions passed/failed. | Bảng chỉ số |
| AIF tr.4 | Throughput (req/s), **response time theo p50/p95/p99 chứ không phải trung bình**, concurrency, error rate, saturation (CPU, memory, I/O, DB connection, thread pool, GC), availability. | Listener / phân tích `.jtl` |
| AIF tr.15 | "Percentiles, not averages": p95 = 95% request nhanh ít nhất bằng giá trị này; p99 lộ phần đuôi; theo dõi xu hướng theo thời gian, response time vs concurrency, error rate khi tải tăng, so với baseline. | Task 2 (bắt lỗi AI đọc sai chỉ số) |
| AIF tr.16 | Phải tương quan latency với tài nguyên: CPU/thread, memory/GC, database (lock contention, pool limit), network/I/O, queue/cache. | Resource monitor của backend |
| AIF tr.48 | Glossary: p50/median, p95, p99, TTFB, throughput (RPS/TPS), **goodput** = throughput đạt SLO. | Định nghĩa trong report |
| AIF tr.51 | VU, arrival rate (open model), think-time. | Tham số plan |

## 3. Loại test

| Nguồn | Loại | Ý chính |
|---|---|---|
| S11.2 tr.18 | Load | Khả năng chạy dưới tải người dùng dự kiến; tìm nghẽn trước khi phát hành. |
| S11.2 tr.19 | Endurance | Chịu tải dự kiến trong thời gian dài. |
| S11.2 tr.20 | Stress | Tải cực lớn để tìm **breaking point**. |
| S11.2 tr.21 | Volume | Lượng dữ liệu lớn trong DB. |
| S11.2 tr.22 | Spike | Phản ứng khi tải tăng đột ngột. |
| S11.2 tr.23 | Scalability | Hiệu quả khi tăng tải; lập kế hoạch dung lượng. |
| AIF tr.5 | 6 loại lõi | Load (đạt mục tiêu ở tải dự kiến?), Stress (gãy ở đâu, gãy thế nào?), Spike (sống sót đột biến?), Soak/Endurance (xuống cấp/rò rỉ theo giờ?), Breakpoint/Capacity (tối đa?), Scalability. |
| AIF tr.7 | Bảng cấu hình | Load: ramp dần tới peak, hold, xem p95 + error rate. Stress: vượt peak, leo tiếp, không có hold an toàn, xem breaking point. Spike: nhảy tức thời (≈10 s), burst ngắn, xem **recovery time**. Soak: tải vừa, hold dài, xem leak/drift. Breakpoint: tăng arrival-rate tới khi lỗi, xem max stable load. |
| AIF tr.8 | Công thức | Cùng một engine, chỉ đổi số stages (load/stress/spike/soak/breakpoint). Ví dụ k6, chuyển sang Thread Group/Ultimate-like trong JMeter. |
| AIF tr.9 | eShop | Load: shopper duyệt + checkout giờ cao điểm, giữ p95 < 800 ms. Stress: thêm shopper tới khi lỗi checkout tăng. Spike: flash sale 12.12, tải ×20 tức thời. Soak: tải vừa lâu, theo dõi memory & DB pool. Breakpoint: tăng orders/s tới khi p95 bẻ cong. |
| AIF tr.11 | Load | Ramp → hold; tương quan response time với tài nguyên; mục tiêu ví dụ **p95 < 2 s, error < 1%** ở peak. |
| AIF tr.12 | Stress | Vượt "knee" tới khi lỗi tăng; quan sát kiểu gãy (graceful 429/503 vs crash); kiểm tra **phục hồi** khi giảm tải. |
| AIF tr.13 | Spike & Soak | Spike: nhảy thấp→rất cao tức thời; assert không rơi request, phục hồi nhanh. Soak: tải vừa giữ lâu; bắt memory leak, cạn kết nối DB; assert chỉ số phẳng theo thời gian. |
| AIF tr.14 | Breakpoint | Ramp tới bão hòa, ghi **max stable load**; "knee" là nơi latency bẻ cong. → dùng cho ngưỡng endurance (max stable RPS). |

## 4. Quy trình

| Nguồn | Ý chính | Dùng cho |
|---|---|---|
| S11.2 tr.26–30 | 7 bước: (1) xác định môi trường test (phần cứng/phần mềm/mạng), (2) xác định tiêu chí hiệu năng, (3) lập kế hoạch & thiết kế (user variability, test data), (4) cấu hình môi trường (công cụ + giám sát), (5) hiện thực thiết kế, (6) chạy & giám sát, (7) phân tích & chạy lại. | Khung report và thứ tự prompt từng bước |
| AIF tr.17 | Vòng lặp: Model (workload & SLO) → Script (scenario + data) → **Baseline** (lần chạy sạch đầu = tham chiếu) → Run → Analyze → Tune. | Baseline 1 VU ở P00 |
| AIF tr.18 | Mô hình hóa thực tế: hỗn hợp hành trình, **think-time & pacing**, dữ liệu thực tế/skew, ramp profile open vs closed. | Lý giải think-time, CSV |
| AIF tr.30 | Khó khăn: môi trường không giống prod, dữ liệu thực tế, chi phí, **noise & flakiness**, đọc kết quả, giới hạn bên thứ ba. | Mục giới hạn (JMeter và SUT cùng máy) |
| AIF tr.43 | Bẫy làm perf test "nói dối": dùng trung bình, **không warm-up**, mô hình tải phi thực tế (một endpoint, không think-time), bỏ frontend, chạy một lần không baseline. | Checklist review plan AI |

## 5. AI-first, CI và đề xuất tối ưu (Task 2, Task 3)

| Nguồn | Ý chính | Dùng cho |
|---|---|---|
| AIF tr.29 | AI trong perf testing: sinh scenario từ spec (guide), anomaly detection, auto root-cause (sensor). | Vai trò AI |
| AIF tr.44 | AI-first workflow: AI soạn scenario → **người review mô hình & dữ liệu** → chạy với ngưỡng SLO → AI gắn cờ bất thường → **người quyết định sửa** rồi baseline lại. | Quy trình Task 1/Task 2 |
| AIF tr.45 | "AI drafts & explains; you set targets & judge"; assert p95/p99 và tài nguyên. | Critique |
| AIF tr.21, tr.47 | SLI / SLO / error budget; vi phạm SLO trong test → fail build. | Task 3 gate |
| AIF tr.23 | Shift-left: smoke tải nhỏ trên PR, threshold làm gate (p95), full stress theo lịch, theo dõi xu hướng qua các build. | Task 3 |
| AIF tr.24 | Pipeline: PR smoke → nightly full load + soak → pre-release stress & breakpoint → production RUM; performance as code. | Task 3 flow chart |
| AIF tr.34 | Tầng dữ liệu: thiếu index → full scan; lock contention; **connection pool quá nhỏ**; dữ liệu tăng; không cache. | Task 2: phân loại đề xuất index/pool/WAL feasible vs hallucinated |
| AIF tr.40 | Bảng bottleneck → cách sửa (thread pool, connection pool, DB slow, thundering herd, load shedding…). | Task 2 |
| AIF tr.3 | Hai lăng kính: product (code) vs system (deployment: DB schema & index, connection pool). | Task 2 |

## 6. Lưu ý áp dụng cho bài này

- Ví dụ VU trong slide (500, 3000, 6000) là cho hệ thống production; SUT chạy trên laptop cùng với JMeter → số VU phải chọn theo phần cứng thật và baseline (không chép số slide). Đây là điểm cần kiểm khi review plan do AI đề xuất.
- Slide dùng k6; đề cho phép JMeter mặc định. Khái niệm stages/ramp/hold áp sang Thread Group (ramp-up, duration, delay) hoặc Stepping/Ultimate Thread Group (plugin — chưa được phép cài).
- Soak trong slide là giờ/ngày (AIF tr.7–8); đề yêu cầu **10–15 phút** (đề §6 tr.5) — theo đề.
- Trang S11.2 tr.8, tr.14, tr.17, tr.25 chủ yếu là hình (text trích được rỗng/tiêu đề); chưa mô tả nội dung hình.
