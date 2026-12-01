# [AI draft P07-1] Mô hình Continuous Performance Testing (CPT) cho EShop backend

> Bản AI đầu (Claude Code, chat B, claude-opus-5-5, 2026-12-01), lưu nguyên văn **trước** khi kiểm bằng demo và sửa. Bản dùng để nộp là `design/continuous-perf-testing.md`.

## 1. Trigger: theo dõi thay đổi của SUT

- SUT `eshop-sut` (`github.com/ttbhanh/eshop-sut`) thuộc người khác, nên **không** cài webhook hay GitHub Actions vào repo đó được. Thay vào đó dùng **polling read-only**:
  - Cứ 15 phút, chạy `git ls-remote` lấy SHA của `refs/heads/main` và `refs/pull/*/head`.
  - Có SHA mới thì `git fetch` vào một **bản clone riêng của runner** và lấy `git diff --name-only <sha_cũ>..<sha_mới>`.
- Webhook (nếu sau này có quyền, hoặc nếu fork repo về tài khoản mình):
  - Ưu: phản hồi tức thì, không tốn request rảnh.
  - Nhược: cần quyền admin repo, endpoint public, phải kiểm chữ ký `X-Hub-Signature-256`.
- Polling:
  - Ưu: không cần quyền, không mở cổng.
  - Nhược: trễ ≤ chu kỳ poll; giới hạn rate API (60 request/giờ không token); có thể bỏ sót commit trung gian nếu bị force-push.
- Không chạy mã của PR lạ trên máy có dữ liệu thật hay credential. Runner chỉ có quyền đọc repo SUT.

## 2. Quyết định chạy (gating theo diff)

| Nhóm đường dẫn | Ví dụ | Quyết định |
|---|---|---|
| Backend runtime | `backend/server.js`, `backend/database.js`, `backend/*.js` | **Chạy** smoke perf |
| Phụ thuộc | `backend/package.json`, `backend/package-lock.json` | **Chạy** smoke perf |
| Cấu hình chạy | `run_servers.sh`, `*.env*`, `compose.yaml`, `Dockerfile` | **Chạy** smoke perf |
| Test, CI | `tests/**`, `.github/**` | Bỏ qua (ghi lý do) |
| Frontend | `frontend-web/**`, `frontend-admin/**`, `frontend-mobile/**` | Bỏ qua (perf test chỉ đo API) |
| Tài liệu | `*.md`, `docs/**`, `*.json` collection Postman | Bỏ qua |
| Không khớp nhóm nào | — | **Chạy** (an toàn: mặc định chạy) |

Một commit chạm **bất kỳ** tệp nhóm "Chạy" thì chạy. Mỗi quyết định ghi lại `sha`, danh sách tệp và nhóm khớp vào `decisions.jsonl`.

Mức test theo rủi ro:

| Mức | Khi nào | Nội dung | Thời lượng |
|---|---|---|---|
| L1 smoke perf | Mỗi commit/PR được chọn chạy | Plan Load, 100 VU, think 1–3 s, giữ 3 phút | ~5 phút |
| L2 Load đầy đủ | Hằng đêm trên `main` nếu có thay đổi trong ngày; trước release | Plan Load chính thức (ramp 120 s + giữ 300 s) | ~7 phút + reset |
| L3 Stress + Spike | Hằng tuần, hoặc khi diff chạm `database.js`/`package*.json` | Plan Stress, Spike | ~12 phút |
| L4 Soak | Trước release, thủ công | Soak 15 phút, 100 VU | ~16 phút |

## 3. Môi trường và trạng thái

- Một máy cố định (laptop của bài: Ryzen 5 5500U, 12 luồng, 16 GB). Ghi hostname và tình trạng nguồn điện (AC) vào mỗi run.
- Trước mỗi run: `reset_sut.ps1` (dừng, khởi động lại backend, DB về seed, kiểm 5 sản phẩm). Sau run: reset lại.
- Pool user đăng ký trong setUp (600 user). Không dùng user chung giữa các run.
- JMeter chạy cùng máy với SUT nên có nhiễu; ghi CPU máy và JVM JMeter để loại run bất thường (CPU máy > 85% thì đánh dấu run "không tin cậy").

## 4. Phát hiện p95 regression

- Công cụ: `p95_regression.py` của skill `api-performance-testing-jmeter`, theo **từng label** `01`–`06`, loại `S0`/`N`.
- **Baseline:** trung vị p95 theo label của **3 run L1 gần nhất đã đạt** trên `main`.
- **Ngưỡng:** REGRESSION khi `delta% > 20%` **và** `delta ms > 5 ms`, mỗi bên ≥ 20 mẫu (`--threshold-pct 20 --min-abs-ms 5 --min-samples 20`).
  - Sàn 5 ms vì p95 ở mức L1 chỉ 2–10 ms. 20% của 5 ms là 1 ms, nhỏ hơn độ phân giải đo.
- **Xử lý nhiễu:**
  - Chỉ so cùng pha (cửa sổ giữ tải, bỏ ramp) và cùng mức tải.
  - Dữ liệu tích lũy (đơn hàng) làm p95 trôi theo thời gian, nên luôn reset DB và so cùng cửa sổ thời gian kể từ đầu run.
- **Xác nhận:** lần đầu gắn cờ thì **chạy lại L1 một lần**. Chỉ báo khi **2/2** run cùng REGRESSION trên cùng label. Nếu lần chạy lại OK thì ghi "flaky", không báo.
- Kết quả theo label: REGRESSION / IMPROVED / OK / INSUFFICIENT.

## 5. Đầu ra

- Báo cáo `regression.md` + `.jtl` + dashboard HTML lưu làm artifact (giữ 30 ngày).
- Có regression đã xác nhận: tạo issue ở repo **của mình** (không spam repo SUT), nêu label, p95 baseline và candidate, delta, SHA, link artifact.
- **Cập nhật baseline có kiểm soát:**
  - Chỉ cập nhật khi run OK, hoặc khi người duyệt chấp nhận thay đổi (IMPROVED, hay regression có chủ đích).
  - **Không** tự nâng baseline khi REGRESSION.

## 6. Flow chart

```mermaid
flowchart TD
  A[Poll git ls-remote 15 phút] --> B{SHA mới?}
  B -- Không --> A
  B -- Có --> C[git diff --name-only]
  C --> D{Chạm backend/deps/config?}
  D -- Không --> E[Ghi lý do bỏ qua] --> A
  D -- Có --> F[reset_sut.ps1]
  F --> G[Chạy L1 smoke perf]
  G --> H[p95_regression.py so baseline]
  H --> I{REGRESSION?}
  I -- Không --> J[Cập nhật baseline nếu OK] --> A
  I -- Có --> K[Chạy lại L1]
  K --> L{Vẫn REGRESSION?}
  L -- Không --> M[Ghi flaky] --> A
  L -- Có --> N[Tạo issue + artifact] --> A
```

## 7. Trade-off

| Khía cạnh | Chặt / nhiều | Lỏng / ít |
|---|---|---|
| Chi phí máy | L1 mỗi commit: ~5 phút/commit | Chỉ nightly: ~7 phút/ngày |
| Độ trễ phản hồi | Biết ngay commit gây chậm | Biết sau 1 ngày, khó tìm commit |
| False alarm | Ngưỡng 10%, không xác nhận: nhiều báo động giả | Ngưỡng 50%, xác nhận 2/2: bỏ sót regression nhỏ |
| Đại diện | Laptop chung JMeter: nhiễu, không giống production | Máy riêng: đắt hơn |
| Bảo trì baseline | Baseline trung vị 3 run: ổn định | Baseline 1 run: dễ lệch |
| Bảo mật | Chạy mã PR lạ: rủi ro | Chỉ chạy `main`: an toàn hơn |
