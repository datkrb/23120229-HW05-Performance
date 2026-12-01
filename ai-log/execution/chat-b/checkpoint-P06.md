## Checkpoint P06 — Task 2: phân tích bằng AI và tìm chỗ AI hiểu sai

### Input cô lập

`_tools/HW05/work/p06-ai-input/`, gồm 18 tệp. sha256 lưu ở `analysis/ai-raw/T2-input-SHA256SUMS.txt`. Sau 2 lượt AI, `sha256sum -c` vẫn OK.

| Tệp | sha256 (rút gọn) |
|---|---|
| Load `.jtl` | `51684349…` |
| Stress `.jtl` | `58cbfd76…` |
| Spike `.jtl` | `057f3637…` |
| Soak150 `.jtl` | `e8a40ca1…` |
| Soak100 `.jtl` | `f3038338…` |
| 5 `monitor-backend.csv` | (xem tệp sha256) |
| 4 `.jmx` | Load `a960d31e…`, Stress `d2fe8e8b…`, Spike `3c2e7687…`, Soak `24e41010…` |
| `sut/server.js` | `e2263811…` |
| `sut/database.js` | `50012f35…` |
| `sut/package.json` | `b42d2fd7…` |
| `context.md` | `af038054…`, chỉ chứa sự thật môi trường; bản sao ở `analysis/ai-raw/T2-input-context.md` |

- Các `.jtl` được copy byte-exact (đã `cmp`).
- Hạn chế: `.jmx` còn chú thích thiết kế, ví dụ "150 ≈ 76% bậc ổn định cao nhất của Stress". Điều này đã ghi trong `T2-misinterpretations.md`.

### 2 lượt AI

| Lượt | Cách chạy | Prompt | Output | Script |
|---|---|---|---|---|
| T2-1 | Subagent Claude Code (Agent tool, `general-purpose`, ngữ cảnh trắng, không fork), 12:54:58 → ~13:00 (+07:00), 16 lần gọi tool | `analysis/ai-raw/T2-1-prompt.md` (sha256 `4154fd3c…`) | `T2-1-output.md` (`d3502c05…`) | `T2-1-artifacts/` (pandas/numpy) |
| T2-2 | **Cùng subagent** (SendMessage), ~13:03 → 13:05 | `T2-2-prompt.md` (`61d6eb41…`) | `T2-2-output.md` (`2482be64…`) | Không tạo tệp mới |

- Output được chép nguyên văn từ tin nhắn hand-back, chỉ bỏ 2 dấu cách thụt đầu dòng do harness thêm vào. Tệp transcript của subagent trống (0 byte), nên không trích tự động được.
- Commit: `344cb9f` (T2-1), `55d2791` (T2-2).

### Đối chiếu

Tệp `analysis/T2-misinterpretations.md`, commit `92b9a73`.

- Lệnh tái lập: `python -I -X utf8 _tools/HW05/p06_verify.py _tools/HW05/work/p06-ai-input _tools/HW05/work/p06-ref/verify.json HW05/results`. Script dùng cùng quy ước t0/pha/nearest-rank với AI.
- Kết quả lưu ở `analysis/t2-verify/` (`verify.json`, `jtl_stats-*.md`).
- **Kiểm 35 nhóm claim: 26 đúng, 6 sai/lệch thật, 3 không kiểm chứng được.**
- AI **không** đọc nhầm cột/đơn vị, không gộp `S0`/`N`, không lấy trung bình thay percentile, không nội suy percentile. Ba ví dụ tiêu biểu:
  1. **M1 (sai khái niệm).** AI nói "hàng đợi tăng không giới hạn" ở S5. Thực tế là mô hình đóng: số request đang xử lý (theo Little's law) tăng 22,5 → 103,7, còn `allThreads` lớn nhất là 305. Hàng đợi bị chặn bởi số VU.
  2. **M2 (sai pha).** p95 theo endpoint ở S6 AI lấy cửa sổ 300–360 s (06 906, 05 830, 04 303). Bảng bậc của chính AI lại bỏ ramp, tức 310–360 s, ở đó giá trị là 06 **910**, 05 **835**, 04 **305**.
  3. **M3 (mốc ramp).** Tóm tắt ghi "06 từ ~0,7 KB", nhưng đó là cửa sổ 0–60 s đang ramp (683 B). §5 dùng khối 2 phút: tính lại được **1.322 B** (AI ghi 1.357), cuối run **17.765 B**.
- **Ngưỡng:** SLO 3 của AI (2× trên các phần ba) **không khớp K4** đã duyệt. Theo K4, Soak100 là 1,65× nên không đạt; theo ngưỡng 2× thì "đạt sát". Các SLO 1, 2, 4, 5 khớp dữ liệu và bằng hoặc chặt hơn tiêu chí đã duyệt.

### Phân loại tối ưu

Tệp `analysis/T2-optimizations.md`, commit `4dd80f6`. Tổng 14 mục:

| Phân loại | Số mục | Gồm |
|---|---|---|
| Feasible, nhắm đúng vấn đề | 1 | O1: index `orders(user_id)` + phân trang `my-orders` |
| Feasible, không giải quyết vấn đề đo được | 4 | O2 WAL, O3c, O4, O7b |
| Feasible, chỉ về bảo mật hoặc phép đo | 5 | O3a, O3d, O5a, O7c, O7d |
| Feasible, tác động chưa kiểm chứng | 2 | O5b (bẫy dòng 162 sửa object `row`), O6 cluster |
| **Hallucinated** | 2 | O3b, O7a |

- O3b: AI hứa login nhanh hơn, nhưng UPDATE ở dòng 47–50 không có callback và `res.json` ở dòng 52 trả ngay, còn `01` p50 đã là 2 ms.
- O7a: AI nói `NODE_ENV=production` nhanh hơn "vài %", nhưng API này chỉ trả JSON, không có view.

Không sửa SUT, không chạy thử tối ưu nào.

### Checklist cho sinh viên

`review/t2-human-review.md`, có các cột Đồng ý SV / Sửa / Ghi chú SV và mục E để sinh viên ghi chỗ tự phát hiện thêm.

**Log:** EXEC-P06-001 (subagent T2-1), EXEC-P06-002 (subagent T2-2), EXEC-P06-003 (P06 của chat B). Commit cuối: `docs(p06): review checklist, manifest, AI log`.
