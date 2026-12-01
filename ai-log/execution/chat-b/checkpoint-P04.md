## Checkpoint P04 — Chạy chính thức Load → Stress → Spike (chat B)

**Kết quả:** đã chạy chính thức cả 3 run. **SUT không trả lỗi nào và JMeter cũng không có lỗi nào** ở cả 3 run. Mỗi run có `.jtl` raw đầy đủ (giữ nguyên byte gốc), `html-report/` đã lọc `S0`/`N`, 3 CSV monitor (backend, JVM JMeter, máy), log reset trước/sau, `run-info.md` và `summary.md`. Một run Load hỏng do lỗi của tôi, được giữ ở `results/_aborted/` kèm lý do. Mã SUT không bị sửa (sha256 `server.js`/`database.js` như P00). Phân tích ở đây là số liệu chuẩn từ script, **chưa phải** "AI analysis" của Task 2.

### Trước khi chạy
- **Commit theo yêu cầu:** checklist do sinh viên điền ở `3c5aa05` (ghi rõ là quyết định của sinh viên); tài liệu điều phối của chat A ở `18f13da`.
- **Áp dụng quyết định của sinh viên** (`e03f499`, `design/load-parameters.md`): Load #8 thêm ngưỡng p95 ≤ max(3 × p95 calibration, 50 ms), tức 50 ms cho mọi label; H-O1 giữ Java 24.0.1.
- **Sửa F3** (`e03f499`): `java.exe` trong PATH là launcher `Oracle\Java\javapath`, launcher này sinh JVM thật `jdk-24\bin\java.exe` làm tiến trình con. `monitor_process.ps1 -CommandLineMatch 'ApacheJMeter.jar'` giờ chọn tiến trình lá; đã kiểm 7 trường hợp (`_tools/HW05/work/p04-skill-check/RESULTS.md`).
- **Thêm vào `jtl_stats.py`:** lọc theo pha `--from-s/--to-s` và tách lỗi `--split-errors` (`0d367f5`). Đã chạy lại các kiểm tra cũ, kết quả không đổi.
- **Nguồn điện:** cắm điện, pin 100% (ghi trong `run-info.md` mỗi run).

### Bảng 3 run (loại mẫu `S0`, `N`; p95 tính bằng nearest-rank, đơn vị ms)
| Run | Thời gian (+07:00) | Mẫu tổng / workflow | req/s workflow | Lỗi SUT / JMeter | p95 tổng | p95 theo label 01 / 02 / 03 / 04 / 05 / 06 | Backend CPU max (% một core) / Private max | CPU máy max | Kết luận |
|---|---|---|---|---|---|---|---|---|---|
| Load | 11-30 21:13:06 → 21:20:18 | 18 525 / 17 925 | 42.87 (cả run); **49.84 ở pha hold** | 0 / 0 | 5 (hold 5) | 4 / 3 / 3 / 2 / 7 / 3 | 117.7 / 101.9 MB | 78.6% (hold 32.5%) | **ĐẠT 5/5** tiêu chí đã duyệt (gồm ngưỡng 50 ms của Load #8) |
| Stress (neg-login bật) | 11-30 21:22:17 → 21:29:29 | 164 363 / 163 427 | 389.3 (cả run); đỉnh 681.9 ở bậc 300 VU | 0 / 0 | 546 | 607 / 491 / 463 / 208 / 608 / 694 | 143.7 / 149.1 MB | 78.6% | Gãy ở bậc 6 (p95 label 883 ms ≥ 800); phục hồi ĐẠT; max stable khoảng 546 req/s ở 200 VU |
| Spike (neg-login tắt) | 12-01 07:59:23 → 08:04:41 | 64 870 / 64 270 | 215.1 (cả run); đỉnh khoảng 883 | 0 / 0 | 346 | 391 / 347 / 320 / 133 / 392 / 410 | 144.1 / 143.2 MB | 72.5% | **ĐẠT** (lỗi < 1%; recovery 0.7 s, tức trong cửa sổ 10 s đầu tiên) |

### Diễn biến Stress theo bậc
| VU | req/s | p95 tổng (ms) | CPU backend trung bình (% một core) |
|---|---|---|---|
| 50 | 140.6 | 6 | 29.9 |
| 100 | 278.4 | 13 | 60.0 |
| 150 | 417.6 | 24 | 78.2 |
| 200 | 546.1 | 33 | 97.6 |
| 300 | 681.9 | 344 | 119.6 |
| 400 | 585.2 | 806 | 116.2 |
| hạ tải 50 | 139.6 | 10 | — |

- **Knee theo đúng quy tắc S5 rơi vào bậc 2**, vì p95 tăng từ 6 lên 13 ms (≥ 2× bậc trước). Quy tắc "2×" quá nhạy khi p95 chỉ vài ms. Tôi ghi đây là điểm yếu của tiêu chí do AI đề xuất và **không tự đổi tiêu chí**.
- Theo nhánh throughput của cùng quy tắc, bậc 5 là điểm uốn rõ về hành vi: req/s chỉ tăng 24.9% khi VU tăng 50%, và p95 tăng gấp 10.
- Kiểu hỏng: chậm dần, throughput đứng rồi giảm; không có lỗi, không crash.

### Lockout và reset ở Stress
- **Bằng chứng trong `.jtl`:** mỗi user neg ở lần đầu cho chuỗi N1 401 → N2 401 → **N3 403** (dòng 1042, 21:22:35.356) → N4 403. Như vậy khóa xảy ra sau 2 lần sai (SRS: 3 lần). Toàn bộ 81 mẫu N3 đều là 403.
- **Reset sau run** (`reset-after.txt`) làm ngày 12-01 lúc 07:57–07:58, vì tôi tạm dừng trước khi kịp reset và **máy đã khởi động lại lúc 07:55**. Do đó không còn kiểm được "user vẫn đang bị khóa" (đã quá 180 s và backend đã dừng). Sau reset, đăng ký lại `perf_neg01` rồi đăng nhập đúng mật khẩu thì nhận **200**.

### Recovery ở Spike
- Baseline p95 7 ms trong cửa sổ [60, 114) s, nên ngưỡng phục hồi là p95 ≤ 17 ms.
- Đỉnh lấy theo dữ liệu: [119.1, 179.3) s.
- Ngay cửa sổ đầu tiên sau đỉnh (t = 180): p95 8 ms, lỗi 0, và 3 cửa sổ liên tiếp đều đạt. Recovery 0.7 s, độ phân giải 10 s.
- **Ghi nhận, chưa kết luận:** throughput đỉnh của Spike (~883 req/s) cao hơn đỉnh của Stress (682 req/s). Trong Stress, response của `06 my-orders` tăng từ ~0.6 KB lên ~7.8 KB (rủi ro D6); ngoài ra Spike chạy sau khi máy khởi động lại. Phân tích để P06.

### Monitor và S6
- Monitor JVM JMeter bám đúng PID lá ở cả 3 run.
- Watcher S6 **không chạy ở Stress** (khởi động trước khi thư mục run tồn tại). Tôi đã kiểm S6 sau run: CPU máy tối đa 78.6%, không có mẫu nào ≥ 95% liên tục; RAM trống tối thiểu 1 805 MB; lỗi 0. Watcher đã sửa và chạy ở Spike (69 lần kiểm, không kích hoạt).

### Ảnh
**Không có ảnh "tool + monitor cùng khung".** Task Manager chạy với quyền admin nên PrintWindow chỉ ra ảnh trắng; ảnh đó đã xóa. Tôi không chụp toàn màn hình (rủi ro riêng tư) và không ghép ảnh. Checklist cho sinh viên chụp nằm ở `evidence/runs/README.md`, gồm ảnh tool + Task Manager, listener của từng plan và dashboard. Cửa sổ Task Manager tôi mở hôm trước đã mất sau khi máy khởi động lại.

### Bug candidate (`results/bug-candidates.md`, chưa đăng, không trùng 43 issue)
- **BC-P04-1:** lockout lệch FR-02, tái hiện được dưới tải.
- **BC-P04-2 (perf):** `my-orders` không phân trang, nên response tăng theo số đơn và p95 của label này tới 883 ms ở bậc 400 VU. SRS không yêu cầu phân trang.
- **BC-P04-3 (quan sát perf):** từ 300 lên 400 VU, throughput giảm thay vì tăng.

### Lỗi của AI trong P04
- **Run Load lần 1 hỏng:** quote sai lệnh `cmd /c` nên JMeter không khởi động; đã giữ ở `_aborted/`.
- **`run-info.md` của Load:** backtick bị PowerShell hiểu thành ký tự điều khiển; đã sửa tay, có ghi chú.
- **Watcher S6 không chạy ở Stress** (đã nêu ở trên).
- **Tiêu chí knee 2×** do AI đề xuất quá nhạy ở mức p95 vài ms.

### Kích thước
`results/` khoảng 53 MB:
- Load 6.1 MB (`.jtl` 2.9 MB)
- Stress 32 MB (`.jtl` 29.3 MB)
- Spike 15 MB (`.jtl` 11.7 MB)
- `_aborted` 35 KB

Không tệp nào vượt 50 MB, nhưng tổng results vượt 50 MB một chút. Cần lưu ý khi đóng ZIP; tôi không tự nén hay cắt.

### Commit
- `3c5aa05` checklist của sinh viên
- `18f13da` tài liệu điều phối của chat A
- `e03f499` sửa F3 và áp dụng Load #8
- `d192f53` run Load
- `5ff5335` `.gitattributes` giữ nguyên byte raw
- `525c419` run Stress
- `50ca81b` run Spike
- `0d367f5` bug candidate, checklist ảnh, manifest/working-context, cập nhật skill
- commit AI log `EXEC-P04-001`

Script phụ trợ `run_official.ps1`, `summarize_run.py`, `s6_watch.py` nằm ở `_tools/HW05/`, ngoài repo.

### Trạng thái SUT
Backend PID 7156, khởi động lại lúc 12-01 08:05:08 sau Spike, DB đã seed lại, sạch.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P04-001` (partial).

Dừng sau P04. Soak là P05.
