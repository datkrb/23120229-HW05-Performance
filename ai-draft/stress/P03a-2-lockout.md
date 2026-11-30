# P03a-2 — Lockout trong Stress (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B, claude-opus-5-5) tạo 2026-11-30 ~19:20–19:25 (+07:00), lượt 2 của P03a. **Đề xuất AI chờ sinh viên duyệt.** Bản làm việc: `HW05/design/stress.md`.
>
> Căn cứ: đề §6 T1 tr.5 ("When Stress/Spike runs trigger the 3-fail login lockout, reset it between runs and document the steps"); SRS FR-02 (`eshop-sut/README.md`); lockout đo thật ở P00 (`_tools/HW05/work/lockout-probe/`, `submission-manifest.md` §3); State & reset (`design/workflow.md` §3).

## 1. Vấn đề

Workflow chính chỉ dùng mật khẩu đúng (P02a §3.2) → Stress tự nó **không** gây lockout. Nếu run Stress không có lần đăng nhập sai nào, yêu cầu "reset lockout giữa các run và ghi bước" chỉ còn là quy trình phòng ngừa, không có bằng chứng lockout thật trong run.

## 2. Phương án: Thread Group đăng nhập sai nhỏ (tách biệt)

| Thành phần | Thiết kế |
|---|---|
| Bật/tắt | `${__P(neg_login,0)}`: 0 = tắt (mặc định trong tệp), 1 = bật. Số thread TG = `neg_login × neg_threads` (`neg_threads` mặc định 2) → 0 thread khi tắt |
| Pool riêng | `data/neg_users.csv` 10 dòng `perf_neg01…10@loadtest.test` — **không trùng** `users.csv` (`perf_vuNNN`); cột `email,password,wrong_password,name` |
| Đăng ký | setUp Thread Group thứ hai `setUp - register neg pool` (`neg_login` thread, CSV `neg_users.csv` `shareMode.group`, `stopThread=true`), sampler `S0 POST /api/register (neg pool)` — tách khỏi setUp chính để CSV hết dòng không dừng nhầm setUp đăng ký 600 user |
| Mỗi vòng (một user neg) | `N1 POST /api/login (wrong #1)` → `N2 … (wrong #2)` → `N3 … (wrong #3)` → `N4 POST /api/login (correct after 3 wrong)`; think Uniform 2000 + [0, 1000) ms (nhịp thấp, không làm tải đáng kể: 2 thread ≈ 0.8 req/s) |
| Lịch | Chạy suốt run (delay 0, duration = 7 × `step_s`) để lockout xảy ra **trong lúc** Stress tăng tải |
| Label | Tiền tố `N` → loại khỏi số liệu workflow bằng `jtl_stats.py --exclude-prefix S0 --exclude-prefix N`; vẫn nằm trong `.jtl` để làm bằng chứng lockout |

### Assertion (kỳ vọng theo SRS và theo hành vi đo P00)

| Label | SRS FR-02 (user mới, bộ đếm 0) | Đo P00 (lệch SRS) | Assertion trong plan |
|---|---|---|---|
| N1 wrong #1 | 401 (đếm 1) | 401 (đếm +2 = 2) | mã ∈ {401, 403} (Response Assertion regex `40[13]`) — đăng nhập sai **không được** 200 |
| N2 wrong #2 | 401 (đếm 2) | 401 (đếm 4 → **khóa 180 s**) | mã ∈ {401, 403} |
| N3 wrong #3 | 401 (đếm 3 → khóa 30 s) | **403** (đã khóa) | mã ∈ {401, 403} |
| N4 correct sau 3 lần sai | 403 (đang khóa) | 403 | mã = 403 (đúng theo cả SRS và thực tế) |

- Assertion chấp nhận cả 401 và 403 cho N1–N3 vì đây là kiểm thử **tải** (không phải kiểm thử chức năng FR-02); điểm lệch SRS (khóa sau 2 lần, 180 s, bộ đếm không reset khi hết khóa — bug candidate P00) được **đọc từ phân bố mã** của N3 trong `.jtl`, không làm fail run.
- Khi user được dùng lại trong lúc còn khóa (10 user, 2 thread → mỗi user quay lại sau ~50 s < 180 s), mọi lần N1–N4 đều 403 — vẫn qua assertion. Sau khi hết khóa, do bộ đếm không reset, lần sai đầu tiên lại khóa ngay (P00 kịch bản D) — vẫn 401/403.

## 3. Lợi ích và rủi ro

| Lợi ích | Rủi ro | Giảm thiểu |
|---|---|---|
| Phủ khía cạnh "auth-heavy có lockout" trong tải thật (đề §5 ví dụ "login, taking the account-lockout behaviour into account") | Bẩn số liệu: mẫu 401/403 làm error% workflow tăng nếu không tách | Label tiền tố `N`; báo số liệu workflow sau khi loại `S0` và `N`; assertion coi 401/403 là đúng nên `success=true` |
| Tạo lockout thật trong run → bằng chứng cho yêu cầu "reset lockout giữa run và ghi bước" | Khóa nhầm user workflow | Pool tách biệt, email khác tiền tố; không user nào nằm trong cả hai tệp (kiểm bằng script) |
| Quan sát hành vi lockout dưới tải (UPDATE `login_attempts` cạnh tranh ghi SQLite với checkout) | Thêm tải ghi DB (~0.8 req/s, nhỏ so với hàng trăm req/s) | Ghi rõ trong báo cáo |
| | Lockout còn tồn tại sau run | Reset bắt buộc sau run (restart backend, `_tools/HW05/reset_sut.ps1`) và ghi bước; xác nhận sau reset: login một user neg bằng mật khẩu đúng = 200 |

## 4. Đề xuất

**Có** — lắp sẵn trong plan Stress, **mặc định tắt** trong tệp (`neg_login=0`) và đề xuất **bật khi chạy run Stress chính thức** (`-Jneg_login=1`). Quyết định chờ sinh viên (S7). Spike (P03b) có thể dùng cùng thành phần.

## 5. Quy trình reset sau run có neg-login (đề tr.5)

1. Kết thúc run (hoặc `stoptest.cmd`), xác nhận không còn tiến trình JMeter.
2. Ghi bằng chứng lockout: đếm mã của N1–N4 trong `.jtl` (vd `N3` có 403 → đã khóa sau 2 lần sai).
3. (Tùy chọn, minh họa) gọi `POST /api/login` đúng mật khẩu cho 1 user neg → 403 (vẫn khóa).
4. `_tools/HW05/reset_sut.ps1 -Log <run>/reset-after.txt` (stop → start → backend seed lại → 5 sản phẩm).
5. Đăng ký lại 1 user neg và đăng nhập đúng → 200 (lock đã mất cùng DB). Ghi log.
6. Lần run tiếp theo setUp đăng ký lại cả hai pool.
