## Checkpoint P05 — Soak/endurance (chat B)

**Kết quả:** đã chạy chính thức một run soak: 150 VU trong 15 phút, 0 lỗi. Ở mức tải này hệ thống **không bền vững** trong 15 phút: p95 tăng dần và throughput giảm dần. Tôi đã thử chạy thêm đúng 1 run ở 100 VU để thu hẹp ngưỡng, nhưng **lệnh bị bộ phân loại quyền của Claude Code chặn**; tôi không tìm cách vượt qua, run này chuyển thành đề xuất K5 cho sinh viên. `.jtl` của soak nặng **57.7 MB**, vượt ngưỡng ~50 MB, nên **chưa commit**; tệp vẫn nằm trên đĩa và chờ quyết định K6. Số liệu ở đây là số chuẩn từ script, chưa phải "AI analysis" của Task 2.

### Bổ sung log P04
Record mới `EXEC-P04-002` (`aef3556`, `P04-addendum-interruption.md`) ghi lại gián đoạn ngày 2026-11-30 lúc ~21:24, khi đạt giới hạn sử dụng. Nội dung gồm: phần đã làm trước và sau gián đoạn; run Stress không bị ảnh hưởng (chạy trọn 431.4 s, exit 0, đủ monitor); máy khởi động lại lúc 2026-12-01 07:55; reset sau Stress làm ở 07:57–07:58. Record `EXEC-P04-001` giữ nguyên.

### Mức tải soak và lý do (từ số Stress thật)
- Chọn **150 VU, think 200–500 ms**, ước lượng khoảng 418 req/s, tức ~76% của 546 req/s (bậc 200 VU, mức ổn định cao nhất trước knee, lúc CPU backend đã 97.6%). Ở Stress, bậc 150 VU đo được 417.6 req/s, p95 24 ms, CPU backend 78%.
- Thời lượng: ramp 60 s + giữ 840 s; chạy thật 08:39:31–08:54:42 (911.2 s, exit 0).
- Kiểm nguồn AC trước run; reset trước và sau có log (PID 24064, sau reset là 22788); có monitor backend, JVM JMeter (PID lá 11308) và máy.
- Watcher S6 kiểm 189 lần, không kích hoạt.

### Bảng theo cửa sổ 60 s (tóm tắt; đầy đủ trong `summary.md`)
| t (s) | req/s | p95 tổng (ms) | p95 login (ms) | p95 my-orders (ms) |
|---|---|---|---|---|
| 120 | 403.9 | 29 | 45 | 29 |
| 240 | 416.2 | 21 | 21 | 23 |
| 300 | 399.5 | 53 | 49 | 87 |
| 480 | 387.6 | 117 | 128 | 141 |
| 600 | 383.1 | 155 | 170 | 191 |
| 720 | 374.7 | 157 | 173 | 179 |
| 840 | 342.9 | 267 | 296 | 306 |

### Ngưỡng
- **Xu hướng p95:** trung vị p95 nửa đầu 38 ms, nửa sau 155.5 ms (vượt giới hạn 1.5×). Độ dốc hồi quy **+17.2 ms/phút** (R² 0.876).
- **Throughput:** nửa đầu 402.8 req/s, nửa sau 372.3 req/s (dưới 95%). Lỗi SUT 0 ở mọi cửa sổ.
- **Max stable RPS (15 phút):** **không xác định được ở mức này.** Hệ thống chỉ ổn định đến t = 300 s, với trung bình **408.2 req/s**.
- **Cận đã đo:** ổn định ở **49.5 req/s** (pha hold của Load, chạy `soak_trend.py` thì đạt cả 3 điều kiện); không ổn định ở ~388 req/s trung bình. Ngưỡng bền vững nằm giữa hai mức này, cần run K5 để thu hẹp.
- **Memory ceiling (backend node):** Private tối đa **119.45 MB** (105.9 → 119.0 MB), dốc **+0.84 MB/phút** (R² 0.919). Working Set tối đa **109.0 MB** (+1.09 MB/phút). Mức tăng chậm, chưa đủ cơ sở để gọi là rò rỉ.
- **CPU:**
  - Backend trung bình 87.3% một core (tối đa 128.8%).
  - Máy trung bình 19.6%, tối đa 78.4%; RAM trống tối thiểu 3 561 MB.
  - JVM JMeter trung bình 21.8% một core, bộ nhớ gần như phẳng, nên load generator không phải nút thắt.
- **Ghi nhận, chưa kết luận nguyên nhân (để P06):** p95 tăng ở **mọi** label. Hiện tượng này đi song song với dữ liệu tích lũy: số đơn tăng từ ~14 200 lên ~56 500, và response của my-orders tăng từ 3.6 lên 17.8 KB.

### Skill
`soak_trend.py` (`35ea433`): tính theo cửa sổ, xu hướng p95/req/s, và bộ nhớ từ CSV monitor. Đã kiểm trên run Load (kết luận ổn định) và Stress (không ổn định); ca âm trả exit 2; các script cũ cho kết quả không đổi. Sửa lỗi R² trước khi commit. Bản trong skill và bản nộp đồng bộ.

### Lỗi của AI (`review/soak-ai-findings.md`)
- **K-F1:** chọn mức 150 VU từ số đo bậc 45 s ngắn, nên không phản ánh được độ bền theo thời gian.
- **K-F2:** lặp lại lỗi F4 (pipe output của `start.ps1` khi chạy dry-run).
- **K-F3:** R² của `soak_trend.py` bị sai khi các giá trị bằng nhau.

### Việc của sinh viên
`review/soak-human-review.md`, gồm K1–K7. Hai quyết định cần chú ý:
- **K5:** có chạy soak 100 VU hay không. Lệnh của tôi bị chặn, nên sinh viên tự chạy hoặc cấp quyền.
- **K6:** cách lưu `.jtl` 57.7 MB.

### Kích thước
- Thư mục soak: 59 MB, trong đó `.jtl` 57.7 MB (chưa commit) và `html-report` 3.2 MB.
- Toàn `results/` khoảng 112 MB nếu tính cả `.jtl` soak.

### Commit
- `8899f2a`: prompt P05 của chat A
- `aef3556`: log bổ sung P04
- `82cd93b`: thiết kế soak
- `35ea433`: skill thêm `soak_trend.py`
- `c4a47f3`: plan soak
- `8bb1dce`: run soak, chưa gồm `.jtl`
- `c6d686e`: docs
- commit AI log `EXEC-P05-001`

Script `run_official.ps1` có thêm `-RunName`; nằm ở `_tools/`, ngoài repo.

### Trạng thái SUT
Backend PID 22788, khởi động lại lúc 08:55:28, DB đã seed lại, sạch.

### AI log
`EXEC-P04-002`, `EXEC-P05-001` (partial).

Dừng sau P05.
