"""HW05 P06 — tính lại các claim trong output AI T2-1 từ raw .jtl/monitor (giá trị đúng để đối chiếu).

Cùng quy ước với AI khi có thể: t0 = max(timeStamp+elapsed) của mẫu S0; t = timeStamp - t0 (lúc gửi);
mẫu nghiệp vụ = label khớp ^0[1-6] ; percentile nearest-rank (phần tử thứ ceil(p*n)); req/s pha = n / độ dài pha.
Ghi kèm số dòng .jtl (1-based, tính cả header là dòng 1) cho các mẫu cụ thể (max).
Dùng: python -I -X utf8 _tools/HW05/p06_verify.py <thư mục input> <out.json>
"""
import csv
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

IN = Path(sys.argv[1])
OUT = Path(sys.argv[2])
RUNS = {"Load": "23120229_Load_20261130", "Stress": "23120229_Stress_20261130", "Spike": "23120229_Spike_20261130",
        "Soak150": "23120229_Soak_20261201", "Soak100": "23120229_Soak_20261201-100vu"}
WF = re.compile(r"^0[1-6] ")


def pct(v, p):
    if not v:
        return None
    s = sorted(v)
    return s[max(1, math.ceil(p / 100 * len(s))) - 1]


def load(run):
    d = IN / RUNS[run]
    rows = []
    with open(d / f"{RUNS[run]}.jtl", encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            rows.append((i, int(r["timeStamp"]), int(r["elapsed"]), r["label"], r["success"] == "true", int(r["bytes"])))
    t0 = max(ts + el for _, ts, el, lab, _, _ in rows if lab.startswith("S0"))
    mon = []
    with open(d / "monitor-backend.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ms = datetime.fromisoformat(r["timestamp"][:26] + r["timestamp"][-6:]).timestamp() * 1000
            mon.append(((ms - t0) / 1000, float(r["cpu_pct"]), float(r["private_mb"]), int(r["handles"])))
    return rows, t0, mon


def stats(rows, t0, a, b, label=None):
    sel = [r for r in rows if WF.match(r[3]) and a <= (r[1] - t0) / 1000 < b and (label is None or r[3].startswith(label))]
    el = [r[2] for r in sel]
    if not sel:
        return {"n": 0}
    mx = max(sel, key=lambda r: r[2])
    return {"n": len(sel), "rps": round(len(sel) / (b - a), 1), "err": sum(not r[4] for r in sel),
            "avg": round(sum(el) / len(el), 1), "p50": pct(el, 50), "p90": pct(el, 90), "p95": pct(el, 95), "p99": pct(el, 99),
            "max": mx[2], "max_line": mx[0]}


def mstat(mon, a, b):
    s = [m for m in mon if a <= m[0] < b]
    if not s:
        return {}
    return {"cpu_avg": round(sum(m[1] for m in s) / len(s), 1), "cpu_max": max(m[1] for m in s),
            "priv_first": s[0][2], "priv_last": s[-1][2], "priv_max": max(m[2] for m in s),
            "handles_min": min(m[3] for m in s), "handles_max": max(m[3] for m in s), "n_ge90": sum(m[1] >= 90 for m in s)}


def windows(rows, t0, a, b, w, label=None):
    return [{"t": x, **{k: v for k, v in stats(rows, t0, x, x + w, label).items() if k in ("n", "rps", "p50", "p95", "p99", "max")}}
            for x in range(a, b, w)]


def orders_before(rows, t0, t):
    return sum(1 for r in rows if r[3].startswith("05") and r[4] and (r[1] + r[2] - t0) / 1000 <= t)


def bytes06(rows, t0, a, b):
    s = [r[5] for r in rows if r[3].startswith("06") and a <= (r[1] - t0) / 1000 < b]
    return round(sum(s) / len(s)) if s else None


out = {}
for run in RUNS:
    rows, t0, mon = load(run)
    wf = [r for r in rows if WF.match(r[3])]
    other = [r for r in rows if not WF.match(r[3])]
    R = out[run] = {"t0_epoch_ms": t0, "n_wf": len(wf), "err_wf": sum(not r[4] for r in wf),
                    "n_other": len(other), "err_other": sum(not r[4] for r in other),
                    "first_wf_t": round((min(r[1] for r in wf) - t0) / 1000, 2)}
    tmax = max((r[1] - t0) / 1000 for r in wf)
    R["all"] = stats(rows, t0, -1e9, 1e9)
    R["b06_first_sample"] = next(r[5] for r in rows if r[3].startswith("06"))
    R["b06_2min"] = [(x, bytes06(rows, t0, x, x + 120)) for x in range(0, int(tmax) + 1, 120)]
    R["mon_all"] = mstat(mon, -1e9, 1e9)
    if run == "Load":
        R["ramp"] = {**stats(rows, t0, 0, 120), **mstat(mon, 0, 120)}
        R["hold"] = {**stats(rows, t0, 120, 420), **mstat(mon, 120, 420)}
        R["hold_ep"] = {l: stats(rows, t0, 120, 420, l) for l in ("01", "02", "03", "04", "05", "06")}
        R["w10"] = windows(rows, t0, 0, 430, 10)
        R["mon_first_samples"] = mon[:5]
    if run == "Stress":
        R["steps"] = {f"S{k + 1}": {**stats(rows, t0, k * 60 + 10, (k + 1) * 60), **mstat(mon, k * 60 + 10, (k + 1) * 60)} for k in range(6)}
        R["recovery_360_420"] = {**stats(rows, t0, 360, 420), **mstat(mon, 360, 420)}
        R["recovery_370_420"] = {**stats(rows, t0, 370, 420), **mstat(mon, 370, 420)}
        R["all_ep"] = {l: stats(rows, t0, -1e9, 1e9, l) for l in ("01", "02", "03", "04", "05", "06")}
        R["S6_ep"] = {l: stats(rows, t0, 310, 360, l) for l in ("04", "05", "06")}
        R["w10"] = windows(rows, t0, 100, 430, 10)
        R["orders_at"] = {t: orders_before(rows, t0, t) for t in (120, 130, 180, 240, 250, 300, 360, 370)}
    if run == "Spike":
        R["base"] = {**stats(rows, t0, 30, 120), **mstat(mon, 30, 120)}
        R["spike"] = {**stats(rows, t0, 120, 180), **mstat(mon, 120, 180)}
        R["spike_125_180"] = stats(rows, t0, 125, 180)
        R["recov"] = {**stats(rows, t0, 180, 300), **mstat(mon, 180, 300)}
        R["spike_ep"] = {l: stats(rows, t0, 120, 180, l) for l in ("01", "02", "03", "04", "05", "06")}
        R["w5"] = windows(rows, t0, 110, 220, 5)
        R["orders_at"] = {t: orders_before(rows, t0, t) for t in (120, 180, 300)}
    if run.startswith("Soak"):
        R["soak"] = {**stats(rows, t0, 60, 900), **mstat(mon, 60, 900)}
        R["thirds"] = [stats(rows, t0, a, a + 280) for a in (60, 340, 620)]
        R["ep"] = {l: stats(rows, t0, 60, 900, l) for l in ("01", "02", "03", "04", "05", "06")}
        R["w60"] = windows(rows, t0, 60, 900, 60)
        R["w60_04"] = windows(rows, t0, 60, 900, 60, "04")
        R["w60_mon"] = [{"t": x, **mstat(mon, x, x + 60)} for x in range(60, 900, 60)]
        R["orders_end"] = orders_before(rows, t0, 1e9)
    if run == "Stress":
        # Little's law: số request đang xử lý trung bình = tổng elapsed / độ dài cửa sổ; allThreads = số thread JMeter đang chạy
        R["inflight10"] = []
        for x in range(240, 360, 10):
            sel = [r for r in rows if WF.match(r[3]) and x <= (r[1] - t0) / 1000 < x + 10]
            R["inflight10"].append({"t": x, "inflight_mean": round(sum(r[2] for r in sel) / 10000, 1)})
        with open(IN / RUNS[run] / f"{RUNS[run]}.jtl", encoding="utf-8", newline="") as f:
            at = [(int(r["timeStamp"]), int(r["allThreads"])) for r in csv.DictReader(f)]
        R["allThreads_max_S5"] = max(a for ts, a in at if 250 <= (ts - t0) / 1000 < 300)
        R["S6_ep_300_360"] = {l: stats(rows, t0, 300, 360, l) for l in ("01", "02", "03", "04", "05", "06")}
    if run == "Spike":
        R["w5_mean_rps_125_180"] = round(sum(w["rps"] for w in R["w5"] if 125 <= w["t"] < 180) / 11, 1)
    R["b06_w60"] = [(x, bytes06(rows, t0, x, x + 60)) for x in range(0, 120, 60)]
    b01 = [r[5] for r in rows if r[3].startswith("01")]
    R["bytes01_avg"] = round(sum(b01) / len(b01), 1)

# Monitor máy + JVM JMeter (KHÔNG có trong input của AI; lấy từ thư mục results nếu truyền argv[3])
if len(sys.argv) > 3:
    RES = Path(sys.argv[3])
    phases = {"Stress": [(10, 60), (190, 240), (250, 300), (310, 360)], "Spike": [(30, 120), (125, 180)],
              "Soak150": [(60, 300), (660, 900)]}
    for run, phs in phases.items():
        t0 = out[run]["t0_epoch_ms"]
        d = RES / RUNS[run]
        mach = []
        with open(d / "monitor-machine.csv", encoding="utf-8-sig", newline="") as f:
            rd = csv.reader(f)
            next(rd)
            for r in rd:
                try:
                    c = float(r[1])
                except ValueError:
                    continue
                mach.append(((datetime.strptime(r[0], "%m/%d/%Y %H:%M:%S.%f").timestamp() * 1000 - t0) / 1000, c))
        jvm = []
        with open(d / "monitor-jmeter-jvm.csv", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                ts = r["timestamp"]
                jvm.append(((datetime.fromisoformat(ts[:26] + ts[-6:]).timestamp() * 1000 - t0) / 1000, float(r["cpu_pct"])))
        out[run]["machine_jvm"] = []
        for a, b in phs:
            mm = [c for t, c in mach if a <= t < b]
            jj = [c for t, c in jvm if a <= t < b]
            out[run]["machine_jvm"].append({"from": a, "to": b, "machine_cpu_avg": round(sum(mm) / len(mm), 1), "machine_cpu_max": round(max(mm), 1),
                                            "jvm_cpu_pct_avg": round(sum(jj) / len(jj), 1), "jvm_cpu_pct_max": round(max(jj), 1)})
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT)
