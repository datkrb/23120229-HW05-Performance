Vai trò: Chat thực hiện. Tiếp tục HW05 (P11). A đã đối soát P10: **chấp nhận**; A đã push tới `fea4b2a` (repo public https://github.com/datkrb/23120229-HW05-Performance).

**Quyết định của sinh viên (chat A, 2026-12-01):**
- **Không làm video** (cả video demo kịch bản §6 T1/§11 và video demo skill §7). Chat A đã nói rõ với SV: dùng lại video/link HW04 là không được (bằng chứng giả), và thiếu video có rủi ro "thiếu tài liệu bắt buộc" (§17) + mất điểm skill demo. SV vẫn chọn không làm.
- **Critique và các mục `[CHỜ SV]`: "AI soạn, em duyệt"** — AI hoàn thiện nội dung và điền **đề xuất**, SV xác nhận sau. AI **không** ký thay, **không** tự quyết điểm tự đánh giá, **không** điền thay cột quyết định review của SV.

Bước này:
1. **Video**: ở `README.md`, `report.md`, `submission-manifest.md`, `user-handoff.md`, `ai-audit.md`: ghi trung thực "Không nộp video — sinh viên quyết định 2026-12-01", nêu hệ quả (yêu cầu §6 T1 video/§11 chưa đáp ứng; skill demo video §7 chưa có) — không ghi link giả, không xóa yêu cầu khỏi manifest (trạng thái "không nộp — SV quyết định"). Bỏ/đánh dấu lưu trữ kịch bản video trong `demo/` (giữ tệp, ghi chú "không dùng").
2. **Critique** `ai-critique.md`: hoàn thiện 200–300 từ dựa trên lỗi AI **có thật** (findings P02–P10, gồm autolink #44, Groovy/Java 24, gating 15/16, misinterpretation T2, H8 tên trong evidence), trả lời đủ 3 câu §10; đếm từ bằng script. Ghi đầu tệp: "Soạn bởi AI (Claude Code, chat thực hiện) theo yêu cầu sinh viên; sinh viên duyệt và chịu trách nhiệm — [CHỜ SV xác nhận]". Khai báo tương ứng trong ai-audit/disclosure.
3. **Các `[CHỜ SV]` còn lại**: với mỗi mục, phân loại và xử lý:
   - Nội dung AI có thể soạn (mô tả, tóm tắt, kết luận dựa trên dữ liệu): điền nội dung, kèm nhãn `[AI đề xuất — chờ SV xác nhận]`.
   - Quyết định review (K1–K4, K7, t2, t3): **không** điền cột "Quyết định SV"; thêm cột/ghi chú "Đề xuất AI" nếu chưa có, để SV chỉ cần ghi Chấp nhận/Sửa. Báo cáo dùng cách diễn đạt trung tính cho tới khi SV chọn (vd K7 trình bày cả hai cách đọc).
   - Chữ ký, ngày ký, cam đoan, điểm tự đánh giá: để trống, giữ `[CHỜ SV]`. Với self-assessment, thêm một bảng **gợi ý** của AI theo rubric §15 với lý do (tính đến việc không có video và ảnh "cùng khung" mới chỉ có ở soak), ghi rõ là gợi ý, cột Self-Assessed vẫn trống.
   - Tạo `docs/pending-student.md` liệt kê mọi `[CHỜ SV]` còn lại (tệp:dòng, việc cần làm) — mục tiêu ≤ 15 mục, đều là việc thật sự của SV.
4. Render lại PDF, QA bố cục; tái tạo `git-log.txt`; chạy ZIP xem trước `--grade 000` vào `_tools/HW05/work/p09-preview/` (không tạo bản nộp).
5. Commit; **không push** — báo để chat A push.
AI log: ID `EXEC-P11-…`; prompt do AI điều phối (chat A) soạn và gửi bằng SendMessage.
Checkpoint: số từ critique, số `[CHỜ SV]` trước/sau + danh sách còn lại, bảng gợi ý điểm, tệp sửa, ZIP xem trước (kích thước), commit cần push. Dừng sau P11.
