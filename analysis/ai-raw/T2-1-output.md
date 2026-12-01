# Báo cáo phân tích kiểm thử hiệu năng: backend EShop (5 run JMeter)

Phạm vi: chỉ dùng dữ liệu trong `D:/KI7/testing/_tools/HW05/work/p06-ai-input/`. Thư mục input không bị sửa. Script và tệp trung gian nằm ở `D:/KI7/testing/_tools/HW05/work/p06-ai-work/`.

## 0. Tóm tắt kết luận

- **Không có lỗi nào:** cả 5 run có tổng 822.777 mẫu nghiệp vụ (`01`–`06`), lỗi 0%. Các mẫu `S0` và `N1`–`N4` cũng không lỗi. Dù vậy, hệ thống vẫn xấu đi rõ ràng, nhưng thể hiện qua **độ trễ**, không qua lỗi. Response timeout 10 s chưa lần nào bị chạm.
- **Nút cổ chai là CPU của tiến trình Node, tức một luồng JS.** Từ khoảng 550 req/s, `cpu_pct` chạm khoảng 100% của một logical CPU. Bước 300 VU đạt đỉnh khoảng 690–780 req/s. Ở 400 VU throughput **giảm ngược** còn 575 req/s, p95 khoảng 830 ms. Đó là điểm gãy.
- **Lỗi chính về độ bền:** chi phí mỗi request tăng theo dữ liệu tích lũy. Mỗi lần checkout thêm một đơn, và `GET /api/orders/my-orders` trả **toàn bộ** đơn của user (pool user được dùng lại). Kích thước phản hồi của `06` tăng từ khoảng 0,7 KB lên khoảng 17,8 KB trong 15 phút. CPU cho mỗi request tăng từ 1,5 lên 2,8 ms.
  - Soak 150 VU (~390 req/s) **không ổn định**: p95 tăng từ 20 lên 266 ms, throughput giảm 15%.
  - Soak 100 VU (~273 req/s) có throughput ổn định, nhưng p95 vẫn tăng gấp đôi (13 → 26–32 ms).
- **Spike** (100 → 500 VU, ~880–960 req/s trong 60 s): không lỗi, p95 368 ms. Hệ thống **hồi phục về mức nền trong ≤ 10 s** sau khi spike kết thúc.
- **SLO đề xuất (tóm tắt):**
  - ≤ 270 req/s duy trì 15 phút: p95 ≤ 50 ms, p99 ≤ 150 ms, lỗi ≤ 0,1%.
  - Tải bình thường ~50 req/s: p95 ≤ 15 ms, p99 ≤ 50 ms.
  - Burst ≤ 60 s, ~900 req/s: p95 ≤ 750 ms, lỗi ≤ 0,1%, hồi phục ≤ 15 s.
  - Không vận hành liên tục trên ~400 req/s.

---

## 1. Cách tính (để tái lập)

**Công cụ:** Python 3.11.9, pandas 2.2.3, numpy 2.2.4.

```
cd D:/KI7/testing/_tools/HW05/work/p06-ai-work
python analyze.py        > out_console.txt   # thống kê theo run/pha/endpoint, xu hướng, độ ổn định soak
python analyze_orders.py > out_orders.txt    # liên hệ độ trễ/CPU với số đơn tích lũy, kích thước phản hồi 06
```

**Đầu ra** (trong `p06-ai-work/out/`):

| Tệp | Nội dung |
|---|---|
| `stats_all.csv` | Mọi bảng thống kê |
| `trend_<run>.csv` | Xu hướng theo cửa sổ thời gian |
| `orders_<run>.csv` | Liên hệ với số đơn tích lũy |
| `summary.txt` | Bản text của `analyze.py` |

**Quy ước:**

1. **Đọc dữ liệu.**
   - `.jtl` đọc bằng `pandas.read_csv` (CSV có header). `success` được coi là đúng khi chuỗi bằng `"true"`.
   - `end = timeStamp + elapsed`.
2. **Lọc nhãn.**
   - Mẫu nghiệp vụ là các nhãn khớp regex `^0[1-6] `, cùng bộ lọc với dashboard.
   - `S0` (setUp đăng ký) và `N1`–`N4` (dò khóa tài khoản, chỉ có trong Stress, ~0,2 req/s mỗi nhãn) được báo riêng, **không** tính vào TOTAL.
3. **Mốc thời gian t0.** t0 của mỗi run là thời điểm mẫu `S0` cuối cùng kết thúc, lúc setUp xong và thread group chính bắt đầu. Thời điểm của một mẫu là `timeStamp − t0`, tức tính theo **lúc gửi**.
4. **Pha của từng run.** Lấy từ tham số mặc định trong `.jmx` cộng với `-J` trong `context.md`.

   | Run | Các pha (giây tính từ t0) |
   |---|---|
   | Load | ramp 0–120, hold 120–420 (100 VU, think 1–3 s) |
   | Stress | 6 bước × 60 s: 50/100/150/200/300/400 VU (mỗi bước ramp 10 s), sau đó 360–420 phục hồi ở 50 VU; think 0,2–0,5 s |
   | Spike | base 100 VU (ramp 0–30, nền 30–120, think 1–3 s); thêm 400 VU ở 120–180 (ramp 5 s, think 0,2–0,5 s); phục hồi 180–300 |
   | Soak | ramp 0–60, soak 60–900 (think 0,2–0,5 s) |

   Với Stress, ngoài số liệu cả bước còn có bản **bỏ 10 s ramp đầu mỗi bước**.
5. **Percentile.** Dùng nearest-rank, `numpy.percentile(..., method="inverted_cdf")`: giá trị nhỏ nhất x sao cho ≥ p% số mẫu ≤ x, không nội suy. Số có thể lệch ±1 ms so với dashboard JMeter.
6. **Throughput.**
   - Toàn run: n / (max(end) − min(timeStamp)), giống định nghĩa JMeter.
   - Theo pha hoặc cửa sổ: số mẫu có thời điểm gửi trong cửa sổ, chia độ dài cửa sổ.
7. **Cửa sổ xu hướng.** Load và Stress 10 s, Spike 5 s, Soak 60 s.
   - Độ ổn định soak đánh giá trên các cửa sổ 60 s của pha soak.
   - Có hồi quy tuyến tính (`np.polyfit` bậc 1), slope tính theo phút.
   - Có so sánh 1/3 đầu, giữa và cuối của pha soak trên mẫu thô.
8. **Monitor.** `timestamp` ISO được đổi sang epoch ms, căn theo cùng t0. `cpu_pct` là % của **một** logical CPU. Lấy trung bình và max trong từng pha hoặc cửa sổ.
9. **Chỉ số suy ra** (trong `analyze_orders.py`):
   - Số đơn tích lũy tại t = số mẫu `05` thành công có end ≤ t. DB được reset về 0 đơn trước mỗi run.
   - Số item giỏ hàng = số mẫu `04` thành công.
   - CPU ms/request = 10 × `cpu_pct` trung bình / throughput.
   - `bytes06` = trung bình cột `bytes` của `06` trong cửa sổ.
   - Riêng phép đếm bytes `06` theo khối 2 phút ở phần 5 được chạy bằng lệnh Python inline. Các con số tương đương nằm ở cột `bytes06` trong `orders_<run>.csv`.

---

## 2. Phân tích từng run

### 2.1 Load (100 VU, think 1–3 s)

| Pha | n | req/s | Lỗi | avg | p50 | p90 | p95 | p99 | max (ms) | CPU avg/max (%1 core) | Private MB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ramp 0–120 s | 2.968 | 24,7 | 0% | 3 | 2 | 5 | 6 | 7 | 25 | 7 / 118* | 67 → 99 |
| **Hold 120–420 s** | 14.953 | **49,8** | 0% | 2 | 2 | 5 | 5 | 7 | 114 | 10 / 25 | 99 → 102 |
| Toàn run | 17.925 | 42,9 | 0% | 2 | 2 | 5 | 5 | 7 | 114 | 9 / 118* | 54 → 102 |

\*Đỉnh 118% chỉ là một mẫu lúc khởi động. Chỉ 2 mẫu ≥ 90%.

Theo endpoint, pha hold (ms):

| Endpoint | req/s | avg | p50 | p90 | p95 | p99 | max |
|---|---|---|---|---|---|---|---|
| 01 login | 8,31 | 2 | 2 | 3 | 4 | 6 | 42 |
| 02 search | 8,32 | 2 | 2 | 3 | 3 | 5 | 21 |
| 03 product/:id | 8,29 | 2 | 2 | 2 | 3 | 5 | 50 |
| 04 cart | 8,31 | 1 | 1 | 2 | 2 | 3 | 4 |
| 05 checkout | 8,31 | 5 | 5 | 6 | 6 | 9 | 114 |
| 06 my-orders | 8,30 | 2 | 2 | 3 | 3 | 5 | 110 |

**Xu hướng (cửa sổ 10 s):**
- Throughput tăng tuyến tính theo VU trong ramp, sau đó phẳng ở 48,6–51,7 req/s (CV 1,4%).
- p95 ở mọi cửa sổ là 5–6 ms. p99 đa số 6–8 ms, có vài cửa sổ lên 22–40 ms do max lẻ tẻ 30–114 ms. Ba phần ba của pha hold gần như trùng nhau.

**Đối chiếu Little's law:** 100 VU / (2,0 s think + ~0,002 s) ≈ 50 req/s, khớp với số đo. Hệ thống rất dư tải ở mức này.

### 2.2 Stress (bậc thang 50 → 400 VU, think 0,2–0,5 s)

Theo bước, **bỏ 10 s ramp đầu mỗi bước**:

| Bước | VU | req/s | avg | p50 | p90 | p95 | p99 | max (ms) | CPU avg/max | Lỗi |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | 50 | 140,7 | 3 | 2 | 5 | 6 | 17 | 140 | 30 / 43 | 0 |
| S2 | 100 | 278,9 | 7 | 3 | 8 | 12 | 122 | 329 | 59 / 81 | 0 |
| S3 | 150 | 417,2 | 9 | 3 | 10 | 24 | 169 | 343 | 77 / 99 | 0 |
| S4 | 200 | 546,3 | 16 | 5 | 18 | 39 | 297 | 684 | **99** / 128 | 0 |
| S5 | 300 | **694,4** | 84 | 37 | 245 | 316 | 519 | 787 | 120 / 144 | 0 |
| S6 | 400 | **575,0 ↓** | 348 | 279 | 733 | **830** | 1003 | 1313 | 116 / 136 | 0 |
| Phục hồi | 50 | 140,5 | 5 | 3 | 8 | 10 | 61 | 160 | 38 / 54 | 0 |

Toàn run: 163.427 mẫu, 389,3 req/s, p50 9, p90 370, p95 546, p99 825, max 1313 ms, lỗi 0%.

Theo endpoint, toàn run (p95/p99, ms): 01 login 607/861, 02 404/… cụ thể như sau: 02 search 491/792, 03 product 463/713, 04 cart 208/315, 05 checkout 608/834, **06 my-orders 694/908**. Ở S6: 06 có p95 906 ms, 05 có 830 ms, 04 có 303 ms.

**Xu hướng (cửa sổ 10 s):**
- S1–S3 phẳng: p95 6–17 ms. Riêng cuối S3 lên 34–56 ms, khi CPU tiến tới 85%.
- S4: throughput khoảng 530–556 req/s, p95 dao động 20–93 ms, CPU 94–108%.
- S5: throughput đạt **đỉnh 783 req/s** ở cửa sổ 250–260 s, rồi **giảm dần** 765 → 720 → 633 → 570 dù VU giữ nguyên 300. p50 tăng 8 → 148 ms. Hàng đợi tăng không giới hạn trong bước.
- S6: 492–637 req/s, p95 611–1013 ms, p99 tối đa 1232 ms.

**Phục hồi:**
- Cửa sổ 360–370 s là lúc xả các request còn đang chạy (p95 608 ms).
- Từ 370 s trở đi, p95 9–10 ms và throughput 138–142 req/s, tức đã về đúng mức S1 (140,7 req/s).
- p95 cao hơn S1 một chút (10 so với 6 ms), CPU ms/req 2,6–2,9 so với 2,0–2,3. Lý do là bảng `orders` lúc đó đã có khoảng 26 nghìn đơn, không phải "dư chấn" của quá tải (xem phần 5).

**Tài nguyên:**
- Private bytes tăng từ 54 lên 149 MB khi tải cao, về 70 MB sau khi ngừng.
- Handles tăng tới 631, xấp xỉ 228 cộng số kết nối keep-alive, rồi về 228.
- Threads giữ 12–16.

### 2.3 Spike (nền 100 VU, thêm 400 VU trong 60 s)

| Pha | req/s | avg | p50 | p90 | p95 | p99 | max (ms) | CPU avg/max | Private MB |
|---|---|---|---|---|---|---|---|---|---|
| Nền 30–120 s (100 VU) | 49,7 | 3 | 3 | 6 | 7 | 9 | 128 | 10 / 48 | 57 → 100 |
| **Spike 120–180 s (500 VU)** | **881,4** | 99 | 66 | 176 | **368** | 647 | 878 | 114 / 144 | 99 → 143 |
| Phục hồi 180–300 s (100 VU) | 51,7 | 19 | 3 | 7 | 13 | 409 | 473 | 16 / 95 | 143 → 109 |

Toàn run: 64.270 mẫu, 215,1 req/s, lỗi 0%. Trong spike, theo endpoint (p95/p99, ms): 01 429/671, 02 371/643, 03 346/655, 04 143/326, 05 423/689, 06 446/672.

**Diễn biến (cửa sổ 5 s):**
- 120–125 s: 476 req/s, p95 150 ms (đang ramp).
- 125–180 s: 786–967 req/s, p95 dao động 147–690 ms. Cửa sổ xấu nhất là 135–140 s với p95 690, p99 826, max 878 ms.
- CPU 107–130% suốt thời gian spike.

**Hồi phục:**
- 180–185 s: xả request của các thread spike (p95 433 ms).
- 185–190 s: p95 76 ms.
- **Từ 190 s, p95 6–8 ms**, bằng mức nền (6–7 ms), throughput khoảng 50 req/s.
- Vậy hồi phục **≤ 10 s**, không lỗi, không có hiện tượng kẹt.
- Bộ nhớ: private giảm về khoảng 74–81 MB sau GC lúc 190–200 s, rồi tăng lại khoảng 109 MB.

Throughput spike (~930 req/s) **cao hơn đỉnh Stress S5** (~690–780 req/s). Lúc spike, DB còn nhỏ (0,8–9,5 nghìn đơn, CPU 1,25–1,35 ms/req). Lúc Stress S5, DB đã có 13–20 nghìn đơn (1,6–2,0 ms/req). Năng lực phụ thuộc lượng dữ liệu.

### 2.4 Soak 150 VU (15 phút, think 0,2–0,5 s)

Pha soak 60–900 s: 326.824 mẫu, **389,1 req/s**, avg 29, p50 12, p90 66, p95 129, p99 255, max 567 ms, lỗi 0%. CPU 85 / 129%. Private 105 → 119 MB.

Chia ba phần pha soak:

| Đoạn | req/s | avg | p50 | p90 | p95 | p99 | max (ms) |
|---|---|---|---|---|---|---|---|
| 1/3 đầu (60–340 s) | 406,9 | 13 | 7 | 17 | **27** | 167 | 318 |
| 1/3 giữa (340–620 s) | 391,2 | 26 | 14 | 45 | 94 | 239 | 478 |
| 1/3 cuối (620–900 s) | 369,2 | 49 | 26 | 125 | **192** | 315 | 567 |

**Xu hướng (cửa sổ 60 s, hồi quy theo phút):**

| Chỉ số | Cửa sổ đầu → cuối | Slope |
|---|---|---|
| Throughput | 406 → 345 req/s | −4,1 req/s/phút |
| p95 | 20 → 266 ms | +16 ms/phút |
| p99 | 140 → 397 ms | +15 ms/phút |
| p95 của 06 | 22 → 305 ms | — |
| CPU | 61 → 97% | +3,1%/phút |
| Private | 105 → 118 MB | +0,9 MB/phút |
| Handles | phẳng 378 (= 228 + 150 kết nối) | — |

Theo endpoint, pha soak (p95/p99, ms): 01 150/272, 02 136/257, 03 126/254, 04 43/126, 05 147/266, **06 161/278**.

**Kết luận: không ổn định.** Độ trễ tăng gần tuyến tính suốt run và không có dấu hiệu bão hòa ổn định. Cuối run CPU khoảng 100%, tức đã chạm trần ở khoảng 345 req/s.

### 2.5 Soak 100 VU (15 phút, think 0,2–0,5 s)

Pha soak: 229.671 mẫu, **273,4 req/s**, avg 9, p50 6, p90 16, p95 22, p99 83, max 272 ms, lỗi 0%. CPU 58 / 120%. Private 103 → 112 MB.

| Đoạn | req/s | avg | p50 | p90 | p95 | p99 | max (ms) |
|---|---|---|---|---|---|---|---|
| 1/3 đầu | 274,0 | 8 | 6 | 11 | 14 | 65 | 202 |
| 1/3 giữa | 273,6 | 9 | 6 | 16 | 22 | 90 | 272 |
| 1/3 cuối | 272,7 | 11 | 8 | 20 | 27 | 92 | 251 |

**Xu hướng (cửa sổ 60 s):**

| Chỉ số | Cửa sổ đầu → cuối | Ghi chú |
|---|---|---|
| Throughput | 270–277 req/s | CV 0,7%, slope ≈ 0 |
| p95 | 13 → 26 ms | max cửa sổ 32 ms; +1,4 ms/phút |
| p99 | 49 → 97 ms | max cửa sổ 110 ms |
| CPU | 44 → 75% | +2,4%/phút |
| Private | 104 → 111 MB | +0,5 MB/phút |
| Handles | phẳng 328 | |

Theo endpoint, pha soak (p95/p99, ms): 01 23/89, 02 21/84, 03 22/88, 04 7/32, 05 24/100, 06 26/90.

**Kết luận: ổn định về throughput và lỗi, các số tuyệt đối tốt, nhưng vẫn trôi.** p95 tăng khoảng 1,9 lần và CPU tăng 70% trong 14 phút, cùng cơ chế với Soak 150.

Ước lượng ngoại suy, độ tin cậy thấp: CPU ms/req tăng khoảng 0,03 ms cho mỗi 1.000 đơn. Ở 273 req/s, CPU sẽ chạm khoảng 100% khi bảng `orders` vào khoảng 65–70 nghìn đơn, tức sau khoảng 25 phút chạy. Cần một soak dài hơn để xác nhận.

---

## 3. So sánh các run

| Run (pha ổn định) | VU | Think | req/s | p50 | p90 | p95 | p99 | max | Lỗi | CPU avg/max | Đơn cuối run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Load hold | 100 | 1–3 s | 49,8 | 2 | 5 | 5 | 7 | 114 | 0% | 10 / 25 | 2.963 |
| Spike nền | 100 | 1–3 s | 49,7 | 3 | 6 | 7 | 9 | 128 | 0% | 10 / 48 | — |
| Stress S1 | 50 | 0,2–0,5 s | 140,7 | 2 | 5 | 6 | 17 | 140 | 0% | 30 / 43 | — |
| **Soak 100** | 100 | 0,2–0,5 s | **273,4** | 6 | 16 | **22** | 83 | 272 | 0% | 58 / 120 | 39.641 |
| Stress S2 | 100 | 0,2–0,5 s | 278,9 | 3 | 8 | 12 | 122 | 329 | 0% | 59 / 81 | — |
| **Soak 150** | 150 | 0,2–0,5 s | **389,1** | 12 | 66 | **129** | 255 | 567 | 0% | 85 / 129 | 56.503 |
| Stress S3 | 150 | 0,2–0,5 s | 417,2 | 3 | 10 | 24 | 169 | 343 | 0% | 77 / 99 | — |
| Stress S4 | 200 | 0,2–0,5 s | 546,3 | 5 | 18 | 39 | 297 | 684 | 0% | 99 / 128 | — |
| Stress S5 | 300 | 0,2–0,5 s | 694,4 | 37 | 245 | 316 | 519 | 787 | 0% | 120 / 144 | — |
| Stress S6 | 400 | 0,2–0,5 s | 575,0 | 279 | 733 | 830 | 1003 | 1313 | 0% | 116 / 136 | 27.186 (cả run) |
| Spike đỉnh | 500 | hỗn hợp | 881,4 | 66 | 176 | 368 | 647 | 878 | 0% | 114 / 144 | 10.607 (cả run) |

**Nhận xét:**

1. **Không so sánh theo số VU.** Cùng 100 VU, Load cho 50 req/s còn Soak100 cho 273 req/s, vì think time khác nhau 5,7 lần. Mọi so sánh và SLO nên tính theo **req/s**. Kiểm tra Little's law: 100 / (0,35 + 0,009) ≈ 278, khớp với 273 req/s đo được.
2. **Cùng mức tải, nhưng thời lượng và dữ liệu khác nhau thì kết quả khác hẳn.**
   - Stress S3 (150 VU, 60 s, DB 4–8 nghìn đơn) có p95 24 ms. Soak150 (150 VU, 15 phút, tới 56 nghìn đơn) có p95 trung bình 129 ms và cuối run 266 ms.
   - Stress S2 so với Soak100 (cùng ~275 req/s): p95 12 so với 22 ms.
3. **Endpoint chậm nhất** dưới tải luôn là `06 my-orders`, `05 checkout` và `01 login`, ba endpoint có ghi hoặc đọc DB nhiều.
   - `04 POST /api/cart` nhanh nhất, chỉ thao tác mảng trong RAM. Nhưng nó vẫn chậm theo, ví dụ p95 tăng từ 5 lên 93 ms trong Soak150. Điều này chứng tỏ **vòng lặp sự kiện** bị nghẽn chung, không chỉ riêng DB.
4. **Tài nguyên:**
   - Handles xấp xỉ 228 + số kết nối và không rò rỉ. Threads giữ 12–16.
   - Private bytes tăng theo tải và theo thời gian (+0,5 đến +0,9 MB/phút trong soak), giảm sau khi ngừng tải (về 65–70 MB, cao hơn mức khởi động 54–61 MB khoảng 10–15 MB).
   - Không thấy rò rỉ bộ nhớ nghiêm trọng trong 15 phút.

---

## 4. Điểm gãy và ngưỡng

**Mô hình tải là "đóng"** (số VU cố định, có think time), nên quá tải biểu hiện bằng độ trễ tăng và throughput chững lại hoặc giảm, không bằng lỗi.

| Mức tải | Trạng thái | Bằng chứng |
|---|---|---|
| ≤ ~280 req/s | **An toàn** | Stress S2 và Soak100: p95 12–32 ms, CPU ≤ ~75% |
| ~400–420 req/s | **Bắt đầu xấu đi** ("đầu gối") | Ngắn hạn vẫn tốt (S3 p95 24 ms), nhưng CPU 77–85%, p99 tăng lên 169 ms và cuối S3 p95 lên 34–56 ms. Duy trì 15 phút thì không ổn định (Soak150) |
| ~550 req/s | **Bão hòa** | CPU Node ~100% của một core (S4), p99 khoảng 300 ms, p95 dao động 20–93 ms |
| ~690–780 req/s | **Throughput tối đa** (khi DB nhỏ) | S5 đạt đỉnh 783 req/s rồi tụt dần ngay trong bước, p50 tăng 8 → 148 ms |
| 400 VU (~575 req/s) | **Điểm gãy** | Throughput giảm so với S5, p95 830 ms, p99 1,0 s, max 1,3 s |

**Spike:** chịu được burst ~880–960 req/s trong 60 s trên DB nhỏ, với p95 368 ms (cửa sổ 5 s xấu nhất 690 ms) và 0 lỗi. Hồi phục về mức nền (p95 6–8 ms ở ~50 req/s) **trong ≤ 10 s**, không tồn đọng.

**Soak:**
- ~273 req/s: ổn định về throughput và lỗi, nhưng độ trễ trôi lên khoảng 1,9 lần sau 14 phút.
- ~390 req/s: **không ổn định**, độ trễ tăng khoảng 10 lần và throughput giảm 15%.

**Lưu ý:** trần năng lực **giảm dần theo lượng dữ liệu**. Trần CPU tương đương khoảng 1000 / (ms CPU mỗi request):
- DB nhỏ (~1,3–1,5 ms/req): khoảng 700–900 req/s.
- ~55 nghìn đơn (~2,8 ms/req): khoảng 350–400 req/s. Soak150 đã chạm mức này ở 345 req/s.

---

## 5. Nguyên nhân gốc (từ dữ liệu và mã `sut/`)

1. **Kích thước phản hồi `06 my-orders` tăng tuyến tính.** Trung bình `bytes`, theo khối 2 phút:

   | Run | Đầu run | Cuối run |
   |---|---|---|
   | Soak150 | 1.357 B | 17.794 B |
   | Soak100 | 1.031 B | 12.534 B |
   | Stress | 1.008 B | 8.791 B |

   - `server.js`: `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC` không phân trang. `database.js` không tạo index trên `orders.user_id`.
   - Pool user được dùng lại (600 user, CSV `recycle=true`), nên mỗi user tích lũy hàng chục đơn.
   - Truy vấn quét toàn bảng và việc serialize JSON trên luồng chính đều tăng theo số đơn.
2. **CPU cho mỗi request tăng theo số đơn.**
   - Soak150: từ 1,50 ms (2 nghìn đơn) lên 2,81 ms (53 nghìn đơn).
   - Soak100: từ 1,61 lên 2,72 ms.
   - Hai run gần như trùng nhau nếu xét **theo số đơn**, cho thấy chi phí do dữ liệu quyết định.
   - Throughput giữ nguyên trong khi CPU tăng, nên mỗi request tốn hơn chứ không phải tải tăng.
3. **Node đơn luồng.** Khi `cpu_pct` khoảng 100%, luồng JS đã bão hòa. Phần trên 100%, tối đa 144%, nhiều khả năng là threadpool của `sqlite3` và GC (đây là suy luận). Mọi endpoint, kể cả `04 cart` chỉ chạy trong RAM, đều chậm theo.
4. **Bộ nhớ.** `userCarts[userId].push(...)` không bao giờ được xóa khi checkout, nên dữ liệu giỏ tăng theo số lần gọi `04`. Điều này khớp với private bytes tăng +0,5 đến +0,9 MB/phút. Tác động trong 15 phút còn nhỏ, nhưng đây là rủi ro khi chạy dài.

---

## 6. Đề xuất ngưỡng hiệu năng (SLO)

Đo phía client (JMeter), cửa sổ đánh giá 60 s, chỉ tính các nhãn `01`–`06`. Lỗi gồm HTTP khác 200, assertion fail và timeout. Môi trường giống lúc đo: một laptop, SUT và JMeter chung máy.

| # | SLO | Ngưỡng đề xuất | Dữ liệu căn cứ | Biên an toàn |
|---|---|---|---|---|
| 1 | **Tải bình thường ≤ 50 req/s** (≈ 100 user think 1–3 s) | p95 ≤ **15 ms**, p99 ≤ **50 ms**, lỗi ≤ 0,1% | Load hold p95 5, p99 7; cửa sổ 10 s xấu nhất p99 40 ms. Spike nền p95 7, p99 9 | ~3 lần cho p95 |
| 2 | **Cao điểm duy trì ≤ 270 req/s trong 15 phút** (≤ ~40 nghìn đơn) | Tổng: p95 ≤ **50 ms**, p99 ≤ **150 ms**, lỗi ≤ **0,1%**, throughput ≥ 95% mức đặt (≥ 260 req/s). Riêng `06` và `05`: p95 ≤ 50 ms | Soak100: p95 22 (cửa sổ 60 s xấu nhất 32), p99 83 (xấu nhất 110), `06` p95 26 (xấu nhất 36), throughput 270–277, 0 lỗi. Stress S2 (279 req/s) p95 12 | ~1,5 lần so với cửa sổ xấu nhất |
| 3 | **Độ ổn định soak** (cùng tải với SLO 2) | p95 1/3 cuối ≤ **2 lần** p95 1/3 đầu; throughput không giảm quá 5%; handles không tăng; private bytes tăng ≤ **1 MB/phút** | Soak100: 27/14 = 1,9 lần (**đạt sát ngưỡng**), throughput −0,5%, +0,5 MB/phút. Soak150: 192/27 ≈ 7 lần, −9% (**trượt**) | — |
| 4 | **Burst ngắn ≤ 60 s, đến ~900 req/s** | p95 ≤ **750 ms**, p99 ≤ **1.000 ms**, lỗi ≤ 0,1%; sau burst, p95 về ≤ 2 lần mức nền **trong ≤ 15 s** | Spike: p95 368 cả pha, cửa sổ 5 s xấu nhất 690; p99 647, xấu nhất 826; max 878; 0 lỗi; hồi phục ≤ 10 s | Ít biên, vì đo trên DB nhỏ |
| 5 | **Giới hạn vận hành / cảnh báo** | Không cam kết SLO trên **~400 req/s duy trì**. Cảnh báo khi CPU tiến trình Node > **70%** của một core trong 1 phút. Năng lực tối đa tham khảo ~550 req/s (CPU 100%), điểm gãy ~575–700 req/s | Từ ~410 req/s p99 > 150 ms và soak không ổn định. S4 CPU 99%. S5/S6 throughput giảm, p95 316 → 830 ms. Soak100 kết thúc ở CPU 75% | — |

**Lý do chọn:**
- p95 và p99 phản ánh trải nghiệm của đa số và phần đuôi. max dao động ngẫu nhiên (outlier 100–300 ms ngay cả ở tải thấp), nên chỉ dùng để tham khảo.
- Lỗi là 0 trong toàn bộ 822 nghìn mẫu, nên ngưỡng 0,1% đủ chặt mà không quá khắt khe.
- SLO 2 và SLO 3 gắn với **lượng dữ liệu** vì độ trễ phụ thuộc số đơn. Nếu sửa `my-orders` (thêm index `orders(user_id)` và phân trang), cần đo lại và có thể nâng SLO 2 lên ~400 req/s.

---

## 7. Hạn chế của phép đo

- JMeter và SUT chạy chung laptop, nên CPU của JMeter có thể ảnh hưởng tới kết quả ở tải cao. Monitor chỉ đo tiến trình `node`. Frontend Vite cũng đang chạy.
- Mô hình tải là đóng, nên các mức req/s phụ thuộc think time. Các ngưỡng trên là req/s đo được, không phải tải mở.
- Dữ liệu seed chỉ có 5 sản phẩm. Mỗi run chỉ chạy một lần, chưa lặp để đánh giá phương sai. Soak 15 phút là ngắn.
- Percentile tính theo nearest-rank và theo thời điểm gửi, nên có thể lệch nhẹ so với dashboard JMeter.

---

**Tệp liên quan:**
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/analyze.py`
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/analyze_orders.py`
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/out_console.txt`
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/out_orders.txt`
- `D:/KI7/testing/_tools/HW05/work/p06-ai-work/out/` (`stats_all.csv`, `trend_<run>.csv`, `orders_<run>.csv`, `summary.txt`)
