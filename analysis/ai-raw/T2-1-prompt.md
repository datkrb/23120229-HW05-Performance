Mình đang làm bài kiểm thử hiệu năng (performance testing) cho backend API của một web bán hàng. Đã chạy xong 5 run bằng JMeter: Load, Stress, Spike và 2 run Soak (150 VU và 100 VU). Nhờ bạn phân tích kết quả giúp mình và đề xuất ngưỡng hiệu năng (SLO) cho hệ thống.

Toàn bộ dữ liệu nằm trong thư mục `D:/KI7/testing/_tools/HW05/work/p06-ai-input/`:
- `context.md`: mô tả máy, cách chạy và ý nghĩa các nhãn/cột. Đọc tệp này trước.
- 5 thư mục run, mỗi thư mục có tệp `.jtl` (kết quả thô của JMeter) và `monitor-backend.csv` (CPU/RAM của tiến trình backend).
- `plans/`: 4 tệp `.jmx` đã dùng để chạy.
- `sut/`: mã backend (`server.js`, `database.js`, `package.json`).

Yêu cầu:
- Chỉ dùng các tệp trong thư mục trên; không đọc chỗ khác trong ổ đĩa hay repo.
- Nếu cần viết script để tính (Python có sẵn), đặt script và tệp trung gian trong `D:/KI7/testing/_tools/HW05/work/p06-ai-work/`. Không sửa gì trong thư mục input.

Mình cần:
1. **Phân tích từng run:** throughput (req/s), thời gian phản hồi p50/p90/p95/p99 (và avg/max nếu có ích), tỉ lệ lỗi, theo từng endpoint và tổng. Thêm xu hướng theo thời gian trong run và tài nguyên backend (CPU, bộ nhớ).
2. **So sánh các run** với nhau.
3. **Điểm gãy / ngưỡng:** hệ thống chịu được đến mức tải nào, bắt đầu xấu đi ở đâu. Spike thì hồi phục ra sao; Soak thì có ổn định suốt thời gian chạy không.
4. **Đề xuất ngưỡng hiệu năng (SLO)** có số cụ thể (vd p95 ≤ … ms ở … req/s, lỗi ≤ …%), kèm lý do từ dữ liệu.
5. **Nêu rõ cách tính:** dùng công cụ/script nào, lọc dữ liệu thế nào, tính percentile ra sao, chia cửa sổ thời gian thế nào. Mình cần tái lập được.

Trả lời bằng tiếng Việt, dạng báo cáo Markdown, có bảng số liệu.
