# P03b-2 — Lockout trong Spike (bản AI đầu, nguyên văn)

> AI (Claude Code, chat B, claude-opus-5-5), 2026-11-30 ~19:35 (+07:00), lượt 2 của P03b. **Đề xuất AI chờ sinh viên duyệt.**

- **Tái dùng** thiết kế neg-login của Stress (`design/stress.md` [P03a-2]): cùng phần tử (setUp `setUp - register neg pool`, TG `Neg login - lockout probe`, N1–N4, assertion Ignore Status `40[13]` / `403`), cùng bật/tắt `${__P(neg_login,0)}` (mặc định tắt trong tệp), cùng tiền tố label `N`.
- **Cùng pool** `data/neg_users.csv` (10 user `perf_neg01..10`) với Stress: được, vì trước và sau mỗi run đều reset bằng restart backend → DB seed lại, mọi user đăng ký và trạng thái khóa bị xóa; setUp của run sau đăng ký lại pool neg. Không cần pool khác. Chỉ không được chạy Stress và Spike **đồng thời** trên cùng SUT (không có trong kế hoạch).
- Đề xuất bật neg-login trong run Spike chính thức? **Tùy chọn** — Stress đã đủ chứng minh lockout + reset; ở Spike, bật thêm cho thấy lockout vẫn đúng khi đột biến (UPDATE `login_attempts` tranh ghi với checkout lúc đỉnh). Mặc định đề xuất **tắt** để số liệu phục hồi sạch hơn; quyết định chờ sinh viên.
- **Reset trước run Spike:** `_tools/HW05/reset_sut.ps1 -Log <run>/reset-before.txt` (không JMeter chạy → stop → start → backend PID mới → 5 sản phẩm).
- **Reset sau run Spike:** (1) xác nhận JMeter đã dừng; (2) nếu neg-login bật: ghi phân bố mã N1–N4 từ `.jtl` và login đúng 1 user neg → 403; (3) `reset_sut.ps1 -Log <run>/reset-after.txt`; (4) nếu neg-login bật: đăng ký lại 1 user neg + login đúng → 200; ghi log.
