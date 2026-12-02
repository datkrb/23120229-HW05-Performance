# Human review — Task 3 (Continuous Performance Testing)

> **Ghi chú P11:** cột đề xuất/kết luận của AI trong bảng là **đề xuất AI**. Sinh viên chỉ cần ghi *Chấp nhận* hoặc *Sửa: …* vào cột của sinh viên; AI không điền cột quyết định.
>
> **P12:** các cột sinh viên được điền theo xác nhận chung của sinh viên (SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»); K7 theo lựa chọn riêng của sinh viên.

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
| D1 | Theo dõi bằng polling `git ls-remote` 15 phút (read-only), không dùng webhook | Repo SUT của người khác, không có quyền | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D2 | Gating theo runtime closure từ `server.js` + `package*.json` + cấu hình chạy; còn lại SKIP có ghi lý do | Demo: 10/16 RUN (bản đầu 15/16) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D3 | Thiếu danh sách tệp (API cắt) thì RUN thận trọng | PR 26, 27 | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D4 | Mức L1 (mỗi thay đổi, ~4 phút), L2 (nightly khi `main` đổi), L3 (tuần hoặc khi deps/DB đổi), L4 (soak trước release) | Thời lượng run thật | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D5 | Baseline = trung vị 3 run L1 đã chấp nhận + baseline neo theo release | Chống trôi chậm (H5) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D6 | Ngưỡng > 20% **và** > 10 ms, ≥ 200 mẫu/label | Nhiễu giữa các run tới +5 ms (N1–N4); bản đầu dùng 5 ms / 20 mẫu | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D7 | Xác nhận: chạy lại L1, chỉ báo khi 2/2 REGRESSION cùng label | Giảm báo động giả | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D8 | Gate L4 theo độ dốc p95 (`soak_trend.py`) | L1 không thấy suy giảm theo dữ liệu (D2, issue #45) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D9 | Chỉ tự động chạy `main`; PR chạy tay nếu không có sandbox | Mã PR lạ không tin cậy | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| D10 | Flow chart PNG vẽ bằng SVG cùng nội dung Mermaid; khối Mermaid chưa kiểm bằng renderer | Không cài gói mới | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## B. Lỗi bản AI đầu (H1–H7, `review/cpt-ai-findings.md`)

| # | Tóm tắt | Đồng ý SV | Sửa | Ghi chú SV |
|---|---|---|---|---|
| H1 | Gating quá rộng (`backend/*.js`, không khớp → RUN) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H2 | Sàn 5 ms bằng đúng nhiễu đo được | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H3 | `min-samples` 20 quá thấp | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H4 | Gộp `git ls-remote` với hạn mức REST API | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H5 | Thiếu baseline neo (trôi chậm) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H6 | Không gate suy giảm theo dữ liệu (soak) | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| H7 | Flow chart thiếu bước kiểm run hợp lệ | Có (chấp nhận) | — | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## C. Trade-off

| Khía cạnh | Lựa chọn của AI | Đồng ý SV | Ghi chú SV |
|---|---|---|---|
| Chi phí máy | Gating + L2 chỉ khi `main` đổi (~8–16 phút/tháng theo lịch sử) | Có (chấp nhận) | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| False alarm và bỏ sót | 20% + 10 ms + xác nhận; không thấy regression < 10 ms | Có (chấp nhận) | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| Tính đại diện | Laptop chỉ dùng để so tương đối giữa các commit | Có (chấp nhận) | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| Bảo mật | Runner không có credential, không ghi lên repo SUT | Có (chấp nhận) | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## D. Sinh viên bổ sung

| # | Nội dung (thiếu sót / ý tưởng / lỗi khác) | Ghi chú |
|---|---|---|
| SV1 | Không có bổ sung (2026-12-02) | — |

## E. Quyết định

- Có cài `@mermaid-js/mermaid-cli` để kiểm khối Mermaid không? (Có / Không): **Không** — chấp nhận hiện trạng như báo cáo (PNG vẽ bằng script; Mermaid chưa kiểm bằng renderer)
- Có chạy loạt L1 lặp 3 lần (~12 phút) để đo nhiễu chuẩn không? (Có / Không): **Không** — chấp nhận hiện trạng như báo cáo
