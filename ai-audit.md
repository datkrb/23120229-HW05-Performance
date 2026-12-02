# AI Audit Report — HW05 Performance Testing (đề §9, mẫu AI-02)

| Mục | Giá trị |
|---|---|
| Sinh viên | MSSV 23120229 (ghi như các HW trước) |
| Mã bài tập | HW05 — Performance Testing |
| Ngày làm bài | 2026-11-30 → 2026-12-01 (Asia/Saigon, +07:00) |
| Công cụ AI đã dùng | [x] Có  [ ] Không — Claude Code (desktop app, model `claude-opus-5-5`) |
| Người lập bản này | AI (Claude Code, chat B), bước P08–P12. Sinh viên rà soát và xác nhận qua chat 2026-12-02 |
| Human review của sinh viên | **confirmed** — đã duyệt checklist Load/Stress/Spike (commit `3c5aa05`), soak K5/K6 (2026-12-01); soak K1–K4, K7, Task 2, Task 3, critique và toàn bộ tài liệu: sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»). Sinh viên chọn "AI soạn, em duyệt" và không nộp video (2026-12-01) |

## Khai báo

**I use AI tools for the following tasks:**
- phân tích đề và điều phối các bước;
- xây Agent Skill `api-performance-testing-jmeter`;
- thiết kế workflow, dữ liệu CSV, tham số, assertion và listener cho 3 test plan JMeter (Load/Stress/Spike) và plan Soak;
- chạy các run và giám sát tài nguyên;
- tính số liệu từ raw `.jtl` bằng script;
- tự rà soát lỗi của AI;
- soạn body issue và đăng issue (lệnh đăng do chat A chạy sau khi sinh viên đồng ý);
- phân tích `.jtl` và đề xuất ngưỡng/tối ưu (Task 2, subagent);
- đề xuất mô hình continuous performance testing (Task 3);
- soạn báo cáo, README, bug report, kịch bản video (lưu trữ, không dùng) và AI Critique (theo yêu cầu "AI soạn, em duyệt" của sinh viên).

| Công cụ | Vai trò | Model |
|---|---|---|
| Claude Code, desktop app — **chat A** (AI điều phối) | Phân tích đề, **soạn và gửi prompt** từng bước (P00–P10) cho chat B qua SendMessage, đối soát checkpoint, chạy lệnh đăng issue khi sinh viên đồng ý, **tạo repo public https://github.com/datkrb/23120229-HW05-Performance và push** (2026-12-01, theo yêu cầu "Bạn tạo và push" của sinh viên). Tài liệu điều phối ở `docs/` (`docs/prompts/P0x-*.md`, `docs/prompt-plan.md`, `docs/assignment-analysis.md`). **Không phải AI log**; theo quy ước hai chat, chat A không có AI log riêng | không ghi nhận trong artifact của chat B |
| Claude Code, desktop app — **chat B** (thực hiện, lập báo cáo này) | Thực hiện mọi bước kỹ thuật và tài liệu; tự ghi AI log | `claude-opus-5-5` (Opus 5.5, theo thông tin môi trường của phiên) |
| Claude Code **subagent** `general-purpose` (Agent tool, ngữ cảnh trắng, chat B gọi) | Task 2: phân tích `.jtl` + SLO (T2-1), đề xuất tối ưu (T2-2, cùng subagent) | cùng model với phiên cha; công cụ không báo riêng |
| Apache JMeter 5.6.3, Java 24.0.1, Python 3.11, PowerShell 5.1, Playwright (headless) | Công cụ chạy tải, tính số liệu, giám sát, chụp trang/ảnh. **Không phải AI** | — |
| Task Manager / PowerShell CIM | Resource monitor (đề §8) | — |

**Nguồn prompt:**
- Prompt các bước P00–P08 do **AI điều phối (chat A) soạn**, không phải sinh viên viết tay.
- Một prompt do **sinh viên gõ trực tiếp** cho chat B: "Có, sửa #44" (EXEC-P05d-002).
- Prompt T2-1/T2-2 cho subagent do **chat B soạn** theo yêu cầu P06.
- Quyết định của sinh viên được chat A chuyển lại trong prompt, và được ghi vào cột SV của các checklist `review/*-human-review.md`.

**Log nguyên văn:**
- `ai-log/execution/chat-b/prompt_log.jsonl` là bản chuẩn (bản chuẩn; sha256 ghi trong `package-qa`/`SHA256SUMS` của gói nộp); `prompt_log.md` là bản để đọc.
- Prompt từng bước ở `P0x-prompt.txt`, output ở `checkpoint-P0x.md`; bản AI đầu của artifact ở `ai-draft/`.
- Mọi record có `capture_status: partial`. Phần thiếu ghi trong trường `missing`, gồm toàn bộ transcript tool call và giờ nhận chính xác.

**Subagent Task 2** (bản nguyên văn, sha256 tệp):

| Tệp | sha256 |
|---|---|
| `analysis/ai-raw/T2-1-prompt.md` | `4154fd3c0e3971867a610774611ccf3fb2d6ad3ff5ac080761d67082829577ee` |
| `analysis/ai-raw/T2-1-output.md` | `d3502c05eef0f13e7aba8e52448cd652b3a16254676efe2efe0a901e001b4ada` |
| `analysis/ai-raw/T2-2-prompt.md` | `61d6eb410d28a6a611643a34c510fddba36150982daa50c52fb114485029d970` |
| `analysis/ai-raw/T2-2-output.md` | `2482be64ba60a4fcebfd8e815e798588c7b6b13ea59a29333ec832f6b96ddf2b` |

Output của subagent được chép từ tin nhắn trả về (chỉ bỏ thụt đầu dòng của harness), vì tệp transcript của subagent trống.

## Bảng audit — 1 hàng / tương tác của chat B (mẫu AI-02 §3)

**Quy ước verdict:**
- **VALID**: đúng, dùng nguyên.
- **INVALID**: sai, loại bỏ.
- **INCOMPLETE**: chấp nhận sau khi sửa, hoặc còn phần phải sửa.

Lý do dẫn slide theo số trang vật lý (`docs/slide-notes.md`) và mã lỗi trong `review/*-ai-findings.md`. Cột "Công cụ": **chat B** = Claude Code desktop, model `claude-opus-5-5`; **subagent** = Agent tool ngữ cảnh trắng do chat B gọi. Tệp prompt/output nằm ở `ai-log/execution/chat-b/` (riêng T2-1/T2-2 ở `analysis/ai-raw/`); ID đầy đủ có tiền tố `EXEC-`. Hash là 12 ký tự đầu SHA-256 của trường `prompt`/`output` trong JSONL. Bảng sinh bằng `python -I -X utf8 _tools/HW05/make_audit_table.py`.

Mẫu AI-02 yêu cầu dán nguyên văn prompt và output. Vì độ dài, nguyên văn nằm trong tệp được dẫn (và trong JSONL), không chép lại vào bảng.

<!-- audit-table-start -->
| ID (EXEC-…) | Artifact | Công cụ | Giờ (2026, +07:00) | (1) Prompt nguyên văn + sha | (2) Output + sha | (3) Verdict | (4) Lý do (nguồn) | (5) Bản sửa |
|---|---|---|---|---|---|---|---|---|
| P00-001 | Cài JMeter, probe contract, đo lockout, smoke 1 VU, hardware report | chat B | 11-30 16:14 | `P00-prompt.txt` `dd25a6b1b9e8` | `checkpoint-P00.md` `0affdc7e9619` | **INCOMPLETE** | Probe và đo lockout đúng (khóa sau 2 lần, ~180 s), xác nhận lại ở Stress. Nhưng lần chụp màn hình đầu dùng chụp toàn màn hình và dính nội dung riêng tư → đã xóa (vi phạm nguyên tắc riêng tư, mẫu AI-05 §2) | Chụp theo cửa sổ (`capture_window.ps1`, PrintWindow); ảnh lỗi đã xóa |
| P01-001 | Agent Skill `api-performance-testing-jmeter` + script | chat B | 11-30 17:11 | `P01-prompt.txt` `0915d06c5c0d` | `checkpoint-P01.md` `9a4e5d82c658` | **INCOMPLETE** | Script kiểm chạy thật đạt (`_tools/HW05/work/p01-skill-check/RESULTS.md`). Về sau phải sửa: monitor bám nhầm launcher (F3), R² sai khi dữ liệu phẳng (K-F3), thêm `--peak-thread-prefix` (G1) | Skill cập nhật ở P03b, P04, P05; bản nộp `skills/` đồng bộ |
| P02a-001 | Workflow 6 bước + CSV | chat B | 11-30 17:49 | `P02a-prompt.txt` `2df19cb5f7c5` | `checkpoint-P02a.md` `cd460837dd25` | **INCOMPLETE** | F1 ghi sai bước; F2 pool 300 < đỉnh 500 VU (AIF tr.18: dữ liệu thực tế phải đủ cho tải) | Pool 600 (P02b); `design/workflow.md` |
| P02b-001 | Calibration + tham số Load | chat B | 11-30 17:54 | `P02b-prompt.txt` `88e123f529d1` | `checkpoint-P02b.md` `0cb8b965675c` | **INCOMPLETE** | Tham số dựa trên đo thật (AIF tr.17 baseline). Lỗi F3 (monitor), F4 (pipe treo reset), F10 (giờ sai trong log) | `reset_sut.ps1`; F3 sửa ở P04; đính chính giờ ở EXEC-P02c-001 |
| P02c-001 | Assertion, listener, `.jmx` Load | chat B | 11-30 18:08 | `P02c-prompt.txt` `5a049d3f56b4` | `checkpoint-P02c.md` `a687174a3a51` | **INCOMPLETE** | Bản `.ai-draft.jmx` fail thật trên Java 24 (F5, F6: thread chết); F7, F8, F9, F11. ISTQB FL: test phải chạy để xác nhận; AIF tr.43: bẫy làm kết quả nói dối | Commit c425919, fa47735; plan nộp `plans/23120229_Load_20261130.jmx` |
| P02d-001 | Review Load + sửa F8, F9 | chat B | 11-30 18:23 | `P02d-prompt.txt` `6c60ac937b63` | `checkpoint-P02d.md` `c9acefd2217b` | **VALID** | Checklist 12/12 sau sửa, dry-run pos/neg kiểm `failureMessage` (`evidence/dryrun/p02d-dryrun.md`); SV đã duyệt `review/load-human-review.md` | — |
| P03a-001 | Plan Stress + lockout probe | chat B | 11-30 19:10 | `P03a-prompt.txt` `e9130e8c0c96` | `checkpoint-P03a.md` `d798e119b85d` | **INCOMPLETE** | Dry-run không lỗi (`evidence/dryrun/p03a-dryrun.md`). Quy trình reset kiểm "vẫn khóa → 403" sai vì khóa không gia hạn (G2); giờ kết thúc ghi sai (G3) | `design/stress.md` lịch sử; đính chính ở EXEC-P03b-001 |
| P03b-001 | Plan Spike + đo recovery | chat B | 11-30 19:24 | `P03b-prompt.txt` `8bf5ae2eac4f` | `checkpoint-P03b.md` `7a4f6ea9dc04` | **INCOMPLETE** | Recovery theo mốc cấu hình lệch trục `.jtl` (G1); G2 lặp lại (AIF tr.7, tr.13: recovery time) | `recovery_time.py --peak-thread-prefix`; `design/spike.md` |
| P04-001 | 3 run chính thức Load/Stress/Spike | chat B | 11-30 21:01 | `P04-prompt.txt` `ff080d06e734` | `checkpoint-P04.md` `5c6a62591d9d` | **INCOMPLETE** | Run và số liệu thật, đạt tiêu chí đã duyệt. Lỗi công cụ: Load lần 1 hỏng do quoting (`results/_aborted/`), watcher S6 không chạy ở Stress, phiên gián đoạn trước khi reset sau Stress | Sửa quoting `run_official.ps1`; watcher chờ thư mục; reset sau Stress làm lúc 07:57 (`P04-addendum-interruption.md`) |
| P04-002 | Bổ sung ghi chú gián đoạn P04 | chat B | 12-01 08:32 | `(trong record)` `d9b9ec7b6e13` | `P04-addendum-interruption.md` `0ef913f7ba00` | **VALID** | Thời gian lấy từ `run-info.md`, `reset-*.txt`, LastBootUpTime, không ước lượng | — |
| P05-001 | Thiết kế + run Soak 150 VU, ngưỡng endurance | chat B | 12-01 08:32 | `P05-prompt.txt` `e8a4b53afee3` | `checkpoint-P05.md` `82fd5a4db729` | **INCOMPLETE** | Run thật, báo đúng "không bền vững". Chọn 150 VU từ bậc Stress 45 s (K-F1); lặp lỗi pipe (K-F2); R² sai (K-F3) (AIF tr.13: soak bắt drift) | Báo thật; SV chọn chạy thêm 100 VU (K5) |
| P05b-001 | Git LFS + run Soak 100 VU | chat B | 12-01 09:05 | `P05b-prompt.txt` `d321e55d3453` | `checkpoint-P05b.md` `c1bbc6b8e77e` | **INCOMPLETE** | LFS đúng (K6). Lệnh chạy 100 VU bị bộ phân loại quyền chặn 2 lần; AI không lách, soạn script cho SV (`results/_blocked/`) | SV tự chạy `_tools/HW05/run_soak_100vu.ps1` |
| P05c-001 | So sánh 100/150 VU + soạn 3 issue | chat B | 12-01 09:43 | `P05c-prompt.txt` `2185b0c0b950` | `checkpoint-P05c.md` `35c047834c9f` | **INCOMPLETE** | Số liệu đúng. Body issue có `#n` bị autolink (G4); ghi K4 "đã duyệt" khi SV chưa duyệt (K-F4) | Sửa body #44 (P05d); đính chính K4 (P08) |
| P05d-001 | Ghi nhận issue #44–#46 + ảnh trang công khai | chat B | 12-01 09:52 | `P05d-prompt.txt` `4a5b6b6332cb` | `checkpoint-P05d.md` `b2b277678d2a` | **VALID** | 5/5 ảnh `naturalWidth > 0`; phát hiện G4 từ ảnh chụp | — |
| P05d-002 | Sửa body #44 (SV yêu cầu trực tiếp) | chat B | 12-01 09:58 | `(prompt trong record: "Có, sửa #44")` `ec1f613e2728` | `checkpoint-P05d-fix44.md` `1406db44a344` | **VALID** | Readback khớp; PATCH trùng nội dung với bản chat A đã áp (no-op) | — |
| P05e-001 | Ghi nhận sửa #44 + kiểm `#số` trước khi đăng | chat B | 12-01 10:01 | `P05e-prompt.txt` `75ee5910c318` | `checkpoint-P05e.md` `77b278c5b1f5` | **VALID** | Kiểm 12/12 ca; bản gốc bị bắt 5 chỗ `#số`. Lỗi regex khi chèn bằng heredoc được bắt trước commit | — |
| P06-001 | Subagent T2-1: phân tích `.jtl` + SLO | subagent | 12-01 12:54 | `T2-1-prompt.md` `4154fd3c0e39` | `T2-1-output.md` `5b77d703b2dc` | **INCOMPLETE** | 26/35 nhóm claim đúng; 6 sai/lệch (M1–M6, vd M1 hàng đợi "không giới hạn" sai với closed model); SLO 3 không khớp K4 (AIF tr.15: percentile, xu hướng) | `analysis/T2-misinterpretations.md` (giá trị đúng từ `.jtl`) |
| P06-002 | Subagent T2-2: đề xuất tối ưu | chat B → subagent | 12-01 13:03 | `T2-2-prompt.md` `61d6eb410d28` | `T2-2-output.md` `e5468c767196` | **INCOMPLETE** | Mô tả mã đúng; 2/14 hallucinated (O3b, O7a); O5b bỏ sót bẫy dòng 162 (AIF tr.34, tr.40: tầng dữ liệu) | `analysis/T2-optimizations.md` |
| P06-003 | Đối chiếu Task 2 + checklist SV | chat B | 12-01 12:47 | `P06-prompt.txt` `aca51e3558ce` | `checkpoint-P06.md` `d01630867014` | **INCOMPLETE** | Giá trị đúng tái lập được (`analysis/t2-verify/`). Ghi K4 là tiêu chí "đã duyệt" (K-F4) | Đính chính ở P08 |
| P07-001 | Mô hình CPT + demo + flow chart | chat B | 12-01 13:13 | `P07-prompt.txt` `c4ddd3455e61` | `checkpoint-P07.md` `bde01361127f` | **INCOMPLETE** | Bản AI đầu sai H1–H7 (gating 15/16 RUN, sàn 5 ms bằng nhiễu…), bản cuối sửa theo demo trên dữ liệu thật (AIF tr.23–24). Mermaid chưa kiểm bằng renderer | `design/continuous-perf-testing.md` |
| P08-001 | Tài liệu nộp (report, audit, critique nháp, README, bug report, kịch bản video, handoff) | chat B | 12-01 13:40 | `P08-prompt.txt` `aef8460c51ad` | `checkpoint-P08.md` `f5e6a1ae5017` | **INCOMPLETE** | Số liệu lấy nguyên từ summary; tự phát hiện và đính chính K-F4 (K4 "đã duyệt") và summary soak cũ; phát hiện H8 (tên SV khác trong evidence). Còn mục chờ sinh viên điền; critique chỉ là bản nháp (đề §10 yêu cầu SV viết) | Đính chính ở các tệp nguồn; H8 xử lý ở P09 (viết lại lịch sử) |
| P09-001 | Viết lại lịch sử (H8), PDF, ZIP xem trước | chat B | 12-01 14:36 | `P09-prompt.txt` `20b67ed9520b` | `checkpoint-P09.md` `2741f0f2bb37` | **VALID** | Kiểm (a)–(e) đạt: 0 blob còn tên, 88/88 commit giữ metadata, LFS fsck OK; PDF 0 tràn lề; ZIP ≤ 20 MB, QA sạch. Lỗi heredoc/regex nhỏ được bắt trước khi commit | — |
| P10-001 | Điền link repo public, chụp trang repo | chat B | 12-01 15:05 | `P10-prompt.txt` `0aedf45d3b61` | `checkpoint-P10.md` `533a60666706` | **VALID** | HTTP 200, nhãn Public; 2 `.jtl` soak "Stored with Git LFS" | — |
| P11-001 | Không video (SV quyết định), critique AI soạn, đề xuất review | chat B | 12-01 15:30 | `P11-prompt.txt` `dd3930f9a1e2` | `checkpoint-P11.md` `6733fa50269e` | **INCOMPLETE** | Phiên bị gián đoạn do hết hạn mức ở cuối P11 (checkpoint viết bù); danh sách markdown trong PDF bị dồn dòng (sửa `blank_before_lists`) | Hoàn tất ở đầu P12 (commit 24810db) |
| P12-001 | Áp xác nhận của SV, bản nộp cuối | chat B | 12-02 08:15 | `P12-prompt.txt` `ef0d7c00abd4` | `checkpoint-P12.md` `2e181a26c053` | **VALID** | Nhãn chờ 13 → 0; điền theo nguyên văn xác nhận của SV (không chữ ký giả); script lần 1 dừng giữa chừng do định dạng bảng, chạy tiếp phần còn lại | — |
<!-- audit-table-end -->

Bảng tái tạo ở P12 (bản nộp cuối): đủ 25 tương tác EXEC-P00 → EXEC-P12.

## Tổng kết độ chính xác AI (mẫu AI-02 §4)

| Chỉ số | Số lượng | Tỉ lệ |
|---|---|---|
| Tổng tương tác AI đã audit (chat B + subagent) | 25 | 100% |
| VALID (đúng, dùng nguyên) | 8 | 32% |
| INVALID (sai, loại bỏ) | 0 | 0% |
| INCOMPLETE (chấp nhận sau khi sửa) | 17 | 68% |

- Không tương tác nào bị loại hẳn. Phần lớn là INCOMPLETE vì bản AI đầu phải sửa sau khi chạy thật hoặc sau khi kiểm bằng dữ liệu.
- Danh sách lỗi cụ thể: `report.md` §4.

## Kết luận — khi nào nên / không nên dùng AI (mẫu AI-02 §5, bản nháp 80–150 chữ)

> Nội dung do AI soạn theo yêu cầu "AI soạn, em duyệt"; sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»).

AI làm tốt phần việc lặp lại và có thể kiểm bằng máy: dựng plan JMeter, viết script tính percentile từ raw `.jtl`, đối chiếu số liệu, mô phỏng pipeline. AI sai ở những chỗ cần trải nghiệm thật với môi trường: Groovy trên Java 24, pipe làm treo PowerShell, GitHub autolink `#n`. AI cũng hay chốt con số trước khi đo (pool user, mức soak, ngưỡng CPT) và đôi khi diễn giải chỉ số vượt dữ liệu (hàng đợi "không giới hạn" trong closed model). Khuyến nghị: dùng AI để soạn và tính, nhưng mọi con số phải được tái lập từ dữ liệu thô, mọi plan phải chạy thử, và mọi thứ đăng công khai phải qua kiểm tự động.

## Mandatory Disclosure (mẫu AI-02 §6 — điền nguyên văn)

Nội dung do AI soạn; sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»).

> "Test plan JMeter, dữ liệu CSV, script phân tích, báo cáo, AI Audit và AI Critique này được sinh phiên bản đầu bởi Claude Code (claude-opus-5-5); tôi đã rà soát và quyết định các mục trong checklist human review (Load, Stress, Spike, soak K1–K7, Task 2, Task 3), quyết định đăng 3 issue, viết lại lịch sử git và không nộp video; tôi tự khởi chạy run soak 100 VU. AI Audit Report chi tiết đính kèm ở Phụ lục A. Tôi cam đoan không dùng AI để sinh bất kỳ artifact nào thuộc danh mục bị cấm."

Xác nhận: qua chat A ngày 2026-12-02 (không có chữ ký tay).

Danh mục cần sinh viên tự cân nhắc theo đề §11 (không được AI sinh hay bịa):
- tên tệp plan (đã theo quy ước `23120229_<Scenario>_<YYYYMMDD>`);
- raw `.jtl` (sinh bởi JMeter chạy thật trên máy SV, không qua AI chỉnh sửa);
- video: **không nộp video — sinh viên quyết định 2026-12-01** (không dùng video của bài khác);
- hardware report (thu thập bằng lệnh hệ thống, hostname thật).

## Biểu mẫu Khai báo Sử dụng AI (mẫu AI-03)

| Mục | Nội dung |
|---|---|
| Môn học | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Mã / tên bài | HW05 — Performance Testing |
| Cấp độ AI (1–5) | Cấp 4 — AI soạn gần như toàn bộ artifact theo hướng AI-first; sinh viên định hướng, ra quyết định review và chịu trách nhiệm |
| Ngày | 2026-12-02 (xác nhận qua chat) |
| 1. Công cụ AI đã dùng | Claude Code (desktop app): chat A điều phối, chat B thực hiện, subagent Task 2; model `claude-opus-5-5` |
| 2. Giai đoạn có dùng AI | [x] brainstorm  [x] outline  [x] viết nháp  [x] phản hồi  [x] sửa chữa  [x] code  [x] phân tích dữ liệu  [x] thiết kế đồ hoạ (flow chart, ảnh issue render từ dữ liệu)  [ ] khác |
| 3. Prompt chính (nguyên văn, xem tệp) | `ai-log/execution/chat-b/P02c-prompt.txt` (plan Load), `analysis/ai-raw/T2-1-prompt.md` (AI phân tích `.jtl`), `ai-log/execution/chat-b/P07-prompt.txt` (mô hình CPT); đầy đủ ở `prompt_log.md` |
| 4. Phần AI đóng góp | AI soạn bản đầu và bản cuối của: `design/`, `plans/*.jmx`, `data/*.csv` (sinh bằng script), `skills/`, `analysis/`, `results/*/summary.md`, `report.md`, `README.md`, `bug-report.md`, `ai-audit.md`, `ai-critique.md` (soạn theo yêu cầu SV), `demo/*.md` (lưu trữ, không dùng). Sinh viên không tự viết nội dung; sinh viên ra quyết định (review Load/Stress/Spike, K5, K6, đăng issue, viết lại lịch sử, tạo repo, không làm video, "AI soạn, em duyệt") và duyệt. |
| 5. Cách rà soát / xác minh | Chạy thật mọi plan (dry-run + run chính thức); số liệu tính lại từ raw `.jtl` bằng script có lệnh tái lập; output AI Task 2 đối chiếu bằng `p06_verify.py`; đề xuất tối ưu kiểm theo mã SUT (trích dòng); mô hình CPT kiểm bằng demo trên commit/PR và `.jtl` thật; issue đọc lại qua API và chụp trang công khai. Sinh viên duyệt checklist human review và tự khởi chạy run soak 100 VU. |
| 6. Trích dẫn (IEEE) | [1] Anthropic, "Claude Code (claude-opus-5-5)," [Large language model / agentic coding tool], 2026. [2] The Apache Software Foundation, "Apache JMeter 5.6.3 User's Manual." |

## Privacy & Responsible AI Use Checklist (mẫu AI-05)

Chỉ tick mục có căn cứ trong repo. Các mục ghi "SV xác nhận chung" không có căn cứ riêng từng mục: sinh viên 23120229 đã đọc và xác nhận qua chat ngày 2026-12-02 (nguồn: chat A; nguyên văn: «ok tôi đọc qua hết rồi ổn đó xóa chữ chờ SV đi»). Vì vậy các ô đó không được tick thay.

**1. Before I use AI**
- [ ] I confirmed the AI Use Category assigned to this assignment. — SV xác nhận chung qua chat 2026-12-02
- [x] I have declared which AI tool(s) I will use in my prompt log. — mọi record JSONL có trường `tool`, `model`
- [ ] I have read the AI Use Agreement for this course. — SV xác nhận chung qua chat 2026-12-02
- [ ] I understand which artifacts MUST NOT be AI-generated. — SV xác nhận chung qua chat 2026-12-02 (đề §11)

**2. While I am using AI**
- [ ] I did not enter personal data of classmates, customers, or patients. — **Chưa tick được:**
  - Demo P07 có đọc danh sách tệp PR công khai của repo SUT; đường dẫn chứa tên riêng của sinh viên khác.
  - Bản evidence đã ẩn danh (P08). Ở P09, theo quyết định của SV, lịch sử repo đã được viết lại: quét mọi blob của mọi commit cho 0 khớp. Bảng hash: `docs/commit-hash-map.md`; finding H8.
  - Email của sinh viên không được gửi ra dịch vụ ngoài nào.
  - Đã xử lý theo quyết định của SV (P09). Mục vẫn để trống vì AI đã đọc các đường dẫn đó trong lúc làm.
- [x] I did not paste copyrighted reading materials wholesale into the AI. — slide chỉ trích ý và số trang (`docs/slide-notes.md`)
- [ ] I did not paste proprietary employer or open-source license-restricted code. — SV xác nhận chung qua chat 2026-12-02 (mã SUT là mã môn học do giảng viên cung cấp)
- [x] I logged each prompt + AI response into prompt_log.md with timestamp. — `ai-log/execution/chat-b/prompt_log.md` (đủ tới P12)

**3. Before I submit my work**
- [x] All AI-generated artifacts are tagged in the AI Audit Report. — bảng trên; bản AI đầu ở `ai-draft/`, `analysis/ai-raw/`
- [ ] All citations from AI have been verified (sources actually exist). — SV xác nhận chung qua chat 2026-12-02. Slide AI đã đọc toàn văn; ISTQB/Anthropic lấy nguyên từ danh mục đề §16, AI không mở các nguồn này
- [x] All AI-generated code has been executed and tested. — plan chạy dry-run và run chính thức; script skill có kiểm (`_tools/HW05/work/p01-skill-check/`, `p05-skill-check/`); `test_issue_refs.py` 12/12
- [x] My 200–300-word AI Critique is included in the report. — 281 từ, `ai-critique.md` và `report.md` §13; AI soạn theo yêu cầu SV; SV xác nhận qua chat 2026-12-02
- [x] The Mandatory Disclosure paragraph is at the end of my report. — `report.md` §15 (AI soạn; SV xác nhận qua chat 2026-12-02)
- [x] I attached the AI Use Disclosure Form. — mục AI-03 ở trên (đã điền)
- [ ] I am ready for a 5–7-min random oral defense the week after submission. — SV xác nhận chung qua chat 2026-12-02

**4. Final Statement:** Final responsibility for the accuracy, originality, and integrity of this submission rests with me. Any undisclosed AI use is treated as academic misconduct.

## Chữ ký

| | |
|---|---|
| Sinh viên | MSSV 23120229 |
| Môn học | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Giảng viên | |
| Ngày | 2026-12-02 |
| Chữ ký | Xác nhận qua chat 2026-12-02 (không có chữ ký tay) |
