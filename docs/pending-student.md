# Việc còn chờ sinh viên

Sinh tự động lúc 2026-12-02T08:23:51+07:00 bằng `_tools/HW05/list_pending.py`, quét các tài liệu nộp (`report.md`, `README.md`, `ai-audit.md`, `ai-critique.md`, `bug-report.md`, `demo/*.md`). Chạy lại sau khi điền.

Theo quyết định của sinh viên ngày 2026-12-01:
- **Không nộp video** (cả video kịch bản và video skill). Đã ghi hệ quả ở `report.md` §11, `README.md`, `submission-manifest.md`.
- **"AI soạn, em duyệt":** AI soạn nội dung; ngày 2026-12-02 sinh viên 23120229 đọc và xác nhận qua chat A (nguyên văn «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»), chọn K7 = ngưỡng tuyệt đối 50 ms, điểm tự đánh giá 090, không chụp ảnh cùng khung Load/Stress/Spike.

**Tổng: 0 mục.**

| # | Tệp:dòng | Nhãn | Việc cần làm |
|---|---|---|---|

Bảng **Chữ ký** cuối `ai-audit.md`: ghi "Xác nhận qua chat 2026-12-02 (không có chữ ký tay)".

Sau khi xong: báo chat A để tạo bản nộp: `python _tools/HW05/package_submission.py --grade NNN --final`. Script từ chối nếu tài liệu nộp còn nhãn chờ.
