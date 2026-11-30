# Khung prompt từng bước cho AI thiết kế plan JMeter

Mỗi bước một prompt. Dán **output đã review** của bước trước vào bước sau; đừng để AI tự nhớ. Thay `<...>` bằng dữ liệu thật. Lưu nguyên văn prompt + output vào AI log, và bản AI đầu (trước khi sửa) vào `ai-draft/`.

Ngữ cảnh chung đặt ở đầu mọi prompt:

```
SUT: <tên>, base URL <http://host:port>. Công cụ: Apache JMeter <version>, chạy non-GUI, không plugin.
Phần cứng: <CPU core/thread, RAM>; JMeter <cùng/khác> máy với SUT.
Contract thật (đã probe): <dán bảng request/response đã che token>.
Trạng thái/chặn: <lockout: khóa sau N lần sai, X s; dữ liệu tích lũy...>; reset: <cách>.
Baseline 1 VU: <bảng p50/p95 theo label>.
```

## P-1 Workflow + correlation

```
Thiết kế workflow end-to-end cho một virtual user gồm các bước: <danh sách>.
Với mỗi bước: method, path, header, body (dùng biến ${...}), dữ liệu đầu vào lấy từ đâu,
giá trị nào cần trích từ response (JSON Extractor: tên biến, JSONPath, match no, default)
và được dùng ở bước nào. Giải thích bước nào thuộc nhóm auth-heavy / read-heavy / transactional.
Chưa chọn số VU hay listener.
```

## P-2 Dữ liệu CSV

```
Từ workflow đã chốt (dán), thiết kế các tệp CSV: tên tệp, cột, số dòng, ví dụ 3 dòng,
cấu hình CSV Data Set Config (shareMode, recycle, stopThread, ignoreFirstLine, đường dẫn tương đối).
Ràng buộc: mỗi VU một tài khoản (số dòng users >= số VU tối đa = <N>) để tránh lockout chéo;
tài khoản được tạo bằng <setUp Thread Group gọi register | script seed>.
```

## P-3 Tham số theo loại test

```
Với workflow + CSV đã chốt, đề xuất tham số cho <Load | Stress | Spike | Soak>:
số thread, ramp-up, thời lượng/hold, số vòng, think-time (loại timer + giá trị), các bậc tải (nếu có).
Căn cứ: baseline 1 VU (dán), phần cứng (dán), JMeter chung máy SUT, pool user <N>.
Mục tiêu của loại test: <Load: đạt SLO ở tải dự kiến | Stress: tìm điểm gãy và kiểu gãy, phục hồi |
Spike: nhảy tức thời, đo thời gian phục hồi | Soak: tải vừa 10–15 phút, tìm drift/rò rỉ>.
Giải thích từng con số; nêu giả định về người dùng thật (think-time).
Chỉ dùng Thread Group chuẩn (không plugin).
```

## P-4 Assertion

```
Đề xuất assertion cho từng sampler: status code VÀ nội dung đúng nghiệp vụ
(JSON Assertion / Response Assertion), dựa trên contract thật (dán).
Ví dụ: login có token; detail có id = id yêu cầu; checkout có orderId; lịch sử chứa orderId vừa tạo.
Có thêm Duration Assertion theo SLO <ms> không? Nêu lý do.
```

## P-5 Listener / report view

```
Plan này dùng listener <loại được giao> (các plan khác dùng <...>; không lặp loại).
Cấu hình để không làm nặng run tải (vd chỉ lưu lỗi cho View Results Tree), và dùng -l để ghi .jtl đầy đủ.
Liệt kê thuộc tính lưu kết quả (jmeter.save.saveservice.*) cần bật.
```

## P-6 Lắp plan + đặt tên

```
Lắp thành tệp .jmx JMeter <version> hoàn chỉnh từ các phần đã chốt (dán).
Tên tệp: <quy ước của đề, vd {StudentID}_Load_{YYYYMMDD}.jmx>. Tham số hóa host/port/thời lượng bằng ${__P(name,default)}.
Đường dẫn CSV tương đối. Không chèn giá trị tuyệt đối của máy tôi.
```

Sau P-6: chạy thử 1 VU ngắn, rồi review bằng [review-checklist.md](review-checklist.md) trước khi chạy tải.

## P-7 (sau khi chạy) Phân tích

```
Đây là kết quả JMeter (<.jtl đầy đủ / statistics.json / bảng>) của run <loại>, tải <...>, phần cứng <...>,
và CSV tài nguyên process backend. Hãy phân tích: p95/p99 theo request, throughput, error rate,
xu hướng theo thời gian, điểm bão hòa; đề xuất ngưỡng hiệu năng (SLO) và các tối ưu cụ thể.
```

Không gợi ý trước cho AI chỗ "cần bắt lỗi" — Task review phải dựa trên output thật của AI.
