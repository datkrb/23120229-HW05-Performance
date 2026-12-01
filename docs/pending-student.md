# Việc còn chờ sinh viên (`[CHỜ SV]`)

Sinh tự động lúc 2026-12-01T16:04:48+07:00 bằng `_tools/HW05/list_pending.py`, quét các tài liệu nộp (`report.md`, `README.md`, `ai-audit.md`, `ai-critique.md`, `bug-report.md`, `demo/*.md`). Chạy lại sau khi điền.

Theo quyết định của sinh viên ngày 2026-12-01:
- **Không nộp video** (cả video kịch bản và video skill). Đã ghi hệ quả ở `report.md` §11, `README.md`, `submission-manifest.md`.
- **"AI soạn, em duyệt":** mọi nội dung AI có thể soạn đã được điền, gắn nhãn `[AI đề xuất — chờ SV xác nhận]`. Bảng dưới chỉ còn việc mà AI **không** được làm thay: quyết định review, ảnh chụp của sinh viên, xác nhận, chữ ký, ngày ký, điểm tự đánh giá.

**Tổng: 13 mục.**

| # | Tệp:dòng | Nhãn | Việc cần làm |
|---|---|---|---|
| 1 | `report.md:5` | [CHỜ SV: họ tên, lớp] | Điền họ tên (in hoa) / lớp |
| 2 | `report.md:258` | [CHỜ SV: duyệt K1–K4 và chọn cách đọc K7 — `review/soak-human-review.md`] | Ghi Chấp nhận/Sửa cho K1–K4 và chọn cách đọc K7 ở `review/soak-human-review.md`, rồi sửa câu kết luận §8 nếu cần |
| 3 | `report.md:322` | [CHỜ SV: duyệt bảng misinterpretation và phân loại tối ưu — `review/t2-human-review.md`] | Ghi Chấp nhận/Sửa ở `review/t2-human-review.md` (mục A–D, F), thêm lỗi tự phát hiện ở mục E nếu có |
| 4 | `report.md:344` | [CHỜ SV: chụp ảnh cùng khung cho Load/Stress/Spike vào `evidence/runs/<plan>/` — `evidence/runs/README.md`] | Chụp ảnh tool + Task Manager cùng khung cho Load/Stress/Spike (checklist `evidence/runs/README.md`), hoặc ghi rõ không chụp |
| 5 | `report.md:396` | [CHỜ SV: duyệt mô hình CPT — `review/t3-human-review.md`] | Ghi Chấp nhận/Sửa ở `review/t3-human-review.md` (D1–D10, H1–H8, trade-off, mục E) |
| 6 | `README.md:17` | [CHỜ SV: điền cột Self-Assessed Grade; tổng điểm dùng cho tên ZIP `23120229_HW05_AI_Performance_<grade>.zip`] | Điền cột Self-Assessed Grade (bảng gợi ý của AI chỉ để tham khảo); điểm tổng dùng cho tên ZIP |
| 7 | `ai-audit.md:5` | [CHỜ SV: họ tên] | Điền họ tên (in hoa) / lớp |
| 8 | `ai-audit.md:7` | [CHỜ SV: lớp] | Điền lớp / khoá |
| 9 | `ai-audit.md:12` | [CHỜ SV: duyệt các mục còn lại và xác nhận báo cáo này] | Sau khi duyệt các checklist trên, xác nhận AI Audit |
| 10 | `ai-audit.md:122` | [CHỜ SV: xác nhận hoặc sửa đoạn cam đoan trên, rồi ký ở mục Chữ ký] | Đọc, sửa nếu cần và xác nhận đoạn Mandatory Disclosure; ký bảng Chữ ký cuối `ai-audit.md` |
| 11 | `ai-audit.md:137` | [CHỜ SV: ngày ký] | Ghi ngày ký biểu mẫu AI-03 |
| 12 | `ai-audit.md:147` | [CHỜ SV: tick các mục AI-05 còn trống] | Tự tick 6 mục "(SV tự tick)" của checklist AI-05 nếu đúng với mình |
| 13 | `ai-critique.md:3` | [CHỜ SV xác nhận] | Đọc AI Critique 281 từ do AI soạn; xác nhận (xóa nhãn) hoặc sửa |

Ngoài ra (không có nhãn): bảng **Chữ ký** cuối `ai-audit.md` để trống cho sinh viên ký.

Sau khi xong: báo chat A để tạo bản nộp: `python _tools/HW05/package_submission.py --grade NNN --final`. Script từ chối nếu còn `[CHỜ SV]` trong tài liệu nộp.
