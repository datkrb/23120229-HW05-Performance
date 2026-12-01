# Human review — Task 3 (Continuous Performance Testing)

> **Ghi chú P11:** cột đề xuất/kết luận của AI trong bảng là **đề xuất AI**. Sinh viên chỉ cần ghi *Chấp nhận* hoặc *Sửa: …* vào cột của sinh viên; AI không điền cột quyết định.

**Sinh viên điền.** AI (chat B) chỉ tạo khung, không điền các cột của sinh viên.

Nguồn cần đọc:
- Bản nộp: `design/continuous-perf-testing.md`, flow chart `design/cpt-flow.png`.
- Bản AI đầu: `ai-draft/cpt/P07-1-proposal.md`.
- Lỗi của bản AI đầu: `review/cpt-ai-findings.md`.
- Demo: `evidence/cpt-demo/RESULTS.md`. Tái lập bằng `python -I -X utf8 _tools/HW05/cpt_simulate.py`.

Cột "Đồng ý SV": ghi **Có / Không / Một phần**.

## A. Quyết định thiết kế

| # | Quyết định | Căn cứ | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|---|
| D1 | Theo dõi bằng polling `git ls-remote` 15 phút (read-only), không dùng webhook | Repo SUT của người khác, không có quyền | | | |
| D2 | Gating theo runtime closure từ `server.js` + `package*.json` + cấu hình chạy; còn lại SKIP có ghi lý do | Demo: 10/16 RUN (bản đầu 15/16) | | | |
| D3 | Thiếu danh sách tệp (API cắt) thì RUN thận trọng | PR 26, 27 | | | |
| D4 | Mức L1 (mỗi thay đổi, ~4 phút), L2 (nightly khi `main` đổi), L3 (tuần hoặc khi deps/DB đổi), L4 (soak trước release) | Thời lượng run thật | | | |
| D5 | Baseline = trung vị 3 run L1 đã chấp nhận + baseline neo theo release | Chống trôi chậm (H5) | | | |
| D6 | Ngưỡng > 20% **và** > 10 ms, ≥ 200 mẫu/label | Nhiễu giữa các run tới +5 ms (N1–N4); bản đầu dùng 5 ms / 20 mẫu | | | |
| D7 | Xác nhận: chạy lại L1, chỉ báo khi 2/2 REGRESSION cùng label | Giảm báo động giả | | | |
| D8 | Gate L4 theo độ dốc p95 (`soak_trend.py`) | L1 không thấy suy giảm theo dữ liệu (D2, issue #45) | | | |
| D9 | Chỉ tự động chạy `main`; PR chạy tay nếu không có sandbox | Mã PR lạ không tin cậy | | | |
| D10 | Flow chart PNG vẽ bằng SVG cùng nội dung Mermaid; khối Mermaid chưa kiểm bằng renderer | Không cài gói mới | | | |

## B. Lỗi bản AI đầu (H1–H7, `review/cpt-ai-findings.md`)

| # | Tóm tắt | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|
| H1 | Gating quá rộng (`backend/*.js`, không khớp → RUN) | | | |
| H2 | Sàn 5 ms bằng đúng nhiễu đo được | | | |
| H3 | `min-samples` 20 quá thấp | | | |
| H4 | Gộp `git ls-remote` với hạn mức REST API | | | |
| H5 | Thiếu baseline neo (trôi chậm) | | | |
| H6 | Không gate suy giảm theo dữ liệu (soak) | | | |
| H7 | Flow chart thiếu bước kiểm run hợp lệ | | | |

## C. Trade-off

| Khía cạnh | Lựa chọn của AI | Đồng ý SV | Ghi chú SV |
|---|---|---|---|
| Chi phí máy | Gating + L2 chỉ khi `main` đổi (~8–16 phút/tháng theo lịch sử) | | |
| False alarm và bỏ sót | 20% + 10 ms + xác nhận; không thấy regression < 10 ms | | |
| Tính đại diện | Laptop chỉ dùng để so tương đối giữa các commit | | |
| Bảo mật | Runner không có credential, không ghi lên repo SUT | | |

## D. Sinh viên bổ sung

| # | Nội dung (thiếu sót / ý tưởng / lỗi khác) | Ghi chú |
|---|---|---|
| SV1 | | |
| SV2 | | |

## E. Quyết định

- Có cài `@mermaid-js/mermaid-cli` để kiểm khối Mermaid không? (Có / Không):
- Có chạy loạt L1 lặp 3 lần (~12 phút) để đo nhiễu chuẩn không? (Có / Không):
