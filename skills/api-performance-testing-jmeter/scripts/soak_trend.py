#!/usr/bin/env python3
"""Soak/endurance: xu hướng p95, throughput, lỗi theo cửa sổ và xu hướng bộ nhớ process → max stable RPS, memory ceiling.

Dùng:
  python soak_trend.py run.jtl --from-s 120 --to-s 900 [--window 60] [--exclude-prefix S0 ...]
         [--monitor monitor-backend.csv] [--p95-ratio 1.5] [--rps-ratio 0.95] [--err-max 1.0] [--md out.md] [--json out.json]

t (giây) tính từ mẫu đầu tiên sau khi loại tiền tố. Trên pha [from, to):
  - cửa sổ `window` s: n, req/s, p50/p95/p99 (nearest-rank), err_sut%, err_nonhttp% (lỗi 'Non HTTP response code'), p95 theo label
  - xu hướng p95: hồi quy tuyến tính p95 cửa sổ theo thời gian (ms/phút, R²); trung vị p95 nửa đầu vs nửa sau
  - ổn định = (mọi cửa sổ err_sut < err_max) VÀ (trung vị p95 nửa sau ≤ p95_ratio × nửa đầu) VÀ (req/s tb nửa sau ≥ rps_ratio × nửa đầu)
  - max stable RPS = req/s tb của pha nếu ổn định; nếu không: thời gian ổn định = cửa sổ cuối trước cửa sổ đầu tiên có
    p95 > p95_ratio × trung vị 3 cửa sổ đầu hoặc err_sut ≥ err_max, và req/s tb đến đó
  - monitor (CSV của monitor_process.ps1): private/working set đầu, cuối, max; độ dốc hồi quy MB/phút trên cùng pha; CPU tb/max
Exit 0; 2 khi lỗi đầu vào.
"""
import argparse
import csv
import json
import os
import statistics
import sys
from collections import OrderedDict
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jtl_stats import JtlError, is_nonhttp, load, pct  # noqa: E402


def linreg(xs, ys):
    """Trả (slope, intercept, r2) của y = a·x + b; None nếu < 2 điểm hoặc x hằng."""
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    a = sxy / sxx
    b = my - a * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (a * x + b)) ** 2 for x, y in zip(xs, ys))
    return a, b, (1 - ss_res / ss_tot) if ss_tot else None  # y hằng: R² không xác định


def ms_iso(s):
    return datetime.fromisoformat(s[:26] + s[-6:] if len(s) > 32 else s).timestamp() * 1000


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl")
    ap.add_argument("--from-s", type=float, required=True)
    ap.add_argument("--to-s", type=float, required=True)
    ap.add_argument("--window", type=int, default=60)
    ap.add_argument("--exclude-prefix", action="append", default=[])
    ap.add_argument("--monitor")
    ap.add_argument("--p95-ratio", type=float, default=1.5)
    ap.add_argument("--rps-ratio", type=float, default=0.95)
    ap.add_argument("--err-max", type=float, default=1.0)
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    try:
        rows = load(a.jtl, a.exclude_prefix)
    except JtlError as e:
        print(e, file=sys.stderr)
        return 2
    t0 = min(int(r["timeStamp"]) for r in rows)
    lo, hi = t0 + a.from_s * 1000, t0 + a.to_s * 1000
    ph = [r for r in rows if lo <= int(r["timeStamp"]) < hi]
    if not ph:
        print("error: không có mẫu trong pha", file=sys.stderr)
        return 2
    labels = sorted({r["label"] for r in ph})
    wins = OrderedDict()
    k = a.from_s
    while k < a.to_s:
        rs = [r for r in ph if t0 + k * 1000 <= int(r["timeStamp"]) < t0 + min(k + a.window, a.to_s) * 1000]
        size = min(a.window, a.to_s - k)
        if rs:
            el = sorted(int(r["elapsed"]) for r in rs)
            err = [r for r in rs if r["success"].strip().lower() != "true"]
            w = OrderedDict(n=len(rs), rps=round(len(rs) / size, 1), p50=pct(el, 50), p95=pct(el, 95), p99=pct(el, 99),
                            err_sut_pct=round(100 * sum(1 for r in err if not is_nonhttp(r)) / len(rs), 3),
                            err_nonhttp_pct=round(100 * sum(1 for r in err if is_nonhttp(r)) / len(rs), 3))
            for lbl in labels:
                le = sorted(int(r["elapsed"]) for r in rs if r["label"] == lbl)
                w["p95_" + lbl.split(" ", 1)[0]] = pct(le, 95)
            wins[k] = w
        k += a.window
    ts = list(wins)
    p95s = [wins[t]["p95"] for t in ts]
    rpss = [wins[t]["rps"] for t in ts]
    half = len(ts) // 2
    first, second = ts[:half], ts[len(ts) - half:]
    med1 = statistics.median([wins[t]["p95"] for t in first]) if first else None
    med2 = statistics.median([wins[t]["p95"] for t in second]) if second else None
    rps1 = statistics.mean([wins[t]["rps"] for t in first]) if first else None
    rps2 = statistics.mean([wins[t]["rps"] for t in second]) if second else None
    reg = linreg([t / 60 for t in ts], p95s)
    err_ok = all(wins[t]["err_sut_pct"] < a.err_max for t in ts)
    p95_ok = med1 is not None and med2 <= a.p95_ratio * med1
    rps_ok = rps1 is not None and rps2 >= a.rps_ratio * rps1
    stable = err_ok and p95_ok and rps_ok
    ref = statistics.median(p95s[:3])
    stable_until = None
    for t in ts:
        if wins[t]["p95"] > a.p95_ratio * ref or wins[t]["err_sut_pct"] >= a.err_max:
            break
        stable_until = t + a.window
    total_n = len(ph)
    res = OrderedDict(source=a.jtl, phase_s=[a.from_s, a.to_s], window_s=a.window, exclude_prefix=a.exclude_prefix, samples=total_n,
                      rps_mean=round(total_n / (a.to_s - a.from_s), 1), p95_phase=pct(sorted(int(r["elapsed"]) for r in ph), 95),
                      p95_median_first_half=med1, p95_median_second_half=med2, rps_mean_first_half=round(rps1, 1) if rps1 else None,
                      rps_mean_second_half=round(rps2, 1) if rps2 else None,
                      p95_slope_ms_per_min=round(reg[0], 3) if reg else None, p95_r2=round(reg[2], 3) if reg and reg[2] is not None else None,
                      criteria=OrderedDict(err_every_window_lt=err_ok, p95_second_half_le_ratio=p95_ok, rps_second_half_ge_ratio=rps_ok),
                      stable=stable, max_stable_rps=round(total_n / (a.to_s - a.from_s), 1) if stable else None,
                      stable_until_s=stable_until, p95_ref_first3_median=ref)
    if not stable and stable_until:
        sn = [r for r in ph if int(r["timeStamp"]) < t0 + stable_until * 1000]
        res["rps_mean_until_unstable"] = round(len(sn) / (stable_until - a.from_s), 1)
    mon = None
    if a.monitor:
        mrows = [r for r in csv.DictReader(open(a.monitor, encoding="utf-8")) if lo <= ms_iso(r["timestamp"]) < hi]
        allm = list(csv.DictReader(open(a.monitor, encoding="utf-8")))
        if mrows:
            xs = [(ms_iso(r["timestamp"]) - t0) / 60000 for r in mrows]
            pv = [float(r["private_mb"]) for r in mrows]
            wv = [float(r["working_set_mb"]) for r in mrows]
            cv = [float(r["cpu_pct"]) for r in mrows]
            rp, rw = linreg(xs, pv), linreg(xs, wv)
            mon = OrderedDict(samples=len(mrows), pid=mrows[0]["pid"],
                              private_mb_first=pv[0], private_mb_last=pv[-1], private_mb_max_phase=max(pv),
                              private_mb_max_run=max(float(r["private_mb"]) for r in allm),
                              private_slope_mb_per_min=round(rp[0], 3) if rp else None, private_r2=round(rp[2], 3) if rp and rp[2] is not None else None,
                              working_set_mb_max_run=max(float(r["working_set_mb"]) for r in allm),
                              working_set_slope_mb_per_min=round(rw[0], 3) if rw else None,
                              cpu_pct_1core_avg=round(sum(cv) / len(cv), 1), cpu_pct_1core_max=max(cv))
            res["monitor"] = mon
    lines = [f"Nguồn `{a.jtl}`; pha [{a.from_s:g}, {a.to_s:g}) s từ mẫu đầu; cửa sổ {a.window} s; loại {a.exclude_prefix or 'không'}; percentile nearest-rank (ms).", "",
             f"- Pha: {total_n} mẫu, **{res['rps_mean']} req/s**, p95 {res['p95_phase']} ms",
             f"- p95 trung vị nửa đầu {med1} ms → nửa sau {med2} ms (ngưỡng ≤ {a.p95_ratio}×) → {'đạt' if p95_ok else 'KHÔNG đạt'}; hồi quy {res['p95_slope_ms_per_min']} ms/phút (R² {res['p95_r2']})",
             f"- req/s nửa đầu {res['rps_mean_first_half']} → nửa sau {res['rps_mean_second_half']} (ngưỡng ≥ {a.rps_ratio}×) → {'đạt' if rps_ok else 'KHÔNG đạt'}",
             f"- error SUT < {a.err_max}% ở mọi cửa sổ → {'đạt' if err_ok else 'KHÔNG đạt'}",
             f"- **Ổn định: {'CÓ' if stable else 'KHÔNG'}**; max stable RPS = {res['max_stable_rps']}; ổn định tới t = {stable_until} s (p95 ref 3 cửa sổ đầu {ref} ms)"
             + (f"; req/s tb tới đó {res.get('rps_mean_until_unstable')}" if res.get("rps_mean_until_unstable") else "")]
    if mon:
        lines += [f"- Bộ nhớ process (PID {mon['pid']}): Private {mon['private_mb_first']} → {mon['private_mb_last']} MB (max pha {mon['private_mb_max_phase']}, max run {mon['private_mb_max_run']}); "
                  f"độ dốc **{mon['private_slope_mb_per_min']} MB/phút** (R² {mon['private_r2']}); Working Set max {mon['working_set_mb_max_run']} MB, dốc {mon['working_set_slope_mb_per_min']} MB/phút; "
                  f"CPU {mon['cpu_pct_1core_avg']}% tb / {mon['cpu_pct_1core_max']}% max (một core)"]
    cols = list(next(iter(wins.values())).keys())
    lines += ["", "| t_start_s | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    lines += [f"| {t:g} | " + " | ".join(str(w[c]) for c in cols) + " |" for t, w in wins.items()]
    text = "\n".join(lines)
    print(text)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(text + "\n")
    if a.json:
        res["windows"] = wins
        json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
