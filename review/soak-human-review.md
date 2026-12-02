# Soak — Checklist human review cho sinh viên (23120229)

> **Ghi chú P11:** cột đề xuất/kết luận của AI trong bảng là **đề xuất AI**. Sinh viên chỉ cần ghi *Chấp nhận* hoặc *Sửa: …* vào cột của sinh viên; AI không điền cột quyết định.
>
> **P12:** các cột sinh viên được điền theo xác nhận chung của sinh viên (SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»); K7 theo lựa chọn riêng của sinh viên.

Lập bởi AI (Claude Code, chat B thực hiện) ngày 2026-12-01, bước P05. **Cột "Quyết định SV" và "Ghi chú SV" để trống cho sinh viên điền** — AI không điền thay. Sau khi sinh viên điền và commit, chat thực hiện áp dụng ở bước sau.

## Cần mở và kiểm gì

1. Thiết kế: `design/soak.md` (bản AI đầu `ai-draft/soak/P05-1-model.md`); plan `plans/23120229_Soak_20261201.jmx` (mở bằng JMeter GUI: 1 setUp, 1 Thread Group, không listener).
2. Kết quả: `results/23120229_Soak_20261201/summary.md` (bảng cửa sổ 60 s, xu hướng p95, bộ nhớ, CPU), `html-report/index.html` (Charts → Response Times Over Time, Throughput), `monitor-backend.csv`, `run-info.md`, `reset-*.txt`, `s6-watch.log`.
3. Script: `skills/api-performance-testing-jmeter/scripts/soak_trend.py` (lệnh tái lập trong `summary.md`).

Cột "Quyết định SV": `Chấp nhận`, `Sửa thành …` hoặc `Bỏ`.

## A. Quyết định

| # | Quyết định | Đề xuất AI / đã làm | Căn cứ | Rủi ro nếu chấp nhận | Quyết định SV | Ghi chú SV |
|---|---|---|---|---|---|---|
| K1 | Mức tải soak | 150 VU, think 200–500 ms (ước lượng ~418 req/s ≈ 76% của 546 req/s bậc 200 VU Stress); **đã chạy** | Số Stress thật: bậc 150 VU 417.6 req/s p95 24 ms CPU backend 78% | Kết quả: **không bền vững 15 phút** (p95 +17.2 ms/phút, throughput −7.6%) — mức này cao hơn ngưỡng bền vững | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| K2 | Thời lượng | ramp 60 s + giữ 840 s = 900 s (15 phút); phân tích [120, 900) s; **đã chạy** 911.2 s | Đề §6 T1 tr.5 (10–15 phút) | 15 phút ngắn hơn soak thực tế (AIF tr.7: giờ) | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| K3 | Listener | Không có trong plan soak; dùng `.jtl` + HTML dashboard lọc `S0` | Đề chỉ yêu cầu 3 loại listener cho Load/Stress/Spike | Không có "report view" listener riêng cho soak | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| K4 | Định nghĩa ổn định / ngưỡng | Ổn định = mọi cửa sổ 60 s error SUT < 1% + trung vị p95 nửa sau ≤ 1.5× nửa đầu + req/s nửa sau ≥ 95% nửa đầu; max stable RPS = req/s tb nếu ổn định, nếu không báo "ổn định tới t"; memory ceiling = Private/Working Set max + dốc MB/phút | Đề xuất AI (AIF tr.13 "no creep", tr.14 max stable load) | Ngưỡng 1.5× / 95% do AI chọn | Chấp nhận | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| K5 | Thêm một run ở mức thấp hơn để thu hẹp ngưỡng | **Đề xuất: 100 VU (~280 req/s), 15 phút**, cùng quy trình (`-Jvu=100`, thư mục `results/23120229_Soak_20261201-100vu`). AI đã thử khởi chạy nhưng **lệnh bị bộ phân loại quyền của Claude Code chặn** → chưa chạy | Cận đã đo: ổn định ở 49.5 req/s (Load), không ổn định ở ~388–404 req/s (soak 150 VU) | Mất thêm ~17 phút; nếu 100 VU vẫn suy giảm (do dữ liệu tích lũy) thì cần mức thấp hơn nữa | Cho chạy 100 VU | SV quyết định qua chat A 2026-12-01 (chat B ghi lại); SV đã tự chạy 2026-12-01 09:11–09:27 (`results/23120229_Soak_20261201-100vu/`) |
| K6 | Commit `.jtl` soak 57.7 MB | Chưa commit (vượt ~50 MB). Phương án: commit nguyên (GitHub cho tới 100 MB/tệp), hoặc Git LFS, hoặc chỉ đính kèm trong ZIP | Đề §11/§14 yêu cầu raw `.jtl` đầy đủ | Repo/ZIP nặng hơn | Dùng Git LFS | SV quyết định qua chat A 2026-12-01 (chat B ghi lại) |
| K7 | Kết luận báo cáo "endurance threshold" | **Cập nhật P05c:** theo K4, max stable RPS 15 phút **chưa chứng minh** ở 100 VU (p95 trung vị 15.5→25.5 ms = 1.65×, +1.42 ms/phút; req/s 274.6→272.2; 0 lỗi) lẫn 150 VU (p95 38→155.5 ms, +17.2 ms/phút; req/s 402.8→372.3). Cận: ~274.6 req/s ổn định ~6 phút, ~408 req/s ổn định ~3 phút, 49.5 req/s ổn định (Load). Nếu đọc theo ngưỡng tuyệt đối p95 ≤ 50 ms (Load #8): 100 VU giữ p95 ≤ 32 ms suốt 15 phút ở 273 req/s. Memory ceiling: Private 119.45 MB (150 VU, +0.84 MB/phút); 100 VU 113.05 MB (+0.48 MB/phút) | `results/soak-threshold.md` | Chọn cách đọc (K4 tương đối vs ngưỡng tuyệt đối) ảnh hưởng con số "endurance threshold" trong README | Chọn ngưỡng tuyệt đối 50 ms | SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |

## B. Ký xác nhận

| Mục | Sinh viên điền |
|---|---|
| Đã đọc thiết kế, kết quả soak, dashboard | Có — SV xác nhận qua chat A 2026-12-02: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi» |
| Lỗi AI bổ sung (nếu có) đã ghi vào `review/soak-ai-findings.md` | Không có lỗi bổ sung |
| Người review / ngày | MSSV 23120229 / 2026-12-02 (xác nhận qua chat) |
