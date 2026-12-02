## Checkpoint P11 — không video, critique do AI soạn, đề xuất review (viết bù ở đầu P12)

**Gián đoạn:** phiên chat B chạm giới hạn sử dụng ở cuối P11 (2026-12-01). Tại thời điểm đó:

**Đã làm và đã commit** (`167ebec`):
- Ghi "Không nộp video — sinh viên quyết định 2026-12-01" kèm hệ quả §6 T1/§11/§7/§17 vào `report.md` §11, `README.md`, `submission-manifest.md` (R14, R20), `user-handoff.md`, `ai-audit.md`.
- `demo/*.md` gắn nhãn lưu trữ, không dùng.
- `ai-critique.md`: 281 từ (đếm bằng `_tools/HW04/count_words.py`), trả lời 3 câu §10 bằng lỗi có thật: Groovy/Java 24, chốt số trước khi đo, gating 15/16, misinterpretation Task 2, K4 "đã duyệt", autolink #44, H8. Phần thân được chép vào `report.md` §13.
- `report.md` §15 thêm Mandatory Disclosure (đề xuất AI).
- Các mục AI soạn được: điền, gắn nhãn `[AI đề xuất — chờ SV xác nhận]`.
- Checklist `soak/t2/t3-human-review.md`: thêm ghi chú "cột đề xuất là của AI"; **không** điền cột quyết định.
- `README.md`: bảng gợi ý điểm của AI (79/100, có lý do); cột Self-Assessed để trống.
- `docs/pending-student.md` (`_tools/HW05/list_pending.py`): **13** mục (trước: 43).

**Đã làm nhưng chưa commit** (commit ở đầu P12):
- `render_pdfs.py` thêm `blank_before_lists`. `python-markdown` cần dòng trống trước danh sách, nên danh sách trong critique và README bị dồn thành một đoạn.
- Sửa dòng đầu `README.md` và một dòng khai báo trong `ai-audit.md`.
- Render lại 5 PDF: report 13 trang, audit 7, critique 1, bug-report 7, README 3; 0 tràn lề, 0 link hỏng.

**Chưa làm** (gộp vào P12, vì P12 thay toàn bộ trạng thái chờ): tái tạo `git-log.txt`, ZIP xem trước, AI log EXEC-P11.

**Log:** EXEC-P11-001 (ghi ở đầu P12).
