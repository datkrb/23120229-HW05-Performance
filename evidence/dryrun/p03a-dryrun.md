# P03a — Dry-run thu nhỏ plan Stress (không phải run nộp)

Plan `plans/23120229_Stress_20261130.jmx` (= bản AI đầu, commit 6c5c7f6 — không cần sửa sau dry-run); JMeter 5.6.3 non-GUI, Java 24.0.1; 2026-11-30 19:13–19:20 (+07:00). Thô: `_tools/HW05/work/p03a-dryrun/`.

| Lượt | Reset | Tham số | Kết quả | Kết luận |
|---|---|---|---|---|
| pos | trước: `reset-before.txt` (backend PID 22540, 19:13:52, 5 SP) | `-Js1=2 -Js2=2 -Js3=2 -Js4=2 -Js5=4 -Js6=4 -Jstep_s=20 -Jstep_ramp=3 -Jneg_login=1`; dữ liệu mặc định `../data` | 3 487 mẫu, **0 lỗi**, log 0 ERROR; 610 `S0` (600 + 10 neg), 109 `N*`, 2 768 workflow đủ 6 label; dashboard tạo được | **Dương: đạt** |
| lịch bậc | — | cửa sổ 10 s (`p03a-check-steps.txt`) | threads workflow đang chạy: 2 (0–20 s) → 4 (20–40) → 6 (40–60) → 8 (60–80) → 12 (80–100) → 16 (100–120) → **2** (120–140, pha hạ tải); TG bậc k bắt đầu ≈ (k−1)×20 s, bậc 2–6 dừng ≈ 120 s, bậc 1 chạy tới 140 s | **Lịch đúng thiết kế** |
| req/s | — | | đo 2.7–2.85 req/s mỗi VU ở cửa sổ ổn định vs ước lượng `1/(Z+S)` = 2.81 (Z = 0.35 s) | **Công thức khớp** |
| neg-login | — | `neg_login=1`, 2 thread, 10 user neg | lần đầu mỗi user: N1 **401**, N2 **401**, N3 **403**, N4 **403**; lần sau (còn khóa): đều 403; mọi mẫu `success=true` (Ignore Status + assertion `40[13]` / `403`) | Lockout xảy ra trong run; xác nhận khóa sau **2** lần sai (SRS: 3) |
| reset sau lockout | sau: `p03a-reset-after-lockout.txt` | | trước reset login đúng `perf_neg01` → **403**; `reset_sut.ps1` (PID 12056, 19:17:02, 5 SP); đăng ký lại + login đúng → **200** | **Quy trình reset có ghi bước: đạt** |
| neg-search | không (user riêng) | `-Js1=2`, các bậc khác 0, `step_s=10`, dữ liệu âm `p02c-dryrun/data-neg` | 391 mẫu, 154 lỗi: search `iPhone` "expected [] … non-empty array" (78), detail `/999` "text expected to contain /"name"…/" (76) | **Âm: assertion bắt lỗi** |
| neg-login âm | không | `-Js1=1`, `neg_login=1`, `neg_threads=1`, `neg_wrong_password` = mật khẩu đúng (`data-neg-login/`) | 838 mẫu, 28 lỗi: N1 trả **200** → "code expected to match /40[13]/" | **Âm: assertion neg-login bắt đăng nhập sai mà lại thành công** |

Số liệu dương (loại `S0`, `N`; `jtl_stats.py`): 2 768 mẫu, p95 tổng 6 ms, error 0% — chỉ để kiểm cấu trúc, tải rất nhẹ (≤ 16 VU).
