# Checklist human review plan JMeter do AI tạo

Chạy trên **bản AI đầu** (đã lưu ở `ai-draft/`) và ghi kết quả vào bảng:

| # | Vấn đề | Bằng chứng trong .jmx (element/thuộc tính) | Sửa | Vì sao AI sai |
|---|---|---|---|---|

Cột "Vì sao AI sai" chọn một hoặc nhiều: **prompt** (thiếu ngữ cảnh: không đưa contract/baseline/lockout), **giới hạn model** (đoán tên trường, chép số mẫu từ tài liệu, XML không hợp lệ), **đặc tính endpoint** (hành vi lệch spec chỉ thấy khi probe). Giữ diff (`git diff ai-draft/x.jmx x.jmx` hoặc bảng trước/sau).

## Các mục kiểm

1. **Ramp-up / think-time phi thực tế**
   - Ramp-up 0–1 s cho Load (trừ Spike); không có timer → robot bắn liên tục (AIF tr.18, tr.43).
   - Think-time quá lớn khiến tải thực tế gần bằng 0; quá nhỏ biến Load thành Stress. Tính tải dự kiến ≈ VU / (thời gian một vòng).
2. **Số VU vượt pool user hoặc phần cứng**
   - Thread > số dòng CSV users với `recycle=true` → hai VU chung tài khoản → token/giỏ chung, lockout chéo.
   - VU vài nghìn chép từ slide (slide cho production) trên laptop chung máy JMeter → đo giới hạn của JMeter chứ không phải SUT.
3. **Thiếu/sai correlation**
   - Token hardcode hoặc không trích; JSONPath sai tên trường; không có default value để phát hiện trích hỏng; dùng id cố định thay vì id từ response.
4. **Assertion yếu**
   - Chỉ kiểm 200 (API có thể trả 200 kèm `{}` hoặc lỗi trong body). Cần kiểm nội dung: token có, id khớp, orderId có, lịch sử chứa đơn mới.
   - Response Assertion test_type sai (equals vs contains vs substring).
5. **CSV sharing/recycle sai**
   - `shareMode` per-thread khiến mọi VU đọc cùng dòng đầu; `stopThread` không hợp với vòng lặp; đường dẫn tuyệt đối; thiếu `ignoreFirstLine`/`variableNames` khớp header.
6. **Lockout / negative login làm bẩn run**
   - Sampler đăng nhập sai trộn trong workflow chính; không có user riêng cho negative; không có bước reset giữa run.
7. **Listener nặng trong run tải**
   - View Results Tree / Graph Results bật ghi toàn bộ response khi chạy hàng nghìn sample → tốn RAM/CPU của load generator. Khi chạy non-GUI, kết quả lấy từ `-l`; listener để "Errors only" hoặc tắt.
8. **setUp/tearDown lẫn vào số liệu**
   - Sampler đăng ký trong setUp có label giống workflow, hoặc không có tiền tố để loại (`--exclude-prefix`). Dashboard Total vẫn tính chúng — ghi chú khi báo số.
9. **Đường dẫn tuyệt đối / giá trị máy cục bộ**
   - `C:\Users\...` trong CSV filename hay output; host/port không tham số hóa.
10. **Loại test không khớp hình tải**
    - Stress không tăng quá điểm bão hòa; Spike ramp dài như Load; Soak ngắn hơn yêu cầu đề.
11. **Tên tệp không đúng quy ước** đề yêu cầu; ngày trong tên không phải ngày tạo/chạy thật.
12. **XML hỏng / thuộc tính sai phiên bản** — mở thử bằng `jmeter -n -t x.jmx` với 1 VU ngắn; lỗi load plan phải sửa trước review khác.

## Kiểm sau sửa

- Chạy 1 VU ngắn: 0 lỗi, mọi assertion pass, `.jtl` có đủ label.
- Chạy lại `jtl_stats.py` thấy đúng số label và không có setUp trong bảng.
- Commit bản sửa riêng với commit bản AI đầu để diff thật.
