# AI Critique — HW05 (đề §10, 200–300 từ)

> **Soạn bởi AI (Claude Code, chat thực hiện) theo yêu cầu sinh viên; sinh viên 23120229 đã đọc và xác nhận qua chat 2026-12-02 và chịu trách nhiệm.**
>
> Sinh viên chọn cách "AI soạn, em duyệt" (chat A ghi nhận ngày 2026-12-01). Nội dung chỉ dựa trên lỗi có thật đã ghi trong `review/*-ai-findings.md` và `analysis/T2-*.md`. Việc dùng AI cho phần này được khai báo trong `ai-audit.md` (EXEC-P11, mẫu AI-03).
>
> Số từ phần thân (đếm bằng `python -I _tools/HW04/count_words.py HW05/ai-critique.md`): **281**.

<!-- critique-start -->
**AI sai, thiên lệch hoặc thiếu ở đâu?**
- *Plan Load:* bản đầu dùng Groovy `JsonSlurper` trên Java 24, nên mọi mẫu tìm kiếm thất bại. Một lỗi trong PostProcessor còn làm chết thread, khiến run trông như "0 lỗi" mà gần như không có tải.
- *Chốt số trước khi đo:* pool 300 user nhỏ hơn đỉnh 500 VU; mức soak 150 VU suy ra từ một bậc Stress dài 45 giây; luật chọn commit để chạy cho 15/16 thay đổi RUN; sàn 5 ms của gate trùng đúng mức nhiễu giữa các run.
- *Phân tích:* subagent tính số đúng 26/35 nhóm, nhưng vẫn nói "hàng đợi tăng không giới hạn" trong mô hình đóng chỉ có 300 VU, và hứa `NODE_ENV=production` nhanh hơn vài phần trăm.
- *Thiên lệch:* AI ghi tiêu chí soak là "đã duyệt" khi sinh viên chưa điền.
- *Thiếu sót về dữ liệu:* body issue #44 có `#n` nên tự liên kết sang issue khác, và lọt qua cả AI điều phối. Evidence của Task 3 chứa tên sinh viên khác, buộc phải viết lại lịch sử git.

**Vì sao không bắt được?**
- Đọc lướt không thấy hành vi của nền tảng: Groovy, pipe PowerShell, GitHub Markdown.
- AI tin vào giả định của chính mình, nên không kiểm nếu không bị buộc chạy thật.
- AI nhầm việc AI khác chấp nhận checkpoint với quyết định của con người.

**Nguyên tắc rút ra:**
- AI soạn và tính; người đặt mục tiêu và phán xét.
- Mọi con số phải tái lập được từ raw `.jtl`, mọi plan phải chạy thử, và mọi thứ đăng công khai phải qua kiểm tự động, kể cả dữ liệu cá nhân của người khác.
<!-- critique-end -->
