# Human review — Task 2 (AI analysis + misinterpretation hunt)

> **Ghi chú P11:** cột đề xuất/kết luận của AI trong bảng là **đề xuất AI**. Sinh viên chỉ cần ghi *Chấp nhận* hoặc *Sửa: …* vào cột của sinh viên; AI không điền cột quyết định.
>
> **P12:** các cột sinh viên được điền theo xác nhận chung của sinh viên (SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»); K7 theo lựa chọn riêng của sinh viên.

**Sinh viên điền.** AI (chat B) chỉ tạo khung, không điền các cột của sinh viên.

Nguồn cần đọc:
- `analysis/ai-raw/T2-1-output.md`, `T2-2-output.md`: output gốc của AI.
- `analysis/T2-misinterpretations.md`: đối chiếu từng claim (AI review).
- `analysis/T2-optimizations.md`: phân loại đề xuất tối ưu (AI review).
- Tái lập giá trị đúng: `python -I -X utf8 _tools/HW05/p06_verify.py _tools/HW05/work/p06-ai-input _tools/HW05/work/p06-ref/verify.json HW05/results`.

Cột "Đồng ý SV": ghi **Có / Không / Một phần**. Cột "Sửa": ghi nội dung cần sửa nếu không đồng ý.

## A. Claim AI sai hoặc lệch (M1–M6)

| # | Tóm tắt | Kết luận của AI review | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|---|
| M1 | "Hàng đợi tăng không giới hạn" ở S5. Thực tế đây là mô hình đóng: số request đang xử lý tối đa 103,7 (trung bình 10 s), bị chặn bởi ~300 VU | Sai (hiểu sai mô hình tải) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| M2 | p95 theo endpoint ở S6 lấy cửa sổ 300–360 s, trong khi bảng bậc dùng 310–360 s (06 910 so với 906, 05 835 so với 830, 04 305 so với 303) | Lệch (sai pha / không nhất quán) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| M3 | "06 tăng từ ~0,7 KB": đây là cửa sổ ramp 0–60 s. §5 lại dùng khối 2 phút (1.322 B tính lại, AI ghi 1.357); lệnh inline không lưu | Lệch nhỏ / không tái lập được | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| M4 | "04 p95 từ 5 lên 93 ms": cửa sổ đầu thực tế là 7 ms, 5 ms là cửa sổ thấp nhất | Lệch nhỏ (chọn mốc) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| M5 | "Throughput spike ~930 req/s": pha 120–180 s là 881,4; bỏ ramp (125–180 s) là 918,2 | Lệch nhỏ (làm tròn) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| M6 | "cpu_pct ≈ 100% = luồng JS bão hòa → năng lực ~550 req/s", trong khi throughput vẫn tăng ở cpu 114–120% | Đúng một phần (diễn giải vượt dữ liệu) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## B. Claim không kiểm chứng được (U1–U3)

| # | Tóm tắt | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|
| U1 | Bộ nhớ tăng do `userCarts` không xóa (không có heap snapshot) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| U2 | Chi phí "do dữ liệu quyết định": đúng với CPU ms/req, nhưng độ trễ còn phụ thuộc tải | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| U3 | Ngoại suy: Soak100 chạm CPU 100% sau ~25 phút | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## C. Ngưỡng (SLO) AI đề xuất

| SLO | Nhận xét AI review | Chấp nhận dùng? (Có / Không / Sửa thành…) | Ghi chú SV |
|---|---|---|---|
| 1. ≤ 50 req/s: p95 ≤ 15, p99 ≤ 50 ms, lỗi ≤ 0,1% | Khớp dữ liệu; chặt hơn tiêu chí Load đã duyệt (50 ms, 1%) | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| 2. ≤ 270 req/s trong 15 phút: p95 ≤ 50, p99 ≤ 150 ms | Khớp dữ liệu và ngưỡng 50 ms/nhãn | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| 3. Soak: p95 1/3 cuối ≤ **2×** 1/3 đầu | **Không khớp K4** (1,5× trên trung vị hai nửa). Theo K4, Soak100 = 1,65×, tức không đạt. Theo ngưỡng 2× của AI, Soak100 = 1,93×, tức "đạt sát" | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| 4. Burst: p95 ≤ 750 ms, hồi phục ≤ 15 s | Khớp dữ liệu; chặt hơn recovery ≤ 60 s đã duyệt; biên latency mỏng | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| 5. Giới hạn ~400 req/s duy trì, cảnh báo CPU > 70%, năng lực ~550, gãy ~575–700 | Điểm gãy/max stable khớp tiêu chí Stress; cách hiểu CPU xem M6 | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## D. Phân loại đề xuất tối ưu

| # | Đề xuất | Phân loại của AI review | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|---|
| O1 | Index `orders(user_id)` + phân trang `my-orders` | Feasible, nhắm đúng vấn đề; mức tác động chưa kiểm chứng | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O2 | SQLite WAL + `synchronous=NORMAL` + `busy_timeout` | Feasible, không giải quyết vấn đề đo được | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O3a | Login: chỉ UPDATE khi cần | Feasible (giảm 1 lần ghi/vòng) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O3b | …để `01` p50 ≈ 2 ms, đuôi −10–30% | **Hallucinated** (UPDATE không được chờ, dòng 47–52; `01` p50 đã là 2 ms) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O3c | Index/UNIQUE `users(email)` | Feasible, không giải quyết vấn đề đo được | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O3d | Không trả `password` trong response login | Feasible (bảo mật) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O4 | Xóa giỏ sau checkout | Feasible; tác động bộ nhớ chưa kiểm chứng | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O5a | Tham số hóa search (SQL injection) | Feasible (bảo mật) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O5b | Cache `products` | Feasible nếu sửa cách cache (dòng 162 sửa object `row`); tác động chưa kiểm chứng | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O6 | Cluster nhiều worker | Feasible, thay đổi lớn; tác động chưa kiểm chứng | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O7a | `NODE_ENV=production` "vài %" | **Hallucinated** (API JSON không có view) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O7b | Tắt Vite, JMeter máy khác | Feasible, không giải quyết vấn đề đo được (máy không bão hòa) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O7c | `SECRET_KEY` ra biến môi trường | Feasible (bảo mật) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| O7d | Ghi số đơn làm biến đo; soak dài hơn | Feasible (phép đo) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## E. Sinh viên tự phát hiện thêm

| # | Vị trí trong output AI | AI nói | Giá trị đúng (lệnh / dòng `.jtl`) | Loại lỗi | Giải thích |
|---|---|---|---|---|---|
| SV1 | Không có — sinh viên không tự phát hiện thêm lỗi (2026-12-02) | — | — | — | — |

## F. Kết luận của sinh viên

- Đánh giá chung về độ tin cậy của AI khi phân tích `.jtl`: chấp nhận đánh giá của AI review (26/35 nhóm đúng, 6 sai/lệch, 3 không kiểm chứng) — SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»
- Chọn tiêu chí soak (K4 1,5× hay ngưỡng 2× của AI, hay ngưỡng tuyệt đối): **ngưỡng tuyệt đối 50 ms** (như K7)
- Đề xuất tối ưu sẽ đưa vào báo cáo: theo phân loại AI review (O1 index + phân trang `my-orders` là đề xuất chính)
