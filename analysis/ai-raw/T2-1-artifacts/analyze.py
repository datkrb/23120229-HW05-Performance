"""Phan tich 5 run JMeter (HW05 P06).

Chay:  python analyze.py
Doc:   ../p06-ai-input/<run>/<run>.jtl va monitor-backend.csv (chi doc)
Ghi:   ./out/*.csv  va in tom tat ra stdout (./out/summary.txt)

Quy uoc tinh (xem bao cao):
- Mau "nghiep vu" = label khop ^0[1-6]  (giong bo loc dashboard). S0 (setUp) va N1-N4 tach rieng.
- t0 cua run = thoi diem ket thuc mau S0 cuoi cung (setUp xong -> thread group chinh bat dau).
  Thoi diem cua mot mau = timeStamp (luc gui request) - t0, tinh bang giay.
- Percentile = nearest-rank (numpy method="inverted_cdf"): gia tri nho nhat x sao cho
  >= p% so mau <= x. Khong noi suy.
- Throughput (cua mot tap mau) = so mau / (max(timeStamp+elapsed) - min(timeStamp)) giay
  (dinh nghia giong JMeter). Throughput theo cua so = so mau co timeStamp trong cua so / do dai cua so.
- Loi = success == false (bao gom HTTP != 200, assertion fail, timeout/ket noi).
"""
import os, re, sys, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.normpath(os.path.join(HERE, "..", "p06-ai-input"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

PCTS = [50, 90, 95, 99]
MAIN_RE = re.compile(r"^0[1-6] ")

# Pha cua tung run (giay tinh tu t0), lay tu tham so mac dinh / -J trong .jmx + context.md
RUNS = {
    "Load": dict(dir="23120229_Load_20261130", win=10, phases=[
        ("ramp 0->100VU", 0, 120), ("hold 100VU", 120, 420)], steady="hold 100VU"),
    "Stress": dict(dir="23120229_Stress_20261130", win=10, phases=[
        ("S1 50VU", 0, 60), ("S2 100VU", 60, 120), ("S3 150VU", 120, 180),
        ("S4 200VU", 180, 240), ("S5 300VU", 240, 300), ("S6 400VU", 300, 360),
        ("Recovery 50VU", 360, 420)], steady=None),
    "Spike": dict(dir="23120229_Spike_20261130", win=5, phases=[
        ("ramp 0->100VU", 0, 30), ("base 100VU", 30, 120), ("spike 100+400VU", 120, 180),
        ("recovery 100VU", 180, 300)], steady=None),
    "Soak150": dict(dir="23120229_Soak_20261201", win=60, phases=[
        ("ramp 0->150VU", 0, 60), ("soak 150VU", 60, 900)], steady="soak 150VU"),
    "Soak100": dict(dir="23120229_Soak_20261201-100vu", win=60, phases=[
        ("ramp 0->100VU", 0, 60), ("soak 100VU", 60, 900)], steady="soak 100VU"),
}

lines = []
def say(*a):
    s = " ".join(str(x) for x in a)
    print(s); lines.append(s)


def pct(arr, p):
    if len(arr) == 0:
        return np.nan
    return float(np.percentile(arr, p, method="inverted_cdf"))


def stats(df):
    n = len(df)
    if n == 0:
        return dict(n=0)
    e = df["elapsed"].to_numpy()
    dur = (df["end"].max() - df["timeStamp"].min()) / 1000.0
    d = dict(n=n, thr=n / dur if dur > 0 else np.nan, err=int((~df["success"]).sum()),
             err_pct=100.0 * (~df["success"]).mean(), avg=e.mean(), min=e.min(), max=e.max())
    for p in PCTS:
        d[f"p{p}"] = pct(e, p)
    return d


def window_thr(df, t_from, t_to):
    m = (df["t"] >= t_from) & (df["t"] < t_to)
    return m.sum() / (t_to - t_from)


def load_jtl(path):
    df = pd.read_csv(path, usecols=["timeStamp", "elapsed", "label", "responseCode", "success",
                                    "failureMessage", "grpThreads", "allThreads", "Latency", "Connect"],
                     dtype={"responseCode": str, "failureMessage": str}, low_memory=False)
    df["success"] = df["success"].astype(str).str.lower().eq("true")
    df["end"] = df["timeStamp"] + df["elapsed"]
    return df


def load_mon(path):
    m = pd.read_csv(path)
    m["ts"] = pd.to_datetime(m["timestamp"], format="ISO8601", utc=True).astype("int64") // 10**6
    return m


def fmt(d, keys=("n", "thr", "err_pct", "avg", "p50", "p90", "p95", "p99", "max")):
    out = []
    for k in keys:
        v = d.get(k, np.nan)
        out.append(f"{v:.0f}" if k in ("n",) else (f"{v:.2f}" if k in ("thr", "err_pct") else f"{v:.0f}"))
    return out


all_rows = []
for run, cfg in RUNS.items():
    rdir = os.path.join(INP, cfg["dir"])
    df = load_jtl(os.path.join(rdir, cfg["dir"] + ".jtl"))
    mon = load_mon(os.path.join(rdir, "monitor-backend.csv"))
    s0 = df[df["label"].str.startswith("S0")]
    t0 = s0["end"].max() if len(s0) else df["timeStamp"].min()
    df["t"] = (df["timeStamp"] - t0) / 1000.0
    mon["t"] = (mon["ts"] - t0) / 1000.0
    main = df[df["label"].str.match(MAIN_RE)].copy()
    neg = df[df["label"].str.match(r"^N[1-4] ")].copy()
    say("\n" + "=" * 100)
    say(f"RUN {run}  ({cfg['dir']})")
    say(f"  tong dong jtl={len(df)}  S0={len(s0)} (loi {int((~s0['success']).sum())})  main={len(main)}  N={len(neg)}")
    say(f"  t0={pd.to_datetime(t0, unit='ms', utc=True).tz_convert('Asia/Bangkok')}  "
        f"main t: {main['t'].min():.1f}s -> {main['t'].max():.1f}s ; end cuoi {((main['end'].max()-t0)/1000):.1f}s")
    say(f"  allThreads max={df['allThreads'].max()}  ; monitor: {len(mon)} mau, t {mon['t'].min():.1f}->{mon['t'].max():.1f}s")

    # ---- tong & theo endpoint (toan run)
    say("\n  [Toan run] label | n | thr(req/s) | err% | avg | p50 | p90 | p95 | p99 | max")
    groups = [("TOTAL 01-06", main)] + [(l, g) for l, g in main.groupby("label")]
    if len(neg):
        groups += [(l, g) for l, g in neg.groupby("label")]
    for l, g in groups:
        d = stats(g); d.update(run=run, scope="whole", label=l); all_rows.append(d)
        say("   ", l, "|", " | ".join(fmt(d)))

    # ---- theo pha
    say("\n  [Theo pha] phase | label | n | thr(window) | err% | avg | p50 | p90 | p95 | p99 | max | CPU avg/max % (1 core) | WS MB min/max | private MB start/end")
    for ph, a, b in cfg["phases"]:
        sel = main[(main["t"] >= a) & (main["t"] < b)]
        mm = mon[(mon["t"] >= a) & (mon["t"] < b)]
        for l, g in [("TOTAL 01-06", sel)] + list(sel.groupby("label")):
            d = stats(g)
            if d["n"] == 0:
                continue
            d["thr"] = len(g) / (b - a)  # throughput theo cua so pha
            d.update(run=run, scope=ph, label=l)
            if l.startswith("TOTAL"):
                d.update(cpu_avg=mm["cpu_pct"].mean(), cpu_max=mm["cpu_pct"].max(),
                         ws_min=mm["working_set_mb"].min(), ws_max=mm["working_set_mb"].max(),
                         priv_start=mm["private_mb"].iloc[0] if len(mm) else np.nan,
                         priv_end=mm["private_mb"].iloc[-1] if len(mm) else np.nan,
                         vu_max=g["allThreads"].max())
                extra = f" | CPU {d['cpu_avg']:.0f}/{d['cpu_max']:.0f} | WS {d['ws_min']:.0f}/{d['ws_max']:.0f} | priv {d['priv_start']:.0f}->{d['priv_end']:.0f} | allThreads max {d['vu_max']}"
            else:
                extra = ""
            all_rows.append(d)
            say("   ", ph, "|", l, "|", " | ".join(fmt(d)), extra)
        # stress: phan on dinh cua moi buoc (bo 10s ramp dau buoc)
        if run == "Stress":
            sel2 = main[(main["t"] >= a + 10) & (main["t"] < b)]
            d = stats(sel2); d["thr"] = len(sel2) / (b - a - 10)
            mm2 = mon[(mon["t"] >= a + 10) & (mon["t"] < b)]
            d.update(run=run, scope=ph + " (bo 10s dau)", label="TOTAL 01-06", cpu_avg=mm2["cpu_pct"].mean(), cpu_max=mm2["cpu_pct"].max())
            all_rows.append(d)
            say("   ", ph + " (bo 10s dau)", "| TOTAL |", " | ".join(fmt(d)), f"| CPU {d['cpu_avg']:.0f}/{d['cpu_max']:.0f}")

    # ---- loi
    err = df[~df["success"]]
    if len(err):
        say("\n  [Loi] label | responseCode | failureMessage (cat 80) | so luong | t dau..t cuoi")
        e2 = err.assign(fm=err["failureMessage"].fillna("").str.slice(0, 80))
        for (l, c, f), g in e2.groupby(["label", "responseCode", "fm"]):
            say(f"    {l} | {c} | {f} | {len(g)} | {g['t'].min():.0f}s..{g['t'].max():.0f}s")
    else:
        say("\n  [Loi] khong co mau loi")

    # ---- xu huong theo cua so
    w = cfg["win"]
    tmax = main["t"].max()
    edges = np.arange(0, tmax + w, w)
    trows = []
    for a in edges:
        b = a + w
        g = main[(main["t"] >= a) & (main["t"] < b)]
        mm = mon[(mon["t"] >= a) & (mon["t"] < b)]
        if len(g) == 0:
            continue
        e = g["elapsed"].to_numpy()
        r = dict(run=run, t_from=a, t_to=b, n=len(g), thr=len(g) / w, err_pct=100 * (~g["success"]).mean(),
                 avg=e.mean(), p50=pct(e, 50), p90=pct(e, 90), p95=pct(e, 95), p99=pct(e, 99), max=e.max(),
                 vu=int(g["allThreads"].max()),
                 cpu_avg=mm["cpu_pct"].mean() if len(mm) else np.nan,
                 cpu_max=mm["cpu_pct"].max() if len(mm) else np.nan,
                 ws=mm["working_set_mb"].mean() if len(mm) else np.nan,
                 priv=mm["private_mb"].mean() if len(mm) else np.nan,
                 handles=mm["handles"].mean() if len(mm) else np.nan)
        for l, gg in g.groupby("label"):
            r["p95_" + l[:2]] = pct(gg["elapsed"].to_numpy(), 95)
        trows.append(r)
    tdf = pd.DataFrame(trows)
    tdf.to_csv(os.path.join(OUT, f"trend_{run}.csv"), index=False, float_format="%.2f")
    say(f"\n  [Xu huong cua so {w}s] t | VU | thr | err% | p50 | p95 | p99 | max | p95_01 | p95_05 | p95_06 | CPU avg/max | WS | priv | handles")
    for _, r in tdf.iterrows():
        say(f"    {r.t_from:5.0f}-{r.t_to:5.0f} | {r.vu:3d} | {r.thr:6.1f} | {r.err_pct:5.2f} | {r.p50:5.0f} | {r.p95:5.0f} | {r.p99:5.0f} | {r['max']:5.0f} | "
            f"{r.get('p95_01', np.nan):5.0f} | {r.get('p95_05', np.nan):5.0f} | {r.get('p95_06', np.nan):5.0f} | "
            f"{r.cpu_avg:5.0f}/{r.cpu_max:4.0f} | {r.ws:6.1f} | {r.priv:6.1f} | {r.handles:5.0f}")

    # ---- soak: on dinh? hoi quy tuyen tinh tren cac cua so 60s trong pha on dinh
    if cfg["steady"]:
        ph = [p for p in cfg["phases"] if p[0] == cfg["steady"]][0]
        st = tdf[(tdf.t_from >= ph[1]) & (tdf.t_to <= ph[2])]
        say(f"\n  [On dinh trong pha '{ph[0]}'] {len(st)} cua so {w}s")
        for col in ["thr", "p50", "p95", "p99", "p95_06", "cpu_avg", "ws", "priv", "handles"]:
            if col not in st or st[col].isna().all():
                continue
            x = (st.t_from.to_numpy() / 60.0); y = st[col].to_numpy()
            k, c = np.polyfit(x, y, 1)
            say(f"    {col:8s}: dau={y[0]:8.1f}  cuoi={y[-1]:8.1f}  min={y.min():8.1f}  max={y.max():8.1f}  "
                f"mean={y.mean():8.1f}  CV={100*y.std()/y.mean():5.1f}%  slope={k:+.3f}/phut")
        # so sanh 1/3 dau vs 1/3 cuoi cua pha on dinh (tren mau tho)
        a, b = ph[1], ph[2]; L = (b - a) / 3
        for nm, lo, hi in [("1/3 dau", a, a + L), ("1/3 giua", a + L, a + 2 * L), ("1/3 cuoi", a + 2 * L, b)]:
            g = main[(main.t >= lo) & (main.t < hi)]
            d = stats(g); d["thr"] = len(g) / (hi - lo)
            d.update(run=run, scope=f"{ph[0]} {nm} [{lo:.0f},{hi:.0f})", label="TOTAL 01-06"); all_rows.append(d)
            say(f"    {nm} [{lo:.0f},{hi:.0f})s: ", " | ".join(fmt(d)))
            for l, gg in g.groupby("label"):
                dd = stats(gg); dd["thr"] = len(gg) / (hi - lo)
                dd.update(run=run, scope=f"{ph[0]} {nm} [{lo:.0f},{hi:.0f})", label=l); all_rows.append(dd)

    # ---- monitor toan run
    say(f"\n  [Monitor toan run] CPU% (1 core) avg={mon.cpu_pct.mean():.1f} max={mon.cpu_pct.max():.1f} ; "
        f">=90%: {(mon.cpu_pct>=90).sum()} mau ; WS start={mon.working_set_mb.iloc[0]:.1f} max={mon.working_set_mb.max():.1f} end={mon.working_set_mb.iloc[-1]:.1f} ; "
        f"private start={mon.private_mb.iloc[0]:.1f} max={mon.private_mb.max():.1f} end={mon.private_mb.iloc[-1]:.1f} ; "
        f"handles {mon.handles.min()}..{mon.handles.max()} ; threads {mon.threads.min()}..{mon.threads.max()}")
    # sanh: connect time & latency
    say(f"  [Client] Connect>0: {(main.Connect>0).sum()} mau ; Connect p99={pct(main.Connect.to_numpy(),99):.0f} max={main.Connect.max()} ; "
        f"elapsed-Latency max={(main.elapsed-main.Latency).max()}")

pd.DataFrame(all_rows).to_csv(os.path.join(OUT, "stats_all.csv"), index=False, float_format="%.2f")
with open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
