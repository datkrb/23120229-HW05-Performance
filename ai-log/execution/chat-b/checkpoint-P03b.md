## Checkpoint P03b — Thiết kế + plan Spike (bản AI, chat B)

**Kết quả:** đã lắp plan `plans/23120229_Spike_20261130.jmx`. Plan nộp giữ nguyên bản AI đầu (commit `920a62d`), vì dry-run không lộ lỗi nào trong plan. Dry-run lộ **2 lỗi thật ở cách đo và quy trình**, đã sửa (G1, G2). Thêm script `recovery_time.py` vào skill. Load và Stress không đổi: sha256 vẫn `a960d31e…` và `d2fe8e8b…`. Chưa chạy run Spike chính thức. Phần review là AI tự kiểm, không phải human review; mọi quyết định chờ sinh viên duyệt.

### Các pha Spike (mặc định; chỉnh bằng `-Jbase_vu -Jpeak_vu -Jspike_start -Jspike_ramp -Jspike_hold -Jrecovery_s -Jpeak_think_*`)
| Pha | Thời gian (s) | VU | Think | req/s ước lượng |
|---|---|---|---|---|
| Nền, lên tải | 0–30 | 0 → 100 (ramp 30 s) | 1–3 s (như Load) | → ~48 |
| Nền ổn định (baseline) | 30–120 | 100 | 1–3 s | ~48 (100 × 0.48, theo calibration) |
| Đỉnh | 120–180 | 100 + 400 (ramp 5 s) | nền 1–3 s; đỉnh 200–500 ms | ~48 + 400 × 2.81 ≈ 1 170 yêu cầu, tức khoảng 2.5× năng lực ngoại suy ~470 req/s (**chưa kiểm**) |
| Về nền, quan sát phục hồi | 180–300 | 100 | 1–3 s | ~48 |

Chỉ dùng một đỉnh. Nếu giữ think như Load ở đỉnh thì chỉ được khoảng 240 req/s, tức ~51% năng lực, không có gì để phục hồi; vì vậy đề xuất giảm think ở đỉnh (quyết định P3, chờ sinh viên).

### Định nghĩa recovery (`recovery_time.py`)
1. **Baseline:** p95 và error% trong cửa sổ nền ổn định trước đỉnh.
2. **Ngưỡng phục hồi:**
   - p95 ≤ max(2 × p95_base, p95_base + 10 ms)
   - error ≤ err_base + 1 điểm %
3. **Recovery time** = t_rec − t_end, trong đó t_rec là đầu chuỗi 3 cửa sổ 10 s liên tiếp đều đạt ngưỡng. Nếu không có chuỗi nào, kết quả là "không phục hồi trong thời gian quan sát".
4. **Mốc đỉnh lấy từ dữ liệu** (`--peak-thread-prefix`), không lấy từ cấu hình (sửa G1).

### Pass/fail đề xuất
- error < 1% (AIF tr.11, 13)
- recovery ≤ 60 s (đề xuất AI)
- backend không chết
- p95 trong đỉnh chỉ ghi nhận, không dùng làm tiêu chí fail

### Dry-run (`evidence/dryrun/p03b-dryrun.md`)
- **Dương** (đã reset trước; 4 VU nền, đỉnh +12, 120 s, `neg_login=1`):
  - 1 893 mẫu, **0 lỗi**, log 0 ERROR.
  - Lịch đúng: 4 → 16 → 4 thread.
  - Tệp VRT chỉ có header, tức không giữ mẫu thành công.
  - Dashboard lọc bằng `sample_filter` chỉ còn 6 label workflow.
  - Recovery tính được: 2.1 s. Tải quá nhỏ nên đỉnh không suy giảm; con số chỉ chứng minh công thức chạy.
- **Âm** (dữ liệu search sai cố ý): 74/197 lỗi. Tệp VRT có **đúng 74 dòng, tất cả `success=false`**, trùng tập mẫu lỗi trong `.jtl`.
- **Lockout:** N3 trả 403 sau 2 lần sai. Reset sau run đã ghi đủ bước (sau reset và đăng ký lại, login trả 200).

### Grep listener của 3 plan
- Load: `StatVisualizer` (Aggregate)
- Stress: `SummaryReport`
- Spike: `ViewResultsFullVisualizer` với `error_logging=true`

Mỗi plan có đúng 1 listener (`evidence/dryrun/p03b-grep-listeners.txt`).

### Sửa (AI tự sửa)
- **G1** (`fdc7e4b`, skill + bản nộp `skills/` đồng bộ): trục t của `.jtl` lệch so với cấu hình Thread Group khoảng một think-time (đỉnh bắt đầu ở 38.4 s thay vì 40 s). Đã thêm `--peak-thread-prefix` để lấy mốc đỉnh từ dữ liệu, và làm tròn kết quả. Các kiểm tra cũ R1, T1, T4 vẫn ra cùng kết quả; R6, R7 là kiểm tra âm mới.
- **G2** (`00be143`, `design/spike.md` + `design/stress.md`): quy trình reset kỳ vọng "login đúng user neg → 403" nhưng thực tế trả 200. Lý do: khóa 180 s không được gia hạn khi sai tiếp trong lúc đang khóa, mà bước kiểm lại diễn ra muộn hơn 180 s. Đã sửa quy trình: kiểm trong vòng ~180 s, hoặc dùng bằng chứng 403 trong `.jtl`.
- **G3:** record `EXEC-P03a-001` ghi giờ kết thúc "~19:30" là sai; P03a thực tế xong trước 19:24:25. Đã đính chính trong record P03b.

### AI review
`review/spike-ai-review.md`: **11/12 mục đạt, 1 mục mở**. Mục mở là chưa đo laptop khi tạo 400 thread trong 5 s.

### Đường dẫn cho sinh viên
- **`HW05/review/README.md`:** chỉ mục 3 checklist, thứ tự nên đọc, và các quyết định chung (Java, pool, think-time, neg-login, sample_filter, ngưỡng, ngày trong tên plan, giám sát JVM).
- `review/spike-human-review.md`: quyết định P1–P8 và mục mở P-O1, P-O2.

### Commit
- `0809a04`, `42381bd`: design (lượt 1, 2)
- `341fad1`: skill thêm `recovery_time.py`
- `920a62d`: test (lắp plan)
- `fdc7e4b`, `00be143`: fix
- `108f2be`: review
- commit AI log `EXEC-P03b-001`

### Trạng thái SUT
Backend PID 4764, khởi động lại lúc 19:31:18. DB còn user `perf_neg01` được đăng ký lại ở bước kiểm reset. Cần reset trước run chính thức.

### AI log
`HW05/ai-log/execution/chat-b/prompt_log.jsonl` (+ `.md`), record `EXEC-P03b-001` (partial).

Dừng sau P03b.
