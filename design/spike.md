<!-- Bản làm việc Spike. Ban đầu = ghép nguyên văn ai-draft/spike/P03b-1-model.md + P03b-2-lockout.md (2026-11-30) và mô tả plan P03b-3. Chỉnh sửa ghi ở 'Lịch sử chỉnh sửa'. -->

# Spike — thiết kế làm việc

Plan: `plans/23120229_Spike_20261130.jmx` (bản AI đầu `ai-draft/spike/23120229_Spike_20261130.ai-draft.jmx`, sha256 `3c2e7687…99ef3`), sinh bởi `_tools/HW05/plan_builder.py spike`. Dry-run: `evidence/dryrun/p03b-dryrun.md`. AI review: `review/spike-ai-review.md`; checklist SV: `review/spike-human-review.md`.

---

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B, claude-opus-5-5) tạo 2026-11-30 ~19:25–19:35 (+07:00), lượt 1 của P03b. **Đề xuất AI chờ sinh viên duyệt**; mọi tham số sẽ là `${__P(...)}`. Bản làm việc: `HW05/design/spike.md`.
>
> Căn cứ: calibration P02b (`evidence/calibration/steps.md`), Load (`design/load-parameters.md`), Stress (`design/stress.md`, năng lực ngoại suy ~470 req/s **chưa kiểm**), dry-run Stress (`evidence/dryrun/p03a-dryrun.md`: 2.7–2.85 req/s/VU với think 200–500 ms), slide (`docs/slide-notes.md`, trang vật lý; AIF = slide AI-First, S11.2).

## [P03b-1] 1. Mục tiêu

- Kiểm phản ứng khi tải **tăng đột ngột** rồi **giảm lại**: hệ thống có sống sót không, có rơi request không, và **mất bao lâu để phục hồi** — S11.2 tr.22 ("reaction to sudden large spikes in the load"), AIF tr.7 (Spike: "instant (10s)… short burst… watch recovery time"), AIF tr.13 ("jump from low to very high instantly… assert: no dropped requests, quick recovery"), AIF tr.9 (eShop 12.12 flash sale, tải ×20 tức thời).
- Khác Stress: Stress tăng dần để tìm điểm gãy; Spike đo **phản ứng với cú sốc** và **thời gian hồi phục** quanh mức tải bình thường.

## [P03b-1] 2. Hình dạng tải (một đỉnh)

| Pha | Thời gian (s) | VU | Ramp | Think | req/s ước lượng | Ghi chú |
|---|---|---|---|---|---|---|
| Nền — lên tải | 0–30 | 0 → 100 | 30 s | Load: 1000 + [0, 2000) ms | → ~48 | ramp nhẹ để không tự tạo đột biến ở đầu run |
| Nền ổn định | 30–120 | 100 | — | Load | ~48 (= 100 × 0.48, calibration P02b bậc 100 VU: 49.8) | đo **baseline** cho recovery ở cửa sổ [60, 120) s |
| **Đột biến** | 120–180 | 100 + **400** = 500 | **5 s** | nền: Load; đỉnh: **200 + [0, 300) ms** | ~48 + 400 × 2.81 ≈ **1 170** yêu cầu | vượt ~2.5× năng lực ngoại suy ~470 req/s → kỳ vọng xếp hàng, p95 tăng |
| Về nền + quan sát phục hồi | 180–300 | 100 | tức thời (TG đỉnh hết duration) | Load | ~48 | đo recovery time |

- Tổng 300 s (5 phút) + setUp (~2 s cho 600 user). Đỉnh 500 VU ≤ pool 600.
- Hệ số đột biến theo số người: 5× (100 → 500) — thấp hơn ví dụ 20× (AIF tr.9) vì giới hạn pool/laptop; theo tốc độ đến: ~24× (48 → ~1 170 req/s yêu cầu), gần với tinh thần "flash crowd".
- **Một đỉnh**: đủ để đo phục hồi sạch (một baseline trước, một cửa sổ phục hồi sau); nhiều đỉnh làm mỗi pha phục hồi ngắn hơn và lẫn dữ liệu tích lũy (D2 giỏ, D6 my-orders). Nếu cần kiểm lặp lại, chạy lại run (sau reset) thay vì thêm đỉnh.

### Think-time ở đỉnh — lý giải (P02b để ngỏ)

| Lựa chọn | req/s yêu cầu ở đỉnh | So với năng lực ~470 req/s (giả thuyết) | Hệ quả |
|---|---|---|---|
| Giữ think Load (1–3 s) cho 400 VU đỉnh | 48 + 400 × 0.48 ≈ 240 | ~51% | Gần như không quá tải → chỉ thấy tăng tải, không có gì để "phục hồi"; recovery time ≈ 0 theo định nghĩa |
| **Giảm think ở đỉnh = think Stress (200–500 ms)** (đề xuất) | ≈ 1 170 | ~2.5× | Có xếp hàng thật trong 60 s → đo được thời gian phục hồi; mô phỏng người dùng flash sale bấm liên tục (AIF tr.9) |

Đề xuất: **nền dùng think Load, đỉnh dùng think Stress** (tham số riêng `peak_think_ms`, `peak_think_jitter_ms`). Quyết định chờ sinh viên — có thể đặt `-Jpeak_think_ms=1000 -Jpeak_think_jitter_ms=2000` để giữ hành vi như Load. Kết quả run Stress (P04) có thể làm thay đổi đề xuất: nếu năng lực thật > 1 170 req/s thì đỉnh không gây quá tải.

## [P03b-1] 3. Hiện thực không plugin

- **TG nền**: `${BASE_VU}` thread, ramp `${BASE_RAMP}` (30), delay 0, duration `${__jexl3(${SPIKE_START} + ${SPIKE_HOLD} + ${RECOVERY_S})}` = 300.
- **TG đỉnh**: `${PEAK_VU}` thread (400), ramp `${SPIKE_RAMP}` (5), delay `${SPIKE_START}` (120), duration `${SPIKE_HOLD}` (60), timer riêng `${PEAK_THINK_MS}` + [0, `${PEAK_THINK_JITTER_MS}`).
- "Tức thời": ramp 5 s → JMeter khởi 80 thread/giây; mỗi thread bắt đầu bằng login → ~80 login/giây trong 5 s đầu đỉnh (đột biến auth-heavy). Ramp 0 cũng được nhưng tạo 400 thread trong vài ms chỉ làm JVM giật, không thực tế hơn; AIF tr.7 nói "instant (10s)".
- Rủi ro laptop khi tạo 400 thread nhanh: (a) **BindException** (cạn cổng client) — đã thấy ở ~200 VU với think 2 s (P02b); ở đỉnh tốc độ kết nối cao hơn nhiều → có thể xuất hiện; phải tách `Non HTTP response code` khỏi lỗi SUT; (b) CPU máy tăng vọt (JMeter + Node cùng máy); (c) heap JMeter 1 GB (`jmeter.bat` mặc định) đủ cho 500 thread với listener VRT chỉ giữ lỗi. Điều kiện dừng sớm giống Stress (`design/stress.md` [P03a-1] §5).

## [P03b-1] 4. Đo recovery time từ `.jtl`

Script `recovery_time.py` (bổ sung vào skill `api-performance-testing-jmeter`), cửa sổ `W` = 10 s, t tính từ mẫu workflow đầu tiên, loại `S0`/`N`:

1. **Baseline**: các mẫu trong [B0, B1) = [60, 120) s → `p95_base`, `err_base`.
2. **Ngưỡng phục hồi**: `p95_ok = max(2 × p95_base, p95_base + 10 ms)`; `err_ok = err_base + 1 điểm %`.
3. **Thời điểm hết đỉnh** `t_end` = SPIKE_START + SPIKE_HOLD = 180 s.
4. **Recovery time** = `t_rec − t_end`, với `t_rec` là đầu cửa sổ đầu tiên (t ≥ t_end) mà **3 cửa sổ liên tiếp** đều có p95 ≤ `p95_ok` và error% ≤ `err_ok`. Nếu không có → "không phục hồi trong thời gian quan sát".
5. Báo kèm: p95/error/req/s từng cửa sổ, p95 tối đa trong pha đỉnh, **thời gian suy giảm** (từ SPIKE_START tới cửa sổ đầu tiên vượt ngưỡng).

Hạn chế: closed model — khi đỉnh dừng, các VU đỉnh đang chờ phản hồi vẫn hoàn tất request dở; vài giây đầu sau `t_end` có thể còn mẫu của TG đỉnh → script tính trên **mọi** mẫu workflow (tải thật mà SUT phải xử lý), ghi rõ.

## [P03b-1] 5. Tiêu chí pass/fail Spike

| Tiêu chí | Ngưỡng | Nguồn |
|---|---|---|
| Không rơi request | error% (loại `S0`/`N`, tách lỗi phía JMeter) < **1%** cả run | AIF tr.13 ("no dropped requests"), ngưỡng 1% từ AIF tr.11 |
| Phục hồi nhanh | recovery time ≤ **60 s** | AIF tr.13 ("quick recovery") — **con số 60 s là đề xuất AI** (= thời lượng đỉnh) |
| Backend sống | process node không thoát/khởi động lại trong run | AIF tr.12 (kiểu hỏng "hard crash") |
| Latency đỉnh | p95 trong pha đỉnh: ghi nhận, **không** làm tiêu chí fail | đề xuất AI — mục tiêu Spike là sống sót + phục hồi, không phải SLO trong lúc sốc |

SRS không có NFR hiệu năng → mọi ngưỡng là mượn slide hoặc đề xuất.

## [P03b-1] 6. AI tự kiểm (không phải human review)

- Năng lực ~470 req/s vẫn là giả thuyết; nếu sai nhiều, đỉnh có thể không gây quá tải (recovery ≈ 0) hoặc gây quá tải nặng hơn dự kiến.
- 400 thread mới trong 5 s + think 200–500 ms trên laptop chung máy → nguy cơ JMeter/OS là nút thắt (BindException); phải theo dõi.
- Quyết định chờ sinh viên: (P1) nền 100 VU think Load; (P2) đỉnh +400 VU, ramp 5 s, giữ 60 s; (P3) think đỉnh 200–500 ms; (P4) một đỉnh, quan sát phục hồi 120 s; (P5) định nghĩa recovery + ngưỡng 2×/+10 ms/+1 pp/3 cửa sổ; (P6) tiêu chí pass/fail.

---

> AI (Claude Code, chat B, claude-opus-5-5), 2026-11-30 ~19:35 (+07:00), lượt 2 của P03b. **Đề xuất AI chờ sinh viên duyệt.**

- **Tái dùng** thiết kế neg-login của Stress (`design/stress.md` [P03a-2]): cùng phần tử (setUp `setUp - register neg pool`, TG `Neg login - lockout probe`, N1–N4, assertion Ignore Status `40[13]` / `403`), cùng bật/tắt `${__P(neg_login,0)}` (mặc định tắt trong tệp), cùng tiền tố label `N`.
- **Cùng pool** `data/neg_users.csv` (10 user `perf_neg01..10`) với Stress: được, vì trước và sau mỗi run đều reset bằng restart backend → DB seed lại, mọi user đăng ký và trạng thái khóa bị xóa; setUp của run sau đăng ký lại pool neg. Không cần pool khác. Chỉ không được chạy Stress và Spike **đồng thời** trên cùng SUT (không có trong kế hoạch).
- Đề xuất bật neg-login trong run Spike chính thức? **Tùy chọn** — Stress đã đủ chứng minh lockout + reset; ở Spike, bật thêm cho thấy lockout vẫn đúng khi đột biến (UPDATE `login_attempts` tranh ghi với checkout lúc đỉnh). Mặc định đề xuất **tắt** để số liệu phục hồi sạch hơn; quyết định chờ sinh viên.
- **Reset trước run Spike:** `_tools/HW05/reset_sut.ps1 -Log <run>/reset-before.txt` (không JMeter chạy → stop → start → backend PID mới → 5 sản phẩm).
- **Reset sau run Spike:** (1) xác nhận JMeter đã dừng; (2) nếu neg-login bật: ghi phân bố mã N1–N4 từ `.jtl` và login đúng 1 user neg → 403; (3) `reset_sut.ps1 -Log <run>/reset-after.txt`; (4) nếu neg-login bật: đăng ký lại 1 user neg + login đúng → 200; ghi log.

---

## [P03b-3] Plan đã lắp

- User Defined Variables (`${__P}`): `HOST`, `PORT`, `DATA=../data`, `SETUP_THREADS=5`, `BASE_VU=100`, `BASE_RAMP=30`, `THINK_MS=1000`, `THINK_JITTER_MS=2000`, `PEAK_VU=400`, `SPIKE_START=120`, `SPIKE_RAMP=5`, `SPIKE_HOLD=60`, `RECOVERY_S=120`, `PEAK_THINK_MS=200`, `PEAK_THINK_JITTER_MS=300`, `NEG_LOGIN=0`, `NEG_THREADS=2`, `NEG_THINK_MS=2000`, `NEG_THINK_JITTER_MS=1000`.
- 2 setUp (pool 600; pool neg khi `neg_login=1`), TG `Spike base load (whole run)` (duration `${__jexl3(${SPIKE_START} + ${SPIKE_HOLD} + ${RECOVERY_S})}`), TG `Spike peak (+PEAK_VU, …)` (delay `${SPIKE_START}`, ramp `${SPIKE_RAMP}`, duration `${SPIKE_HOLD}`, timer `T peak think time uniform`), TG `Neg login - lockout probe`.
- Listener duy nhất `L View Results Tree (errors only)` ở cấp Test Plan, `error_logging=true`, không lưu response data; ghi tệp khi `-Jlistener_file=…`.
- Dashboard: tạo với `-Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"`.

## Lịch sử chỉnh sửa

| Ngày | Người/AI | Thay đổi | Lý do |
|---|---|---|---|
| 2026-11-30 | AI (chat B, P03b) | Tạo từ các bản AI đầu P03b-1, P03b-2 và plan P03b-3 | — |
| 2026-11-30 | AI (chat B, P03b — AI tự sửa, không phải human review) | [P03b-1] §4 bước 3: thời điểm đỉnh lấy **từ dữ liệu** (`recovery_time.py --peak-thread-prefix "Spike peak"`: mẫu đầu / kết thúc mẫu cuối của TG đỉnh), không dùng `SPIKE_START`/`SPIKE_START + SPIKE_HOLD` của cấu hình; baseline chọn trước điểm bắt đầu đỉnh theo dữ liệu (vd [60, 115) s ở run thật). Skill cập nhật ở fdc7e4b | Dry-run: trục t của `.jtl` (từ mẫu workflow đầu) lệch cấu hình TG ~một think-time — TG đỉnh bắt đầu 38.4 s khi cấu hình 40 s (`evidence/dryrun/p03b-check-steps.txt`) |
| 2026-11-30 | AI (chat B, P03b — AI tự sửa) | [P03b-2] bước "reset sau run" (2): kiểm "user neg còn khóa" (login đúng → 403) chỉ có ý nghĩa nếu làm trong ~180 s sau lần khóa đầu của user đó; nếu muộn hơn, dùng bằng chứng 403 của N3/N4 trong `.jtl`. Bước reset (3)–(4) giữ nguyên | Dry-run: kiểm lúc 19:31:12 trả 200 (khóa đặt ~19:27:2x đã hết; lần sai khi đang khóa không gia hạn) — `evidence/dryrun/p03b-reset-after.txt` |
