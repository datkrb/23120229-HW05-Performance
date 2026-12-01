# Demo mô phỏng CPT (P07) — kết quả thật

Tạo bởi `python -I -X utf8 _tools/HW05/cpt_simulate.py`. Không chạy tải mới; chỉ dùng commit/PR thật của `eshop-sut` và `.jtl` đã có.

## (a) Gating trên commit/PR thật

Runtime closure (require tĩnh từ `backend/server.js` của `eshop-sut` HEAD): `backend/database.js`, `backend/server.js`.

Luật **DRAFT** = bảng §2 bản AI đầu (`backend/*.js`, `package*.json`, cấu hình → RUN; không khớp → RUN). Luật **FINAL** = runtime closure + phụ thuộc + cấu hình chạy → RUN; `database.sqlite` (bị DROP/seed lại khi khởi động) và mọi thứ khác → SKIP.

| Nguồn | Commit/PR | Ngày | Số tệp | DRAFT | FINAL | Mức (FINAL) | Lý do FINAL | Tệp làm FINAL chạy |
|---|---|---|---|---|---|---|---|---|
| local git | 85af3ba | 2026-05-15 | 66 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: runtime-closure (2 tệp), backend-deps (2 tệp), run-config (1 tệp) | `backend/database.js`, `backend/server.js`, `backend/package-lock.json`, `backend/package.json`, `run_servers.sh` |
| local git | 2f9bf2b | 2026-05-15 | 1 | SKIP | **SKIP** | — | SKIP: chỉ có docs-ci-other (1) | — |
| PR (public API) | PR 1 | 2026-07-14 | 12 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: backend-deps (2 tệp) | `backend/package-lock.json`, `backend/package.json` |
| PR (public API) | PR 2 | 2026-07-23 | 14 | RUN | **SKIP** | — | SKIP: chỉ có docs-ci-other (13), seed-db-file (1) | — |
| PR (public API) | PR 3 | 2026-08-07 | 14 | RUN | **SKIP** | — | SKIP: chỉ có docs-ci-other (13), seed-db-file (1) | — |
| PR (public API) | PR 4 | 2026-08-09 | 14 | RUN | **SKIP** | — | SKIP: chỉ có docs-ci-other (13), seed-db-file (1) | — |
| PR (public API) | PR 5 | 2026-08-21 | 18 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: backend-deps (2 tệp) | `backend/package-lock.json`, `backend/package.json` |
| PR (public API) | PR 6 | 2026-09-16 | 22 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: run-config (6 tệp), runtime-closure (2 tệp) | `.env.example`, `compose.yaml`, `deploy/Dockerfile.backend`, `deploy/Dockerfile.frontend`, `deploy/README.md`, `deploy/nginx.conf`, `backend/database.js`, `backend/server.js` |
| PR (public API) | PR 7 | 2026-10-15 | 21 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: backend-deps (2 tệp), runtime-closure (1 tệp) | `backend/package-lock.json`, `backend/package.json`, `backend/server.js` |
| PR (public API) | PR 8 | 2026-10-16 | 29 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: backend-deps (2 tệp), runtime-closure (1 tệp) | `backend/package-lock.json`, `backend/package.json`, `backend/server.js` |
| PR (public API) | PR 9 | 2026-10-16 | 25 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: backend-deps (2 tệp), runtime-closure (1 tệp) | `backend/package-lock.json`, `backend/package.json`, `backend/server.js` |
| PR (public API) | PR 10 | 2026-10-18 | 75 | RUN | **SKIP** | — | SKIP: chỉ có docs-ci-other (69), backend-not-loaded (4), seed-db-file (2) | — |
| PR (public API) | PR 24 | 2026-10-22 | 78 | RUN | **RUN** | L1 smoke + L3 (Stress/Spike) lượt tuần | RUN: runtime-closure (2 tệp), backend-deps (2 tệp) | `backend/database.js`, `backend/server.js`, `backend/package-lock.json`, `backend/package.json` |
| PR (public API) | PR 25 | 2026-10-23 | 29 | RUN | **SKIP** | — | SKIP: chỉ có docs-ci-other (26), backend-not-loaded (1), seed-db-file (1), frontend (1) | — |
| PR (public API) | PR 26 | 2026-10-28 | 100 (≥100, API cắt) | RUN | **RUN** | L1 smoke (thận trọng) | RUN (thận trọng): danh sách tệp bị API cắt ở 100 — pipeline thật phải dùng git diff trong clone; 100 tệp thấy được: SKIP: chỉ có docs-ci-other (100) | — |
| PR (public API) | PR 27 | 2026-10-29 | 100 (≥100, API cắt) | RUN | **RUN** | L1 smoke (thận trọng) | RUN (thận trọng): danh sách tệp bị API cắt ở 100 — pipeline thật phải dùng git diff trong clone; 100 tệp thấy được: SKIP: chỉ có docs-ci-other (100) | — |

Tổng: 16 thay đổi — DRAFT **15 RUN**, FINAL **10 RUN**.

## (b) Cửa sổ `.jtl` dùng làm baseline/candidate

| Cửa sổ | Mô tả | Nguồn | t (s) | n | p95 01/02/03/04/05/06 (ms) |
|---|---|---|---|---|---|
| `calib-100VU` | calibration P02b bậc 100 VU (think 1–3 s), 45 s | `_tools\HW05\work\p02b-calibration\run\calibration.jtl` | 135–180 | 2240 | 9/8/7/5/10/8 |
| `load-hold` | Load chính thức, pha giữ 100 VU, 300 s | `HW05\results\23120229_Load_20261130\23120229_Load_20261130.jtl` | 120–420 | 14857 | 4/3/3/2/6/3 |
| `load-hold-3min` | Load chính thức, 3 phút đầu pha giữ (cỡ run L1) | `HW05\results\23120229_Load_20261130\23120229_Load_20261130.jtl` | 120–300 | 8983 | 4/3/3/2/6/3 |
| `spike-base` | Spike, pha nền 100 VU (think 1–3 s), 90 s | `HW05\results\23120229_Spike_20261130\23120229_Spike_20261130.jtl` | 30–120 | 4587 | 7/6/6/3/9/6 |
| `stress-S1` | Stress bậc 1, 50 VU think 0,2–0,5 s (DB ~0,5–3 nghìn đơn) | `HW05\results\23120229_Stress_20261130\23120229_Stress_20261130.jtl` | 15–60 | 6329 | 5/5/4/3/7/5 |
| `stress-recovery` | Stress pha hạ tải, 50 VU think 0,2–0,5 s (DB ~26 nghìn đơn) | `HW05\results\23120229_Stress_20261130\23120229_Stress_20261130.jtl` | 375–420 | 6280 | 8/7/8/3/11/12 |
| `stress-S6` | Stress bậc 6, 400 VU (quá tải) | `HW05\results\23120229_Stress_20261130\23120229_Stress_20261130.jtl` | 315–360 | 26333 | 842/764/692/299/806/883 |
| `soak100-first` | Soak 100 VU, 2 phút đầu pha soak | `HW05\results\23120229_Soak_20261201-100vu\23120229_Soak_20261201-100vu.jtl` | 60–180 | 32863 | 14/13/13/5/15/13 |
| `soak100-last` | Soak 100 VU, 2 phút cuối (cùng code, DB đã ~37–40 nghìn đơn) | `HW05\results\23120229_Soak_20261201-100vu\23120229_Soak_20261201-100vu.jtl` | 780–900 | 32890 | 30/27/30/10/31/33 |
| `smoke1vu` | smoke 1 VU P00 | `_tools\HW05\work\smoke\run-1vu\p00_smoke_1vu.jtl` | 0–hết | 120 | 7/5/6/7/10/5 |
| `synthetic` | candidate giả lập P01 (checkout ×3) | `_tools\HW05\work\p01-skill-check\synthetic-candidate.jtl` | 0–hết | 120 | 7/6/6/7/30/5 |

## (c) Gate p95 — exit code của `p95_regression.py` theo bộ ngưỡng (0 = pass, 1 = REGRESSION)

| Cặp | Baseline → candidate | Loại | Kỳ vọng | A: chỉ % (20%, sàn 0 ms) | B: đề xuất (20% + 5 ms) | C: chặt sàn (20% + 10 ms) | CI 95% bootstrap Δp95 theo label (ms) |
|---|---|---|---|---|---|---|---|
| N1 | `load-hold` → `calib-100VU` | nhiễu (cùng hình tải, khác run) | không regression | exit 1 (01, 02, 03, 04, 05, 06) | exit 0 | exit 0 | 01: [3, 6]; 02: [4, 6]; 03: [4, 5]; 04: [3, 4]; 05: [3, 5]; 06: [3, 6] |
| N2 | `calib-100VU` → `load-hold` | nhiễu (đảo chiều) | không regression | exit 0 | exit 0 | exit 0 | 01: [-6, -3]; 02: [-6, -4]; 03: [-5, -4]; 04: [-4, -3]; 05: [-5, -3]; 06: [-5, -3] |
| N3 | `load-hold` → `spike-base` | nhiễu (cùng hình tải, khác run) | không regression | exit 1 (01, 02, 03, 04, 05, 06) | exit 0 | exit 0 | 01: [2, 3]; 02: [2, 3]; 03: [3, 4]; 04: [1, 1]; 05: [1, 3]; 06: [2, 4] |
| N4 | `load-hold-3min` → `spike-base` | nhiễu, baseline cỡ L1 | không regression | exit 1 (01, 02, 03, 04, 05, 06) | exit 0 | exit 0 | 01: [2, 3]; 02: [2, 3]; 03: [3, 4]; 04: [1, 1]; 05: [1, 3]; 06: [2, 4] |
| D1 | `stress-S1` → `stress-recovery` | trôi do dữ liệu tích lũy (cùng code, cùng tải) | không regression (không đổi code) | exit 1 (01, 02, 03, 05, 06) | exit 1 (06) | exit 0 | 01: [2, 4]; 02: [2, 4]; 03: [4, 7]; 04: [-1, 0]; 05: [2, 6]; 06: [6, 8] |
| D2 | `soak100-first` → `soak100-last` | trôi do dữ liệu tích lũy (cùng code, cùng tải) | không regression (không đổi code) | exit 1 (01, 02, 03, 04, 05, 06) | exit 1 (01, 02, 03, 05, 06) | exit 1 (01, 02, 03, 05, 06) | 01: [14, 18]; 02: [13, 17]; 03: [15, 19]; 04: [4, 5]; 05: [14, 19]; 06: [18, 21] |
| R1 | `load-hold` → `stress-S6` | đối chứng dương (quá tải thật) | REGRESSION | exit 1 (01, 02, 03, 04, 05, 06) | exit 1 (01, 02, 03, 04, 05, 06) | exit 1 (01, 02, 03, 04, 05, 06) | 01: [825, 846]; 02: [741, 777]; 03: [674, 707]; 04: [290, 306]; 05: [788, 811]; 06: [874, 889] |
| R2 | `smoke1vu` → `synthetic` | đối chứng dương (giả lập P01) | REGRESSION | exit 1 (05) | exit 1 (05) | exit 1 (05) | 01: [-3, 2]; 02: [0, 2]; 03: [-3, 3]; 04: [-2, 2]; 05: [16, 24]; 06: [-1, 1] |

Bootstrap: 400 lần lấy mẫu lại có hoàn lại mỗi bên, Δ = p95(candidate) − p95(baseline), nearest-rank, seed 7.
