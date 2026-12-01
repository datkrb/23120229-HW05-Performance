# Soak — AI sai/thiếu gì (P05)

Do AI (Claude Code, chat B, claude-opus-5-5) tự rà soát ngày 2026-12-01; **chỉ ghi điểm có thật** trong evidence. Không phải human review.

| # | Bản AI đầu / thao tác AI | Vấn đề | Bằng chứng | Đã xử lý | Nguyên nhân |
|---|---|---|---|---|---|
| K-F1 | P05-1 chọn 150 VU là "tải bền vững" vì ở Stress bậc 150 VU (45 s) có p95 24 ms, CPU 78% | Mức này **không bền vững 15 phút**: p95 26 → 267 ms, throughput 404 → 343 req/s. Bản AI đầu đã nêu rủi ro dữ liệu tích lũy (D2/D6) nhưng vẫn chọn mức từ số đo bậc ngắn 45 s, vốn không phản ánh tác động thời gian | `results/23120229_Soak_20261201/summary.md`; Stress bậc 150 VU chạy trên DB còn ít đơn | Kết quả được báo thật (không đổi định nghĩa cho "đẹp số"); đề xuất run 100 VU (K5) chờ sinh viên | Giới hạn model (suy từ đo ngắn sang độ bền dài) + đặc tính endpoint (dữ liệu tích lũy làm chậm dần) |
| K-F2 | Dry-run P05: gọi `reset_sut.ps1 … \| Out-Host` | Lệnh bọc treo vì pipe output `start.ps1` — **lặp lại lỗi F4** đã ghi ở Load (P02b–P02c) | `_tools/HW05/work/p05-dryrun/reset-before.txt` (dòng ghi chú cuối) | Dừng lệnh bọc; reset đã hoàn tất; chạy dry-run riêng. `run_official.ps1` không pipe nên run chính thức không bị | Giới hạn model (không áp bài học F4 vào lệnh soạn mới) |
| K-F3 | `soak_trend.py` bản đầu | Khi p95 các cửa sổ bằng nhau, R² trả 1.0 (sai — không xác định) | Kiểm trên run Load (`_tools/HW05/work/p05-skill-check/check.log`, dòng ST1 rồi dòng sửa) | Sửa trước khi commit skill (35ea433): trả `None` | Giới hạn model |
