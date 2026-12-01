# Kịch bản video demo HW05 (sinh viên quay, giọng Việt của sinh viên)

> **LƯU TRỮ — KHÔNG DÙNG.** Không nộp video — sinh viên quyết định 2026-12-01 (chat A ghi nhận; hệ quả ghi ở `report.md` §11). Tệp giữ lại để truy vết.

AI (chat B) soạn kịch bản này ở bước P08; **AI không quay, không upload**. Yêu cầu của đề (§6 T1 tr.5, §11):
- YouTube **unlisted**, tổng **≥ 6 phút** (được tách mỗi kịch bản 1 clip).
- **Tool và resource monitor trong cùng khung hình.**
- **Giọng thuyết minh tiếng Việt của chính sinh viên.**

Số liệu trong lời gợi ý lấy từ run chính thức (`results/*/summary.md`). Khi quay bằng run rút gọn, số sẽ khác: **đọc số thật trên màn hình**, chỉ dùng số chính thức khi nói về kết quả đã nộp.

## 0. Checklist trước khi quay

- [ ] Cắm sạc (power plan Acer; run chính thức đều chạy ở AC).
- [ ] Đóng mọi app có nội dung riêng tư: chat, email, trình duyệt cá nhân, thông báo. Bật Focus/Do-not-disturb.
- [ ] Reset SUT:

  ```
  powershell -NoProfile -ExecutionPolicy Bypass -File D:\KI7\testing\_tools\HW05\reset_sut.ps1 -Log D:\KI7\testing\_tools\HW05\work\video\reset-<plan>.txt
  ```

  Ghi lại **PID backend** mà log in ra.
- [ ] Mở **Task Manager** → tab **Details** → chuột phải tiêu đề cột → thêm cột **PID**, **CPU**, **Memory (private working set)** → sắp theo tên, để thấy `node.exe` (đúng PID trên) và `java.exe` (JMeter).
- [ ] Xếp 2 cửa sổ cạnh nhau, **cùng khung hình**: trái là console chạy JMeter (hoặc JMeter GUI mở plan), phải là Task Manager.
- [ ] Thư mục ghi kết quả khi quay: `D:\KI7\testing\_tools\HW05\work\video\<plan>\`. **Không ghi vào `HW05/results/`** (đó là run chính thức đã nộp).
- [ ] Phần mềm quay: OBS hoặc Xbox Game Bar (Win+Alt+R), có micro.

## 1. Mở đầu (~40 s)

**Hình:** `README.md` (bảng test summary) → `evidence/hardware/dxdiag-system.png`.

**Lời gợi ý:**
> "Em là [tên], MSSV 23120229. Đây là bài HW05 kiểm thử hiệu năng backend EShop bằng JMeter, làm theo hướng AI-first: AI soạn plan từng bước, em review, sửa và chịu trách nhiệm. Máy chạy là laptop Ryzen 5 5500U 6 nhân 12 luồng, 16 GB RAM, hostname LAPTOP-S2UJ5VI8. JMeter và backend chạy chung một máy, nên em giám sát cả hai."

## 2. Workflow và dữ liệu (~50 s)

**Hình:** JMeter GUI mở `plans/23120229_Load_20261130.jmx`, mở cây Thread Group (6 sampler), CSV Data Set; sau đó `data/users.csv`.

**Lời gợi ý:**
> "Ba plan dùng chung một workflow 6 bước: đăng nhập, tìm kiếm, xem chi tiết, thêm giỏ, thanh toán, xem lịch sử đơn. Workflow phủ đủ ba nhóm: auth-heavy, read-heavy và transactional. Dữ liệu lấy từ 4 file CSV, trong đó có 600 user được đăng ký ở setUp mỗi run. Mỗi request đều có assertion nội dung, ví dụ bước cuối kiểm response có chứa đúng mã đơn vừa tạo."

## 3. Clip Load (~1 phút 40 s)

**Lệnh rút gọn** (100 VU, ramp 30 s, tổng 150 s), chạy trong `D:\KI7\testing\HW05`:

```
D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t plans\23120229_Load_20261130.jmx -Jrampup=30 -Jduration=150 -l D:\KI7\testing\_tools\HW05\work\video\load\load.jtl -j D:\KI7\testing\_tools\HW05\work\video\load\jmeter.log
```

**Hình:** console JMeter (dòng `summary +` mỗi 30 s) cùng khung với Task Manager (`node.exe` CPU thấp, khoảng 10%).

**Chụp ảnh "cùng khung":** khoảng phút thứ 2 (pha giữ tải), Win+Shift+S chụp cả 2 cửa sổ → lưu `HW05/evidence/runs/23120229_Load_20261130/tool-and-monitor-<YYYYMMDD-HHMMSS>.png`.

**Lời gợi ý:**
> "Load chạy 100 người dùng ảo, nghỉ 1 đến 3 giây giữa các thao tác, ramp lên dần. Ở run chính thức, pha giữ tải đạt 49,84 request mỗi giây, p95 chỉ 5 mili giây, không lỗi, và đạt cả 5 tiêu chí. Như trên Task Manager, CPU của backend chỉ khoảng 10% một nhân. Listener của plan Load là Aggregate Report."

Sau khi chạy: mở JMeter GUI → listener **L Aggregate Report** → *Browse…* chọn `load.jtl` để thấy p95 theo label.

## 4. Clip Stress (~2 phút)

**Lệnh rút gọn** (6 bậc × 30 s thay vì 60 s), có lockout probe:

```
D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t plans\23120229_Stress_20261130.jmx -Jneg_login=1 -Jstep_s=30 -l D:\KI7\testing\_tools\HW05\work\video\stress\stress.jtl -j D:\KI7\testing\_tools\HW05\work\video\stress\jmeter.log
```

**Hình:** console + Task Manager. Ở bậc 5–6 (300–400 VU), CPU của `node.exe` lên khoảng 100–120% một nhân, trong khi `java.exe` thấp hơn nhiều.

**Chụp ảnh "cùng khung"** ở bậc 5–6 → `HW05/evidence/runs/23120229_Stress_20261130/tool-and-monitor-<…>.png`.

**Lời gợi ý:**
> "Stress tăng tải theo 6 bậc từ 50 lên 400 người dùng, nghỉ 0,2 đến 0,5 giây. Ở run chính thức, hệ thống ổn định tới khoảng 546 request mỗi giây ở 200 người dùng. Đến 400 người dùng thì gãy: p95 của my-orders lên 883 mili giây, và throughput giảm từ 682 xuống 585. Không có lỗi hay crash, kiểu hỏng là chậm dần. Nút thắt là CPU một nhân của Node.js; JMeter không phải nút thắt vì CPU cả máy chỉ khoảng 27%. Khi hạ tải về 50 người dùng, p95 về 10 mili giây, tức là phục hồi đạt."

**Phần lockout (~30 s):** mở `results/23120229_Stress_20261130/summary.md` mục Neg-login.
> "Luồng đăng nhập sai cho thấy tài khoản bị khóa ngay sau 2 lần sai, trong khi SRS yêu cầu 3 lần, và khóa khoảng 180 giây thay vì 30. Em đã báo thành issue số 44. Giữa các run em reset bằng script: dừng backend, khởi động lại để DB seed lại, kiểm đủ 5 sản phẩm, rồi setUp đăng ký lại pool user."

## 5. Clip Spike (~1 phút 30 s)

**Lệnh rút gọn** (đỉnh bắt đầu ở 60 s, giữ 30 s, quan sát 60 s):

```
D:\KI7\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t plans\23120229_Spike_20261130.jmx -Jneg_login=0 -Jspike_start=60 -Jspike_hold=30 -Jrecovery_s=60 -l D:\KI7\testing\_tools\HW05\work\video\spike\spike.jtl -j D:\KI7\testing\_tools\HW05\work\video\spike\jmeter.log
```

**Hình:** console + Task Manager. Khi đỉnh vào, CPU của `node.exe` vọt lên rồi tụt về ngay sau đỉnh.

**Chụp ảnh "cùng khung"** trong đỉnh → `HW05/evidence/runs/23120229_Spike_20261130/tool-and-monitor-<…>.png`.

**Lời gợi ý:**
> "Spike giữ nền 100 người dùng, rồi trong 5 giây thêm 400 người dùng nữa, giữ 60 giây. Ở run chính thức, đỉnh đạt khoảng 883 request mỗi giây, p95 377 mili giây, và không rơi request nào. Sau đỉnh, hệ thống về mức nền ngay trong cửa sổ 10 giây đầu tiên. Listener của Spike là View Results Tree chỉ hiện lỗi, và ở đây nó trống vì không có lỗi."

## 6. Soak và endurance threshold (~50 s)

**Hình:** `results/soak-threshold.md`; ảnh có sẵn `evidence/runs/23120229_Soak_20261201/soak100vu-tool-and-monitor-student-20261201-092654.png`; dashboard `results/23120229_Soak_20261201/html-report/` → Response Times Over Time.

**Lời gợi ý:**
> "Em chạy soak 15 phút ở hai mức. Ở 150 người dùng, p95 tăng từ 26 lên 267 mili giây, nên không bền vững. Ở 100 người dùng, khoảng 273 request mỗi giây, p95 chỉ tăng từ 15 lên 26 mili giây. Theo tiêu chí tương đối 1,5 lần thì mức này vẫn chưa đạt, nhưng nếu so với ngưỡng tuyệt đối 50 mili giây thì vẫn đạt. Memory ceiling của backend là khoảng 119 MB."
> (không dùng)
> "Em nghi nguyên nhân là API my-orders trả về toàn bộ đơn hàng, không phân trang, nên response to dần theo thời gian. Em đã báo issue số 45."

## 7. Task 2 và Task 3 (~50 s)

**Hình:** `analysis/T2-misinterpretations.md` (bảng M1–M6), `design/cpt-flow.png`.

**Lời gợi ý:**
> "Ở Task 2, em cho một AI ngữ cảnh trắng phân tích file .jtl. Em kiểm lại 35 nhóm nhận định: 26 đúng, 6 sai hoặc lệch. Ví dụ AI nói hàng đợi tăng không giới hạn, nhưng đây là mô hình đóng với 300 người dùng, nên số request đang xử lý tối đa chỉ khoảng 104. Ở Task 3, em đề xuất pipeline theo dõi commit, chỉ chạy test khi code backend thật sự thay đổi, và gắn cờ p95 regression khi tăng quá 20% và quá 10 mili giây, có chạy lại để xác nhận trước khi báo."

## 8. Kết (~15 s)

> "Toàn bộ plan, raw .jtl, báo cáo HTML và AI log có trong repo. Cảm ơn thầy cô đã xem."

**Tổng dự kiến:** khoảng 9–10 phút (≥ 6 phút). Nếu tách clip: mỗi clip Load, Stress, Spike ≥ 1,5 phút, cộng clip mở đầu và kết.

## Sau khi quay

- Upload YouTube, chế độ **Unlisted**. Dán link vào `README.md` (không dùng).
- Commit các ảnh trong `evidence/runs/<plan>/`.
- Thư mục `_tools/HW05/work/video/` là dữ liệu tạm, không nộp.
