## Checkpoint P03a — Thiết kế + plan Stress (bản AI, chat B)

**Kết quả:** đã làm xong 4 lượt AI, mỗi lượt một commit:
- `022c07a`: mô hình tải
- `79c1072`: lockout
- `6c5c7f6`: lắp plan `plans/23120229_Stress_20261130.jmx`
- `15fe680`: dry-run, review và checklist cho sinh viên

Dry-run thu nhỏ **không lộ lỗi nào**, nên plan nộp giữ nguyên bản AI đầu và không cần commit `fix`. Load plan không đổi: sinh lại bằng builder cho cùng sha256 `a960d31e…`. Chưa chạy run Stress chính thức. Mọi đề xuất chờ sinh viên duyệt; phần review là AI tự kiểm, không phải human review.

### Bảng bậc Stress (mặc định; chỉnh bằng `-Js1..-Js6`, `-Jstep_s`, `-Jstep_ramp`, `-Jthink_*`)
Think-time Uniform 200 + [0, 300) ms (trung bình Z ≈ 0.35 s). Mỗi VU tạo khoảng `1/(Z+S)` ≈ **2.81 req/s**. Ở P02b công thức này đã khớp số đo trong vòng 5%; dry-run P03a đo được 2.7–2.85 req/s/VU.

| Pha | Thời gian (s) | VU tổng | req/s yêu cầu ≈ VU × 2.81 |
|---|---|---|---|
| Bậc 1 | 0–60 | 50 | 140 |
| Bậc 2 | 60–120 | 100 | 281 |
| Bậc 3 | 120–180 | 150 | 421 |
| Bậc 4 | 180–240 | 200 | 562 |
| Bậc 5 | 240–300 | 300 | 843 |
| Bậc 6 | 300–360 | 400 | 1 124 |
| Hạ tải | 360–420 | 50 | 140 |

- Mỗi bậc ramp 10 s. Đỉnh 400 VU nằm trong pool 600.
- Năng lực backend ngoại suy (P02b, **chưa kiểm**) khoảng 470 req/s, nên knee được kỳ vọng giữa bậc 3 và 4.
- Khi đã bão hòa, theo định luật Little: R ≈ N/X_max − Z, tức khoảng 0.29 s ở 300 VU và 0.50 s ở 400 VU. Vì vậy điểm gãy nhiều khả năng biểu hiện bằng latency tăng và throughput đứng, chưa chắc có lỗi.
- Bậc được hiện thực bằng 6 Thread Group chuẩn, delay và duration tính bằng `__jexl3` (không dùng plugin, không dùng Groovy).
- Tiêu chí điểm gãy lấy từ slide: error ≥ 1% (AIF tr.11), p95 ≥ 800 ms (AIF tr.9). Tiêu chí knee (p95 tăng ≥ 2× bậc trước, hoặc throughput tăng < 50% so với mức tăng VU) và tiêu chí phục hồi là đề xuất AI.
- Có điều kiện dừng sớm: CPU máy ≥ 95%, RAM trống < 1 GB, error ≥ 50%, hoặc chạy pin thì dừng bằng `stoptest.cmd`.

### Quyết định neg-login (chờ sinh viên, S7)
- **Đề xuất: có.** Đã lắp sẵn; mặc định tắt trong tệp (`neg_login=0`); đề xuất bật khi chạy run Stress chính thức (`-Jneg_login=1`).
- Cấu hình: 2 thread, 10 user riêng trong `data/neg_users.csv`, không trùng email nào với `users.csv` (đã kiểm). Label có tiền tố `N` để tách khỏi số liệu workflow.
- Mỗi vòng: 3 lần sai rồi 1 lần đúng. Assertion: lần sai phải trả 401 hoặc 403, không được 200; lần đúng sau đó phải trả 403. Có bật Ignore Status để mẫu 4xx không bị tính là lỗi.

### Dry-run (`evidence/dryrun/p03a-dryrun.md`, dữ liệu thô `_tools/HW05/work/p03a-dryrun/`)
- **Dương** (đã reset trước; các bậc 2/2/2/2/4/4 VU, mỗi bậc 20 s, `neg_login=1`):
  - 3 487 mẫu, **0 lỗi**, log 0 ERROR: 610 mẫu setUp `S0`, 109 mẫu `N`, 2 768 mẫu workflow.
  - Lịch đúng: 2 → 4 → 6 → 8 → 12 → 16 VU, rồi về 2 VU ở pha hạ tải.
- **Lockout:**
  - Lần đầu mỗi user, chuỗi mã là 401, 401, **403**, 403. Như vậy khóa xảy ra sau 2 lần sai, giống P00 (SRS kỳ vọng N3 vẫn 401).
  - Quy trình reset sau lockout đã chạy và ghi từng bước: trước reset login đúng mật khẩu trả 403; sau `reset_sut.ps1` và đăng ký lại thì trả 200 (`evidence/dryrun/p03a-reset-after-lockout.txt`).
- **Âm 1** (dữ liệu search sai cố ý): 154/391 lỗi bị bắt, có `failureMessage`.
- **Âm 2** (neg-login với "mật khẩu sai" thật ra là mật khẩu đúng): N1 trả 200, assertion `40[13]` bắt được 28 lỗi.

### Sửa
Không có sửa sau dry-run. Trong lúc soạn, trước khi lưu bản AI đầu, AI đã tự thêm Ignore Status cho assertion neg-login. Điều này ghi minh bạch trong `review/stress-spike-ai-findings.md`; không tính là lỗi vì không có bằng chứng chạy cho phiên bản thiếu nó.

### AI review (`review/stress-ai-review.md`)
**10/12 mục đạt, 2 mục mở:**
- **Mục 2:** chưa đo phần cứng ở đỉnh 400 VU.
- **Mục 8:** Summary Report ở cấp Test Plan và dashboard đều gộp mẫu `S0`/`N` vào TOTAL; cần lọc khi tạo dashboard.

`review/stress-spike-ai-findings.md` ghi nhận không có lỗi AI nào được xác nhận ở P03a, và liệt kê các điểm chưa kiểm.

### Checklist cho sinh viên
`HW05/review/stress-human-review.md`: quyết định S1–S8, mục mở S-O1 đến S-O4, cột của sinh viên để trống.

### Tệp tạo/sửa khác
- `plans/23120229_Stress_20261130.jmx`
- `ai-draft/stress/{P03a-1-model.md, P03a-2-lockout.md, 23120229_Stress_20261130.ai-draft.jmx}`
- `design/stress.md`
- `data/neg_users.csv`
- `evidence/dryrun/p03a-*`
- `working-context.md`
- `_tools/HW05/plan_builder.py` (thêm stress, neg-login, tùy chọn Ignore Status), `_tools/HW05/gen_load_data.py` (thêm `neg_users.csv`)

### Trạng thái SUT
Backend PID 12056, khởi động lại lúc 19:17:02 trong bước reset sau lockout. Sau đó hai dry-run âm đã thêm user và đơn hàng (gồm 600 user pool và một số email `perf_neg` bị trùng). Cần reset trước run chính thức.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P03a-001` (partial).

Dừng sau P03a. Spike là P03b.
