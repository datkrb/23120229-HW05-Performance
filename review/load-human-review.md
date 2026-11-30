# Load — Checklist human review cho sinh viên (23120229)

Lập bởi AI (Claude Code, chat B thực hiện) ngày 2026-11-30, bước P02d. **Các cột "Quyết định SV" và "Ghi chú SV" để trống cho sinh viên điền** — AI không điền thay. Sau khi sinh viên điền và commit tệp này, chat thực hiện sẽ áp dụng thay đổi vào `plans/`, `design/`, `data/` ở bước sau và ghi lịch sử chỉnh sửa (nhãn "theo quyết định của sinh viên"). Đề §6 T1 tr.4–5: sinh viên review, sửa và chịu trách nhiệm toàn bộ test plan.

## Cần mở và kiểm gì trước khi quyết định

1. **Mở plan bằng JMeter GUI:** `D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat` → File → Open → `HW05\plans\23120229_Load_20261130.jmx`. Xem cây phần tử: Test Plan (User Defined Variables), HTTP Request Defaults, setUp Thread Group (`S0 POST /api/register`), Thread Group `Load - 6-step shopping workflow` (3 CSV Data Set, timer, 6 sampler với assertion `A …`, extractor `X …`, script `P …`), listener `L Aggregate Report`. Không bấm Run trong GUI cho run chính thức (chạy non-GUI).
2. **Đọc thiết kế:** `design/workflow.md` (workflow, CSV, State & reset, rủi ro D1–D8), `design/load-parameters.md` (calibration + tham số), `design/assertions-listeners.md` (assertion, listener, lịch sử chỉnh sửa).
3. **Đọc bằng chứng:** `evidence/calibration/steps.md`, `evidence/dryrun/p02c-dryrun.md`, `evidence/dryrun/p02d-dryrun.md`; dashboard dry-run `_tools/HW05/work/p02d-dryrun/pos/dashboard/index.html`.
4. **Đọc AI tự rà soát:** `review/load-ai-findings.md` (11 lỗi thật AI đã mắc) và `review/load-ai-review-checklist.md` (12 mục checklist + điểm (a)–(e)). Bổ sung vào `load-ai-findings.md` nếu sinh viên thấy thêm lỗi AI bỏ sót.
5. **So bản AI đầu với bản hiện tại:** `ai-draft/load/` (P02a, P02b, P02c, `.ai-draft.jmx`) vs `design/`, `plans/`; diff `.jmx`: `evidence/dryrun/p02c-diff-aidraft-to-plan.txt`, `evidence/dryrun/p02d-diff-p02c-to-plan.txt`.

Cột "Quyết định SV": ghi `Chấp nhận`, `Sửa thành …` hoặc `Bỏ`.

## A. 13 quyết định thiết kế (đề xuất AI)

| # | Quyết định | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| 1 | Cỡ pool user | ~~300~~ → **600** (P02b đã nâng; xem `review/load-ai-findings.md` F2) | Pool ≥ VU đồng thời tối đa (đỉnh Spike sơ bộ 500); calibration | setUp đăng ký 600 user mỗi run (~2 s); nếu P03 chọn đỉnh > 600 phải sinh lại | | |
| 2 | Đăng nhập ở mọi vòng (mỗi vòng một user mới từ pool) | Có | Phủ auth-heavy liên tục; mỗi vòng = một phiên mua hàng | Tải login cao hơn thực tế nếu người dùng thật giữ phiên; số đơn mỗi user ít | | |
| 3 | Tỉ lệ từ khóa không kết quả | 4/18 ≈ 22% | Phủ nhánh empty state FR-05; probe P02a | Tỉ lệ là giả định, không có dữ liệu thật | | |
| 4 | Reset bằng restart backend trước mỗi run | Có (`_tools/HW05/reset_sut.ps1`) | Xóa lockout, dữ liệu tích lũy D1/D2/D6; P00 đo lockout 2 lần sai/~180 s | Restart cũng khởi động lại web/admin; mất mọi dữ liệu tay trong DB | | |
| 5 | Không dùng từ khóa chữ hoa có dấu (vd `BÀN PHÍM`) | Không dùng | `LIKE` SQLite chỉ không phân biệt hoa/thường với ASCII; SRS không nói rõ → chưa đủ oracle | Bỏ qua một hành vi có thể là bug tìm kiếm | | |
| 6 | Load: VU / ramp-up / hold | **100 VU, ramp 120 s, hold 300 s** (duration 420 s) | Bậc 100 VU đo được 49.8 req/s, p95 9 ms, 0 lỗi; AIF tr.7, tr.8, tr.11 | 100 VU không có nguồn nghiệp vụ (SRS không có số người dùng dự kiến); có thể chọn 200 VU (đã đo ổn định) | | |
| 7 | Think-time | Uniform Random Timer 1000 + [0, 2000) ms (1–3 s) trước mỗi request | AIF tr.18, tr.43 (người dùng thật có thời gian suy nghĩ) | Giả định của AI; think dài → tải thấp; think ngắn → gần Stress | | |
| 8 | Tiêu chí pass/fail Load | Error < 1% (AIF tr.11); p95 mỗi label < 800 ms (AIF tr.9); throughput ≥ 45 req/s trong hold, ổn định theo cửa sổ 30 s (đề xuất AI) | SRS không có NFR hiệu năng → mượn ví dụ slide | Ngưỡng 800 ms rất rộng so với p95 đo được ~10 ms → gần như chắc chắn pass, ít giá trị phát hiện | | |
| 9 | Pool 600 | (trùng #1 — giữ để khớp đánh số P02b) | — | — | | |
| 10 | Stress tăng tải bằng **giảm think-time** (vd 200–500 ms), đỉnh ~400 VU | Có (chi tiết P03) | Giữ think 1–3 s cần ~1000 VU mới gần bão hòa CPU backend (ngoại suy chưa kiểm) | Đổi think-time làm Stress khác "người dùng thật"; JMeter chung máy dễ thành nút thắt | | |
| 11 | Không dùng Duration Assertion | Không dùng; chống treo bằng response timeout 10 s | p95 là chỉ số tổng hợp; assertion từng mẫu trộn "chậm" vào "lỗi" | Mẫu rất chậm (< 10 s) không bị đánh dấu trong `.jtl` | | |
| 12 | Phân bổ listener 3 plan | Load = Aggregate Report; Stress = Summary Report; Spike = View Results Tree (chỉ lỗi) | Đề §6 T1 tr.4: 3 loại khác nhau; chi phí bộ nhớ | VRT ở Spike chỉ thấy lỗi, không thấy mẫu thành công | | |
| 13 | Khi một bước lỗi: `startnextloop` | Bỏ phần còn lại của vòng, sang vòng mới | Tránh lỗi dây chuyền sai nguyên nhân | Số mẫu từng label không bằng nhau; bước sau lỗi ít mẫu hơn | | |

## B. Mục AI review còn mở

| # | Mục | Đề xuất AI | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| H-O1 | Phiên bản Java chạy JMeter cho run chính thức | Giữ Java 24.0.1 (đã chạy ổn với plan hiện tại) **hoặc** dùng JetBrains Runtime 21.0.7 có sẵn trong IntelliJ qua `set JM_LAUNCH=…\jbr\bin\java.exe` (chưa thử) | F5/F6: Groovy 3.0.20 kèm JMeter 5.6.3 lỗi trên Java 24 với script phân giải lớp JDK; `load-ai-review-checklist.md` (c) | Java 24: script Groovy mới (P03) có thể lỗi lại, lỗi PostProcessor làm chết thread. JBR 21: phải chạy lại calibration/dry-run và cập nhật hardware report | | |
| H-O2 | HTML dashboard gộp mẫu setUp `S0` vào Total | Tạo dashboard chính thức với `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` | F11; thử ở `_tools/HW05/work/p02d-dryrun/pos/dashboard-filtered/` (Total 630 → 30 mẫu) | Dashboard không còn hiển thị thời gian setUp (vẫn có trong `.jtl`) | | |
| H-O3 | Ngày trong tên plan | Giữ `20261130` (ngày tạo plan) kể cả nếu run chính thức ở ngày khác | Đề: `{StudentID}_{ScenarioType}_{YYYYMMDD}` không nói rõ ngày tạo hay ngày chạy | TA có thể hiểu là ngày chạy | | |
| H-O4 | Guard `A price is integer` chưa thử âm thật | Chấp nhận thử dương (giá chuỗi + số); không sửa SUT để tạo giá sai | F9; `evidence/dryrun/p02d-dryrun.md` | Nếu regex sai cho dạng giá khác, guard có thể fail nhầm (dry-run chưa thấy) | | |
| H-O5 | Monitor tài nguyên JMeter bám nhầm launcher | Ở run chính thức tìm PID JVM bằng dòng lệnh chứa `ApacheJMeter.jar` (không phải tiến trình java đầu tiên) | F3 | Nếu không sửa, không có số CPU/RAM của JMeter để chứng minh load generator không phải nút thắt | | |
| H-O6 | Rủi ro BindException (cạn cổng client) | Không xử lý cho Load (100 VU chưa gặp); theo dõi ở P03 | Calibration: 3 lỗi ở ~200 VU | Nếu xuất hiện trong Load, error% có lỗi phía JMeter → phải tách khi báo cáo | | |

## C. Ký xác nhận

| Mục | Sinh viên điền |
|---|---|
| Đã mở plan bằng JMeter GUI và xem cây phần tử | |
| Đã đọc thiết kế, evidence và AI findings | |
| Lỗi AI bổ sung (nếu có) đã ghi vào `review/load-ai-findings.md` | |
| Người review / ngày | |
