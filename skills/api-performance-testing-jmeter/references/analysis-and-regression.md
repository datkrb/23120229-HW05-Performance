# Phân tích có kiểm chứng, ngưỡng soak, review AI, regression p95

## 1. Số liệu chuẩn từ raw `.jtl`

```
python scripts/jtl_stats.py run.jtl --exclude-prefix S0 --window 10 --md stats.md --json stats.json
```

- Percentile **nearest-rank**: sắp xếp `elapsed` tăng dần, p = giá trị thứ `ceil(p/100 × n)`. Luôn là một mẫu thật trong log, tái lập được bằng tay.
- Dashboard JMeter dùng percentile nội suy và **gồm sampler setUp vào Total** → có thể lệch vài ms ở mẫu nhỏ. Khi đối chiếu số, nêu rõ thuật toán và phạm vi mẫu.
- RPS = số mẫu / (kết thúc mẫu cuối − bắt đầu mẫu đầu) theo label hoặc toàn bộ. Không dùng thời lượng cấu hình của plan.
- error% = mẫu `success=false` / tổng. Một mẫu có thể fail vì assertion dù status 200 → xem `failureMessage`.
- `--window N`: bảng theo cửa sổ N giây (n, err%, p50, p95, RPS, số thread đang chạy lớn nhất) để thấy xu hướng/knee.

## 2. Cách đọc chỉ số

| Chỉ số | Đọc | Bẫy |
|---|---|---|
| p50 | trải nghiệm điển hình | |
| p90/p95 | phần đuôi phổ biến; dùng cho SLO | so p95 của 20 mẫu với p95 của 20 000 mẫu là không cùng độ tin cậy |
| p99, max | đuôi hiếm; nhạy với GC/nhiễu | max của một mẫu không phải "thời gian phản hồi" |
| avg | chỉ để tham khảo | che đuôi (AIF tr.15) |
| throughput | công việc/giây hệ thống chịu được | throughput tăng nhưng error tăng → goodput giảm (AIF tr.48) |
| error% | theo label và theo thời gian | 403 do lockout, 429 do rate limit khác lỗi server 5xx |

Tương quan với CSV tài nguyên: CPU chạm trần đúng lúc p95 bẻ cong → nghẽn CPU; Private Bytes tăng tuyến tính không giảm sau run → nghi rò rỉ/tích lũy dữ liệu trong RAM.

## 3. Ngưỡng soak / endurance

Nêu tiêu chí **trước** khi đọc số, ví dụ (điều chỉnh theo đề/SLO):

- Ổn định = trong mọi cửa sổ 30–60 s sau warm-up: error% < 1% **và** p95 < SLO **và** RPS không giảm > 10% so với cửa sổ đầu.
- Max stable RPS = RPS lớn nhất mà tiêu chí còn đúng (từ stress/step hoặc nhiều mức soak).
- Memory ceiling = Private Bytes / Working Set lớn nhất trong run + độ dốc MB/phút; nêu có hồi phục sau run không.

Báo bằng số cụ thể kèm lệnh/tệp nguồn. Ghi giới hạn (chung máy, thời lượng ngắn hơn soak thực tế).

## 3a. Lệnh soak

```
python scripts/soak_trend.py run.jtl --exclude-prefix S0 --from-s 120 --to-s 900 --window 60 --monitor monitor-backend.csv --md soak.md --json soak.json
```

Ổn định = mọi cửa sổ error SUT < 1% **và** trung vị p95 nửa sau ≤ 1.5× nửa đầu **và** req/s nửa sau ≥ 95% nửa đầu (ngưỡng đổi bằng tham số). Không ổn định → báo "ổn định tới t" và req/s đến đó. Bộ nhớ: max + độ dốc hồi quy MB/phút trên cùng pha; một run soak chỉ kết luận cho mức tải đã chạy.

## 3b. Thời gian phục hồi sau đột biến (Spike)

```
python scripts/recovery_time.py run.jtl --exclude-prefix S0 --baseline 60 115 --peak-thread-prefix "<tên Thread Group đỉnh>" --window 10 --md recovery.md
# hoặc --spike-start/--spike-end (giây theo trục .jtl, lệch cấu hình TG khoảng một think-time)
```

- Baseline = cửa sổ tải nền ổn định trước đỉnh. Ngưỡng phục hồi mặc định: p95 ≤ max(2× p95_base, p95_base + 10 ms), error ≤ err_base + 1 điểm %; cần 3 cửa sổ 10 s liên tiếp đạt.
- Báo: p95 trong đỉnh, thời điểm bắt đầu suy giảm, recovery time (hoặc "không phục hồi trong thời gian quan sát"), bảng theo cửa sổ.
- Closed model: request dở của VU đỉnh vẫn hoàn tất sau khi đỉnh kết thúc — tính trên mọi mẫu workflow, ghi rõ.

## 4. Review phân tích của AI

Bảng:

| # | AI nói (trích nguyên văn) | Giá trị đúng từ `.jtl` | Lệnh/tệp tính | Giải thích lỗi |
|---|---|---|---|---|

Các kiểu sai hay gặp: lấy avg làm p95; đọc p95 dashboard (gồm setUp) làm của workflow; nhầm ms/s; tính RPS bằng thời lượng cấu hình; gộp lỗi lockout 403 vào "server quá tải"; kết luận rò rỉ bộ nhớ từ một điểm; suy ra số VU tối đa vượt pool user. Chỉ ghi lỗi thật; nếu AI đúng thì ghi "khớp".

Phân loại đề xuất tối ưu:

| Đề xuất AI | Phân loại | Căn cứ (mã/stack/số liệu) |
|---|---|---|
| vd "thêm index cột name" | feasible / hallucinated / không áp dụng | vd truy vấn `LIKE '%x%'` không dùng được B-tree index; bảng 5 dòng |

"Hallucinated" = đề xuất dựa trên thành phần không tồn tại hoặc không hoạt động như AI nói trong stack thật (vd connection pool cho một kết nối SQLite dùng chung; Redis khi không có). Kiểm bằng mã nguồn, cấu hình, tài liệu thư viện — không bằng cảm giác.

## 5. Regression p95 (continuous performance testing)

```
python scripts/p95_regression.py baseline.jtl candidate.jtl --threshold-pct 20 --min-abs-ms 5 --min-samples 20 --exclude-prefix S0 --md regression.md
```

- REGRESSION khi `delta% > threshold-pct` **và** `delta ms > min-abs-ms` và cả hai bên đủ `min-samples`; IMPROVED khi giảm tương ứng; còn lại OK; thiếu mẫu → INSUFFICIENT. Exit code 1 nếu có REGRESSION (gate CI), 2 nếu lỗi đầu vào.
- Ngưỡng ms tuyệt đối tránh báo động giả: 4 → 6 ms là +50% nhưng vô nghĩa.
- Kiểm nhiễu: chạy baseline 2–3 lần, so baseline với chính nó; ngưỡng phải lớn hơn biến thiên quan sát được.
- Mô hình pipeline (AIF tr.23–24): commit → lọc theo đường dẫn thay đổi (chỉ chạy khi backend/route/DB đổi) → smoke tải ngắn trên PR với gate p95 → full load/soak nightly → stress trước release; so với baseline đã lưu, cập nhật baseline khi chấp nhận thay đổi. Trade-off: chi phí/thời gian chạy vs độ nhạy; báo động giả do nhiễu máy chung.

## 6. Báo bug hiệu năng / đăng issue

- Mỗi issue có: phạm vi đo (plan, VU, thời lượng, máy), số liệu lấy từ raw `.jtl` kèm lệnh tái lập, oracle (SRS/ngưỡng đã chốt) và mức lệch. Ghi rõ "nghi ngờ" khi chưa chứng minh nguyên nhân. Kiểm xem issue đã có chưa trước khi đề xuất đăng.
- Đăng idempotent: đặt marker HTML duy nhất trong body; dry-run chỉ đọc trước; đọc lại sau khi đăng; ảnh gắn theo commit cố định.
- **Kiểm autolink trước khi đăng (bằng máy, không đọc lướt):** trên GitHub, `#` + số ngoài code (`#\d+`) tự thành link sang issue/PR khác và tạo sự kiện *cross-referenced* trên issue đó; sửa body sau **không xóa** được sự kiện này. `@tên` cũng gửi thông báo cho tài khoản đó. Viết "lần thứ n"/"số n" hoặc để trong `` `code` ``. Đặt kiểm này trong dry-run và chặn lệnh đăng khi có (ví dụ `issue_refs()` trong script đăng của bài). Sự cố thật: cả AI soạn lẫn AI điều phối đọc body trước khi đăng đều bỏ sót "sai #2".
