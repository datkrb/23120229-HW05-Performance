# AI Audit Report — HW05 Performance Testing (đề §9, mẫu AI-02)

| Mục | Giá trị |
|---|---|
| Họ tên sinh viên (in hoa) | [CHỜ SV: họ tên] |
| MSSV | 23120229 |
| Lớp / Khoá | [CHỜ SV: lớp] |
| Mã bài tập | HW05 — Performance Testing |
| Ngày làm bài | 2026-11-30 → 2026-12-01 (Asia/Saigon, +07:00) |
| Công cụ AI đã dùng | [x] Có  [ ] Không — Claude Code (desktop app, model `claude-opus-5-5`) |
| Người lập bản này | AI (Claude Code, chat B), bước P08. Sinh viên rà soát, sửa và ký |
| Human review của sinh viên | Đã duyệt checklist Load/Stress/Spike và soak K5/K6. [CHỜ SV: K1–K4, K7, Task 2, Task 3, và xác nhận báo cáo này] |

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
- soạn báo cáo, README, bug report, kịch bản video và bản nháp AI Critique.

| Công cụ | Vai trò | Model |
|---|---|---|
| Claude Code, desktop app — **chat A** (AI điều phối) | Phân tích đề, **soạn và gửi prompt** từng bước (P00–P08) cho chat B qua SendMessage, đối soát checkpoint, chạy lệnh đăng issue khi sinh viên đồng ý. Tài liệu điều phối ở `docs/` (`docs/prompts/P0x-*.md`, `docs/prompt-plan.md`, `docs/assignment-analysis.md`). **Không phải AI log**; theo quy ước hai chat, chat A không có AI log riêng | không ghi nhận trong artifact của chat B |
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
- `ai-log/execution/chat-b/prompt_log.jsonl` là bản chuẩn (sha256 `9c3118691cc3…` tại P08); `prompt_log.md` là bản để đọc.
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

Lý do dẫn slide theo số trang vật lý (`docs/slide-notes.md`) và mã lỗi trong `review/*-ai-findings.md`. Hash là 12 ký tự đầu SHA-256 của trường `prompt`/`output` trong JSONL. Bảng sinh bằng `python -I -X utf8 _tools/HW05/make_audit_table.py`.

Mẫu AI-02 yêu cầu dán nguyên văn prompt và output. Vì độ dài, nguyên văn nằm trong tệp được dẫn (và trong JSONL), không chép lại vào bảng.

<!-- audit-table-start -->
| ID | Artifact | Công cụ; model | Thời gian (+07:00) | (1) Prompt nguyên văn | (2) Output | (3) Verdict | (4) Lý do (nguồn) | (5) Bản sửa |
|---|---|---|---|---|---|---|---|---|
| EXEC-P00-001 | Cài JMeter, probe contract, đo lockout, smoke 1 VU, hardware report | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T16:14:00+07:00 (observed) | `ai-log/execution/chat-b/P00-prompt.txt` (sha `dd25a6b1b9e8`) | `ai-log/execution/chat-b/checkpoint-P00.md` (sha `0affdc7e9619`) | **INCOMPLETE** | Probe và đo lockout đúng (khóa sau 2 lần, ~180 s), xác nhận lại ở Stress. Nhưng lần chụp màn hình đầu dùng chụp toàn màn hình và dính nội dung riêng tư → đã xóa (vi phạm nguyên tắc riêng tư, mẫu AI-05 §2) | Chụp theo cửa sổ (`capture_window.ps1`, PrintWindow); ảnh lỗi đã xóa |
| EXEC-P01-001 | Agent Skill `api-performance-testing-jmeter` + script | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T17:11:58+07:00 (observed) | `ai-log/execution/chat-b/P01-prompt.txt` (sha `0915d06c5c0d`) | `ai-log/execution/chat-b/checkpoint-P01.md` (sha `9a4e5d82c658`) | **INCOMPLETE** | Script kiểm chạy thật đạt (`_tools/HW05/work/p01-skill-check/RESULTS.md`). Về sau phải sửa: monitor bám nhầm launcher (F3), R² sai khi dữ liệu phẳng (K-F3), thêm `--peak-thread-prefix` (G1) | Skill cập nhật ở P03b, P04, P05; bản nộp `skills/` đồng bộ |
| EXEC-P02a-001 | Workflow 6 bước + CSV | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T17:49:57+07:00 (observed) | `ai-log/execution/chat-b/P02a-prompt.txt` (sha `2df19cb5f7c5`) | `ai-log/execution/chat-b/checkpoint-P02a.md` (sha `cd460837dd25`) | **INCOMPLETE** | F1 ghi sai bước; F2 pool 300 < đỉnh 500 VU (AIF tr.18: dữ liệu thực tế phải đủ cho tải) | Pool 600 (P02b); `design/workflow.md` |
| EXEC-P02b-001 | Calibration + tham số Load | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T17:54:27+07:00 (observed) | `ai-log/execution/chat-b/P02b-prompt.txt` (sha `88e123f529d1`) | `ai-log/execution/chat-b/checkpoint-P02b.md` (sha `0cb8b965675c`) | **INCOMPLETE** | Tham số dựa trên đo thật (AIF tr.17 baseline). Lỗi F3 (monitor), F4 (pipe treo reset), F10 (giờ sai trong log) | `reset_sut.ps1`; F3 sửa ở P04; đính chính giờ ở EXEC-P02c-001 |
| EXEC-P02c-001 | Assertion, listener, `.jmx` Load | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T18:08:41+07:00 (observed) | `ai-log/execution/chat-b/P02c-prompt.txt` (sha `5a049d3f56b4`) | `ai-log/execution/chat-b/checkpoint-P02c.md` (sha `a687174a3a51`) | **INCOMPLETE** | Bản `.ai-draft.jmx` fail thật trên Java 24 (F5, F6: thread chết); F7, F8, F9, F11. ISTQB FL: test phải chạy để xác nhận; AIF tr.43: bẫy làm kết quả nói dối | Commit c425919, fa47735; plan nộp `plans/23120229_Load_20261130.jmx` |
| EXEC-P02d-001 | Review Load + sửa F8, F9 | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T18:23:43+07:00 (observed) | `ai-log/execution/chat-b/P02d-prompt.txt` (sha `6c60ac937b63`) | `ai-log/execution/chat-b/checkpoint-P02d.md` (sha `c9acefd2217b`) | **VALID** | Checklist 12/12 sau sửa, dry-run pos/neg kiểm `failureMessage` (`evidence/dryrun/p02d-dryrun.md`); SV đã duyệt `review/load-human-review.md` | — |
| EXEC-P03a-001 | Plan Stress + lockout probe | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T19:10:28+07:00 (observed) | `ai-log/execution/chat-b/P03a-prompt.txt` (sha `e9130e8c0c96`) | `ai-log/execution/chat-b/checkpoint-P03a.md` (sha `d798e119b85d`) | **INCOMPLETE** | Dry-run không lỗi (`evidence/dryrun/p03a-dryrun.md`). Quy trình reset kiểm "vẫn khóa → 403" sai vì khóa không gia hạn (G2); giờ kết thúc ghi sai (G3) | `design/stress.md` lịch sử; đính chính ở EXEC-P03b-001 |
| EXEC-P03b-001 | Plan Spike + đo recovery | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T19:24:25+07:00 (observed) | `ai-log/execution/chat-b/P03b-prompt.txt` (sha `8bf5ae2eac4f`) | `ai-log/execution/chat-b/checkpoint-P03b.md` (sha `7a4f6ea9dc04`) | **INCOMPLETE** | Recovery theo mốc cấu hình lệch trục `.jtl` (G1); G2 lặp lại (AIF tr.7, tr.13: recovery time) | `recovery_time.py --peak-thread-prefix`; `design/spike.md` |
| EXEC-P04-001 | 3 run chính thức Load/Stress/Spike | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-11-30T21:01:43+07:00 (observed) | `ai-log/execution/chat-b/P04-prompt.txt` (sha `ff080d06e734`) | `ai-log/execution/chat-b/checkpoint-P04.md` (sha `5c6a62591d9d`) | **INCOMPLETE** | Run và số liệu thật, đạt tiêu chí đã duyệt. Lỗi công cụ: Load lần 1 hỏng do quoting (`results/_aborted/`), watcher S6 không chạy ở Stress, phiên gián đoạn trước khi reset sau Stress | Sửa quoting `run_official.ps1`; watcher chờ thư mục; reset sau Stress làm lúc 07:57 (`P04-addendum-interruption.md`) |
| EXEC-P04-002 | Bổ sung ghi chú gián đoạn P04 | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T08:32:55+07:00 (observed) | `(trong record)` (sha `d9b9ec7b6e13`) | `ai-log/execution/chat-b/P04-addendum-interruption.md` (sha `0ef913f7ba00`) | **VALID** | Thời gian lấy từ `run-info.md`, `reset-*.txt`, LastBootUpTime, không ước lượng | — |
| EXEC-P05-001 | Thiết kế + run Soak 150 VU, ngưỡng endurance | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T08:32:55+07:00 (observed) | `ai-log/execution/chat-b/P05-prompt.txt` (sha `e8a4b53afee3`) | `ai-log/execution/chat-b/checkpoint-P05.md` (sha `82fd5a4db729`) | **INCOMPLETE** | Run thật, báo đúng "không bền vững". Chọn 150 VU từ bậc Stress 45 s (K-F1); lặp lỗi pipe (K-F2); R² sai (K-F3) (AIF tr.13: soak bắt drift) | Báo thật; SV chọn chạy thêm 100 VU (K5) |
| EXEC-P05b-001 | Git LFS + run Soak 100 VU | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T09:05:05+07:00 (observed) | `ai-log/execution/chat-b/P05b-prompt.txt` (sha `d321e55d3453`) | `ai-log/execution/chat-b/checkpoint-P05b.md` (sha `c1bbc6b8e77e`) | **INCOMPLETE** | LFS đúng (K6). Lệnh chạy 100 VU bị bộ phân loại quyền chặn 2 lần; AI không lách, soạn script cho SV (`results/_blocked/`) | SV tự chạy `_tools/HW05/run_soak_100vu.ps1` |
| EXEC-P05c-001 | So sánh 100/150 VU + soạn 3 issue | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T09:43:11+07:00 (observed) | `ai-log/execution/chat-b/P05c-prompt.txt` (sha `2185b0c0b950`) | `ai-log/execution/chat-b/checkpoint-P05c.md` (sha `35c047834c9f`) | **INCOMPLETE** | Số liệu đúng. Body issue có `#n` bị autolink (G4); ghi K4 "đã duyệt" khi SV chưa duyệt (K-F4) | Sửa body #44 (P05d); đính chính K4 (P08) |
| EXEC-P05d-001 | Ghi nhận issue #44–#46 + ảnh trang công khai | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T09:52:01+07:00 (observed) | `ai-log/execution/chat-b/P05d-prompt.txt` (sha `4a5b6b6332cb`) | `ai-log/execution/chat-b/checkpoint-P05d.md` (sha `b2b277678d2a`) | **VALID** | 5/5 ảnh `naturalWidth > 0`; phát hiện G4 từ ảnh chụp | — |
| EXEC-P05d-002 | Sửa body #44 (SV yêu cầu trực tiếp) | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T09:58:00+07:00 (observed) | `(prompt trong record: "Có, sửa #44")` (sha `ec1f613e2728`) | `ai-log/execution/chat-b/checkpoint-P05d-fix44.md` (sha `1406db44a344`) | **VALID** | Readback khớp; PATCH trùng nội dung với bản chat A đã áp (no-op) | — |
| EXEC-P05e-001 | Ghi nhận sửa #44 + kiểm `#số` trước khi đăng | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T10:01:00+07:00 (observed) | `ai-log/execution/chat-b/P05e-prompt.txt` (sha `75ee5910c318`) | `ai-log/execution/chat-b/checkpoint-P05e.md` (sha `77b278c5b1f5`) | **VALID** | Kiểm 12/12 ca; bản gốc bị bắt 5 chỗ `#số`. Lỗi regex khi chèn bằng heredoc được bắt trước commit | — |
| EXEC-P06-001 | Subagent T2-1: phân tích `.jtl` + SLO | Claude Code Agent tool - subagent general-purpose, fresh context (not a fork), launched by chat B; same | 2026-12-01T12:54:58+07:00 (observed) | `analysis/ai-raw/T2-1-prompt.md` (sha `4154fd3c0e39`) | `analysis/ai-raw/T2-1-output.md` (sha `5b77d703b2dc`) | **INCOMPLETE** | 26/35 nhóm claim đúng; 6 sai/lệch (M1–M6, vd M1 hàng đợi "không giới hạn" sai với closed model); SLO 3 không khớp K4 (AIF tr.15: percentile, xu hướng) | `analysis/T2-misinterpretations.md` (giá trị đúng từ `.jtl`) |
| EXEC-P06-002 | Subagent T2-2: đề xuất tối ưu | Claude Code SendMessage to the same subagent as EXEC-P06-001 (continued context); same | 2026-12-01T13:03:02+07:00 (observed) | `analysis/ai-raw/T2-2-prompt.md` (sha `61d6eb410d28`) | `analysis/ai-raw/T2-2-output.md` (sha `e5468c767196`) | **INCOMPLETE** | Mô tả mã đúng; 2/14 hallucinated (O3b, O7a); O5b bỏ sót bẫy dòng 162 (AIF tr.34, tr.40: tầng dữ liệu) | `analysis/T2-optimizations.md` |
| EXEC-P06-003 | Đối chiếu Task 2 + checklist SV | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T12:47:00+07:00 (observed) | `ai-log/execution/chat-b/P06-prompt.txt` (sha `aca51e3558ce`) | `ai-log/execution/chat-b/checkpoint-P06.md` (sha `d01630867014`) | **INCOMPLETE** | Giá trị đúng tái lập được (`analysis/t2-verify/`). Ghi K4 là tiêu chí "đã duyệt" (K-F4) | Đính chính ở P08 |
| EXEC-P07-001 | Mô hình CPT + demo + flow chart | Claude Code desktop app (Code tab), execution chat B; claude-opus-5-5 | 2026-12-01T13:13:00+07:00 (observed) | `ai-log/execution/chat-b/P07-prompt.txt` (sha `c4ddd3455e61`) | `ai-log/execution/chat-b/checkpoint-P07.md` (sha `bde01361127f`) | **INCOMPLETE** | Bản AI đầu sai H1–H7 (gating 15/16 RUN, sàn 5 ms bằng nhiễu…), bản cuối sửa theo demo trên dữ liệu thật (AIF tr.23–24). Mermaid chưa kiểm bằng renderer | `design/continuous-perf-testing.md` |
<!-- audit-table-end -->

Chưa có hàng EXEC-P08 (bước soạn chính báo cáo này). Hàng này được thêm khi tái tạo bảng ở P09.

## Tổng kết độ chính xác AI (mẫu AI-02 §4)

| Chỉ số | Số lượng | Tỉ lệ |
|---|---|---|
| Tổng tương tác AI đã audit (chat B + subagent) | 20 | 100% |
| VALID (đúng, dùng nguyên) | 5 | 25% |
| INVALID (sai, loại bỏ) | 0 | 0% |
| INCOMPLETE (chấp nhận sau khi sửa) | 15 | 75% |

- Không tương tác nào bị loại hẳn. Phần lớn là INCOMPLETE vì bản AI đầu phải sửa sau khi chạy thật hoặc sau khi kiểm bằng dữ liệu.
- Danh sách lỗi cụ thể: `report.md` §4.

## Kết luận — khi nào nên / không nên dùng AI (mẫu AI-02 §5, bản nháp 80–150 chữ)

> Bản nháp do AI soạn; [CHỜ SV: viết lại bằng lời của mình].

AI làm tốt phần việc lặp lại và có thể kiểm bằng máy: dựng plan JMeter, viết script tính percentile từ raw `.jtl`, đối chiếu số liệu, mô phỏng pipeline. AI sai ở những chỗ cần trải nghiệm thật với môi trường: Groovy trên Java 24, pipe làm treo PowerShell, GitHub autolink `#n`. AI cũng hay chốt con số trước khi đo (pool user, mức soak, ngưỡng CPT) và đôi khi diễn giải chỉ số vượt dữ liệu (hàng đợi "không giới hạn" trong closed model). Khuyến nghị: dùng AI để soạn và tính, nhưng mọi con số phải được tái lập từ dữ liệu thô, mọi plan phải chạy thử, và mọi thứ đăng công khai phải qua kiểm tự động.

## Mandatory Disclosure (mẫu AI-02 §6 — điền nguyên văn)

> "[Test plan JMeter, script phân tích, báo cáo] này được sinh phiên bản đầu bởi [Claude Code (claude-opus-5-5)]; tôi đã rà soát và chỉnh sửa [CHỜ SV: phần X], bổ sung [CHỜ SV: edge case Y, Z]; [CHỜ SV: phần W] do tôi tự viết. AI Audit Report chi tiết đính kèm ở Phụ lục A. Tôi cam đoan không dùng AI để sinh bất kỳ artifact nào thuộc danh mục bị cấm."

Danh mục cần sinh viên tự cân nhắc theo đề §11 (không được AI sinh hay bịa):
- tên tệp plan (đã theo quy ước `23120229_<Scenario>_<YYYYMMDD>`);
- raw `.jtl` (sinh bởi JMeter chạy thật trên máy SV, không qua AI chỉnh sửa);
- video (SV tự quay, giọng SV);
- hardware report (thu thập bằng lệnh hệ thống, hostname thật).

## Biểu mẫu Khai báo Sử dụng AI (mẫu AI-03)

| Mục | Nội dung |
|---|---|
| Môn học | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Mã / tên bài | HW05 — Performance Testing |
| Cấp độ AI (1–5) | [CHỜ SV: chọn cấp] |
| Ngày | [CHỜ SV] |
| 1. Công cụ AI đã dùng | Claude Code (desktop app): chat A điều phối, chat B thực hiện, subagent Task 2; model `claude-opus-5-5` |
| 2. Giai đoạn có dùng AI | [x] brainstorm  [x] outline  [x] viết nháp  [x] phản hồi  [x] sửa chữa  [x] code  [x] phân tích dữ liệu  [x] thiết kế đồ hoạ (flow chart, ảnh issue render từ dữ liệu)  [ ] khác |
| 3. Prompt chính (nguyên văn, xem tệp) | `ai-log/execution/chat-b/P02c-prompt.txt` (plan Load), `analysis/ai-raw/T2-1-prompt.md` (AI phân tích `.jtl`), `ai-log/execution/chat-b/P07-prompt.txt` (mô hình CPT); đầy đủ ở `prompt_log.md` |
| 4. Phần AI đóng góp | AI soạn bản đầu và bản cuối của: `design/`, `plans/*.jmx`, `data/*.csv` (sinh bằng script), `skills/`, `analysis/`, `results/*/summary.md`, `report.md`, `README.md`, `bug-report.md`, `ai-audit.md`, bản nháp `ai-critique.md`, `demo/*.md`. Sinh viên quyết định các mục trong `review/*-human-review.md` đã điền. [CHỜ SV: ghi phần SV tự viết hoặc sửa] |
| 5. Cách rà soát / xác minh | Chạy thật mọi plan (dry-run + run chính thức); số liệu tính lại từ raw `.jtl` bằng script có lệnh tái lập; output AI Task 2 đối chiếu bằng `p06_verify.py`; đề xuất tối ưu kiểm theo mã SUT (trích dòng); mô hình CPT kiểm bằng demo trên commit/PR và `.jtl` thật; issue đọc lại qua API và chụp trang công khai. [CHỜ SV: bổ sung cách SV tự kiểm] |
| 6. Trích dẫn (IEEE) | [1] Anthropic, "Claude Code (claude-opus-5-5)," [Large language model / agentic coding tool], 2026. [2] The Apache Software Foundation, "Apache JMeter 5.6.3 User's Manual." |

## Privacy & Responsible AI Use Checklist (mẫu AI-05)

Chỉ tick mục có căn cứ trong repo. Mục chưa tick là để sinh viên tự xác nhận.

**1. Before I use AI**
- [ ] I confirmed the AI Use Category assigned to this assignment. — [CHỜ SV]
- [x] I have declared which AI tool(s) I will use in my prompt log. — mọi record JSONL có trường `tool`, `model`
- [ ] I have read the AI Use Agreement for this course. — [CHỜ SV]
- [ ] I understand which artifacts MUST NOT be AI-generated. — [CHỜ SV] (đề §11)

**2. While I am using AI**
- [ ] I did not enter personal data of classmates, customers, or patients. — **Chưa tick được:**
  - Demo P07 có đọc danh sách tệp PR công khai của repo SUT; đường dẫn chứa tên riêng của sinh viên khác.
  - Bản evidence đã ẩn danh (P08). Ở P09, theo quyết định của SV, lịch sử repo đã được viết lại: quét mọi blob của mọi commit cho 0 khớp. Bảng hash: `docs/commit-hash-map.md`; finding H8.
  - Email của sinh viên không được gửi ra dịch vụ ngoài nào.
  - [CHỜ SV: quyết định]
- [x] I did not paste copyrighted reading materials wholesale into the AI. — slide chỉ trích ý và số trang (`docs/slide-notes.md`)
- [ ] I did not paste proprietary employer or open-source license-restricted code. — [CHỜ SV] (mã SUT là mã môn học do giảng viên cung cấp)
- [x] I logged each prompt + AI response into prompt_log.md with timestamp. — `ai-log/execution/chat-b/prompt_log.md` (20 record trước P08)

**3. Before I submit my work**
- [x] All AI-generated artifacts are tagged in the AI Audit Report. — bảng trên; bản AI đầu ở `ai-draft/`, `analysis/ai-raw/`
- [ ] All citations from AI have been verified (sources actually exist). — slide đã đọc toàn văn; [CHỜ SV: kiểm lại tham chiếu ở `report.md` §14]
- [x] All AI-generated code has been executed and tested. — plan chạy dry-run và run chính thức; script skill có kiểm (`_tools/HW05/work/p01-skill-check/`, `p05-skill-check/`); `test_issue_refs.py` 12/12
- [ ] My 200–300-word AI Critique is included in the report. — hiện mới là **bản nháp AI** (`ai-critique.md`); [CHỜ SV: viết lại]
- [ ] The Mandatory Disclosure paragraph is at the end of my report. — mẫu ở trên; [CHỜ SV: điền và đặt cuối báo cáo]
- [x] I attached the AI Use Disclosure Form. — mục AI-03 ở trên (nội dung; phần SV còn trống)
- [ ] I am ready for a 5–7-min random oral defense the week after submission. — [CHỜ SV]

**4. Final Statement:** Final responsibility for the accuracy, originality, and integrity of this submission rests with me. Any undisclosed AI use is treated as academic misconduct.

## Chữ ký

| | |
|---|---|
| Họ tên sinh viên (in hoa) | |
| MSSV | 23120229 |
| Lớp / Khoá | |
| Môn học | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| Giảng viên | |
| Ngày | |
| Chữ ký | |
