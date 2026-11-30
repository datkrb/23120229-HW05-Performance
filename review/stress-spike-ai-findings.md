# Stress / Spike — AI sai/thiếu gì

Tổng hợp do AI (Claude Code, chat B thực hiện, claude-opus-5-5), **chỉ ghi lỗi có thật** trong lịch sử chỉnh sửa (`design/stress.md`, sau này `design/spike.md`) và evidence. AI tự rà soát, không phải human review; sinh viên đối chiếu, bổ sung, chịu trách nhiệm. Lỗi của thiết kế Load ở `review/load-ai-findings.md` (F1–F11). Phân loại nguyên nhân như tệp Load: prompt / giới hạn model / đặc tính endpoint-môi trường.

## Stress (P03a, 2026-11-30)

**Không phát hiện lỗi ở các bản AI đầu P03a** qua dry-run thu nhỏ (`evidence/dryrun/p03a-dryrun.md`): plan chạy 0 lỗi, lịch bậc đúng, neg-login cho 401→403 như thiết kế, hai kiểm tra âm bị bắt. Plan nộp = bản AI đầu (không có sửa sau dry-run). AI không dựng lỗi để có mục.

Ghi chú minh bạch (không tính là lỗi của bản AI đầu đã lưu):

- Trong lúc soạn (trước khi lưu bản AI đầu `.ai-draft.jmx`), AI nhận ra JMeter mặc định đánh dấu mẫu 4xx là lỗi nên đã thêm tùy chọn "Ignore Status" cho assertion của neg-login ngay trong bản đầu. Không có bằng chứng chạy cho phiên bản thiếu tùy chọn này.
- Những điểm **chưa kiểm** (có thể thành lỗi khi chạy thật, cần theo dõi ở run Stress chính thức): năng lực ~470 req/s là ngoại suy (P02b); laptop chưa chạy ở 400 VU với think 200–500 ms; JVM JMeter chưa được giám sát đúng (F3 của Load chưa sửa); Summary Report/dashboard gộp `S0`/`N` vào TOTAL (cùng loại F11 Load).

| # | Bước | Bản AI đầu nói/làm gì | Vấn đề | Bằng chứng | Đã sửa ở đâu / chưa | Nguyên nhân |
|---|---|---|---|---|---|---|
| — | P03a | (chưa có lỗi được xác nhận) | | | | |

## Spike (P03b)

Chưa thực hiện.
