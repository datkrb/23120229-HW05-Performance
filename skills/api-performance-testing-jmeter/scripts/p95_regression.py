#!/usr/bin/env python3
"""So p95 theo label giữa hai .jtl (baseline vs candidate) và gắn cờ regression.

Dùng:
  python p95_regression.py baseline.jtl candidate.jtl [--threshold-pct 20] [--min-abs-ms 5]
         [--min-samples 20] [--exclude-prefix S0 ...] [--md out.md] [--json out.json]

Trạng thái mỗi label:
  REGRESSION   delta% > threshold-pct VÀ delta_ms > min-abs-ms (cả hai bên đủ min-samples)
  IMPROVED     delta% < -threshold-pct VÀ delta_ms < -min-abs-ms
  OK           còn lại
  INSUFFICIENT một bên ít hơn min-samples mẫu
  MISSING      label chỉ có ở một bên
Exit code: 0 không có regression; 1 có ít nhất một REGRESSION; 2 lỗi đầu vào.
p95 nearest-rank, tính như jtl_stats.py. Ngưỡng ms tuyệt đối để tránh báo động giả ở endpoint vài ms.
"""
import argparse
import json
import os
import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jtl_stats import JtlError, load, pct  # noqa: E402


def p95_by_label(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["label"], []).append(int(r["elapsed"]))
    return {k: (len(v), pct(sorted(v), 95)) for k, v in groups.items()}


def compare(base, cand, thr_pct, min_abs, min_n):
    out = OrderedDict()
    for lbl in sorted(set(base) | set(cand)):
        if lbl not in base or lbl not in cand:
            out[lbl] = OrderedDict(n_base=base.get(lbl, (0, None))[0], n_cand=cand.get(lbl, (0, None))[0],
                                   p95_base=base.get(lbl, (0, None))[1], p95_cand=cand.get(lbl, (0, None))[1],
                                   delta_ms=None, delta_pct=None, status="MISSING")
            continue
        (nb, pb), (nc, pc) = base[lbl], cand[lbl]
        d = pc - pb
        dp = round(100 * d / pb, 1) if pb else (float("inf") if d > 0 else 0.0)
        if nb < min_n or nc < min_n:
            st = "INSUFFICIENT"
        elif dp > thr_pct and d > min_abs:
            st = "REGRESSION"
        elif dp < -thr_pct and d < -min_abs:
            st = "IMPROVED"
        else:
            st = "OK"
        out[lbl] = OrderedDict(n_base=nb, n_cand=nc, p95_base=pb, p95_cand=pc, delta_ms=d, delta_pct=dp, status=st)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("baseline")
    ap.add_argument("candidate")
    ap.add_argument("--threshold-pct", type=float, default=20.0)
    ap.add_argument("--min-abs-ms", type=float, default=5.0)
    ap.add_argument("--min-samples", type=int, default=20)
    ap.add_argument("--exclude-prefix", action="append", default=[])
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        res = compare(p95_by_label(load(a.baseline, a.exclude_prefix)),
                      p95_by_label(load(a.candidate, a.exclude_prefix)),
                      a.threshold_pct, a.min_abs_ms, a.min_samples)
    except JtlError as e:
        print(e, file=sys.stderr)
        return 2
    cols = ["n_base", "n_cand", "p95_base", "p95_cand", "delta_ms", "delta_pct", "status"]
    lines = [f"Baseline `{a.baseline}` vs candidate `{a.candidate}`; ngưỡng +{a.threshold_pct}% và "
             f"+{a.min_abs_ms} ms; mẫu tối thiểu {a.min_samples}; loại tiền tố {a.exclude_prefix or 'không'}; "
             "p95 nearest-rank (ms).", "",
             "| label | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    lines += ["| " + k + " | " + " | ".join(str(v[c]) for c in cols) + " |" for k, v in res.items()]
    regs = [k for k, v in res.items() if v["status"] == "REGRESSION"]
    verdict = f"VERDICT: {'REGRESSION in ' + ', '.join(regs) if regs else 'no regression'}"
    lines += ["", verdict]
    text = "\n".join(lines)
    print(text)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"baseline": a.baseline, "candidate": a.candidate, "threshold_pct": a.threshold_pct,
                       "min_abs_ms": a.min_abs_ms, "min_samples": a.min_samples, "labels": res,
                       "regressions": regs}, f, ensure_ascii=False, indent=2)
    return 1 if regs else 0


if __name__ == "__main__":
    sys.exit(main())
