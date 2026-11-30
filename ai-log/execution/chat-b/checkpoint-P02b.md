## Checkpoint P02b — tham số Load từ calibration (bản AI, chat B)

**Kết quả:** đã chạy calibration thật, 5 bậc từ 25 đến 300 VU. Tới 300 VU vẫn **chưa thấy điểm gãy**: lỗi do SUT bằng 0, p95 tổng chỉ tăng từ 8 lên 11 ms. Từ số đo đó, AI đề xuất tham số Load và đỉnh sơ bộ cho Stress/Spike, nâng pool user lên **600**. Commit `689bef0` `design(load): load parameters from calibration (AI draft P02b)`. Chưa viết `.jmx` nộp. Mọi đề xuất đang chờ sinh viên duyệt; phần review trong tài liệu là AI tự kiểm.

### Tệp tạo/sửa
- `HW05/ai-draft/load/P02b-parameters.md`: bản AI đầu nguyên văn, sha256 `5294f081…60eb`.
- `HW05/design/load-parameters.md`: bản làm việc, hiện trùng bản AI.
- `HW05/design/workflow.md`: sửa chú thích "P02d" thành "P02c" ở §1 bước 2, D4, §5; ghi pool 600 vào Lịch sử chỉnh sửa. Bản `ai-draft` của P02a giữ nguyên.
- `HW05/data/users.csv`: từ 300 lên 600 dòng. `git diff` chỉ có dòng thêm, 300 dòng đầu không đổi.
- `HW05/evidence/calibration/`: `README.md`, `reset-log.txt`, `steps.md`, `stats-window30.md`.
- `HW05/working-context.md`: thêm dòng trạng thái P02b.
- `_tools/HW05/work/p02b-calibration/`:
  - plan tạm: `gen_calib_jmx.py`, `p02b_calibration.jmx`, `dry_check.jmx` cùng `dry-run/` (2 VU, 0 lỗi)
  - `calib_steps.py`
  - `run/`: `calibration.jtl`, `dashboard/`, `backend-monitor.csv`, `machine-cpu.csv`, `jmeter-console.txt`, `jmeter.log`, `reset-log.txt`, `steps.md`, `stats.json`
- AI log: `P02b-prompt.txt` (trùng `docs/prompts/P02b-LOAD-PARAMETERS.md`), `checkpoint-P02b.md`, record `EXEC-P02b-001`.

### Reset trước calibration (`reset-log.txt`)
Các bước chạy lúc 17:57–17:59:
1. Kiểm không còn JMeter nào chạy.
2. `stop.ps1`; cổng 3000 đóng.
3. `start.ps1`; backend PID 17540, DB seed lại.
4. `GET /api/products` trả 5 sản phẩm.
5. 17:59:12 bắt đầu JMeter.

Lệnh bọc `start.ps1` bị treo vì bắt output qua pipe, nên tôi đã dừng nó; các server vẫn chạy bình thường. Việc này có ghi trong log.

### Bảng calibration theo bậc
Think time Uniform 1000 + [0, 2000) ms; mỗi bậc đo trong cửa sổ 45 s sau ramp. Đơn vị p95 là ms. CPU backend tính theo % của một core.

| VU | req/s | err% | p95 tổng | login | search | detail | cart | checkout | my-orders | CPU backend avg/max | Private MB max | CPU máy avg/max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 25 | 12.2 | 0 | 8 | 6 | 6 | 5 | 5 | 10 | 6 | 5.1/16.3 | 68.1 | 5.5/16.5 |
| 50 | 24.8 | 0 | 8 | 7 | 6 | 6 | 5 | 10 | 6 | 5.8/17.1 | 96.1 | 3.8/10.3 |
| 100 | 49.8 | 0 | 9 | 9 | 8 | 7 | 5 | 10 | 8 | 12.2/31.6 | 98.8 | 4.7/9.6 |
| 200 | 99.1 | 0.07 | 10 | 10 | 9 | 9 | 5 | 12 | 9 | 18.2/58.7 | 101.6 | 8.2/19.6 |
| 300 | 142.5 | 0 | 11 | 11 | 11 | 11 | 7 | 13 | 11 | 30.4/78.5 | 102.8 | 14.1/49.6 |

- Toàn run: 19 188 mẫu workflow, cộng 300 mẫu setUp đều đạt.
- 3 lỗi đều là `java.net.BindException: Address already in use` phía JMeter (Windows cạn cổng client). SUT không trả lỗi nào.
- Throughput tăng tuyến tính, khoảng 0.48 req/s mỗi VU.
- Ngoại suy thô: CPU backend bão hòa một core ở khoảng 450–500 req/s, tương đương ~1000 VU với think time này. Chưa kiểm chứng.

### Tham số Load đề xuất (lý do tóm tắt)
- **VU 100:** đúng bậc đã đo ổn định, 49.8 req/s, p95 9 ms. Bằng khoảng 10% năng lực ngoại suy. SRS không cho số người dùng dự kiến.
- **Ramp-up 120 s, hold 300 s:** ramp dần như ví dụ "gradual 2m, hold 5m" ở AIF tr.7, 8, 11. Pha hold cho khoảng 15 000 mẫu.
- **Duration 420 s, loops vô hạn,** closed model. Không thêm pacing.
- **Think time:** Uniform Random Timer 1–3 s (trung bình 2 s), áp trước mỗi request. Theo AIF tr.18, 43. Đây là giả định về người dùng thật, chờ sinh viên duyệt.
- **Tải mục tiêu:** khoảng 48–50 req/s, tương đương ~8 đơn/s.
- **Tiêu chí sơ bộ:** SRS không có yêu cầu hiệu năng, nên các ngưỡng lấy từ slide hoặc là đề xuất AI:
  - Lấy từ slide: error < 1% (AIF tr.11); p95 mỗi label < 800 ms (AIF tr.9).
  - Đề xuất AI: throughput ≥ 45 req/s trong pha hold; ổn định theo cửa sổ 30 s; lỗi phía load generator tính riêng; so p95 với calibration chỉ để tham khảo.

### Đỉnh sơ bộ Stress/Spike và cỡ pool
- **Stress:** khoảng 400 VU với think time giảm còn 200–500 ms. Nếu giữ think time của Load thì cần khoảng 1000 VU, vượt pool và dễ cạn cổng client. Chi tiết để P03.
- **Spike:** nền 100 VU, tăng lên 500 VU trong khoảng 10 s, giữ ~60 s, rồi về lại 100 VU để đo phục hồi.
- **Pool:** 600 = 1.2 × 500. Đã sinh lại bằng `gen_load_data.py --users 600`.

### Giới hạn
- JMeter chạy chung máy với SUT; CPU máy trung bình tối đa 14% trong calibration.
- Lỗi BindException phía client sẽ tăng ở Stress. Không sửa cấu hình hệ điều hành.
- Chưa kiểm trạng thái pin/sạc khi chạy.
- Dữ liệu tích lũy trong run: giỏ hàng (D2) và my-orders (D6).
- Chỉ chạy một lần, chưa đánh giá nhiễu giữa các lần chạy.
- **Monitor riêng cho JMeter bám nhầm tiến trình java launcher**, nên đã loại; chỉ còn số CPU tổng của máy.

### Trạng thái SUT
Backend PID 17540 vẫn chạy (khởi động lại lúc 17:57). DB còn 300 user calibration và các đơn hàng của run calibration; cần reset trước run chính thức.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P02b-001` (partial).

Dừng sau P02b, chờ prompt tiếp theo.
