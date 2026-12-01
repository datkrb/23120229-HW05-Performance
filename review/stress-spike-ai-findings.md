# Stress / Spike — AI sai/thiếu gì

Tổng hợp do AI (Claude Code, chat B thực hiện, claude-opus-5-5), **chỉ ghi lỗi có thật** trong lịch sử chỉnh sửa (`design/stress.md`, `design/spike.md`) và evidence. AI tự rà soát, không phải human review; sinh viên đối chiếu, bổ sung, chịu trách nhiệm. Lỗi của thiết kế Load ở `review/load-ai-findings.md` (F1–F11). Phân loại nguyên nhân: prompt / giới hạn model / đặc tính endpoint-môi trường.

## Stress (P03a, 2026-11-30)

**Không phát hiện lỗi ở các bản AI đầu P03a** qua dry-run thu nhỏ (`evidence/dryrun/p03a-dryrun.md`): plan chạy 0 lỗi, lịch bậc đúng, neg-login cho 401→403 như thiết kế, hai kiểm tra âm bị bắt. Plan nộp = bản AI đầu. Lỗi G2 dưới đây (quy trình reset) thuộc thiết kế P03a-2 nhưng chỉ lộ ra ở dry-run Spike.

Ghi chú minh bạch (không tính là lỗi của bản AI đầu đã lưu): trong lúc soạn, trước khi lưu `.ai-draft.jmx` Stress, AI đã thêm "Ignore Status" cho assertion neg-login; không có bằng chứng chạy cho phiên bản thiếu tùy chọn này.

## Spike (P03b, 2026-11-30)

| # | Bước | Bản AI đầu nói/làm gì | Vấn đề | Bằng chứng | Đã sửa ở đâu / chưa | Nguyên nhân |
|---|---|---|---|---|---|---|
| G1 | P03b-1 §4 | Định nghĩa recovery dùng mốc cấu hình: đỉnh [SPIKE_START, SPIKE_START + SPIKE_HOLD) trên trục t tính từ mẫu workflow đầu; script `recovery_time.py` bản đầu chỉ nhận `--spike-start/--spike-end` | Trục t của `.jtl` lệch đồng hồ cấu hình Thread Group khoảng một think-time (mẫu workflow đầu đến sau timer) → đỉnh dry-run bắt đầu ở 38.4 s khi cấu hình 40 s; dùng mốc cấu hình làm lệch cửa sổ baseline/recovery 1–3 s (lớn hơn ở run thật với think nền 1–3 s) | `evidence/dryrun/p03b-check-steps.txt` (TG đỉnh 38.4 → 67.9 s) | Sửa: `recovery_time.py --peak-thread-prefix` lấy đầu/cuối đỉnh từ dữ liệu (skill fdc7e4b, bản nộp `skills/` đồng bộ); `design/spike.md` lịch sử. Kết quả cũ (R1 giả lập) không đổi | Giới hạn model (giả định trục thời gian của `.jtl` trùng thời gian cấu hình) |
| G2 | P03a-2 §5 bước 3, P03b-2 bước reset (2) | Quy trình reset sau run: "login đúng 1 user neg → **403** (vẫn khóa)" | Khóa ~180 s tính từ lần sai #2 đầu tiên và **không gia hạn** khi tiếp tục sai lúc đang khóa (P00); kiểm muộn hơn 180 s → 200. Dry-run Spike kiểm lúc 19:31:12, khóa đặt ~19:27:2x → 200 | `evidence/dryrun/p03b-reset-after.txt` dòng 3 và 6 | Sửa trong `design/spike.md` và `design/stress.md` (lịch sử): kiểm trong ~180 s hoặc dùng 403 trong `.jtl`; bước reset giữ nguyên | Đặc tính endpoint (khóa không gia hạn — đã đo P00 nhưng AI không áp vào quy trình) + giới hạn model |
| G3 | Ghi log | Record `EXEC-P03a-001` ghi P03a kết thúc "~19:30" | Sai: P03b bắt đầu 19:24:25 nên P03a kết thúc trước đó (lặp lại lỗi F10 của Load) | `_tools/HW05/work/p03b-start-time.txt` | Đính chính trong `EXEC-P03b-001` (mục `missing`); không sửa record cũ | Giới hạn model (ước lượng thời gian thay vì đọc đồng hồ) |

Điểm **chưa kiểm** (có thể thành lỗi ở run chính thức): năng lực ~470 req/s là ngoại suy; laptop chưa chạy 400 thread mới trong 5 s với think 200–500 ms; giám sát JVM JMeter chưa sửa (F3 Load).

## Đăng issue (P05c soạn, P05d phát hiện)

| # | Bước | Bản AI làm gì | Vấn đề | Bằng chứng | Đã sửa ở đâu / chưa | Nguyên nhân |
|---|---|---|---|---|---|---|
| G4 | P05c (body BC-P04-1), soát trước khi đăng ở P05d | AI viết "lần sai #2", "sai #1 → sai #2 → sai #3" trong body issue | Theo cú pháp GitHub Markdown, `#n` tự thành link sang issue #1, #2, #3 (không liên quan) và tạo sự kiện *cross-referenced* từ #44 trên dòng thời gian của chúng (2026-12-01T02:51:23Z). **Chat B phát hiện sau khi đăng** (P05d, nhìn ảnh chụp trang công khai). **Chat điều phối A đã đọc body trước khi đăng nhưng cũng không bắt được**; dry-run chỉ kiểm marker/ảnh/commit | `evidence/issues/issue-44.png` (link màu xanh); `evidence/issues/timeline-1-3-after-fix.json` | **Đã sửa** body #44 (chat A PATCH bằng `docs/issue-bodies/BC-P04-1.fix-autolink.md` lúc 02:58:45Z, sinh viên đồng ý; PATCH của chat B ngay sau đó trùng nội dung). Sự kiện cross-reference ở #1–#3 **vẫn còn**, không xóa được. Phòng lại: `publish_issues.py` kiểm `#số` ở `dry-run`/`publish` + lệnh `check-refs` (`evidence/issues/check-refs-p05e.txt`); thêm vào skill `references/review-checklist.md` và `scoping-and-state.md` (bản nộp `skills/` đồng bộ). **Bài học:** trước khi đăng lên nền tảng có autolink, kiểm `#\d` (và `@tên`) ngoài code bằng máy, vì người và AI đọc lướt đều bỏ sót | Đặc tính nền tảng (GitHub Markdown autolink) + giới hạn model (không lường trước; cả hai chat đều bỏ sót) |
