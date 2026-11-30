# P03b — Dry-run thu nhỏ plan Spike (không phải run nộp)

Plan `plans/23120229_Spike_20261130.jmx` (= bản AI đầu, commit 920a62d — không sửa plan sau dry-run); JMeter 5.6.3 non-GUI, Java 24.0.1; 2026-11-30 19:26–19:32 (+07:00). Thô: `_tools/HW05/work/p03b-dryrun/`.

| Lượt | Reset | Tham số | Kết quả | Kết luận |
|---|---|---|---|---|
| pos | trước: `p03b-reset-before.txt` (backend PID 7988, 19:27:02, 5 SP) | `-Jbase_vu=4 -Jbase_ramp=5 -Jspike_start=40 -Jpeak_vu=12 -Jspike_ramp=2 -Jspike_hold=30 -Jrecovery_s=50 -Jneg_login=1 -Jlistener_file=…` + `-e -o` với `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` | 1 893 mẫu, **0 lỗi**, log 0 ERROR; 610 `S0`, 94 `N`, 1 189 workflow | **Dương: đạt** |
| lịch | — | `p03b-check-steps.txt` (cửa sổ 10 s) | threads workflow: 4 (0–30 s) → **16** (40–70 s) → 4 (70–120 s); TG đỉnh hoạt động 38.4 → 67.9 s (trục t tính từ mẫu workflow đầu); req/s 1.8–2.1 ở nền, 29–35 ở đỉnh | **Lịch nền → đỉnh → nền đúng**; trục `.jtl` lệch cấu hình ~1.6 s (xem sửa) |
| VRT dương | — | `pos/vrt-errors.csv` | 1 dòng (chỉ header) — không giữ mẫu thành công nào | **Đạt** |
| dashboard | — | sample_filter | `statistics.json` chỉ có 6 label workflow + Total (không `S0`, `N`) | **Đạt** |
| recovery | — | `recovery_time.py --exclude-prefix S0 --exclude-prefix N --baseline 20 38 --peak-thread-prefix "Spike peak"` (`p03b-recovery.md`) | baseline p95 7 ms; ngưỡng ≤ 17 ms; đỉnh [38.4, 67.9) s p95 7 ms; **recovery 2.1 s** (độ phân giải 10 s) — tải dry-run quá nhỏ để quá tải, chỉ chứng minh công thức tính được | **Tính được** |
| neg-login | — | `neg_login=1` | N1 401×10 / 403×14, N3 403×23, N4 403×23 — khóa sau 2 lần sai | Như Stress |
| reset sau | sau: `p03b-reset-after.txt` | | bước 3 (login đúng user neg trước reset) trả **200**, không phải 403 như dự kiến: khóa đã hết 180 s và không được gia hạn bởi các lần sai khi đang khóa → sửa quy trình (xem lịch sử `design/spike.md`); reset (PID 4764, 19:31:18) + đăng ký lại + login → 200 | Quy trình reset chạy được; bước kiểm "còn khóa" phải làm trong ~180 s |
| neg-vrt (âm) | không (user riêng `p02c_neg_*`) | dữ liệu âm `p02c-dryrun/data-neg`, `-Jbase_vu=2 -Jpeak_vu=4 …`, `listener_file` | 197 mẫu, 74 lỗi; `vrt-errors.csv` **đúng 74 dòng, tất cả `success=false`, trùng tập mẫu lỗi của `.jtl`** (`p03b-check-vrt.txt`) | **VRT chỉ giữ mẫu lỗi: đạt** |
| listener 3 plan | — | `p03b-grep-listeners.txt` | Load `StatVisualizer` (Aggregate), Stress `SummaryReport`, Spike `ViewResultsFullVisualizer` (`error_logging=true`) — mỗi plan 1 listener | **3 loại khác nhau** |
| Load/Stress không đổi | — | sinh lại bằng builder | sha256 Load `a960d31e…`, Stress `d2fe8e8b…` trùng bản đã commit | **Không đổi** |
