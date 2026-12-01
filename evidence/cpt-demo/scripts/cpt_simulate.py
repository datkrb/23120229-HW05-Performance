"""HW05 P07 — mô phỏng pipeline Continuous Performance Testing trên dữ liệu THẬT (không CI, không chạy tải).

(a) Gating: phân loại danh sách tệp thay đổi -> RUN/SKIP + lý do, chạy trên
    - commit thật của eshop-sut (git log --name-only, đọc bằng -c safe.directory, không sửa repo),
    - PR công khai của eshop-sut (danh sách tệp đã tải read-only vào upstream-prs.json).
(b) Gate p95: cắt cửa sổ pha từ .jtl thật -> .jtl tạm (chỉ nhãn 0[1-6]) -> gọi p95_regression.py của skill
    với nhiều bộ ngưỡng; ghi exit code. Thêm bootstrap CI 95% cho chênh lệch p95 theo label (đo nhiễu).
t (giây) tính từ mẫu workflow đầu tiên của file (quy ước jtl_stats.py --from-s).

Dùng: python -I -X utf8 _tools/HW05/cpt_simulate.py   (ghi vào _tools/HW05/work/p07-cpt-demo/)
"""
import csv
import fnmatch
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_tools/HW05/work/p07-cpt-demo"
SKILL = ROOT / "_tools/skills/api-performance-testing-jmeter/scripts"
SUT = ROOT / "eshop-sut"
RES = ROOT / "HW05/results"
WORK = ROOT / "_tools/HW05/work"
sys.stdout.reconfigure(encoding="utf-8")

# ---------------- (a) gating ----------------
# Hai bộ luật; luật đầu tiên khớp quyết định nhóm của tệp.
# DRAFT = đúng bảng §2 của bản AI đầu (ai-draft/cpt/P07-1-proposal.md): backend/*.js, package*.json, cấu hình chạy -> RUN;
#         test/CI, frontend, docs, collection Postman -> SKIP; không khớp -> RUN.
RULES_DRAFT = [
    ("backend-js", "RUN", ["backend/*.js", "backend/**/*.js"]),
    ("backend-deps", "RUN", ["backend/package.json", "backend/package-lock.json"]),
    ("run-config", "RUN", ["run_servers.sh", "*.env*", "**/*.env*", "compose.yaml", "Dockerfile", "**/Dockerfile"]),
    ("ci-tests", "SKIP", [".github/**", "tests/**"]),
    ("frontend", "SKIP", ["frontend-web/**", "frontend-admin/**", "frontend-mobile/**"]),
    ("docs", "SKIP", ["*.md", "**/*.md", "docs/**", "EShop_*.json"]),
]
DRAFT_DEFAULT = ("unknown", "RUN")


def runtime_closure(entry="backend/server.js"):
    """Tập tệp backend thực sự được nạp: theo require('./…') tĩnh từ server.js trên bản SUT đang theo dõi."""
    seen, todo = set(), [entry]
    while todo:
        f = todo.pop()
        if f in seen or not (SUT / f).exists():
            continue
        seen.add(f)
        src = (SUT / f).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"require\(\s*['\"](\.{1,2}/[^'\"]+)['\"]\s*\)", src):
            p = (Path(f).parent / m.group(1)).as_posix()
            p = str(Path(p)).replace("\\", "/")
            todo.append(p if p.endswith(".js") or p.endswith(".json") else p + ".js")
    return sorted(seen)


CLOSURE = []  # điền trong main()


def rules_final():
    # FINAL = sau khi kiểm bằng demo: chỉ những gì backend nạp lúc chạy + phụ thuộc + cấu hình chạy -> RUN; còn lại SKIP (có ghi lý do).
    return [
        ("runtime-closure", "RUN", CLOSURE),
        ("backend-deps", "RUN", ["backend/package.json", "backend/package-lock.json"]),
        ("run-config", "RUN", ["run_servers.sh", "start.ps1", "compose.yaml", "docker-compose*.yml", "Dockerfile", "**/Dockerfile",
                               "deploy/**", ".env*", "backend/.env*"]),
        ("seed-db-file", "SKIP", ["backend/*.sqlite", "backend/*.sqlite.bak"]),  # initDatabase() DROP + seed lại khi khởi động
        ("backend-not-loaded", "SKIP", ["backend/**"]),  # tệp backend server.js không require (test, demo, script lẻ)
        ("frontend", "SKIP", ["frontend-web/**", "frontend-admin/**", "frontend-mobile/**"]),
        ("docs-ci-other", "SKIP", ["*"]),
    ]


def classify_file(path, rules, default):
    for group, action, pats in rules:
        if any(fnmatch.fnmatch(path, p) for p in pats):
            return group, action
    return default


def decide(files, rules, default=("unmatched", "SKIP")):
    groups = {}
    for f in files:
        g, a = classify_file(f, rules, default)
        groups.setdefault((g, a), []).append(f)
    run = [g for (g, a) in groups if a == "RUN"]
    level = "L1 smoke"
    if "backend-deps" in run or any(f.endswith("database.js") for f in files):
        level = "L1 smoke + L3 (Stress/Spike) lượt tuần"
    reason = ("RUN: " + ", ".join(f"{g} ({len(groups[(g, 'RUN')])} tệp)" for g in run)) if run else \
        "SKIP: chỉ có " + ", ".join(f"{g} ({len(v)})" for (g, a), v in groups.items())
    return {"decision": "RUN" if run else "SKIP", "level": level if run else None, "reason": reason,
            "groups": {f"{g}/{a}": len(v) for (g, a), v in groups.items()},
            "run_files": [f for (g, a), v in groups.items() if a == "RUN" for f in v][:8]}


def local_commits():
    out = subprocess.run(["git", "-c", f"safe.directory={SUT.as_posix()}", "-C", str(SUT), "log", "--name-only", "--format=@@%h|%ad|%s",
                          "--date=short"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    commits, cur = [], None
    for line in out.splitlines():
        if line.startswith("@@"):
            h, d, s = line[2:].split("|", 2)
            cur = {"source": "local git", "id": h, "date": d, "title": s, "files": []}
            commits.append(cur)
        elif line.strip():
            cur["files"].append(line.strip())
    return commits


def upstream_prs():
    p = OUT / "upstream-prs.json"
    if not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    return [{"source": "PR (public API)", "id": f"PR {x['number']}", "date": x["created_at"][:10], "title": "(không lưu tiêu đề)",
             "files": [f["filename"] for f in x["files"]], "files_truncated": len(x["files"]) >= 100} for x in data["pulls"]]


# ---------------- (b) p95 gate ----------------
WF = ("01", "02", "03", "04", "05", "06")


def slice_jtl(src, a, b, dst):
    with open(src, encoding="utf-8", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        il, its = head.index("label"), head.index("timeStamp")
        rows = [r for r in rd if r[il][:2] in WF]
    t0 = min(int(r[its]) for r in rows)
    sel = [r for r in rows if a <= (int(r[its]) - t0) / 1000 < b]
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(sel)
    by = {}
    ie = head.index("elapsed")
    for r in sel:
        by.setdefault(r[il], []).append(int(r[ie]))
    return by


def p95(v):
    s = sorted(v)
    return s[max(1, math.ceil(0.95 * len(s))) - 1]


def boot_ci(x, y, n=400, seed=7):
    rnd = random.Random(seed)
    d = sorted(p95(rnd.choices(y, k=len(y))) - p95(rnd.choices(x, k=len(x))) for _ in range(n))
    return d[int(0.025 * n)], d[int(0.975 * n) - 1]


SRC = {
    "calib": WORK / "p02b-calibration/run/calibration.jtl",
    "load": RES / "23120229_Load_20261130/23120229_Load_20261130.jtl",
    "spike": RES / "23120229_Spike_20261130/23120229_Spike_20261130.jtl",
    "stress": RES / "23120229_Stress_20261130/23120229_Stress_20261130.jtl",
    "soak100": RES / "23120229_Soak_20261201-100vu/23120229_Soak_20261201-100vu.jtl",
    "smoke1vu": WORK / "smoke/run-1vu/p00_smoke_1vu.jtl",
    "synthetic": WORK / "p01-skill-check/synthetic-candidate.jtl",
}
WIN = {  # tên: (nguồn, from_s, to_s, mô tả)
    "calib-100VU": ("calib", 135, 180, "calibration P02b bậc 100 VU (think 1–3 s), 45 s"),
    "load-hold": ("load", 120, 420, "Load chính thức, pha giữ 100 VU, 300 s"),
    "load-hold-3min": ("load", 120, 300, "Load chính thức, 3 phút đầu pha giữ (cỡ run L1)"),
    "spike-base": ("spike", 30, 120, "Spike, pha nền 100 VU (think 1–3 s), 90 s"),
    "stress-S1": ("stress", 15, 60, "Stress bậc 1, 50 VU think 0,2–0,5 s (DB ~0,5–3 nghìn đơn)"),
    "stress-recovery": ("stress", 375, 420, "Stress pha hạ tải, 50 VU think 0,2–0,5 s (DB ~26 nghìn đơn)"),
    "stress-S6": ("stress", 315, 360, "Stress bậc 6, 400 VU (quá tải)"),
    "soak100-first": ("soak100", 60, 180, "Soak 100 VU, 2 phút đầu pha soak"),
    "soak100-last": ("soak100", 780, 900, "Soak 100 VU, 2 phút cuối (cùng code, DB đã ~37–40 nghìn đơn)"),
    "smoke1vu": ("smoke1vu", 0, 1e9, "smoke 1 VU P00"),
    "synthetic": ("synthetic", 0, 1e9, "candidate giả lập P01 (checkout ×3)"),
}
PAIRS = [  # (id, baseline, candidate, loại, kỳ vọng)
    ("N1", "load-hold", "calib-100VU", "nhiễu (cùng hình tải, khác run)", "không regression"),
    ("N2", "calib-100VU", "load-hold", "nhiễu (đảo chiều)", "không regression"),
    ("N3", "load-hold", "spike-base", "nhiễu (cùng hình tải, khác run)", "không regression"),
    ("N4", "load-hold-3min", "spike-base", "nhiễu, baseline cỡ L1", "không regression"),
    ("D1", "stress-S1", "stress-recovery", "trôi do dữ liệu tích lũy (cùng code, cùng tải)", "không regression (không đổi code)"),
    ("D2", "soak100-first", "soak100-last", "trôi do dữ liệu tích lũy (cùng code, cùng tải)", "không regression (không đổi code)"),
    ("R1", "load-hold", "stress-S6", "đối chứng dương (quá tải thật)", "REGRESSION"),
    ("R2", "smoke1vu", "synthetic", "đối chứng dương (giả lập P01)", "REGRESSION"),
]
THRESH = {"A: chỉ % (20%, sàn 0 ms)": ["--threshold-pct", "20", "--min-abs-ms", "0", "--min-samples", "20"],
          "B: đề xuất (20% + 5 ms)": ["--threshold-pct", "20", "--min-abs-ms", "5", "--min-samples", "20"],
          "C: chặt sàn (20% + 10 ms)": ["--threshold-pct", "20", "--min-abs-ms", "10", "--min-samples", "20"]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    CLOSURE.extend(runtime_closure())
    res = {"runtime_closure": CLOSURE, "gating": [], "windows": {}, "pairs": []}
    for c in local_commits() + upstream_prs():
        base = {**{k: c[k] for k in ("source", "id", "date", "title")}, "n_files": len(c["files"]), "files_truncated": c.get("files_truncated", False)}
        fin = decide(c["files"], rules_final())
        if base["files_truncated"] and fin["decision"] == "SKIP":  # API chỉ trả ≤100 tệp: không đủ dữ liệu để bỏ qua an toàn
            fin = {**fin, "decision": "RUN", "level": "L1 smoke (thận trọng)",
                   "reason": "RUN (thận trọng): danh sách tệp bị API cắt ở 100 — pipeline thật phải dùng git diff trong clone; 100 tệp thấy được: " + fin["reason"]}
        res["gating"].append({**base, "draft": decide(c["files"], RULES_DRAFT, DRAFT_DEFAULT), "final": fin})
    by = {}
    for name, (src, a, b, desc) in WIN.items():
        by[name] = slice_jtl(SRC[src], a, b, OUT / "windows" / f"{name}.jtl")
        res["windows"][name] = {"desc": desc, "source": str(SRC[src].relative_to(ROOT)), "from_s": a, "to_s": b if b < 1e9 else None,
                                "n": sum(len(v) for v in by[name].values()),
                                "p95": {l[:2]: p95(v) for l, v in sorted(by[name].items())}}
    for pid, base, cand, kind, expect in PAIRS:
        row = {"id": pid, "baseline": base, "candidate": cand, "kind": kind, "expect": expect, "gates": {}, "ci95_delta_p95": {}}
        for tname, args in THRESH.items():
            js = OUT / "gates" / f"{pid}-{tname[0]}.json"
            js.parent.mkdir(exist_ok=True)
            p = subprocess.run([sys.executable, "-I", "-X", "utf8", str(SKILL / "p95_regression.py"), str(OUT / "windows" / f"{base}.jtl"),
                                str(OUT / "windows" / f"{cand}.jtl"), *args, "--json", str(js)], capture_output=True, text=True, encoding="utf-8")
            data = json.loads(js.read_text(encoding="utf-8")) if js.exists() else {}
            flagged = [l[:2] for l in data.get("regressions", [])]
            row["gates"][tname] = {"exit": p.returncode, "regression_labels": flagged,
                                   "cmd": f"p95_regression.py windows/{base}.jtl windows/{cand}.jtl " + " ".join(args)}
        for l in sorted(set(by[base]) & set(by[cand])):
            lo, hi = boot_ci(by[base][l], by[cand][l])
            row["ci95_delta_p95"][l[:2]] = [lo, hi]
        res["pairs"].append(row)
    (OUT / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    write_md(res)
    print("wrote", OUT / "RESULTS.md")


def write_md(res):
    L = ["# Demo mô phỏng CPT (P07) — kết quả thật",
         "", "Tạo bởi `python -I -X utf8 _tools/HW05/cpt_simulate.py`. Không chạy tải mới; chỉ dùng commit/PR thật của `eshop-sut` và `.jtl` đã có.",
         "", "## (a) Gating trên commit/PR thật", "",
         f"Runtime closure (require tĩnh từ `backend/server.js` của `eshop-sut` HEAD): {', '.join('`' + x + '`' for x in res['runtime_closure'])}.", "",
         "Luật **DRAFT** = bảng §2 bản AI đầu (`backend/*.js`, `package*.json`, cấu hình → RUN; không khớp → RUN). "
         "Luật **FINAL** = runtime closure + phụ thuộc + cấu hình chạy → RUN; `database.sqlite` (bị DROP/seed lại khi khởi động) và mọi thứ khác → SKIP.", "",
         "| Nguồn | Commit/PR | Ngày | Số tệp | DRAFT | FINAL | Mức (FINAL) | Lý do FINAL | Tệp làm FINAL chạy |", "|---|---|---|---|---|---|---|---|---|"]
    for g in res["gating"]:
        d, f = g["draft"], g["final"]
        L.append(f"| {g['source']} | {g['id']} | {g['date']} | {g['n_files']}{' (≥100, API cắt)' if g['files_truncated'] else ''} | {d['decision']} | **{f['decision']}** | "
                 f"{f['level'] or '—'} | {f['reason']} | {', '.join('`' + x + '`' for x in f['run_files']) or '—'} |")
    nd = sum(g["draft"]["decision"] == "RUN" for g in res["gating"])
    nf = sum(g["final"]["decision"] == "RUN" for g in res["gating"])
    L += ["", f"Tổng: {len(res['gating'])} thay đổi — DRAFT **{nd} RUN**, FINAL **{nf} RUN**.", "",
          "## (b) Cửa sổ `.jtl` dùng làm baseline/candidate", "", "| Cửa sổ | Mô tả | Nguồn | t (s) | n | p95 01/02/03/04/05/06 (ms) |", "|---|---|---|---|---|---|"]
    for k, w in res["windows"].items():
        p = w["p95"]
        L.append(f"| `{k}` | {w['desc']} | `{w['source']}` | {w['from_s']}–{w['to_s'] if w['to_s'] is not None else 'hết'} | {w['n']} | "
                 + "/".join(str(p.get(x, '—')) for x in WF) + " |")
    L += ["", "## (c) Gate p95 — exit code của `p95_regression.py` theo bộ ngưỡng (0 = pass, 1 = REGRESSION)", "",
          "| Cặp | Baseline → candidate | Loại | Kỳ vọng | " + " | ".join(THRESH) + " | CI 95% bootstrap Δp95 theo label (ms) |",
          "|---|---|---|---|" + "---|" * len(THRESH) + "---|"]
    for r in res["pairs"]:
        cells = [f"exit {g['exit']}" + (f" ({', '.join(g['regression_labels'])})" if g["regression_labels"] else "") for g in r["gates"].values()]
        ci = "; ".join(f"{l}: [{a}, {b}]" for l, (a, b) in r["ci95_delta_p95"].items())
        L.append(f"| {r['id']} | `{r['baseline']}` → `{r['candidate']}` | {r['kind']} | {r['expect']} | " + " | ".join(cells) + f" | {ci} |")
    L += ["", "Bootstrap: 400 lần lấy mẫu lại có hoàn lại mỗi bên, Δ = p95(candidate) − p95(baseline), nearest-rank, seed 7."]
    (OUT / "RESULTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
