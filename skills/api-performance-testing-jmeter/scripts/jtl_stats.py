#!/usr/bin/env python3
"""Thống kê chuẩn từ JMeter .jtl (CSV có header) — dùng làm "giá trị đúng".

Dùng:
  python jtl_stats.py run.jtl [--exclude-prefix S0 ...] [--window 10] [--md out.md] [--json out.json]

Theo label + TOTAL: n, err_pct, avg, min, p50, p90, p95, p99, max, rps (ms).
--window N: thêm bảng theo cửa sổ N giây (toàn bộ label sau khi loại): n, err_pct, p50, p95, rps, max_threads.

Phương pháp percentile: nearest-rank — sắp xếp elapsed tăng dần, pX = phần tử thứ ceil(X/100*n) (1-based).
RPS = n / (max(timeStamp+elapsed) - min(timeStamp)) giây. Lỗi = success != "true".
Dashboard JMeter dùng percentile nội suy và tính cả setUp vào Total, nên có thể lệch ở mẫu nhỏ.
--from-s/--to-s: giới hạn pha (giây từ mẫu đầu tiên sau khi loại tiền tố). --split-errors: tách lỗi SUT và lỗi
'Non HTTP response code' (phía JMeter/OS, vd BindException).
Exit code: 0 thành công; 2 lỗi đầu vào. Thư viện chuẩn, Python 3.9+.
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import OrderedDict

REQUIRED = ("timeStamp", "elapsed", "label", "success")


class JtlError(Exception):
    """Lỗi đầu vào (.jtl thiếu/sai định dạng/rỗng) — script thoát mã 2."""


def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    return sorted_vals[max(1, math.ceil(p / 100 * len(sorted_vals))) - 1]


def load(path, exclude_prefixes=()):
    if not os.path.isfile(path):
        raise JtlError(f"error: không tìm thấy {path}")
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise JtlError(f"error: {path} không phải .jtl CSV có header (thiếu cột {missing})")
        rows = [r for r in reader if not any(r["label"].startswith(x) for x in exclude_prefixes)]
    if not rows:
        raise JtlError(f"error: {path} không còn mẫu nào sau khi loại {list(exclude_prefixes)}")
    return rows


def is_nonhttp(r):
    """Lỗi phía load generator (JMeter/OS): mã 'Non HTTP response code: …' (vd BindException, timeout kết nối)."""
    return r.get("responseCode", "").startswith("Non HTTP")


def summarize(rows, split_errors=False):
    el = sorted(int(r["elapsed"]) for r in rows)
    start = min(int(r["timeStamp"]) for r in rows)
    end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    span = (end - start) / 1000
    err = sum(1 for r in rows if r["success"].strip().lower() != "true")
    out = OrderedDict(n=len(el), err_pct=round(100 * err / len(el), 2))
    if split_errors:
        nh = sum(1 for r in rows if r["success"].strip().lower() != "true" and is_nonhttp(r))
        out["err_sut_pct"] = round(100 * (err - nh) / len(el), 2)
        out["err_nonhttp_pct"] = round(100 * nh / len(el), 2)
    out.update(avg=round(sum(el) / len(el), 1), min=el[0], p50=pct(el, 50), p90=pct(el, 90), p95=pct(el, 95),
               p99=pct(el, 99), max=el[-1], rps=round(len(el) / span, 2) if span > 0 else None)
    return out


def by_label(rows, split_errors=False):
    groups = OrderedDict()
    for r in rows:
        groups.setdefault(r["label"], []).append(r)
    out = OrderedDict((lbl, summarize(rs, split_errors)) for lbl, rs in sorted(groups.items()))
    out["TOTAL"] = summarize(rows, split_errors)
    return out


def by_window(rows, size):
    t0 = min(int(r["timeStamp"]) for r in rows)
    buckets = OrderedDict()
    for r in sorted(rows, key=lambda r: int(r["timeStamp"])):
        buckets.setdefault((int(r["timeStamp"]) - t0) // (size * 1000), []).append(r)
    out = []
    for k, rs in buckets.items():
        el = sorted(int(r["elapsed"]) for r in rs)
        err = sum(1 for r in rs if r["success"].strip().lower() != "true")
        threads = [int(r["allThreads"]) for r in rs if r.get("allThreads", "").isdigit()]
        out.append(OrderedDict(t_start_s=k * size, n=len(el), err_pct=round(100 * err / len(el), 2),
                               p50=pct(el, 50), p95=pct(el, 95), rps=round(len(el) / size, 2),
                               max_threads=max(threads) if threads else None))
    return out


def md_table(dict_rows, first_col):
    cols = list(next(iter(dict_rows.values())).keys())
    lines = [f"| {first_col} | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    lines += ["| " + str(k) + " | " + " | ".join(str(v[c]) for c in cols) + " |" for k, v in dict_rows.items()]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl")
    ap.add_argument("--exclude-prefix", action="append", default=[], help="loại label bắt đầu bằng tiền tố (lặp được)")
    ap.add_argument("--window", type=int, default=0, help="kích thước cửa sổ thời gian (giây)")
    ap.add_argument("--from-s", type=float, help="chỉ lấy mẫu có timeStamp ≥ t0 + from_s (t0 = mẫu đầu tiên sau khi loại tiền tố)")
    ap.add_argument("--to-s", type=float, help="chỉ lấy mẫu có timeStamp < t0 + to_s")
    ap.add_argument("--split-errors", action="store_true", help="thêm cột err_sut_pct / err_nonhttp_pct (lỗi 'Non HTTP response code' của load generator)")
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
    phase = ""
    if a.from_s is not None or a.to_s is not None:
        t0 = min(int(r["timeStamp"]) for r in rows)
        lo = t0 + (a.from_s or 0) * 1000
        hi = t0 + a.to_s * 1000 if a.to_s is not None else float("inf")
        rows = [r for r in rows if lo <= int(r["timeStamp"]) < hi]
        phase = f" pha [{a.from_s or 0:g}, {a.to_s if a.to_s is not None else '∞'}) s từ mẫu đầu;"
        if not rows:
            print("error: không có mẫu trong pha đã chọn", file=sys.stderr)
            return 2
    labels = by_label(rows, a.split_errors)
    windows = by_window(rows, a.window) if a.window > 0 else []
    header = (f"Nguồn: `{a.jtl}`; loại tiền tố: {a.exclude_prefix or 'không'};{phase} "
              "ms; percentile nearest-rank (ceil(p*n)); RPS = n / khoảng thời gian thực của mẫu.")
    text = header + "\n\n" + md_table(labels, "label")
    if windows:
        text += f"\n\n### Theo cửa sổ {a.window} s\n\n" + md_table(
            OrderedDict((w["t_start_s"], {k: v for k, v in w.items() if k != "t_start_s"}) for w in windows), "t_start_s")
    print(text)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"source": a.jtl, "exclude_prefix": a.exclude_prefix, "percentile": "nearest-rank",
                       "unit": "ms", "labels": labels, "windows": windows}, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
