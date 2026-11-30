<!-- Bản làm việc. Ban đầu = bản AI ai-draft/load/P02c-assertions-listeners.md (2026-11-30). Chỉnh sửa ghi ở 'Lịch sử chỉnh sửa'. -->

# P02c — Assertion, listener và lắp plan Load (bản AI đầu, nguyên văn)

> **Trạng thái:** bản thiết kế do AI (Claude Code, chat B thực hiện, model claude-opus-5-5) tạo ngày 2026-11-30 ~18:09–18:20 (+07:00) theo prompt P02c. **Đề xuất AI chờ sinh viên duyệt**; "AI review" là AI tự kiểm, không phải human review. Bản làm việc: `HW05/design/assertions-listeners.md`. Plan: `HW05/plans/23120229_Load_20261130.jmx` (bản AI đầu nguyên văn: `HW05/ai-draft/load/23120229_Load_20261130.ai-draft.jmx`, sha256 `ea96205d…d0aa`), sinh bởi `_tools/HW05/plan_builder.py load`. **Chưa chạy run Load chính thức.**
>
> Căn cứ: workflow + rủi ro D1–D8 `design/workflow.md` (P02a), tham số `design/load-parameters.md` (P02b), contract probe P00/P02a, SRS `eshop-sut/README.md`, slide `docs/slide-notes.md`, skill `api-performance-testing-jmeter` (`references/prompt-templates.md` P-4/P-5, `references/review-checklist.md`).

## 1. Assertion theo bước

| Label | Assertion | Loại JMeter | Căn cứ SRS / contract | Rủi ro liên quan |
|---|---|---|---|---|
| `01 POST /api/login` | `A status 200`: mã 200 | Response Assertion (response_code, equals) | Contract P00: login đúng → 200 | — |
| | `A token is JWT`: `$.token` khớp regex `eyJ.+` | JSON Assertion (validate + regex) | FR-02 "Đăng nhập thành công trả về JWT Token" | D8 (response có `user.password` — không assert/lưu) |
| `02 GET /api/products?search` | `A status 200` | Response Assertion | Contract: search luôn 200 | — |
| | `A array and matches expect_hit`: body là mảng JSON; `expect_hit=1` → mảng không rỗng; `expect_hit=0` → `[]` | JSR223 Assertion (Groovy, `JsonSlurper`, cache) | FR-05 "tìm theo tên sản phẩm", "không có kết quả… empty state"; probe P02a 18 từ khóa | D7 (chỉ dùng từ khóa đã probe, không chữ hoa có dấu) |
| `03 GET /api/products/:id` | `A status 200` | Response Assertion | Contract | — |
| | `A id == pid`: `$.id` bằng `${pid}` | JSON Assertion (validate) | FR-06 chi tiết SP đúng id | **D3**: id không tồn tại vẫn 200 `{}` → chỉ status sẽ bỏ sót |
| | `A has name`: `$.name` tồn tại | JSON Assertion (exists) | FR-06 "Tên" | D3 |
| `04 POST /api/cart` | `A status 200` | Response Assertion | Contract | — |
| | `A Added to cart`: body chứa `"message":"Added to cart"` | Response Assertion (substring) | FR-07 thêm vào giỏ; contract P00 | D2 (giỏ không xóa — không assert trạng thái giỏ) |
| `05 POST /api/checkout` | `A status 200` | Response Assertion | Contract | — |
| | `A orderId is number`: `$.orderId` khớp `\d+` | JSON Assertion (validate + regex) | FR-08 tạo đơn; contract `{"orderId":N}` | D4 (total tính từ price chuỗi — nếu ép kiểu hỏng, total=0 vẫn tạo đơn; xem §4), D5 |
| `06 GET /api/orders/my-orders` | `A status 200` | Response Assertion | Contract | — |
| | `A contains new orderId`: body chứa `"id":${orderId},` | Response Assertion (substring) | FR-11 xem đơn của chính mình; xác nhận giao dịch bước 5 đã ghi | D6 (payload lớn dần — substring vẫn đúng) |
| `S0 POST /api/register` (setUp) | 200 + chứa `User registered successfully` | Response Assertion ×2 | Contract register | D1 (trùng email vẫn 200 — kiểm bằng số mẫu `S0` = 600) |

Bổ trợ không phải assertion nhưng giúp lộ lỗi: extractor có giá trị mặc định dễ nhận (`NO_TOKEN`, `NONE`, `NA`, `NO_ORDER`) → nếu trích hỏng, request sau sẽ fail assertion của chính nó (401, `id` không khớp, không có `orderId`).

### Duration Assertion: **không dùng**

- Tiêu chí P02b "p95 < 800 ms" là ngưỡng **tổng hợp** trên phân phối của cả pha hold, đánh giá sau run bằng `jtl_stats.py`. Duration Assertion áp lên **từng mẫu**: một mẫu chậm > 800 ms sẽ bị đánh `success=false`, trộn "chậm" vào "lỗi" → error% không còn nghĩa là lỗi chức năng, và tiêu chí error < 1% bị ảnh hưởng bởi latency.
- Bảo vệ treo: `response_timeout = 10 000 ms`, `connect_timeout = 5 000 ms` ở HTTP Request Defaults — mẫu quá 10 s thành lỗi thật (timeout), có nghĩa vận hành rõ.
- Nếu sinh viên muốn có cảnh báo từng mẫu, chỉ nên đặt ngưỡng rất rộng (vd 4 s theo S11.2 tr.7) — ghi là đề xuất, mặc định tắt.

## 2. Listener / report view

Đề §6 T1 tr.4: ba plan phải dùng ba loại listener khác nhau, không lặp. Kết quả chính thức luôn lấy từ `-l <run>.jtl` (đầy đủ) + `-e -o <dashboard>`; listener trong plan là **report view** thứ hai, xem được trong GUI bằng cách nạp `.jtl` ("Browse…"/"Filename") để chụp ảnh minh chứng.

| Plan | Listener | Lý do chọn | Chi phí khi chạy tải | Cấu hình |
|---|---|---|---|---|
| **Load** | **Aggregate Report** | Tiêu chí Load là p95 theo label → Aggregate hiển thị Median/90%/95%/99%, error%, throughput theo label, khớp trực tiếp tiêu chí | Giữ mọi giá trị elapsed theo label để tính percentile → bộ nhớ O(số mẫu); Load ~15–20k mẫu → vài MB, chấp nhận được | Trong Thread Group chính (không nhận mẫu setUp); `filename=${__P(listener_file,)}` (mặc định trống → không ghi tệp trùng với `-l`); `error_logging=false` |
| **Stress** | **Summary Report** | Stress có nhiều mẫu nhất (bậc tăng tới gãy); Summary chỉ giữ tổng/trung bình/min/max/std/error%/throughput theo label → nhẹ nhất; percentile lấy từ `.jtl` bằng script | O(số label) | Như trên |
| **Spike** | **View Results Tree – chỉ lỗi** | Spike ngắn; điều quan trọng là xem **lỗi nào** xuất hiện ở đỉnh đột biến (timeout? 5xx? BindException?) → VRT cho xem request/response từng lỗi | Nặng nếu ghi mọi mẫu (giữ response); bật `error_logging=true` ("Log/Display Only: Errors") để chỉ giữ mẫu lỗi | Như trên + errors only |

Lưu tệp: mọi listener dùng cùng `saveConfig` (CSV, có header; timeStamp, elapsed, label, responseCode, responseMessage, threadName, dataType, success, failureMessage, bytes, sentBytes, grpThreads, allThreads, URL, Latency, IdleTime, Connect; **không** lưu response data/headers — tránh lưu mật khẩu trả về từ login, D8). Khi muốn listener ghi tệp riêng: `-Jlistener_file=<path>`.

Phân bổ trên được ghi để P03 dùng cho Stress/Spike.

## 3. Cấu trúc plan `23120229_Load_20261130.jmx`

- **Test Plan** `23120229_Load_20261130` — User Defined Variables (đều là `${__P(name,default)}`):

| Biến | Mặc định | Nguồn |
|---|---|---|
| `HOST`, `PORT` | `localhost`, `3000` | SUT local |
| `DATA` | `../data` (tương đối với thư mục chứa `.jmx` → `HW05/data`) | không đường dẫn tuyệt đối |
| `SETUP_THREADS` | 5 | đăng ký 600 user nhanh |
| `VU` | 100 | P02b |
| `RAMPUP` | 120 | P02b |
| `DURATION` | 420 (= 120 ramp + 300 hold) | P02b |
| `THINK_MS`, `THINK_JITTER_MS` | 1000, 2000 | P02b (uniform 1–3 s) |

- **HTTP Request Defaults**: `${HOST}:${PORT}`, http, UTF-8, connect 5 s, response 10 s; keep-alive bật ở từng sampler.
- **Header Manager** `Content-Type: application/json` (toàn plan); Bearer ở từng sampler cần xác thực (bước 4–6).
- **setUp Thread Group** `${SETUP_THREADS}` thread, loop vô hạn nhưng CSV `users.csv` riêng (`shareMode.group`, `recycle=false`, `stopThread=true`) → đăng ký đúng mỗi dòng một lần; sampler `S0 POST /api/register`.
- **Thread Group** `Load - 6-step shopping workflow`: `${VU}` thread, ramp `${RAMPUP}`, scheduler duration `${DURATION}`, loop vô hạn, lỗi → `startnextloop` (một bước hỏng thì bỏ phần còn lại của phiên, tránh dây chuyền lỗi sai nguyên nhân).
  - CSV `users.csv`, `search_keywords.csv`, `orders.csv` (`shareMode.all`, `recycle=true`, `stopThread=false`).
  - Uniform Random Timer `${THINK_MS}` + [0, `${THINK_JITTER_MS}`).
  - 6 sampler + assertion (§1) + extractor/hậu xử lý: `X token`; `X pid (random match)` + `P fallback pid when no result`; `X name, price` + `P total = price x quantity` (Groovy, ép kiểu, lỗi → total 0); `X orderId`.
  - Listener `L Aggregate Report`.

Tiền tố tên phần tử: `A` assertion, `X` extractor, `P` post-processor Groovy, `H` header, `T` timer, `L` listener, `S0` sampler setUp.

## 4. AI review (tự kiểm, không thay human review)

- Đã đối chiếu với `references/review-checklist.md` của skill: có correlation (token/pid/orderId), assertion nội dung cho mọi bước, CSV `shareMode.all` + pool 600 ≥ VU 100, không đăng nhập sai, không listener nặng (VRT không dùng ở Load), setUp tách tiền tố `S0` và listener chỉ trong TG chính, không đường dẫn tuyệt đối (grep), tên tệp đúng quy ước, ngày 20261130 = ngày tạo.
- Điểm có thể sai, cần dry-run xác nhận: (1) `${VU}` từ UDV dùng được trong trường Thread Group; (2) `DATA=../data` được JMeter giải theo thư mục `.jmx`; (3) JSON Assertion regex `\d+` với `orderId` số; (4) JSR223 Assertion `AssertionResult` hoạt động như mong đợi; (5) nếu `pprice` hỏng (`NA`), total=0 vẫn tạo đơn → assertion không bắt được ở bước 5 (chỉ lộ ra nếu `A id == pid`/`A has name` ở bước 3 đã fail trước — và khi bước 3 fail thì `startnextloop` đã bỏ bước 4–6).
- Quyết định chờ sinh viên duyệt (thêm vào 10 quyết định P02a/P02b): (11) không dùng Duration Assertion; (12) phân bổ listener Load=Aggregate, Stress=Summary, Spike=VRT chỉ lỗi; (13) `startnextloop` khi lỗi.

## Lịch sử chỉnh sửa

| Ngày | Người/AI | Thay đổi | Lý do |
|---|---|---|---|
| 2026-11-30 | AI (chat B, P02c) | Tạo từ bản AI đầu, chưa sửa | — |
| 2026-11-30 | AI (chat B, P02c dry-run — AI tự sửa, không phải human review) | Bước 2: thay JSR223 Assertion dùng `groovy.json.JsonSlurper` bằng kiểm chuỗi (`startsWith('[')`/`endsWith(']')`, rỗng ⇔ `[]`); thêm JSON Assertion `A valid JSON` (`$`) để vẫn kiểm body là JSON | Dry-run 1 (`_tools/HW05/work/p02c-dryrun/pos-1-groovy-fail/`): 13/13 mẫu search fail `GroovyBugError … Unsupported class file major version 68` — Groovy kèm JMeter 5.6.3 không đọc được class của Java 24 khi phân giải lớp JDK/JSON |
| 2026-11-30 | AI (chat B, P02c dry-run — AI tự sửa) | Bước 3: hậu xử lý `P total = price x quantity` bỏ `try/catch (Exception)`, dùng `isLong()`/`isInteger()` của Groovy; không phải số → total 0 | Dry-run 2 (`pos-2-groovy-thread-death/`): cùng lỗi Groovy/Java 24 ở `catch (Exception)`, lỗi ở PostProcessor **làm chết thread** (`Uncaught exception in thread`) → Thread Group dừng sau 1 vòng, chỉ 4 mẫu workflow. Bản calibration P02b không gặp vì script total ở đó không có try/catch |
| 2026-11-30 | AI (chat B, P02c) | Ghi nhận giới hạn: khi JSR223 Assertion fail, cột `failureMessage` của `.jtl` CSV để trống (thông điệp chỉ có trong XML/listener — `p02c-dryrun/neg-xml/neg.xml`). Chưa sửa plan; khi phân tích lỗi search dùng XML/listener hoặc đối chiếu URL + keyword | Dry-run âm (`neg/`, `neg-xml/`) |
| 2026-11-30 | AI (chat B, P02d — AI tự sửa, không phải human review) | Bước 2: đổi thứ tự — JSR223 `A array and matches expect_hit` trước, JSON Assertion `A valid JSON` cuối. Bước 3: `A has name` từ JSON Assertion → Response Assertion regex `"name":"[^"]+"`; **thêm** `A price is integer` (Response Assertion regex `"price":"?[0-9]+"?[,}]`) làm guard trước khi tính total; JSON Assertion `A id == pid` để cuối. Diff: `evidence/dryrun/p02d-diff-p02c-to-plan.txt` | (1) P02c dry-run âm: cột `failureMessage` CSV trống. Nguyên nhân xác nhận ở P02d: JSON Assertion pass trả thông điệp rỗng (không null), JMeter ghi thông điệp không-null đầu tiên → che thông điệp fail phía sau. Sau sửa, dry-run âm P02d có đủ thông điệp (`_tools/HW05/work/p02d-dryrun/neg/failures.txt`). (2) Khoảng hở P02c §4.5: giá trích hỏng → total 0 vẫn tạo đơn; guard chặn từ bước 3 (`startnextloop` bỏ bước 4–6). Dry-run dương P02d: 630 mẫu, 0 lỗi, guard đạt với giá chuỗi (id 2, 4) và số (id 1, 3, 5). Guard chưa thử âm với giá không phải số vì SUT không có dữ liệu như vậy (không sửa SUT) |
| 2026-11-30 | AI (chat B, P02d) | Ghi chú thực thi (không đổi plan): HTML dashboard gộp mẫu setUp `S0` vào Total; khi tạo report chính thức dùng `-Jjmeter.reportgenerator.sample_filter=^0[1-6] .*` (đã thử: Total 630 → 30 mẫu, `_tools/HW05/work/p02d-dryrun/pos/dashboard-filtered/`) hoặc giữ nguyên và ghi chú — chờ sinh viên chọn | P02d AI review mục 8 |
