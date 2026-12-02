## Checkpoint P12 — áp xác nhận của sinh viên, bản nộp cuối

### Hoàn tất P11 sau gián đoạn

Commit `24810db`:
- `checkpoint-P11.md` và EXEC-P11-001 ghi rõ phiên chạm giới hạn sử dụng ở cuối P11, cùng phần đã làm và chưa làm.
- Commit các thay đổi dở: `README.md`, `ai-audit.md`, 5 PDF render lại sau khi sửa lỗi danh sách gạch đầu dòng.

### Xác nhận của sinh viên

Nguồn: chat A, 2026-12-02. Nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi».

| Hạng mục | Lựa chọn của sinh viên |
|---|---|
| Điểm tự đánh giá | 27 / 18 / 18 / 10 / 10 / 7, tổng **090** |
| K7 | Ngưỡng tuyệt đối 50 ms |
| Ảnh cùng khung Load/Stress/Spike | Không chụp |
| Họ tên / lớp | Chỉ ghi MSSV 23120229, như HW04 |

### Nhãn chờ: 13 `[CHỜ SV]` (+ 9 nhãn `[AI đề xuất — chờ SV xác nhận]`) → **0**

Quét bằng `_tools/HW05/list_pending.py`; `docs/pending-student.md` ghi "Tổng: 0 mục". Các chỗ còn khớp chữ "chờ SV" đều nằm trong câu trích nguyên văn của sinh viên, hoặc trong tệp lịch sử/nguyên văn (AI log, `ai-draft/`, `docs/prompts/`, `docs/prompt-plan.md`, message commit trong `docs/commit-hash-map.md`). Các tệp đó không sửa.

### Tệp sửa

Script `_tools/HW05/work/p12_confirm.py` dừng giữa chừng ở checklist t2 vì bộ điền bảng đổi khoảng trắng; phần còn lại chạy bằng `p12_confirm_cont.py`. Commit `e124e13`.

- `report.md`:
  - Bảng đầu: MSSV, trạng thái review "đã duyệt toàn bộ" kèm nguyên văn xác nhận.
  - §3: dòng P05/P06/P07.
  - §8: kết luận endurance theo K7 — **≈ 273 req/s (100 VU) giữ p95 ≤ 32 ms suốt 15 phút, 0 lỗi**; theo K4 1.5× chưa đạt.
  - §9: tiêu chí soak đã chọn.
  - §11: không chụp ảnh cùng khung, thay bằng CSV monitor + ảnh soak.
  - §12, §13, §15: kết luận soak, critique đã xác nhận, Mandatory Disclosure.
- `README.md`: cột Self-Assessed 27/18/18/10/10/7, tổng **90**, ghi "do sinh viên chọn ngày 2026-12-02"; giữ bảng gợi ý AI (79); endurance theo K7.
- `ai-audit.md`:
  - Thông tin SV: "MSSV 23120229" (như HW trước); Human review **confirmed** kèm nguyên văn.
  - Mandatory Disclosure: xác nhận qua chat, không có chữ ký tay.
  - AI-03: ngày 2026-12-02.
  - AI-05: các mục "SV xác nhận chung qua chat 2026-12-02", **không** tick thay.
  - Bảng Chữ ký: "Xác nhận qua chat 2026-12-02 (không có chữ ký tay)".
  - Bảng audit tái tạo, có thêm EXEC-P09…P12.
- `ai-critique.md`: dòng đầu ghi "Soạn bởi AI theo yêu cầu sinh viên; sinh viên 23120229 đã đọc và xác nhận qua chat 2026-12-02".
- Checklist `review/soak-human-review.md`:
  - K1–K4: Chấp nhận; K7: "Chọn ngưỡng tuyệt đối 50 ms".
  - Mục ký: MSSV / 2026-12-02 (xác nhận qua chat).
- Checklist `review/t2-human-review.md`: mọi hàng "Có (chấp nhận)"; mục E "Không có"; mục F: chọn ngưỡng tuyệt đối, O1 là đề xuất chính.
- Checklist `review/t3-human-review.md`: mọi hàng chấp nhận; mục D "Không có bổ sung"; mục E: không cài mermaid-cli, không chạy thêm L1 (chấp nhận hiện trạng).
- `review/soak-ai-findings.md`, `user-handoff.md` (đã xong toàn bộ), `submission-manifest.md` (R09, R13, R16–R19, R21–R23, R25, R27–R30), `docs/pending-student.md`.

### PDF, git-log, gói nộp

- Render lại 5 PDF, QA không tràn lề.
- `git-log.txt` tái tạo.
- **Bản nộp:** `python _tools/HW05/package_submission.py --grade 90 --final` → `D:/KI7/testing/HW05-submission/23120229_HW05_AI_Performance_090.zip`.
  - Kích thước, SHA256 và QA ghi trong `HW05-submission/package-qa.json` và `SHA256SUMS.txt`, và được báo lại trong tin nhắn cuối P12.
  - Chạy thử trước ở chế độ xem trước (điểm 090): 18.27 MB, 980 tệp, 1 tệp upload; 0 link hỏng, 0 bí mật, 0 email cá nhân, 0 tên sinh viên khác, 0 con trỏ LFS, 0 nhãn chờ.

**Log:** EXEC-P12-001. Không push.
