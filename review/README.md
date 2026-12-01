# review/ — Chỉ mục human review cho sinh viên (23120229)

Lập bởi AI (Claude Code, chat B thực hiện) ngày 2026-11-30, cuối bước P03b. Thư mục này chứa phần **AI tự rà soát** (không phải human review) và **3 checklist sinh viên cần điền**. Đề §6 T1 tr.4–5: sinh viên review, sửa và chịu trách nhiệm các test plan; báo AI sai/thiếu gì và vì sao. Sau khi sinh viên điền và commit, chat thực hiện sẽ áp dụng quyết định vào `plans/`, `design/`, `data/` ở bước sau.

## 1. Ba checklist cần điền (cột "Quyết định SV", "Ghi chú SV", mục C ký xác nhận)

| Plan | Checklist | Số quyết định | AI review | AI sai/thiếu gì |
|---|---|---|---|---|
| Load `plans/23120229_Load_20261130.jmx` | `load-human-review.md` | 13 + H-O1…H-O6 | `load-ai-review-checklist.md` (12/12 sau sửa) | `load-ai-findings.md` (F1–F11) |
| Stress `plans/23120229_Stress_20261130.jmx` | `stress-human-review.md` | S1–S8 + S-O1…S-O4 | `stress-ai-review.md` (10/12, 2 mở) | `stress-spike-ai-findings.md` (mục Stress; G2) |
| Soak `plans/23120229_Soak_20261201.jmx` (P05) | `soak-human-review.md` | K1–K7 | — | `soak-ai-findings.md` (K-F1…K-F3) |
| Spike `plans/23120229_Spike_20261130.jmx` | `spike-human-review.md` | P1–P8 + P-O1, P-O2 | `spike-ai-review.md` (11/12, 1 mở) | `stress-spike-ai-findings.md` (G1–G3) |

## 2. Thứ tự nên đọc

1. **Bối cảnh:** `../submission-manifest.md` (yêu cầu đề), `../working-context.md` (trạng thái), `../design/workflow.md` (workflow 6 bước, CSV, State & reset, rủi ro D1–D8 — dùng chung 3 plan).
2. **Quyết định chung** (mục 3 dưới) — chọn một lần.
3. **Load:** `../design/load-parameters.md` → `../design/assertions-listeners.md` → `../evidence/calibration/steps.md` → `../evidence/dryrun/p02c-dryrun.md`, `p02d-dryrun.md` → `load-ai-findings.md`, `load-ai-review-checklist.md` → điền `load-human-review.md`.
4. **Stress:** `../design/stress.md` → `../evidence/dryrun/p03a-dryrun.md` → `stress-ai-review.md` → điền `stress-human-review.md`.
5. **Spike:** `../design/spike.md` → `../evidence/dryrun/p03b-dryrun.md` → `spike-ai-review.md`, `stress-spike-ai-findings.md` → điền `spike-human-review.md`.
6. Mở cả 3 `.jmx` bằng JMeter GUI (`D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat`) để xem cây phần tử; so với bản AI đầu trong `../ai-draft/`.

## 3. Quyết định chung cho cả 3 plan (chọn một lần, ghi vào checklist được dẫn)

| Mục | Đề xuất AI | Ảnh hưởng | Ghi quyết định ở |
|---|---|---|---|
| Java chạy JMeter | Giữ Oracle Java 24.0.1 (đã chạy ổn với cả 3 plan) **hoặc** JetBrains Runtime 21.0.7 có sẵn trong IntelliJ qua `set JM_LAUNCH=…\jbr\bin\java.exe` (chưa thử) | Groovy 3.0.20 + Java 24 lỗi với script phân giải lớp JDK (F5/F6); đổi Java phải chạy lại calibration/dry-run và cập nhật hardware report | `load-human-review.md` H-O1 |
| Pool user | 600 dòng `data/users.csv` (≥ đỉnh Spike 500, Stress 400); neg-login dùng `data/neg_users.csv` 10 dòng riêng | Đỉnh > 600 phải sinh lại | `load-human-review.md` #1 |
| Think-time | Load + nền Spike: 1–3 s; Stress + đỉnh Spike: 200–500 ms | Quyết định tải "người dùng thật" vs áp lực | Load #7, Stress S1, Spike P3 |
| Neg-login (lockout probe) | Lắp sẵn ở Stress và Spike, mặc định tắt; **bật ở Stress** (`-Jneg_login=1`), **tắt ở Spike** | Bằng chứng lockout + reset (đề tr.5) vs số liệu sạch | Stress S7, Spike P7 |
| Lọc dashboard (`S0`, `N`) | Tạo mọi dashboard chính thức với `-Jjmeter.reportgenerator.sample_filter="^0[1-6] .*"` | Total dashboard chỉ còn workflow; `.jtl` vẫn đủ | Load H-O2, Stress S-O2 |
| Ngưỡng | error < 1% (AIF tr.11); p95 < 800 ms (AIF tr.9); các ngưỡng khác là đề xuất AI | SRS không có NFR hiệu năng | Load #8, Stress S5, Spike P6 |
| Ngày trong tên plan | Giữ `20261130` (ngày tạo) | Đề không nói rõ ngày tạo hay ngày chạy | Load H-O3 |
| Giám sát JVM JMeter | Tìm PID theo dòng lệnh chứa `ApacheJMeter.jar` (sửa F3) | Chứng minh load generator không phải nút thắt | Load H-O5, Stress S-O1, Spike P-O1 |

## 4. Kiểm nhanh 3 plan (AI đã chạy, sinh viên có thể chạy lại)

- 3 loại listener khác nhau: `../evidence/dryrun/p03b-grep-listeners.txt` (Aggregate / Summary / View Results Tree chỉ lỗi).
- Không đường dẫn tuyệt đối; dữ liệu `${DATA}` = `../data`.
- Reset SUT trước/sau mỗi run: `_tools/HW05/reset_sut.ps1 -Log <file>`.
