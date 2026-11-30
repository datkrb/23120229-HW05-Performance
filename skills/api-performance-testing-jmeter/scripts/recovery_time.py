#!/usr/bin/env python3
"""Đo thời gian phục hồi sau đột biến (Spike) từ JMeter .jtl.

Dùng:
  python recovery_time.py run.jtl --baseline 60 120 --spike-end 180 [--spike-start 120]
         [--window 10] [--consecutive 3] [--p95-factor 2] [--p95-margin-ms 10] [--err-margin-pp 1]
         [--exclude-prefix S0 ...] [--md out.md] [--json out.json]

Thời gian (giây) tính từ mẫu đầu tiên còn lại sau khi loại tiền tố (thường là mẫu workflow đầu tiên) — trục này lệch
khỏi đồng hồ cấu hình của Thread Group (delay tính từ lúc test bắt đầu, mẫu đầu đến sau một think-time). Nên dùng
--peak-thread-prefix "<tên TG đỉnh>" để lấy đầu/cuối đỉnh từ chính dữ liệu thay vì giá trị cấu hình.
Định nghĩa:
  p95_base, err_base  = trên mọi mẫu trong [baseline_start, baseline_end)
  p95_ok  = max(p95_factor × p95_base, p95_base + p95_margin_ms);  err_ok = err_base + err_margin_pp
  recovery_time = t_rec − spike_end, t_rec = đầu cửa sổ đầu tiên (≥ spike_end) mà `consecutive` cửa sổ liên tiếp
                  đều có p95 ≤ p95_ok và err% ≤ err_ok (cửa sổ rỗng = không đạt). Không có → null ("not recovered").
  degradation_onset (nếu có --spike-start) = đầu cửa sổ đầu tiên ≥ spike_start vượt ngưỡng.
Percentile nearest-rank như jtl_stats.py. Exit 0 khi tính được (kể cả not recovered); 2 lỗi đầu vào.
"""
import argparse
import json
import os
import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jtl_stats import JtlError, load, pct  # noqa: E402


def window_stats(rows, t0, size):
    buckets = OrderedDict()
    for r in rows:
        buckets.setdefault((int(r["timeStamp"]) - t0) // (size * 1000), []).append(r)
    out = OrderedDict()
    for k in range(0, max(buckets) + 1 if buckets else 0):
        rs = buckets.get(k, [])
        el = sorted(int(r["elapsed"]) for r in rs)
        err = sum(1 for r in rs if r["success"].strip().lower() != "true")
        out[k * size] = OrderedDict(n=len(rs), p95=pct(el, 95), err_pct=round(100 * err / len(rs), 2) if rs else None,
                                    rps=round(len(rs) / size, 2))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl")
    ap.add_argument("--baseline", nargs=2, type=float, required=True, metavar=("START", "END"))
    ap.add_argument("--spike-end", type=float, help="giây; bắt buộc nếu không dùng --peak-thread-prefix")
    ap.add_argument("--spike-start", type=float)
    ap.add_argument("--peak-thread-prefix", help="lấy đầu/cuối đỉnh từ dữ liệu: mẫu đầu tiên / kết thúc mẫu cuối của thread có tên bắt đầu bằng chuỗi này")
    ap.add_argument("--window", type=int, default=10)
    ap.add_argument("--consecutive", type=int, default=3)
    ap.add_argument("--p95-factor", type=float, default=2.0)
    ap.add_argument("--p95-margin-ms", type=float, default=10.0)
    ap.add_argument("--err-margin-pp", type=float, default=1.0)
    ap.add_argument("--exclude-prefix", action="append", default=[])
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        rows = load(a.jtl, a.exclude_prefix)
    except JtlError as e:
        print(e, file=sys.stderr)
        return 2
    t0 = min(int(r["timeStamp"]) for r in rows)
    peak_src = "tham số"
    if a.peak_thread_prefix:
        pk = [r for r in rows if r.get("threadName", "").startswith(a.peak_thread_prefix)]
        if not pk:
            print(f"error: không có mẫu của thread '{a.peak_thread_prefix}'", file=sys.stderr)
            return 2
        a.spike_start = round((min(int(r["timeStamp"]) for r in pk) - t0) / 1000, 1)
        a.spike_end = round((max(int(r["timeStamp"]) + int(r["elapsed"]) for r in pk) - t0) / 1000, 1)
        peak_src = f"dữ liệu thread '{a.peak_thread_prefix}'"
    if a.spike_end is None:
        print("error: cần --spike-end hoặc --peak-thread-prefix", file=sys.stderr)
        return 2
    b0, b1 = a.baseline
    base = [r for r in rows if b0 * 1000 <= int(r["timeStamp"]) - t0 < b1 * 1000]
    if not base:
        print("error: không có mẫu trong cửa sổ baseline", file=sys.stderr)
        return 2
    p95_base = pct(sorted(int(r["elapsed"]) for r in base), 95)
    err_base = round(100 * sum(1 for r in base if r["success"].strip().lower() != "true") / len(base), 2)
    p95_ok = max(a.p95_factor * p95_base, p95_base + a.p95_margin_ms)
    err_ok = err_base + a.err_margin_pp
    wins = window_stats(rows, t0, a.window)

    def ok(w):
        return w["n"] > 0 and w["p95"] <= p95_ok and w["err_pct"] <= err_ok

    starts = [t for t in wins if t >= a.spike_end]
    t_rec = None
    for i, t in enumerate(starts):
        seq = starts[i:i + a.consecutive]
        if len(seq) == a.consecutive and all(ok(wins[s]) for s in seq):
            t_rec = t
            break
    onset = None
    if a.spike_start is not None:
        onset = next((t for t in wins if a.spike_start <= t < a.spike_end and not ok(wins[t])), None)
    spike_p95 = None
    if a.spike_start is not None:
        sp = [int(r["elapsed"]) for r in rows if a.spike_start * 1000 <= int(r["timeStamp"]) - t0 < a.spike_end * 1000]
        spike_p95 = pct(sorted(sp), 95)
    res = OrderedDict(source=a.jtl, exclude_prefix=a.exclude_prefix, window_s=a.window, baseline_s=[b0, b1],
                      baseline_n=len(base), p95_base_ms=p95_base, err_base_pct=err_base,
                      p95_ok_ms=p95_ok, err_ok_pct=err_ok, spike_start_s=a.spike_start, spike_end_s=a.spike_end, spike_source=peak_src,
                      spike_p95_ms=spike_p95, degradation_onset_s=onset, consecutive=a.consecutive,
                      recovered_at_s=t_rec, recovery_time_s=round(t_rec - a.spike_end, 1) if t_rec is not None else None)
    lines = [f"Nguồn `{a.jtl}`; loại {a.exclude_prefix or 'không'}; cửa sổ {a.window} s; percentile nearest-rank; t tính từ mẫu đầu tiên còn lại.", "",
             f"- Baseline [{b0:g}, {b1:g}) s: n={len(base)}, p95={p95_base} ms, error={err_base}%",
             f"- Ngưỡng phục hồi: p95 ≤ {p95_ok:g} ms (max({a.p95_factor:g}×p95_base, p95_base+{a.p95_margin_ms:g})), error ≤ {err_ok:g}%; cần {a.consecutive} cửa sổ liên tiếp",
             f"- Đỉnh (theo {peak_src}): [{a.spike_start}, {a.spike_end:g}) s; p95 trong đỉnh = {spike_p95} ms; bắt đầu suy giảm = {onset}",
             f"- **Recovery time = {res['recovery_time_s']} s** (phục hồi tại t = {t_rec}; độ phân giải = cửa sổ {a.window} s)" if t_rec is not None
             else "- **Recovery time = không phục hồi trong thời gian quan sát**", "",
             "| t_start_s | n | p95 | err% | req/s | đạt ngưỡng |", "|---|---|---|---|---|---|"]
    lines += [f"| {t} | {w['n']} | {w['p95']} | {w['err_pct']} | {w['rps']} | {'✓' if ok(w) else '✗'} |" for t, w in wins.items()]
    text = "\n".join(lines)
    print(text)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(text + "\n")
    if a.json:
        res["windows"] = wins
        json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
