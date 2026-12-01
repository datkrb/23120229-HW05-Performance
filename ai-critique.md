# AI Critique — HW05 (đề §10, 200–300 từ)

> **Bản nháp do AI soạn; sinh viên phải tự viết lại/chỉnh và chịu trách nhiệm.** Người soạn: Claude Code (chat B, `claude-opus-5-5`), bước P08, 2026-12-01. Nội dung chỉ dựa trên lỗi có thật đã ghi trong `review/*-ai-findings.md` và `analysis/T2-*.md`. Đây **không** phải bài sinh viên viết. [CHỜ SV: viết lại bằng lời của mình]
>
> Số từ phần thân (giữa hai mốc, đếm bằng `python -I _tools/HW04/count_words.py HW05/ai-critique.md`): **295**.

<!-- critique-start -->
AI sai nhiều nhất ở những chỗ chỉ lộ ra khi chạy thật hoặc khi đối chiếu với dữ liệu. Plan Load đầu tiên dùng Groovy `JsonSlurper` trên Java 24, nên mọi mẫu tìm kiếm thất bại. Tệ hơn, một lỗi trong PostProcessor làm chết thread, khiến run trông như "0 lỗi" nhưng gần như không có tải. AI cũng thường chốt con số trước khi đo: pool 300 user nhỏ hơn đỉnh 500 VU, mức soak 150 VU suy ra từ một bậc Stress dài 45 giây, sàn 5 ms của gate CPT trùng đúng mức nhiễu giữa các run. Khi phân tích kết quả, subagent tính số chính xác: 26 trên 35 nhóm claim khớp raw `.jtl`. Nhưng nó vẫn diễn giải vượt dữ liệu, ví dụ nói "hàng đợi tăng không giới hạn" trong mô hình đóng chỉ có 300 VU, và đề xuất `NODE_ENV=production` nhanh hơn "vài phần trăm" cho một API chỉ trả JSON. AI cũng thiên lệch về phía kết luận đẹp: nó ghi tiêu chí soak là "đã duyệt" trong khi sinh viên chưa điền. Lỗi autolink `#n` trong issue #44 lọt qua cả AI soạn lẫn AI điều phối đã đọc body trước khi đăng.

Vì sao không bắt được? Đọc lướt không thấy được hành vi của nền tảng: Groovy, pipe PowerShell, GitHub Markdown. AI lại tự tin vào giả định của chính nó, nên không kiểm lại nếu không bị buộc phải chạy.

Nguyên tắc rút ra: AI soạn và tính, còn người đặt mục tiêu và phán xét. Mọi con số phải tái lập được từ dữ liệu thô bằng lệnh ghi sẵn, mọi plan phải chạy thử trước khi tin, và mọi thứ đăng công khai phải qua một bước kiểm tự động.
<!-- critique-end -->
