# Bảng map hash commit sau khi viết lại lịch sử (P09, 2026-12-01)

**Lý do:** finding H8 (`review/cpt-ai-findings.md`). Commit `29d55a0` (P07) đưa vào repo đường dẫn tệp của PR công khai trên repo SUT. Các đường dẫn này chứa tên riêng của sinh viên khác. Sinh viên quyết định viết lại lịch sử trước lần push đầu tiên; repo chưa từng được push.

**Cách làm:**
- Dùng `git fast-export --all --show-original-ids` → thay nội dung 3 blob bằng đúng quy tắc của `anonymize_cpt_evidence.py` → `git fast-import` vào repo tạm → kiểm → `git update-ref refs/heads/main`. Script: `_tools/HW05/p09_rewrite_history.py`.
- Giữ nguyên thứ tự commit, message, tác giả, author date và committer date: 88/88 commit khớp metadata.
- Các tệp khác và con trỏ Git LFS giữ nguyên. Tệp `.jtl` soak giữ cùng blob con trỏ.
- Bản sao lưu toàn bộ refs trước khi viết lại (ngoài repo, không nộp): `_tools/HW05/work/p09-history/backup-before-rewrite.bundle`.

**3 blob được thay:**
- `evidence/cpt-demo/upstream-prs.json` và `evidence/cpt-demo/results.json` (bản thô ở commit P07): thay bằng bản đã ẩn danh.
- `evidence/cpt-demo/scripts/anonymize_cpt_evidence.py`: script này chứa token tên trong regex; nay đọc token từ tệp cục bộ ngoài repo.

**Kết quả:** 88 commit.
- 70 commit trước `29d55a0` **giữ nguyên hash**: nội dung tái tạo đúng từng byte.
- 18 commit từ `29d55a0` trở đi **đổi hash**, liệt kê dưới đây.

Tài liệu viết trước P09 (AI log nguyên văn, checkpoint, `docs/`, findings…) dẫn **hash cũ**. Tra hash mới ở bảng này.

| # | Hash cũ | Hash mới | Message |
|---|---|---|---|
| 1 | `29d55a0` (`29d55a0274fbecf7f7e4f04ebcf4e0fa681de8d5`) | `0590080` (`059008050065a61fdb3229225061871e43b0fd24`) | feat(cpt): simulate pipeline on real commits and jtl |
| 2 | `69d95f9` (`69d95f98026805d931b487dc4afb4f42b9b46f75`) | `a90736e` (`a90736e33bee3c3a137ac086d3462b1ce2fd7944`) | design(cpt): continuous performance testing model grounded in demo (gating, p95 gate, trade-offs) |
| 3 | `c4b5a3f` (`c4b5a3f58764736a0c17f8b1a919a21882e317f0`) | `f2b84cf` (`f2b84cf765240756570a7c7be6a9992cba4f7e88`) | review(cpt): AI findings on the first draft and student checklist |
| 4 | `4793a13` (`4793a1373e4de5054e39420a3a20a7812138a950`) | `b773e76` (`b773e76536cc35224cce8a746e2787e5ef6d1111`) | docs(ai-log): P07 prompt, checkpoint and EXEC-P07-001 |
| 5 | `2fcc76f` (`2fcc76f63353587b8116cf8f5aded4ff35fc7a95`) | `fd6a580` (`fd6a580ded1a413b68c56293b0cbb37ba02df533`) | docs(results): mark outdated statements in Soak 150 VU summary (LFS commit, 100 VU run done) |
| 6 | `a4ce7dd` (`a4ce7dd15c7b2a53ac1f70bc0a6acf5130c39d1b`) | `72ce958` (`72ce95871b134f59b59b3a35d255cd4571d45799`) | docs: correct 'K4 approved' claims (student has not reviewed K4); add finding K-F4 |
| 7 | `525bade` (`525bade2df639255511f1c17d053a37c3445eef0`) | `b272736` (`b2727366abac219484901631d236d6e39aaf9e21`) | docs(report): main HW05 report (Task 1-3, findings, limits) with [CHỜ SV] markers |
| 8 | `58715b2` (`58715b2d01e6fa2845e0409c6bbeaab13c410941`) | `27009e3` (`27009e33c772c8ff1b5a370f907cd3f4d4394422`) | chore(evidence): anonymize public PR file paths in cpt-demo (names of other students); decisions unchanged |
| 9 | `ff9c3bb` (`ff9c3bbf461bf599a3fd9e4730303be5c07e97c4`) | `9906abb` (`9906abb5052788ad78583e5e4d1508ee9d851a48`) | review(cpt): finding H8 (names in public PR paths stored in evidence) |
| 10 | `5cc3b1a` (`5cc3b1afedbc893c5255770464b8f638116e757e`) | `e3790f5` (`e3790f5c4417af4e79f2c2630de2aaaaae4d847f`) | docs(audit): AI Audit Report (AI-02 table from chat B log, AI-03 disclosure, AI-05 checklist) |
| 11 | `83101ea` (`83101eafcfeec2edde4764f184ac84655b34d864`) | `20476d4` (`20476d4e422c6232cb4180fd5c38407b1c321e88`) | docs(critique): AI-drafted AI Critique (295 words) for the student to rewrite |
| 12 | `0645df9` (`0645df9796d551ae60906158b6cfe9ca530e3e8b`) | `b1f6b17` (`b1f6b1798059fe0360f91e83c57157b3a53e3881`) | docs(bug-report): 3 published issues #44-#46 with evidence |
| 13 | `a4a3cac` (`a4a3caca97038c309ba036eb900960e8405aee51`) | `453750e` (`453750e737dce02a9286573d6052db522cc118ec`) | docs(readme): self-assessment table (blank for student) and test summary |
| 14 | `0f9e95e` (`0f9e95e2a65a14e445290e738db50fbb19ae3d8d`) | `2228772` (`2228772f443f5024b156b4b0c00a787e3beaee13`) | docs(demo): video scripts for scenario demo and Agent Skill demo (student records) |
| 15 | `761bd69` (`761bd69f3a20dd55024d68e39674c40510ddf9e0`) | `77f27b2` (`77f27b2a31a0dc924c505c5e23fdbdb5a2b0a167`) | docs(handoff): remaining student tasks in priority order |
| 16 | `e3123e9` (`e3123e9eebd600115d377fc1541426b7734649f1`) | `9efd7ec` (`9efd7ecaa07d721e86ec72ee9ef8c4e3aabb726d`) | docs(manifest): map every §14 requirement to files/status after P08; working-context |
| 17 | `f3a1f9a` (`f3a1f9a05300794b2a4182041893c601e5d27f8a`) | `a003bfa` (`a003bfa0c7c150018cc3912a435827da788fb3a8`) | docs(ai-log): P08 prompt, checkpoint and EXEC-P08-001 |
| 18 | `859165a` (`859165ae860c9ab115eb4a2cacf6e6db55bb49ba`) | `7c2c5d7` (`7c2c5d71286aaa848d74ef09ce1228ac5959a3d1`) | docs(git-log): export git log --stat at end of P08 (regenerate in P09) |
