# Mô hình Continuous Performance Testing (CPT) cho EShop backend — Task 3

Lập bởi AI (Claude Code, chat B, claude-opus-5-5, P07, 2026-12-01); sinh viên duyệt ở `review/t3-human-review.md`.

- Bản AI đầu (nguyên văn): `ai-draft/cpt/P07-1-proposal.md`. Bản này là bản sau khi **kiểm bằng demo trên dữ liệu thật** (§8); các chỗ đổi so với bản đầu liệt kê ở §9.
- Mô hình là **đề xuất**, chưa dựng CI thật. Demo chỉ mô phỏng: gating chạy trên commit và PR thật, gate p95 chạy trên `.jtl` thật. **Không chạy thêm run tải nào.**

## 1. Theo dõi thay đổi của SUT (trigger)

Nguồn cần theo dõi:
- Repo SUT `github.com/ttbhanh/eshop-sut` (người khác sở hữu; bản local ở `eshop-sut/`, HEAD `85af3ba` trùng `refs/heads/main` upstream).
- Kiểm 2026-12-01 bằng `git ls-remote`: repo có 2 commit trên `main` và 14 PR công khai (`refs/pull/*/head`).

| Cách | Ưu | Nhược | Dùng ở đây? |
|---|---|---|---|
| **Polling read-only** (`git ls-remote` mỗi 15 phút trên `refs/heads/main` + `refs/pull/*/head`, so với SHA đã lưu) | Không cần quyền trên repo người khác; không mở cổng vào máy chạy test; `ls-remote` đi qua giao thức git, không tốn hạn mức REST API | Trễ tối đa 15 phút; 96 lần poll/ngày dù không có gì mới; force-push có thể làm mất SHA trung gian (vẫn so được với SHA baseline đã lưu) | **Có** |
| Webhook `push`/`pull_request` | Phản hồi tức thì, không poll rảnh | Cần quyền admin repo SUT (không có); phải mở endpoint public và kiểm chữ ký `X-Hub-Signature-256` | Chỉ khi fork về tài khoản của mình |
| GitHub Actions trong repo SUT | Chạy sát commit | Không có quyền; runner GitHub khác hẳn máy đo nên số không so được với baseline | Không |

Có SHA mới thì runner `git fetch` vào **bản clone riêng** của nó và lấy `git diff --name-only <baseline_sha>..<sha>`.
- Danh sách tệp phải lấy bằng git, không lấy qua REST API. Lý do: API chỉ trả tối đa 100 tệp mỗi trang, và demo đã gặp PR 26, 27 bị cắt (§8).
- Repo `eshop-sut` bản local **không bao giờ bị sửa**. Demo chỉ đọc nó, bằng `git -c safe.directory=…`.

**An toàn khi theo dõi repo ngoài:**
- Mã của PR lạ là mã không tin cậy. Runner chạy dưới tài khoản không có credential, không có token GitHub và không chạm dữ liệu cá nhân.
- `npm ci` của PR (có thể chạy script `postinstall`) chỉ chạy trong máy tách biệt (VM hoặc container). Nếu không có máy như vậy thì **chỉ tự động chạy cho `main`**; PR thì người duyệt bấm chạy tay.
- Báo cáo ghi vào repo của mình, không comment hay tạo issue trên repo SUT.

## 2. Quyết định có chạy không (gating)

Luật được rút ra từ chính mã SUT (`cpt_simulate.py`, hàm `runtime_closure`):
- `backend/server.js` chỉ `require("./database")` (`server.js` dòng 4), còn lại là gói npm.
- `database.js` khi khởi động `DROP` mọi bảng rồi seed lại (`database.js` dòng 15–20, gọi ở dòng 117). Vì vậy tệp `backend/database.sqlite` trong git **không ảnh hưởng** tới run.

| Nhóm | Mẫu đường dẫn | Quyết định | Lý do |
|---|---|---|---|
| Runtime closure | tệp `require('./…')` tĩnh từ `backend/server.js`; hiện là `backend/server.js`, `backend/database.js` | **RUN** | Mã chạy thật khi đo |
| Phụ thuộc | `backend/package.json`, `backend/package-lock.json` | **RUN** | Đổi phiên bản `express`, `sqlite3`… đổi hiệu năng |
| Cấu hình chạy | `run_servers.sh`, `start.ps1`, `compose.yaml`, `Dockerfile`, `deploy/**`, `.env*` | **RUN** | Đổi cách khởi động hoặc tài nguyên |
| Tệp DB seed | `backend/*.sqlite`, `*.sqlite.bak` | SKIP | Bị DROP và seed lại khi khởi động |
| Backend không được nạp | `backend/**` khác (test, demo, script lẻ, `auth.js`, `waf_middleware.js`…) | SKIP | `server.js` không `require` |
| Frontend | `frontend-web/**`, `frontend-admin/**`, `frontend-mobile/**` | SKIP | Plan chỉ đo API |
| Còn lại | docs, `.github/**`, collection Postman, thư mục bài làm… | SKIP | Không thuộc đường chạy |
| Danh sách tệp không đầy đủ | (vd API cắt ở 100 tệp) | **RUN** (thận trọng) | Không đủ dữ liệu để bỏ qua an toàn |

- Closure được tính lại trên **chính bản SHA ứng viên**. Nếu `server.js` đổi để `require` thêm tệp mới thì `server.js` đã nằm trong diff, nên run vẫn xảy ra.
- Mỗi quyết định ghi một dòng vào `decisions.jsonl`: sha, danh sách tệp, nhóm khớp, lý do. Như vậy kiểm tra lại được vì sao một commit bị bỏ qua.

**Mức test theo rủi ro.** Thời lượng lấy từ run thật của bài: reset ~12 s (`reset-before.txt` Stress 21:22:02 → 21:22:14), dashboard 8–16 s, thời lượng JMeter trong `run-info.md`.

| Mức | Khi nào | Nội dung | Thời gian máy ước lượng |
|---|---|---|---|
| **L1 smoke perf** | Mỗi thay đổi RUN | Plan Load, 100 VU, think 1–3 s, ramp 30 s + giữ 180 s; gate p95 trên cửa sổ giữ | ~4 phút (210 s tải + 2×12 s reset + ~15 s dashboard/gate); ~8 phút nếu phải chạy lại xác nhận |
| **L2 Load đầy đủ** | Hằng đêm **chỉ khi `main` đổi trong ngày**; trước release | `plans/23120229_Load_20261130.jmx` (431 s) | ~7,5 phút |
| **L3 Stress + Spike** | Hằng tuần, hoặc ngay khi diff chạm `database.js` / `package*.json` | Plan Stress (431 s) + Spike (317 s) | ~13 phút |
| **L4 Soak + xu hướng** | Trước release, hoặc thủ công | Soak 100 VU 15 phút + `soak_trend.py` (độ dốc p95, req/s, bộ nhớ) | ~16 phút |

## 3. Môi trường và trạng thái

- **Một máy cố định** (laptop của bài: Ryzen 5 5500U, 12 luồng, 16 GB, `evidence/hardware/spec.md`). Mỗi run ghi hostname, nguồn điện (AC), phiên bản Node/Java/JMeter (như `run-info.md`).
- **Trạng thái SUT:** `reset_sut.ps1` trước và sau mỗi run (dừng, khởi động lại backend, DB về seed, kiểm 5 sản phẩm).
  - Đây là điều kiện **bắt buộc**, không phải tùy chọn: demo D1/D2 (§8) cho thấy chỉ riêng việc đơn hàng tích lũy đã đủ gây báo động giả.
- **Pool user:** 600 user đăng ký trong setUp mỗi run. Không dùng user sai mật khẩu trong L1 (lockout làm bẩn run).
- **Kiểm run hợp lệ** trước khi so (INVALID thì chạy lại 1 lần, rồi báo hạ tầng):
  - 0 lỗi `Non HTTP response code`.
  - CPU máy trung bình < 85%. Đã đo: max 78% ở soak, 55% ở Stress.
  - Mỗi label đủ mẫu.
  - Không có tiến trình JMeter khác chạy.
- **JMeter chạy cùng máy với SUT là nguồn nhiễu.** JVM JMeter dùng trung bình 31–53% một core ở các pha tải cao (`analysis/t2-verify/verify.json`). Vì vậy baseline và candidate phải cùng máy, cùng plan và cùng cấu hình monitor; số đo **không** đại diện cho production.

## 4. Phát hiện p95 regression

**Công cụ:** `p95_regression.py` của skill `api-performance-testing-jmeter`, chạy theo **từng label** `01`–`06`, loại `S0`/`N`, percentile nearest-rank. Exit code 1 là gate fail.

**Baseline:**
- Giá trị baseline là **trung vị p95 theo label của 3 run L1 gần nhất đã được chấp nhận** trên `main`, cùng plan, cùng cửa sổ pha (giữ 30–210 s).
- Lưu thêm một **baseline neo theo release** (cố định cho tới khi người duyệt đổi) để chống "trôi chậm": nhiều thay đổi, mỗi thay đổi +4 ms (dưới ngưỡng), cộng dồn thành chậm thật. Mỗi run so với **cả hai**; báo khi vượt ngưỡng so với baseline neo dù vẫn đạt so với baseline cuộn.

**Ngưỡng** (căn cứ ở §8, demo N1–N4). REGRESSION khi:
- `delta% > 20%` **và** `delta > 10 ms`,
- mỗi bên ≥ 200 mẫu/label (`--threshold-pct 20 --min-abs-ms 10 --min-samples 200`). L1 3 phút cho khoảng 1.500 mẫu/label.

Căn cứ:
- Giữa các run **cùng hình tải và không đổi code** (calibration bậc 100 VU, Load giữ tải, Spike nền), p95 theo label lệch tới **+5 ms** (2–3 lần, vì p95 chỉ 2–10 ms).
  - Chỉ dùng % (không có sàn ms) thì cả 3 cặp nhiễu bị gắn cờ **trên cả 6 label**.
  - Sàn 5 ms của bản đầu lọt qua cặp N1 với **biên bằng 0**: 3 label lệch đúng +5 ms, và chỉ qua vì điều kiện là "> 5".
  - Sàn 10 ms gấp đôi mức nhiễu lớn nhất đã đo.
- `min-samples` 20 của bản đầu quá thấp: với n = 20, p95 nearest-rank là giá trị lớn thứ 2, nên một mẫu ngoại lai cũng đổi kết quả.
- **Bootstrap trong một run không đo được nhiễu giữa các run.** CI 95% bootstrap của Δp95 cho các cặp nhiễu **không chứa 0** (vd N1 label 01: [3, 6] ms), dù code không đổi. Vì vậy không dùng bootstrap một run làm kiểm định "có ý nghĩa". Thay vào đó dùng trung vị nhiều run cộng sàn ms.
- **Mức phát hiện được:** L1 bắt được regression p95 khoảng > +10 ms trên một label, ví dụ checkout chậm ×3 (R2: +20 ms, bắt được).
  - Nó **không** bắt được suy giảm theo dữ liệu tích lũy, vốn là vấn đề thật đã đo ở Soak (p95 +1,42 ms/phút ở 100 VU, `results/soak-threshold.md`). Lý do: L1 chạy trên DB mới seed.
  - Vấn đề đó thuộc L4: gate theo **độ dốc** p95 (`soak_trend.py`), báo khi độ dốc > 2 lần độ dốc của baseline soak gần nhất.

**So cùng pha.** Không bao giờ so cửa sổ muộn của run này với cửa sổ sớm của run kia:
- Demo D2: cùng run Soak 100 VU, 2 phút đầu so với 2 phút cuối, bị gắn cờ trên 5 label ngay cả với sàn 10 ms.
- Demo D1: Stress bậc 1 so với pha hạ tải (cùng 50 VU), bị gắn cờ `06` với sàn 5 ms.

**Xác nhận trước khi báo:**
- Lần đầu gắn cờ: reset rồi **chạy lại L1** ngay.
- Chỉ báo khi lần chạy lại **cũng REGRESSION trên cùng label**.
- Nếu lần chạy lại OK, ghi `flaky` và tăng bộ đếm nhiễu. Nhiều lần flaky liên tiếp là dấu hiệu môi trường đã đổi, cần đo lại baseline.

## 5. Đầu ra

- **Artifact mỗi run:** `.jtl` thô, dashboard HTML (lọc `^0[1-6] .*`), `run-info.md`, monitor CSV, `regression.md/json` (bảng p95 theo label, delta, trạng thái), dòng `decisions.jsonl`. Giữ 30 ngày; run được chấp nhận làm baseline thì giữ lâu dài.
- **Báo regression đã xác nhận:** tạo issue ở repo **của mình**, gồm SHA, danh sách tệp RUN, label, p95 baseline và candidate, delta, link artifact, lệnh tái lập.
  - Body phải qua kiểm `#số` trước khi đăng (`publish_issues.py check-refs`, bài học từ issue #44).
- **Cập nhật baseline có kiểm soát:**
  - Run OK tự vào cửa sổ baseline cuộn (3 run).
  - Run REGRESSION **không bao giờ** tự vào.
  - Baseline neo theo release chỉ đổi khi người duyệt ghi lý do, ví dụ chấp nhận chậm hơn để đổi lấy tính năng.
  - Run IMPROVED cũng chỉ vào khi người duyệt chấp nhận, để tránh một run may mắn làm baseline quá chặt.

## 6. Flow chart

Mã Mermaid dưới đây render được trên GitHub. Ảnh `design/cpt-flow.png` (kèm `cpt-flow.svg`) vẽ **cùng nội dung** bằng `_tools/HW05/cpt_flow_svg.py`, rồi chụp bằng Playwright Chromium có sẵn. Lý do: máy không có `mermaid-cli`, Graphviz hay matplotlib, và P07 không cho cài gói mới. **Khối Mermaid chưa được render cục bộ để kiểm cú pháp** (§10).

```mermaid
flowchart TD
  poll["Poll read-only 15 phút: git ls-remote main + refs/pull/*"] --> new{"SHA mới?"}
  new -- không --> poll
  new -- có --> diff["git fetch vào clone riêng; git diff --name-only baseline_sha..sha"]
  diff --> cls["Phân loại: runtime closure từ server.js + package*.json + cấu hình chạy"]
  cls --> touch{"Chạm nhóm RUN?"}
  touch -- không --> skip(["SKIP: ghi decisions.jsonl (sha, tệp, nhóm, lý do)"])
  touch -- có --> level["Chọn mức: L1 mỗi thay đổi; deps/DB thêm L3; L2 nightly; L4 trước release"]
  level --> env["Môi trường: AC, máy rảnh, reset_sut.ps1, pool user setUp"]
  env --> run["JMeter non-GUI + monitor → .jtl + dashboard"]
  run --> valid{"Run hợp lệ?"}
  valid -- không --> inv["INVALID: chạy lại 1 lần, rồi báo hạ tầng"]
  valid -- có --> gate["p95_regression.py theo label, cùng pha; baseline = trung vị 3 run chấp nhận; >20% và >10 ms, ≥200 mẫu"]
  gate --> reg{"REGRESSION?"}
  reg -- không --> ok(["OK: lưu artifact; vào cửa sổ baseline"])
  reg -- có --> rerun["Xác nhận: reset + chạy lại L1"]
  rerun --> still{"Vẫn REGRESSION cùng label?"}
  still -- không --> flaky(["Ghi flaky, đếm nhiễu"])
  still -- có --> alert["Báo: issue ở repo của mình + artifact; baseline giữ nguyên, người duyệt quyết"]
```

![Flow chart CPT](cpt-flow.png)

## 7. Trade-off

| Khía cạnh | Lựa chọn chặt / nhiều hơn | Lựa chọn lỏng / ít hơn | Chọn ở đây (và số liệu) |
|---|---|---|---|
| **Chi phí máy** | L1 cho mọi commit, không gating: 16/16 thay đổi lịch sử chạy | Chỉ nightly cố định: ~7,5 phút × 30 = 225 phút/tháng, kể cả khi `main` không đổi (`main` không đổi từ 2026-05-15) | Gating theo closure: 10/16 thay đổi RUN (§8) trong ~5,5 tháng, tức ~2 L1/tháng ≈ 8–16 phút/tháng. L2 nightly chỉ khi `main` đổi |
| **Phần cứng** | Máy đo riêng (không chạy việc khác) | Laptop dùng chung | Laptop chung, kèm kiểm run hợp lệ (CPU máy < 85%) + xác nhận chạy lại. Đổi lại: số đo nhiễu hơn và laptop bận ~4–8 phút mỗi thay đổi |
| **Độ trễ phản hồi** | Webhook + L1 ngay: biết sau ~4 phút | Nightly: biết sau ≤ 24 giờ, nhiều commit gộp, khó chỉ ra thủ phạm | Poll 15 phút + L1: ≤ ~20 phút; có xác nhận thì ≤ ~25 phút |
| **False alarm và bỏ sót** | Chỉ ngưỡng % (20%): **3/3 cặp nhiễu bị gắn cờ cả 6 label** | Sàn 10 ms + xác nhận 2/2: bỏ sót regression < 10 ms hoặc chỉ xuất hiện 1 lần | 20% + 10 ms: 0/4 cặp nhiễu bị gắn cờ, 2/2 cặp đối chứng dương bị bắt (R1 quá tải, R2 checkout ×3). Đổi lại: không thấy chậm +5–9 ms (nằm trong nhiễu giữa các run của máy này) |
| **Số lần lặp** | 3 run/candidate, so trung vị: ít nhiễu nhất, ~12 phút | 1 run: nhanh, nhiễu | 1 run, cộng 1 run xác nhận khi có cờ: trung bình ~4 phút; khi có cờ ~8 phút |
| **Tính đại diện** | Môi trường giống production (máy riêng, DB thật, mạng thật) | Laptop, JMeter cùng máy, SQLite seed 5 sản phẩm | Laptop: chỉ phát hiện **thay đổi tương đối** giữa các commit, không dùng số tuyệt đối làm SLO production (Task 2, SLO chỉ đúng cho môi trường này) |
| **Bảo trì baseline và dữ liệu** | Baseline neo + cuộn, duyệt tay khi đổi | Tự lấy run gần nhất làm baseline | Cuộn 3 run tự động (chỉ run OK) + neo theo release duyệt tay. Chi phí: người duyệt mỗi release; khi đổi máy hoặc phiên bản JMeter/Java phải đo lại baseline |
| **Phạm vi lỗi phát hiện được** | Thêm L4 soak + độ dốc vào gate | Chỉ L1 trên DB mới seed | L1 + L4 trước release. L1 không thấy suy giảm theo dữ liệu tích lũy (vấn đề thật của SUT, issue #45), L4 thấy |
| **Bảo mật** | Tự động chạy cả PR lạ | Chỉ `main`, PR chạy tay | Chỉ tự động trên `main` nếu không có sandbox. Runner không có credential; không ghi gì lên repo SUT |

Tóm lại, với SUT này chi phí chính **không** nằm ở thời gian máy (~2 thay đổi/tháng). Nó nằm ở **độ nhiễu của laptop dùng chung**: p95 của API chỉ vài ms, nên nhiễu giữa các run (+5 ms) xấp xỉ mức regression muốn bắt. Ngưỡng 20% + 10 ms cùng với xác nhận chạy lại cho 0 báo động giả trên dữ liệu đã có, đổi lại là không thấy regression nhỏ hơn 10 ms.
- Muốn nhạy hơn thì phải giảm nhiễu: máy đo riêng, JMeter tách máy, hoặc so trung vị 3 run. Không nên siết ngưỡng.
- Suy giảm thật của SUT này là suy giảm theo dữ liệu, và chỉ mức soak mới thấy.

## 8. Căn cứ: demo trên dữ liệu thật

Lệnh: `python -I -X utf8 _tools/HW05/cpt_simulate.py`. Kết quả đầy đủ ở `evidence/cpt-demo/RESULTS.md` và `results.json`; bản sao script ở `evidence/cpt-demo/scripts/`.

**(a) Gating** trên 2 commit local (`git log --name-only`, đọc bằng `-c safe.directory`) và 14 PR công khai.
- Danh sách tệp của PR lấy bằng GET `api.github.com/repos/ttbhanh/eshop-sut/pulls` (không token, không lưu tên tác giả), lưu ở `evidence/cpt-demo/upstream-prs.json`.

| Luật | RUN | SKIP | Ghi chú |
|---|---|---|---|
| Bản AI đầu (`backend/*.js`, `package*.json`, cấu hình → RUN; không khớp → RUN) | **15/16** | 1 | Chạy cả PR chỉ đổi `database.sqlite` (PR 2–4, 25), test/script lẻ trong `backend/` (PR 10), thư mục bài làm của sinh viên khác (PR 26–27) |
| Bản cuối (runtime closure + phụ thuộc + cấu hình) | **10/16** | 6 | RUN: `85af3ba`, PR 1, 5, 6, 7, 8, 9, 24 (chạm `server.js`/`database.js`/`package*.json`/`compose.yaml`/`deploy/**`) + PR 26, 27 (thận trọng, danh sách tệp bị API cắt ở 100). SKIP: `2f9bf2b` (README), PR 2, 3, 4, 10, 25 |

Còn một chỗ chạy thừa: PR 1, 5, 7, 8, 9 RUN vì `package.json` đổi, nhưng nhiều khả năng chỉ thêm devDependencies cho test. Cải tiến tiếp theo: chỉ RUN khi khối `dependencies` hoặc phiên bản đã khóa của gói runtime đổi; việc này cần đọc nội dung diff trong clone.

**(b) Gate p95** trên cửa sổ `.jtl` thật. p95 theo label `01/02/03/04/05/06`, đơn vị ms:

| Cửa sổ | p95 |
|---|---|
| Calibration bậc 100 VU | 9/8/7/5/10/8 |
| Load giữ tải | 4/3/3/2/6/3 |
| Spike nền | 7/6/6/3/9/6 |

Exit code `p95_regression.py` (0 = pass, 1 = REGRESSION):

| Cặp | Loại | Chỉ % (20%) | 20% + 5 ms (bản đầu) | 20% + 10 ms (chọn) |
|---|---|---|---|---|
| N1 Load giữ → calibration | nhiễu | 1 (6 label) | 0 (biên 0: 01, 02, 06 lệch đúng +5) | 0 |
| N2 calibration → Load giữ | nhiễu | 0 | 0 | 0 |
| N3 Load giữ → Spike nền | nhiễu | 1 (6 label) | 0 | 0 |
| N4 Load 3 phút → Spike nền | nhiễu, cỡ L1 | 1 (6 label) | 0 | 0 |
| D1 Stress bậc 1 → pha hạ tải (DB ~26 nghìn đơn) | trôi theo dữ liệu, cùng code | 1 (5 label) | **1 (06)** | 0 |
| D2 Soak 100 VU 2 phút đầu → 2 phút cuối | trôi theo dữ liệu, cùng code | 1 | 1 (5 label) | **1 (5 label)** |
| R1 Load giữ → Stress bậc 6 | đối chứng dương (quá tải) | 1 | 1 | 1 |
| R2 smoke 1 VU → giả lập checkout ×3 | đối chứng dương | 1 (05) | 1 (05) | 1 (05) |

- D2 vẫn fail với ngưỡng chọn. Điều này đúng như mong đợi: nó chứng minh **phải reset và so cùng pha**, không phải lỗi của ngưỡng.
- Lưu ý về N1/N2: calibration P02b dùng plan khác (`gen_calib_jmx.py`, bậc thang) và chạy cùng ngày, sớm hơn Load khoảng 3 giờ. Nó không phải bản sao hoàn hảo của Load, nhưng là cặp gần nhất có sẵn. Muốn đo nhiễu chuẩn: chạy L1 **3 lần liên tiếp không đổi code** (~12 phút) và lấy chênh lệch lớn nhất làm sàn. Đề xuất, chưa làm.

## 9. Đổi so với bản AI đầu (`ai-draft/cpt/P07-1-proposal.md`)

| # | Bản đầu | Vấn đề (phát hiện nhờ demo hoặc kiểm mã) | Bản cuối |
|---|---|---|---|
| C1 | Gating `backend/*.js` → RUN; không khớp → RUN | 15/16 thay đổi RUN. Chạy cả PR chỉ đổi `database.sqlite` (bị DROP/seed lại khi khởi động) và thư mục không liên quan | Runtime closure từ `server.js`; còn lại SKIP có lý do; thiếu dữ liệu thì RUN thận trọng (10/16) |
| C2 | Sàn `--min-abs-ms 5` | Nhiễu giữa các run đo được tới +5 ms; N1 qua với biên 0; D1 gắn cờ `06` | Sàn 10 ms |
| C3 | `--min-samples 20` | n = 20 thì p95 là giá trị lớn thứ 2, một mẫu ngoại lai đổi kết quả | ≥ 200 mẫu/label |
| C4 | "Polling… giới hạn rate API (60 request/giờ không token)" | `git ls-remote` dùng giao thức git, không tính vào hạn mức REST API. Hạn mức chỉ áp cho REST API, và demo có gặp: còn 42 sau lần gọi đầu, còn 28 sau 15 lần gọi | Sửa §1; danh sách tệp lấy bằng `git diff` trong clone (API còn cắt ở 100 tệp) |
| C5 | Baseline cuộn tự động mỗi run OK | Trôi chậm: nhiều thay đổi dưới ngưỡng cộng dồn mà không bao giờ bị gắn cờ | Thêm baseline neo theo release |
| C6 | Chỉ có L1–L4 theo lịch, gate chỉ so p95 L1 | Không bắt được suy giảm theo dữ liệu tích lũy, vấn đề thật của SUT (Soak, issue #45) | Gate L4 theo độ dốc p95 (`soak_trend.py`) |
| C7 | Flow chart không có bước kiểm run hợp lệ | Run bẩn (lỗi JMeter, máy bận) bị so như run thật | Thêm nút "Run hợp lệ?" + nhánh INVALID |

## 10. Hạn chế

- Chưa dựng CI thật. Demo dùng cửa sổ của các run có sẵn làm "candidate", không chạy L1 thật cho từng commit.
- Nhiễu giữa các run mới ước lượng từ 3 run có cùng hình tải nhưng khác plan hoặc thời điểm. Chưa có loạt run lặp chuẩn.
- Khối Mermaid chưa được kiểm cú pháp bằng renderer Mermaid trên máy, vì phải cài `@mermaid-js/mermaid-cli` hoặc tải `mermaid.js`, mà P07 không cho cài. PNG là bản vẽ tay cùng nội dung. Nếu sinh viên đồng ý cài, có thể kiểm bằng `npx @mermaid-js/mermaid-cli -i design/continuous-perf-testing.md`.
- Closure tính bằng regex `require('./…')` tĩnh, không bắt `require` động hay `import()`. Với SUT hiện tại thì đủ (chỉ có 1 `require` nội bộ).
