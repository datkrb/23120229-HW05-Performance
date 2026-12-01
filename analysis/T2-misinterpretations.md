# Task 2 — Đối chiếu phân tích AI với raw `.jtl` (misinterpretation hunt)

Đây là **AI review** do Claude Code (chat B, claude-opus-5-5, P06, 2026-12-01) lập; **không thay human review**. Sinh viên duyệt ở `review/t2-human-review.md`.

Đối tượng là output của **lượt AI 1**: `analysis/ai-raw/T2-1-output.md` (sha256 `d3502c05…`), prompt `T2-1-prompt.md`.
- Lượt này do một subagent Claude Code (Agent tool, `general-purpose`, ngữ cảnh trắng, cùng model với phiên) thực hiện lúc 12:55–13:00 (+07:00).
- Input cô lập: `analysis/ai-raw/T2-input-SHA256SUMS.txt`, 18 tệp. Sau run, sha256 của input vẫn khớp, tức AI không sửa input.
- Script AI viết: `analysis/ai-raw/T2-1-artifacts/`.

## Cách tính giá trị đúng (tái lập)

```
python -I -X utf8 _tools/HW05/p06_verify.py _tools/HW05/work/p06-ai-input _tools/HW05/work/p06-ref/verify.json HW05/results
python -I -X utf8 _tools/skills/api-performance-testing-jmeter/scripts/jtl_stats.py <run>.jtl --exclude-prefix S0 --exclude-prefix N --window 10
python -I -X utf8 _tools/skills/api-performance-testing-jmeter/scripts/soak_trend.py <soak>.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor <run>/monitor-backend.csv
```

- `p06_verify.py` dùng **cùng quy ước với AI**: t0 = lúc mẫu `S0` cuối kết thúc; t = lúc gửi; chỉ lấy nhãn `^0[1-6] `; percentile nearest-rank; req/s của pha = n / độ dài pha. Như vậy chỗ lệch là do AI đọc hoặc diễn giải, không do khác quy ước.
- Kết quả của `p06_verify.py`: `analysis/t2-verify/verify.json`. Số dòng `.jtl` tính cả header là dòng 1.
- `jtl_stats.py` cho Total toàn run khớp hoàn toàn với AI ở cả 5 run (`analysis/t2-verify/jtl_stats-<run>.md`).
- Tham số `HW05/results` chỉ dùng để đọc `monitor-machine.csv` và `monitor-jmeter-jvm.csv`. **AI không có hai tệp này** (theo P06 bước 1). Chúng chỉ dùng để đánh giá claim về JMeter chạy cùng máy.

## Tóm tắt

- **Đã kiểm 35 nhóm claim** (mỗi dòng bảng dưới đây là một nhóm, thường gồm nhiều con số; T2-1 có hơn 100 con số).
  - **26 nhóm đúng:** số khớp tới 0,1 req/s / 1 ms, hoặc đúng khái niệm.
  - **6 nhóm sai hoặc lệch thật** (M1–M6): 1 lỗi khái niệm (M1), 3 lỗi chọn pha hoặc cửa sổ (M2–M4), 1 lỗi làm tròn (M5), 1 diễn giải vượt dữ liệu (M6).
  - **3 nhóm không kiểm chứng được** bằng dữ liệu đo (U1–U3).
- **AI không đọc nhầm cột/đơn vị, không gộp setUp hay neg-login, không lấy trung bình thay percentile, không nội suy percentile.**
  - Lý do: prompt cho `context.md` mô tả rõ cột và tiền tố. AI tự viết script tính từ raw `.jtl` thay vì đọc dashboard. Ở cả 5 run, nó báo riêng `S0`/`N` và dùng nearest-rank.
  - Vì vậy các lỗi "kinh điển" trong đề không xuất hiện. Không dựng thêm lỗi để cho đủ.
- **Hạn chế của bài kiểm (ghi để minh bạch):**
  - `.jmx` được copy nguyên văn, nên còn chú thích thiết kế. Ví dụ `Argument.desc` của Soak có câu "150 ≈ 76% bậc ổn định cao nhất của Stress". Đây là nhận định từ giai đoạn thiết kế, AI có thể đã đọc thấy.
  - `context.md` không chứa kết luận nào.

## M — Claim sai hoặc lệch (lỗi thật)

| # | Vị trí trong output | AI nói | Giá trị đúng (raw `.jtl`) | Kết luận | Loại lỗi | Giải thích |
|---|---|---|---|---|---|---|
| M1 | §2.2 Xu hướng S5 | "Hàng đợi tăng **không giới hạn** trong bước" (S5, 300 VU) | Số request đang xử lý (Little, tổng `elapsed`/10 s) ở S5: 22,5 → 31,0 → 27,2 → 50,5 → 77,5 → **103,7** (cửa sổ 240–300 s). `allThreads` lớn nhất trong 250–300 s là **305** (300 VU + 2 thread neg-login + thread S6 bắt đầu khởi động) | **Sai** | Hiểu sai mô hình tải (closed model) | JMeter chạy mô hình đóng: mỗi VU chỉ có tối đa 1 request đang chờ. Hàng đợi ở backend vì vậy **bị chặn trên bởi số VU** (≤ 300). Nó tăng, nhưng có giới hạn. Ở §4 AI tự viết "Mô hình tải là đóng", nên hai chỗ mâu thuẫn nhau. Đúng ra: thời gian phản hồi tăng (R ≈ N/X − Z, với Z = think time) vì throughput X giảm trong khi N cố định. |
| M2 | §2.2 câu "Ở S6: 06 có p95 906 ms, 05 có 830 ms, 04 có 303 ms" (T2-2 §3 cũng dẫn "S6 01 p95 855, p50 423; 02/03 787/704") | Số theo endpoint ở S6 | Bảng bậc của AI **bỏ 10 s ramp** (S6 = 310–360 s): 06 **910**, 05 **835**, 04 **305**, 01 p95 871 / p50 449, 02 797, 03 712. Số AI dẫn là của **cả bước 300–360 s** (06 906, 05 830, 04 303, 01 855/423) | **Lệch** (số đúng cho cửa sổ khác) | Sai pha / không nhất quán cửa sổ | Trong cùng mục, bảng bậc tính trên 310–360 s còn số theo endpoint tính trên 300–360 s. Đặt cạnh nhau sẽ khiến người đọc so sai. Chênh lệch nhỏ (4–24 ms), không đổi kết luận "S6 > 800 ms". |
| M3 | §0 Tóm tắt | "Kích thước phản hồi của `06` tăng từ khoảng **0,7 KB** lên khoảng 17,8 KB trong 15 phút" | 0,7 KB là trung bình bytes `06` của **cửa sổ 0–60 s (đang ramp)** của Soak150 (683 B; tệp `orders_Soak150.csv` dòng 2 của chính AI: 682,56). §5 lại dùng khối 2 phút đầu: AI ghi 1.357 B, tính lại được **1.322 B**. Cuối run: AI 17.794, tính lại **17.765 B** | **Lệch nhỏ / không nhất quán** | Sai pha (lấy cửa sổ ramp làm mốc đầu) + số không tái lập được | Tóm tắt và §5 dùng hai mốc đầu khác nhau, nên tỉ lệ tăng ở tóm tắt bị phóng đại (≈ 26 lần thay vì ≈ 13 lần). AI ghi rằng phép đếm khối 2 phút "chạy bằng lệnh Python inline" và không lưu lệnh, nên không tái lập đúng được. Số tính lại lệch 20–35 B ở mọi run (Soak100 1.012 so với 1.031, Stress 986 so với 1.008). |
| M4 | §3 nhận xét 3; T2-2 §1 | "`04 POST /api/cart`… p95 tăng **từ 5 lên 93 ms** trong Soak150" | p95 của `04` theo cửa sổ 60 s của pha soak: **7** (60–120 s) → 10 → 9 → **5** (240–300 s) → … → **93** (840–900 s) | **Lệch nhỏ** | Chọn cửa sổ thấp nhất làm mốc "đầu" | Đúng ra là tăng từ 7 lên 93 ms (≈ 13 lần); 5 ms là cửa sổ thấp nhất, không phải cửa sổ đầu. Kết luận "04 cũng chậm theo" vẫn đúng. |
| M5 | §2.3 câu cuối; T2-2 không dẫn | "Throughput spike (**~930 req/s**)" | Pha spike 120–180 s: **881,4 req/s** (52.881 mẫu, đúng như bảng của AI). Bỏ 5 s ramp (125–180 s): **918,2 req/s** | **Lệch nhỏ** | Làm tròn hoặc chọn cửa sổ không nêu rõ | Cùng mục, bảng ghi 881,4 còn văn bản ghi ~930. Kết luận "spike cao hơn đỉnh S5" vẫn đúng. |
| M6 | §0, §4, SLO 5 | "Nút cổ chai là CPU của tiến trình Node, **tức một luồng JS**… từ ~550 req/s `cpu_pct` chạm ~100% của một logical CPU"; "Năng lực tối đa tham khảo ~550 req/s (CPU 100%)" | `cpu_pct` là CPU của **cả tiến trình** (`context.md`: % một logical CPU, có thể > 100). S4: cpu 98,9% tb ở 546,3 req/s; S5: **119,8% tb ở 694,4 req/s**; Spike: **114,4% tb ở 881,4 req/s**. Throughput vẫn tăng sau mốc 100% | **Đúng một phần** (diễn giải vượt dữ liệu) | Đọc chỉ số tiến trình như chỉ số một luồng | Dữ liệu không tách được CPU của luồng JS với threadpool `sqlite3` và GC. Coi "cpu_pct ≈ 100%" là "luồng JS bão hòa", từ đó suy ra "năng lực tối đa ~550", là suy luận. AI có thừa nhận phần > 100% "nhiều khả năng là threadpool" nhưng vẫn giữ mốc 550 req/s. Mốc 546 req/s / 200 VU thì trùng với "max stable load" sinh viên đã duyệt (`results/23120229_Stress_20261130/summary.md`), nhưng lý do của tiêu chí đó là p95, không phải CPU. |

## U — Không kiểm chứng được bằng dữ liệu đo

| # | AI nói | Vì sao không kiểm chứng được | Dữ liệu liên quan |
|---|---|---|---|
| U1 | §5.4: private bytes tăng +0,5–0,9 MB/phút "khớp với" `userCarts[userId].push(...)` không bao giờ xóa | Không có heap snapshot hay phân rã bộ nhớ. Đây chỉ là tương quan theo thời gian. Mã thì đúng là không xóa giỏ (`server.js` dòng 290–295, checkout ở dòng 297–309 không đụng `userCarts`) | Private Soak150 104,8 → 119,0 MB, Soak100 103,2 → 111,7 MB (`verify.json` `soak`); số item giỏ ≈ số mẫu `04` |
| U2 | §5.1–5.2: chi phí tăng "do" `my-orders` trả toàn bộ đơn và quét toàn bảng; "hai run trùng nhau theo số đơn → chi phí do dữ liệu quyết định" | Là **tương quan**, chưa có thực nghiệm sửa mã rồi đo lại. Bằng chứng ủng hộ thì mạnh: bytes `06` tăng tuyến tính, mã không có index hay `LIMIT`. Nhưng ở cùng ~38–40 nghìn đơn, p95 cửa sổ là 26–32 ms (100 VU) so với ~155 ms (150 VU) (`results/soak-threshold.md`), tức tải vẫn ảnh hưởng tới độ trễ. Câu "do dữ liệu quyết định" chỉ đúng với **CPU ms/req**, không đúng với độ trễ | `T2-1-artifacts/out/orders_Soak{100,150}.csv` (cột `cpu_ms_per_req`, `bytes06`) |
| U3 | §5 / Soak100: "CPU sẽ chạm ~100% khi `orders` khoảng 65–70 nghìn đơn, tức sau khoảng 25 phút" | Ngoại suy tuyến tính ra ngoài dữ liệu (run chỉ 15 phút, 39.641 đơn). AI tự ghi "độ tin cậy thấp" | CPU Soak100 theo cửa sổ 60 s: 44,2 → 75,3% |

## Claim đúng (đã kiểm, khớp)

| Nhóm | Claim của AI | Giá trị tính lại |
|---|---|---|
| Tổng | 822.777 mẫu nghiệp vụ, lỗi 0%; `S0`/`N` không lỗi; max < timeout 10 s | 17.925 + 163.427 + 64.270 + 339.148 + 238.007 = 822.777; lỗi 0. Mẫu khác: 600/936/600/600/600, lỗi 0. Max lớn nhất 1.313 ms (Stress, dòng `.jtl` 128763) |
| Load | Ramp 2.968 mẫu, 24,7 req/s, p95 6; hold 14.953 mẫu, **49,8 req/s**, p50/p90/p95/p99/max 2/5/5/7/114 | Khớp (max 114 ms ở dòng 11928) |
| Load | Theo endpoint ở hold (vd 05 p95 6, p99 9, max 114; 06 max 110) | Khớp cả 6 nhãn |
| Load | CPU max 118% chỉ là 1 mẫu lúc khởi động; 2 mẫu ≥ 90%; private 54 → 102 MB | 117,7%; `n_ge90` = 2 (1 mẫu ở ramp); 54,16 → 101,89 |
| Load | Little's law 100/(2,0 + 0,002) ≈ 50 req/s | Think = 1000 + U[0,2000) ms trước **mỗi** sampler (`UniformRandomTimer` ở mức Thread Group), trung bình 2,0 s → đúng |
| Stress | Bảng bậc (bỏ 10 s ramp): S1 140,7 / p95 6; S2 278,9 / 12; S3 417,2 / 24; S4 546,3 / 39; S5 694,4 / 316; S6 575,0 / 830; phục hồi 140,5 / 10; CPU tb 30 / 59 / 77 / 99 / 120 / 116 | Khớp từng số (`verify.json` `steps`, `recovery_370_420`) |
| Stress | Toàn run 163.427, 389,3 req/s, p50/p90/p95/p99/max 9/370/546/825/1313 | Khớp (`jtl_stats.py`) |
| Stress | Theo endpoint toàn run: 01 607/861, 02 491/792, 03 463/713, 04 208/315, 05 608/834, 06 694/908 | Khớp |
| Stress | Đỉnh 783 req/s ở cửa sổ 250–260 s, sau đó 765 → 720 → 633 → 570; p50 8 → 148 ms | 783,2 → 765,0 → 720,5 → 632,8 → 570,5; p50 8 (240 s) → 148 (290 s) |
| Stress | Phục hồi: 360–370 s p95 608; từ 370 s p95 9–10, 138–142 req/s | Khớp |
| Stress | Số đơn: S3 4–8 nghìn, S5 13–20 nghìn, lúc phục hồi ~26 nghìn | 3.932–7.986; 13.320–20.133; 26.006 |
| Stress | Private 54 → 149 MB, về 70 MB; handles tới 631 rồi về 228 | 53,76 / max 149,14 / cuối 69,67; handles max 631, min 228 |
| Spike | Nền 49,7 req/s p95 7; spike 881,4 req/s, p50/p90/p95/p99/max 66/176/368/647/878; phục hồi 51,7 req/s, p95 13 / p99 409 | Khớp |
| Spike | Theo endpoint trong spike (01 429/671 … 06 446/672) | Khớp cả 6 nhãn |
| Spike | Cửa sổ 5 s: xấu nhất 135–140 s p95 690 / p99 826 / max 878; 180–185 s p95 433; 185–190 s p95 76; từ 190 s p95 6–8 → **hồi phục ≤ 10 s** | Khớp. Tiêu chí sinh viên duyệt là recovery ≤ 60 s (`design/spike.md` §5), nên đạt |
| Spike | Số đơn trong spike 0,8–9,5 nghìn | 840 → 9.516 |
| Soak150 | Pha 60–900 s: 326.824 mẫu, 389,1 req/s, p50/p90/p95/p99/max 12/66/129/255/567; CPU 85/129 | Khớp (`verify.json` `soak`) |
| Soak150 | Ba phần: p95 27 / 94 / 192; req/s 406,9 / 391,2 / 369,2 | Khớp |
| Soak150 | Cửa sổ 60 s: req/s 406 → 345; p95 20 → 266; p99 140 → 397; CPU 61 → 97%; handles 378 | 406,3 → 344,7; 20 → 266; 140 → 397; 61,1 → 96,7; handles 379 |
| Soak150 | Private +0,9 MB/phút | `soak_trend.py` (pha 120–900 s): +0,84 MB/phút |
| Soak150 | Theo endpoint (01 150/272 … 06 161/278) | Khớp |
| Soak100 | 229.671 mẫu, 273,4 req/s, p95 22, p99 83; ba phần p95 14 / 22 / 27; cửa sổ p95 13 → 26 (max 32); CPU 44 → 75% | Khớp |
| So sánh | Số đơn cuối run: Load 2.963, Stress 27.186, Spike 10.607, Soak100 39.641, Soak150 56.503 | Khớp (số mẫu `05` thành công) |
| So sánh | "Không so sánh theo số VU", think time khác nhau 5,7 lần; Little 100/(0,35 + 0,009) ≈ 278 | 2,0 / 0,35 = 5,7; đúng |
| Mã SUT | `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC` không phân trang; không có index `orders.user_id`; pool 600 user dùng lại | `server.js` dòng 311–319; `database.js` dòng 74–81 (không có `CREATE INDEX`); 600 mẫu `S0`, `recycle=true` |
| Môi trường | §7: JMeter chung máy có thể ảnh hưởng ở tải cao | AI nêu như một hạn chế, không khẳng định. Dữ liệu AI không có: CPU máy trung bình 27–29% (max 55%) ở S4–S6, 24% (max 70%) ở spike; JVM JMeter trung bình 31–53% một core. Máy không bão hòa, nên đây là nhận định thận trọng hợp lý |

## Đánh giá ngưỡng (SLO) AI đề xuất

So với tiêu chí sinh viên đã duyệt:
- Load: p95 mỗi nhãn ≤ 50 ms, trần cứng 800 ms, lỗi < 1% (`design/load-parameters.md`, quyết định #8).
- Stress: điểm gãy khi p95 của bất kỳ nhãn ≥ 800 ms hoặc lỗi ≥ 1% (`design/stress.md` §6).
- Spike: recovery ≤ 60 s (`design/spike.md` §5).
- Soak, tiêu chí K4: trung vị p95 cửa sổ 60 s nửa sau ≤ 1,5 × nửa đầu, req/s nửa sau ≥ 95% nửa đầu, lỗi < 1% (`results/soak-threshold.md`). **Đính chính P08:** K4 là định nghĩa **AI đề xuất** ở P05; sinh viên **chưa** duyệt (ô K4 trong `review/soak-human-review.md` còn trống). Vì vậy so sánh SLO 3 với K4 dưới đây là so với đề xuất của AI, không phải với tiêu chí đã duyệt.

| SLO của AI | Khớp dữ liệu? | Khớp tiêu chí đã duyệt? | Nhận xét |
|---|---|---|---|
| 1. ≤ 50 req/s: p95 ≤ 15, p99 ≤ 50 ms, lỗi ≤ 0,1% | Có. Load hold p95 5 / p99 7; cửa sổ 10 s xấu nhất p99 40 | Chặt hơn (50 ms → 15 ms; 1% → 0,1%), không mâu thuẫn | Hợp lý cho môi trường một laptop. Biên ×3 trên p95 rất nhỏ (5 ms), nên dễ báo động giả vì nhiễu máy |
| 2. ≤ 270 req/s trong 15 phút: p95 ≤ 50, p99 ≤ 150 ms, `05`/`06` p95 ≤ 50 | Có. Soak100 p95 22 (cửa sổ xấu nhất 32), `06` 26 | Khớp mức 50 ms mỗi nhãn của Load | Gắn điều kiện "≤ ~40 nghìn đơn" là điểm tốt, vì độ trễ phụ thuộc dữ liệu |
| 3. Độ ổn định soak: p95 1/3 cuối ≤ **2×** 1/3 đầu; req/s giảm ≤ 5%; private ≤ 1 MB/phút | Tự nhất quán: Soak100 27/14 = 1,93 → "đạt sát ngưỡng" | **Không khớp K4.** K4 dùng 1,5× trên trung vị p95 hai nửa. Theo K4, Soak100 có 15,5 → 25,5 ms = **1,65× → không đạt** | AI không biết K4 (không có trong input). Ngưỡng 2× được chọn vừa đủ để Soak100 qua (1,93), nên rất sát tiêu chí. Sinh viên đã nêu đúng điểm này ở K7: tiêu chí tương đối nhạy khi p95 nhỏ. Cần sinh viên chọn |
| 4. Burst ≤ 60 s ~900 req/s: p95 ≤ 750, p99 ≤ 1.000 ms; hồi phục ≤ 15 s | Có (p95 368; cửa sổ xấu nhất 690; hồi phục ≤ 10 s) | Chặt hơn tiêu chí đã duyệt (60 s → 15 s); thêm ngưỡng latency đỉnh mà thiết kế Spike cố ý **không** dùng làm tiêu chí fail | Biên 690/750 mỏng; AI tự ghi "ít biên, đo trên DB nhỏ" |
| 5. Không cam kết trên ~400 req/s duy trì; cảnh báo CPU > 70%; năng lực ~550 req/s; điểm gãy ~575–700 req/s | Phần lớn có. Xem M6 về cách hiểu "CPU 100%" | Điểm gãy theo tiêu chí đã duyệt là S6 (400 VU, p95 `06` 910 ms ≥ 800), max stable ~546 req/s @200 VU, nên khớp | "Điểm gãy 575–700 req/s" diễn đạt lẫn throughput đỉnh (S5) và throughput lúc gãy (S6). Cảnh báo CPU 70% là đề xuất mới, chưa có tiêu chí tương ứng |
