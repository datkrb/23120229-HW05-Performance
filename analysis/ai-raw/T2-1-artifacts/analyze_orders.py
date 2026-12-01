"""Bo sung: lien he do tre / CPU voi so don hang tich luy trong bang orders va so item gio hang (userCarts).

So don tich luy tai thoi diem t ~= so mau '05 POST /api/checkout' thanh cong co end <= t
(DB reset ve 0 don truoc moi run theo context.md). So item gio hang ~= so mau '04 POST /api/cart' thanh cong
(server.js push vao userCarts, checkout khong xoa).
Chay: python analyze_orders.py  -> out/orders_<run>.csv va in ra stdout.
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.normpath(os.path.join(HERE, "..", "p06-ai-input"))
OUT = os.path.join(HERE, "out")
RUNS = {"Load": ("23120229_Load_20261130", 30), "Stress": ("23120229_Stress_20261130", 10),
        "Spike": ("23120229_Spike_20261130", 10), "Soak150": ("23120229_Soak_20261201", 60),
        "Soak100": ("23120229_Soak_20261201-100vu", 60)}


def p(a, q):
    return float(np.percentile(a, q, method="inverted_cdf")) if len(a) else np.nan


for run, (d, w) in RUNS.items():
    df = pd.read_csv(os.path.join(INP, d, d + ".jtl"), usecols=["timeStamp", "elapsed", "label", "success", "bytes"],
                     low_memory=False)
    df["success"] = df["success"].astype(str).str.lower().eq("true")
    df["end"] = df.timeStamp + df.elapsed
    t0 = df[df.label.str.startswith("S0")]["end"].max()
    df["t"] = (df.timeStamp - t0) / 1000
    mon = pd.read_csv(os.path.join(INP, d, "monitor-backend.csv"))
    mon["t"] = (pd.to_datetime(mon.timestamp, format="ISO8601", utc=True).astype("int64") // 10**6 - t0) / 1000
    main = df[df.label.str.match(r"^0[1-6] ")]
    co = np.sort(((main[(main.label.str.startswith("05")) & main.success]["end"] - t0) / 1000).to_numpy())
    ca = np.sort(((main[(main.label.str.startswith("04")) & main.success]["end"] - t0) / 1000).to_numpy())
    rows = []
    for a in np.arange(0, main.t.max(), w):
        g = main[(main.t >= a) & (main.t < a + w)]
        mm = mon[(mon.t >= a) & (mon.t < a + w)]
        if len(g) < 10:
            continue
        thr = len(g) / w
        rows.append(dict(t_from=a, orders_at_start=int(np.searchsorted(co, a)), cart_items_at_end=int(np.searchsorted(ca, a + w)),
                         thr=thr, cpu=mm.cpu_pct.mean(),
                         cpu_ms_per_req=10 * mm.cpu_pct.mean() / thr,  # (cpu%/100 * 1000 ms) / req/s
                         avg06=g[g.label.str.startswith("06")].elapsed.mean(),
                         p95_06=p(g[g.label.str.startswith("06")].elapsed.to_numpy(), 95),
                         p95_04=p(g[g.label.str.startswith("04")].elapsed.to_numpy(), 95),
                         p95_03=p(g[g.label.str.startswith("03")].elapsed.to_numpy(), 95),
                         bytes06=g[g.label.str.startswith("06")].bytes.mean(),
                         priv=mm.private_mb.mean()))
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(OUT, f"orders_{run}.csv"), index=False, float_format="%.2f")
    print(f"\n=== {run}: tong don cuoi run={len(co)} ; item gio hang cuoi run={len(ca)}")
    print(r.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
