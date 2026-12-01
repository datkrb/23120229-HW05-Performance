---
name: api-performance-testing-jmeter
description: "Quy trình AI-first có human review để kiểm thử hiệu năng REST API bằng Apache JMeter: map workflow vào nhóm endpoint auth-heavy/read-heavy/transactional, probe contract thật, xử lý lockout/rate limit và reset trạng thái, để AI thiết kế từng bước plan Load/Stress/Spike/Soak data-driven (CSV), review và sửa plan AI, chạy non-GUI ra .jtl + HTML dashboard kèm giám sát tài nguyên backend, tính số liệu chuẩn từ raw .jtl (p50/p95/p99, RPS, error%, theo cửa sổ), tìm ngưỡng soak, bắt lỗi AI đọc sai chỉ số, phân loại đề xuất tối ưu feasible/hallucinated, gắn cờ p95 regression. Dùng khi muốn load/stress/spike/soak test một API, viết/review .jmx, phân tích .jtl hay dashboard JMeter, so p95 giữa hai lần chạy, đo tài nguyên backend khi chạy tải — kể cả khi chỉ nói 'chạy JMeter cho endpoint X', 'p95 có regression không', 'đọc giúp file jtl'. Không dùng cho test chức năng UI hay Core Web Vitals."
---

# API performance testing với JMeter (AI-first, human-in-the-loop)

Skill giữ **phương pháp** để AI soạn và người làm bài kiểm soát một đợt kiểm thử hiệu năng API: từ phạm vi, thiết kế plan, chạy, đến phân tích có kiểm chứng và theo dõi regression. AI soạn từng bước và giải thích; người quyết định mục tiêu, review và chịu trách nhiệm (slide AI-first "AI drafts & explains; you set targets & judge"). Số VU, thời lượng, tên tệp, rubric, nơi đăng bug… lấy từ đề hoặc yêu cầu hiện tại — không phải mặc định của skill. Với bài môn học, dùng kèm skill quy trình chung (vd `software-testing-ai-first`) để ghi AI log.

Lý do skill nhấn mạnh "số liệu chuẩn từ raw `.jtl`": dashboard và bản tóm tắt AI đều có thể nội suy percentile, gộp sampler setUp, hoặc lấy trung bình che mất đuôi. Chỉ số tính trực tiếp từ raw log, có ghi phương pháp, mới dùng được làm bằng chứng và làm "giá trị đúng" khi review AI.

## Khi nào đọc tệp nào

| Bước | Đọc |
|---|---|
| Lập phạm vi, probe contract, xử lý lockout/reset | [references/scoping-and-state.md](references/scoping-and-state.md) |
| Prompt từng bước để AI thiết kế plan | [references/prompt-templates.md](references/prompt-templates.md) |
| Review plan AI, ghi diff và lý do AI sai | [references/review-checklist.md](references/review-checklist.md) |
| Chạy non-GUI, giám sát tài nguyên, reset giữa run | [references/execution.md](references/execution.md) |
| Đọc chỉ số, ngưỡng soak, review phân tích AI, regression p95, báo bug/đăng issue (kiểm autolink `#số`) | [references/analysis-and-regression.md](references/analysis-and-regression.md) |
| Dựng plan mới từ khung có sẵn | [assets/workflow-template.jmx](assets/workflow-template.jmx) |

Script trong `scripts/` (Python 3.9+ thư viện chuẩn; PowerShell 5.1+ trên Windows):

| Script | Việc |
|---|---|
| `jtl_stats.py` | Thống kê theo label + TOTAL (n, err%, avg, min, p50/p90/p95/p99, max, RPS), tùy chọn theo cửa sổ thời gian; loại label theo tiền tố; lọc pha `--from-s/--to-s`; `--split-errors` tách lỗi SUT và lỗi `Non HTTP response code` (load generator); xuất Markdown/JSON; ghi phương pháp percentile |
| `p95_regression.py` | So 2 `.jtl` (baseline/candidate) theo label: p95 delta ms và %, cờ REGRESSION/IMPROVED/OK theo ngưỡng % **và** ngưỡng ms tuyệt đối (lọc nhiễu), mẫu tối thiểu; exit code 1 khi có regression (dùng làm gate CI) |
| `recovery_time.py` | Spike: baseline [a,b) → ngưỡng `max(2×p95_base, p95_base+10 ms)` và `err_base+1 pp`; recovery time = từ hết đỉnh tới đầu chuỗi N cửa sổ liên tiếp đạt ngưỡng; bảng theo cửa sổ; exit 2 khi lỗi đầu vào |
| `soak_trend.py` | Soak: cửa sổ 60 s (req/s, p50/p95/p99, lỗi SUT/JMeter, p95 theo label), xu hướng p95 (nửa đầu/nửa sau + hồi quy ms/phút), bộ nhớ process từ CSV monitor (max, dốc MB/phút) → max stable RPS, memory ceiling |
| `monitor_process.ps1` | Lấy mẫu CPU%, Working Set, Private Bytes, handles, threads của một PID, process đang LISTEN ở một cổng, hoặc process có dòng lệnh chứa chuỗi (`-CommandLineMatch 'ApacheJMeter.jar'` → chọn JVM thật, không phải launcher), mỗi N giây ra CSV; dừng theo thời lượng hoặc khi process dừng |
| `capture_window.ps1` | Chụp **riêng một cửa sổ** (PrintWindow) làm bằng chứng — không chụp toàn màn hình để tránh lộ nội dung khác |

## Quy trình

Bám 7 bước của slide S11.2 tr.26–30 (môi trường → tiêu chí → thiết kế → cấu hình → hiện thực → chạy → phân tích & chạy lại) và vòng lặp Model → Script → Baseline → Run → Analyze → Tune (AIF tr.17).

### 1. Phạm vi và trạng thái (chi tiết: scoping-and-state.md)

- Map workflow end-to-end vào nhóm endpoint: **auth-heavy** (login, token), **read-heavy** (list/search/detail), **transactional** (ghi: cart, order). Một workflow nên chạm đủ các nhóm mà đề yêu cầu; ghi bảng `bước | method path | nhóm | requirement`.
- **Probe contract thật** trước khi cho AI viết plan: gọi từng request bằng script/curl, lưu request/response (che token). AI hay đoán sai đường dẫn, tên trường, mã lỗi; spec/README có thể khác implementation.
- Liệt kê **trạng thái dùng chung** (giỏ in-memory, bộ đếm đăng nhập sai, dữ liệu tích lũy) và **cơ chế chặn** (lockout, rate limit, token hết hạn). Đo chúng thực nghiệm bằng tài khoản riêng, không bằng tài khoản seed dùng chung.
- Chọn cách **reset** giữa các run (restart + seed lại, chờ hết hạn, pool dữ liệu mới theo run-id) và hệ quả của từng cách.
- Chạy **baseline 1 VU** (vài chục vòng) — đây là tham chiếu cho mọi lựa chọn tham số sau.

### 2. Thiết kế từng bước với AI (chi tiết: prompt-templates.md)

Không dùng một prompt chung. Theo thứ tự, mỗi bước một prompt, có input là output đã review của bước trước:

1. Workflow + correlation (trích token/id từ response, truyền vào request sau).
2. CSV data: tệp, cột, `shareMode`, `recycle`/`stopThread`, số dòng ≥ số VU tối đa.
3. Tham số theo **loại test** (Load / Stress / Spike / Soak) có căn cứ baseline 1 VU và phần cứng — không chép số VU của slide (slide dành cho hệ thống production).
4. Assertion (status + nội dung/JSON đúng nghiệp vụ, không chỉ status code).
5. Listener / report view (mỗi plan một loại khác nhau nếu đề yêu cầu; listener nặng tắt khi chạy tải).
6. Tên plan theo quy ước truyền vào (vd `{StudentID}_{ScenarioType}_{YYYYMMDD}`).

**Lưu bản AI đầu nguyên văn** vào `ai-draft/` (prompt + output + tệp `.jmx` đầu) trước khi sửa, để review/diff là có thật.

### 3. Human review plan AI (chi tiết: review-checklist.md)

Chạy checklist trên mỗi plan, ghi bảng `vấn đề | bằng chứng trong .jmx | sửa | vì sao AI sai (prompt / giới hạn model / đặc tính endpoint)` và giữ diff giữa bản AI và bản cuối. Lỗi thường gặp: ramp-up/think-time phi thực tế, VU vượt pool user hoặc phần cứng, thiếu correlation, assertion yếu, CSV chia sẻ sai, lockout làm bẩn run, View Results Tree trong run tải, setUp lẫn vào số liệu, đường dẫn tuyệt đối.

### 4. Thực thi (chi tiết: execution.md)

```
jmeter -n -t <plan>.jmx -l <run>.jtl -j <run>.log -e -o <run-dashboard>/ [-Jkey=value ...]
```

- `.jtl` CSV đầy đủ trường (timestamp, elapsed, label, responseCode, success, failureMessage, bytes, threads, Latency, Connect); không chỉ summary. Thư mục dashboard phải chưa tồn tại.
- Song song: `monitor_process.ps1 -Port <port> -IntervalSec 1 -DurationSec <run+buffer> -Out <csv>` cho process backend; chụp ảnh tool + monitor nếu đề yêu cầu.
- Reset theo quy trình đã chọn ở bước 1, **ghi từng bước** (lệnh, giờ, kiểm tra sau reset).
- Ghi rõ giới hạn khi load generator chạy cùng máy SUT (tranh CPU/RAM; số đo là của cấu hình chung máy).

### 5. Phân tích có kiểm chứng (chi tiết: analysis-and-regression.md)

```
python scripts/jtl_stats.py <run>.jtl --exclude-prefix <setUp-prefix> --window 10 --md stats.md --json stats.json
```

- Đọc theo label và theo thời gian: p95/p99 thay vì avg (AIF tr.15), throughput (req/s), error%, xu hướng theo cửa sổ (knee nơi latency bẻ cong, AIF tr.14).
- Tương quan với CSV tài nguyên (CPU, Working Set/Private Bytes) — Private Bytes tăng không hồi phục = nghi rò rỉ (AIF tr.13, tr.16).
- Ngưỡng soak/endurance: nêu **tiêu chí "ổn định"** trước khi đọc số (vd error% < 1% và p95 < ngưỡng SLO trong mọi cửa sổ, RPS không giảm > 10% giữa đầu và cuối), rồi báo max stable RPS và memory ceiling bằng số.

### 6. Review phân tích của AI

- Cho AI đọc `.jtl`/dashboard và đề xuất ngưỡng + tối ưu; lưu output nguyên văn.
- Bảng misinterpretation: `AI nói | giá trị đúng từ .jtl + lệnh tính | giải thích`. Chỉ ghi chỗ AI sai thật; nếu AI không sai chỉ số nào thì báo đúng như vậy, không dựng lỗi.
- Phân loại đề xuất tối ưu **feasible / hallucinated / không áp dụng** dựa trên mã và stack thật (vd "connection pool" cho driver SQLite một kết nối, "thêm index" cho cột đã có index hay bảng 5 dòng).

### 7. Regression p95 cho continuous testing

```
python scripts/p95_regression.py baseline.jtl candidate.jtl --threshold-pct 20 --min-abs-ms 5 --min-samples 20 --exclude-prefix S0
```

Exit 1 khi có label regression. Ngưỡng % kèm ngưỡng ms tuyệt đối để tránh báo động giả ở endpoint vài ms; chạy lặp baseline để biết mức nhiễu trước khi chọn ngưỡng (AIF tr.23–24).

## Ví dụ áp dụng (EShop, chỉ minh họa)

Workflow `POST /api/login` (auth) → `GET /api/products?search=` → `GET /api/products/:id` (read) → `POST /api/cart` → `POST /api/checkout` (transactional) → `GET /api/orders/my-orders`. Probe phát hiện lockout thật khóa sau 2 lần sai ~180 s (khác SRS 3 lần/30 s) và giỏ in-memory không xóa sau checkout → pool user riêng mỗi VU, setUp đăng ký lại sau restart, assertion my-orders chứa `orderId` vừa tạo. Baseline 1 VU p95 ≈ 5–10 ms/label trên laptop 6C/12T chung máy JMeter.
