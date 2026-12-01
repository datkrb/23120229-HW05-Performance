# Continuous Performance Testing (Task 3): bản AI đầu sai hoặc thiếu gì

Tổng hợp do AI (Claude Code, chat B, claude-opus-5-5, P07, 2026-12-01). File chỉ ghi **lỗi có thật** của bản AI đầu `ai-draft/cpt/P07-1-proposal.md`, phát hiện bằng demo trên dữ liệu thật (`evidence/cpt-demo/RESULTS.md`) hoặc bằng cách đọc mã SUT.

Đây là AI tự rà soát, **không phải** human review; sinh viên duyệt ở `review/t3-human-review.md`. Nguyên nhân được phân loại theo prompt / giới hạn model / đặc tính SUT-môi trường.

| # | Bản AI đầu | Vấn đề | Bằng chứng | Sửa ở đâu | Nguyên nhân |
|---|---|---|---|---|---|
| H1 | §2 gating: `backend/*.js` → RUN; tệp không khớp nhóm nào → RUN | Quá rộng: **15/16** thay đổi lịch sử bị cho chạy. Gồm cả PR chỉ đổi `backend/database.sqlite`, trong khi tệp này bị `DROP` và seed lại khi backend khởi động (`database.js` dòng 15–20, 117). Cũng chạy cả PR chỉ đổi test/script lẻ trong `backend/` không được `require`, và PR chỉ có thư mục bài làm | `evidence/cpt-demo/RESULTS.md` (a), cột DRAFT | `design/continuous-perf-testing.md` §2: runtime closure từ `server.js` → 10/16 RUN (trong đó 2 RUN thận trọng vì API cắt danh sách tệp) | Giới hạn model: suy luận theo tên thư mục thay vì đọc cách SUT nạp mã và dữ liệu |
| H2 | §4 sàn `--min-abs-ms 5` | Nhiễu giữa các run cùng hình tải, không đổi code, tới **+5 ms**. Cặp N1 chỉ qua vì điều kiện là "> 5" (3 label lệch đúng +5 ms). Cặp D1 bị gắn cờ `06` | `RESULTS.md` (c), cột "20% + 5 ms"; p95 theo cửa sổ ở (b) | §4: sàn 10 ms | Giới hạn model: chọn ngưỡng trước khi đo nhiễu (ngưỡng copy từ ví dụ trong skill) |
| H3 | §4 `--min-samples 20` | n = 20 thì p95 nearest-rank là giá trị lớn thứ 2; một mẫu ngoại lai đổi kết quả gate | Định nghĩa nearest-rank: ceil(0,95 × 20) = 19 | §4: ≥ 200 mẫu/label | Giới hạn model (giá trị mặc định của script, không xét lại cho gate CI) |
| H4 | §1 "Polling… giới hạn rate API (60 request/giờ không token)" khi nói về `git ls-remote` | `git ls-remote` qua HTTPS dùng giao thức git, không phải REST API, nên không tính vào hạn mức 60/giờ. Hạn mức chỉ áp cho REST API. Demo có gọi REST API: còn 42 sau lần gọi đầu, 28 sau 15 lần, và danh sách tệp bị cắt ở 100 | Log demo (rate remaining); PR 26, 27 có 100 tệp (cắt) | §1: tách rõ `ls-remote` với REST; lấy danh sách tệp bằng `git diff` | Giới hạn model (gộp hai cơ chế) |
| H5 | §5 baseline: cập nhật tự động mỗi run OK, so với trung vị 3 run | Thiếu chống trôi chậm: nhiều thay đổi, mỗi cái dưới ngưỡng, cộng dồn mà không bao giờ bị gắn cờ | Lập luận. Với ngưỡng 10 ms, 3 thay đổi +4 ms mỗi cái đều qua gate cuộn | §4–§5: thêm baseline neo theo release | Thiếu sót thiết kế |
| H6 | §2/§4 chỉ gate p95 ở L1 (DB mới seed) | Không bắt được suy giảm theo dữ liệu tích lũy, chính là vấn đề thật đã đo ở Soak (p95 +1,42 ms/phút ở 100 VU, +17,2 ở 150 VU). Cặp D2 cho thấy suy giảm này rất lớn so với ngưỡng | `results/soak-threshold.md`; `RESULTS.md` D2 | §4: gate L4 theo độ dốc (`soak_trend.py`) | Thiếu sót thiết kế (không gắn với kết quả P05) |
| H7 | §6 flow chart không có bước kiểm run hợp lệ | Run có lỗi JMeter hoặc máy bận bị đem so như run thật, gây báo động giả | So sánh hai flow chart | §3, §6: nút "Run hợp lệ?" + nhánh INVALID | Thiếu sót thiết kế |
| H8 | P07 demo: lưu nguyên danh sách tệp của 14 PR công khai vào `evidence/cpt-demo/upstream-prs.json` (+ `results.json`) | Đường dẫn chứa **tên riêng của sinh viên khác** (thư mục bài làm trên fork). Dữ liệu công khai, nhưng không cần cho mục đích demo, và đưa vào bài nộp là lan truyền thông tin cá nhân không cần thiết (mẫu AI-05 §2) | Phát hiện khi rà checklist riêng tư ở P08 | P08: ẩn danh bản evidence (`anonymize_cpt_evidence.py`, commit `27009e3`, hash cũ `58715b2`); quyết định gating không đổi. **P09 (SV quyết định):** viết lại lịch sử repo trước lần push đầu tiên (`_tools/HW05/p09_rewrite_history.py`). Quét mọi blob của mọi commit sau đó: 0 khớp. Bảng hash cũ → mới: `docs/commit-hash-map.md`. Script ẩn danh nay đọc token tên từ tệp cục bộ ngoài repo | Giới hạn model (chỉ bỏ trường tác giả, không xét tên trong đường dẫn) |

**Điểm bản đầu làm đúng, demo xác nhận:**
- Polling read-only thay vì webhook trên repo người khác.
- Reset SUT và so cùng cửa sổ pha. Cặp D1/D2 cho thấy đây là điều kiện bắt buộc.
- Ngưỡng % phải kèm sàn ms. Chỉ dùng % (20%) thì 3/3 cặp nhiễu bị gắn cờ cả 6 label.
- Xác nhận bằng chạy lại trước khi báo.
- Không tự nâng baseline khi có regression.
- Không tạo issue trên repo SUT.

**Hạn chế của chính lần review này:**
- Nhiễu giữa các run ước lượng từ 3 run khác plan hoặc thời điểm, không phải loạt run lặp chuẩn.
- Gating mới kiểm trên 16 thay đổi; đa số PR là bài làm của sinh viên khác trên fork, không phải phát triển SUT thật.
- Khối Mermaid chưa được kiểm bằng renderer Mermaid trên máy.
