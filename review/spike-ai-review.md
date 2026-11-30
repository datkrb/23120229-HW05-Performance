# Spike — AI review theo checklist của skill (P03b lượt 4)

AI review (Claude Code, chat B, claude-opus-5-5, 2026-11-30) plan `plans/23120229_Spike_20261130.jmx` (= bản AI đầu, commit 920a62d) theo `_tools/skills/api-performance-testing-jmeter/references/review-checklist.md`. **Không phải human review.** Bằng chứng: tên phần tử (`testname`) và `evidence/dryrun/p03b-dryrun.md`.

Kết quả: **11/12 mục đạt, 1 mục mở** (mục 2 — laptop chưa đo khi tạo 400 thread trong 5 s với think 200–500 ms). Plan không cần sửa sau dry-run; 2 sửa nằm ở **cách đo** (script recovery, skill fdc7e4b) và **quy trình reset** (`design/spike.md`, `design/stress.md` lịch sử chỉnh sửa).

| # | Mục checklist | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Ramp-up / think-time phi thực tế | Đạt (giá trị chờ SV) | Nền: ramp `BASE_RAMP=30`, think Load 1–3 s; đỉnh: ramp `SPIKE_RAMP=5` (AIF tr.7 "instant (10s)"), think `PEAK_THINK_MS=200` + `PEAK_THINK_JITTER_MS=300` — lý giải req/s ở `design/spike.md` [P03b-1] §2 |
| 2 | VU vượt pool user hoặc phần cứng | **Mở** | Pool: 100 + 400 = 500 ≤ 600 — đạt. Phần cứng: dry-run chỉ 16 thread; chưa đo 400 thread mới trong 5 s (~80 login/s) + ~1 170 req/s yêu cầu; BindException đã thấy ở ~200 VU (P02b) |
| 3 | Thiếu/sai correlation | Đạt | Cùng workflow Load (sau sửa P02d); dry-run 1 189 mẫu workflow 0 lỗi |
| 4 | Assertion yếu | Đạt | Cùng assertion Load; âm `neg-vrt`: 74 lỗi bị bắt có `failureMessage` |
| 5 | CSV sharing/recycle sai | Đạt | TG nền + TG đỉnh dùng `shareMode.all` (chung con trỏ, 500 ≤ 600); setUp `shareMode.group` + `stopThread` |
| 6 | Lockout / negative login làm bẩn run | Đạt | Neg-login tách pool/label, mặc định tắt (đề xuất giữ tắt ở Spike); reset trước/sau có ghi bước (`p03b-reset-before.txt`, `p03b-reset-after.txt`) |
| 7 | Listener nặng trong run tải | Đạt | `L View Results Tree (errors only)` (`error_logging=true`): dương → tệp chỉ header; âm → đúng 74 mẫu lỗi, không mẫu thành công (`p03b-check-vrt.txt`) |
| 8 | setUp/tearDown lẫn vào số liệu | Đạt | VRT chỉ giữ lỗi nên không nhận `S0`/`N` thành công; dashboard tạo với `sample_filter` → chỉ 6 label workflow; phân tích loại `S0`/`N` bằng `--exclude-prefix` |
| 9 | Đường dẫn tuyệt đối | Đạt | grep 0 kết quả; `${DATA}` tương đối |
| 10 | Hình tải khớp loại test | Đạt | Nền → đỉnh (ramp 5 s) → nền; lịch xác nhận ở `p03b-check-steps.txt` (4 → 16 → 4 thread ở dry-run thu nhỏ) — AIF tr.7, tr.13 |
| 11 | Tên tệp đúng quy ước | Đạt | `23120229_Spike_20261130.jmx` |
| 12 | XML / chạy được | Đạt | 2 lượt non-GUI log 0 ERROR; Load/Stress sinh lại trùng sha256 |

## Điểm thêm của Spike

| Điểm | Đánh giá |
|---|---|
| Thời điểm đỉnh theo cấu hình vs dữ liệu | Trục t của `.jtl` lệch cấu hình TG ~một think-time (38.4 s vs 40 s) → recovery đo bằng `--peak-thread-prefix` (đã sửa trong skill) |
| Recovery ở dry-run = 2.1 s, đỉnh không suy giảm | Tải dry-run quá nhỏ (16 thread) để quá tải — chỉ chứng minh công thức; giá trị thật đo ở run P04 |
| Độ phân giải recovery = cửa sổ 10 s | Có thể đổi `--window 5` ở run thật nếu đủ mẫu |
| Một đỉnh | Đủ đo phục hồi; muốn kiểm lặp lại thì chạy lại (sau reset) |
| Kiểm "còn khóa" sau run | Phải làm trong ~180 s sau lần khóa đầu (lần sai khi đang khóa không gia hạn) — đã sửa quy trình |
