Vai trò: Chat thực hiện. Tiếp tục HW05 (P12). Phiên của bạn đã chạm giới hạn sử dụng ở cuối P11. Trạng thái A thấy: commit `167ebec` (P11: không video, critique AI soạn 281 từ, đề xuất review, `docs/pending-student.md` 13 mục) **chưa push**; còn thay đổi chưa commit: `README.md`, `ai-audit.md`, `pdf/*.pdf`, `ai-log/execution/chat-b/P11-prompt.txt` (untracked), và `docs/prompt-plan.md`, `docs/prompts/P11…` của A. Trước khi làm: kiểm các thay đổi dở đó, hoàn tất phần P11 còn thiếu (AI log `EXEC-P11-…` — ghi rõ gián đoạn do hết hạn mức, phần nào đã làm/chưa), commit.

**Sinh viên xác nhận (chat A, 2026-12-02), nguyên văn:** "ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi". Trả lời thêm qua câu hỏi của A:
- Điểm tự đánh giá tổng **090**, chia: Load **27**, Stress **18**, Spike **18**, Task 2 **10**, Task 3 **10**, Agent Skill **7**.
- K7: dùng **ngưỡng tuyệt đối 50 ms** — "~273 req/s (100 VU) giữ p95 ≤ 32 ms suốt 15 phút, 0 lỗi"; nói rõ theo tiêu chí tương đối 1,5× (K4) thì chưa đạt.
- Ảnh tool + Task Manager cùng khung cho Load/Stress/Spike: **không chụp** (chỉ có ảnh soak 100 VU do SV chụp; Load/Stress/Spike có CSV monitor).
- Họ tên/lớp: "ghi như các HW trước" — HW04 chỉ ghi **MSSV 23120229** (không họ tên, không lớp). Làm giống vậy.

Bước này (P12):
1. Thay mọi `[CHỜ SV…]` và `[AI đề xuất — chờ SV xác nhận]` trong tài liệu nộp theo xác nhận trên, theo cách HW04 đã làm (`HW04/ai-audit.md` dòng 71: ghi "sinh viên 23120229 xác nhận qua chat ngày … (nguyên văn …)"):
   - Checklist `review/soak-human-review.md` K1–K4, K7; `review/t2-human-review.md`; `review/t3-human-review.md`: cột Quyết định SV = "Chấp nhận" (K7 = "Chọn ngưỡng tuyệt đối 50 ms"), ghi chú "SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó…»". Mục E (lỗi SV tự phát hiện thêm): "Không có".
   - Nội dung gắn nhãn AI đề xuất: bỏ nhãn chờ, thêm (một lần ở đầu mỗi tài liệu hoặc ở mục khai báo) câu "Nội dung do AI soạn; sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02" — không xóa thông tin rằng AI soạn.
   - Report §8 kết luận endurance threshold theo K7 đã chọn; §ảnh: ghi "không chụp ảnh cùng khung cho Load/Stress/Spike — SV quyết định; thay bằng CSV monitor + ảnh soak".
   - `README.md` self-assessment: điền cột Self-Assessed 27/18/18/10/10/7, tổng 90 (ghi "do sinh viên chọn 2026-12-02"); giữ bảng gợi ý AI (79) để minh bạch.
   - `ai-audit.md`: thông tin SV = "MSSV 23120229" như HW04; xác nhận báo cáo/cam đoan: ghi xác nhận qua chat ngày 2026-12-02 (nguyên văn), **không** tạo chữ ký giả — ô Chữ ký ghi "Xác nhận qua chat 2026-12-02 (không có chữ ký tay)"; ngày ký AI-03 = 2026-12-02; checklist AI-05: chỉ tick mục có căn cứ trong bằng chứng, các mục "(SV tự tick)" ghi "SV xác nhận chung qua chat 2026-12-02" thay vì tự tick từng ô nếu không có căn cứ riêng.
   - `ai-critique.md`: bỏ nhãn chờ; dòng đầu ghi "Soạn bởi AI theo yêu cầu sinh viên; sinh viên 23120229 đã đọc và xác nhận qua chat 2026-12-02".
   - `submission-manifest.md`, `user-handoff.md`, `working-context.md`, `docs/pending-student.md` (chạy lại `list_pending.py` → kỳ vọng 0), `review/soak-ai-findings.md`, `docs/commit-hash-map.md`: cập nhật/khử nhãn chờ cho khớp; trong tệp lịch sử (prompt-plan, AI log nguyên văn, ai-draft, docs/prompts) **không sửa**.
2. Quét lại: `grep "CHỜ SV"` trong tài liệu nộp = 0 (ngoài tệp lịch sử/nguyên văn).
3. Render lại PDF + QA; tái tạo `git-log.txt`; tạo **bản nộp thật**: `python _tools/HW05/package_submission.py --grade 090 --final` → `HW05-submission/` (hoặc đúng thư mục script quy định theo HW04); kiểm QA gói (số tệp, ≤ 20 MB/tệp, `.jtl` nội dung thật, quét bí mật/tên người khác), SHA256.
4. Commit theo lượt; **không push** — báo commit để chat A push.
AI log: ID `EXEC-P12-…`; prompt do AI điều phối (chat A) soạn và gửi bằng SendMessage; ghi nguyên văn xác nhận của SV như trên (nguồn: chat A).
Checkpoint: số `[CHỜ SV]` trước/sau, tệp sửa, đường dẫn ZIP nộp + kích thước + SHA256, QA gói, commit cần push. Dừng sau P12.
