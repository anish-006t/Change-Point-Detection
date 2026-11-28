"""P6: real-data benchmark of all detectors (+ ML baselines via extra_detectors).

Protocol (surveillance with reset after every alarm)
  variant 'static'   : features standardised by the Monday benign model only
  variant 'adaptive' : features first normalised by a rolling, lagged median/MAD baseline
                       (common.adaptive_normalise), then the same detectors
  reference f0       : Monday first 55 %   (benign)
  calibration        : Monday last 45 %    -> threshold for target FA/hour ("monday")
  test               : Tue-Fri (flow60) / Thu-Fri (pcap1), whole days
  trade-off curve    : threshold sweep on the test days; 'oracle-test' = best threshold meeting the
                       target FA/hour on the test days (an upper bound on what calibration can give)
Outputs: results/real/<scale>_<variant>/
"""
import os, sys, time, pickle
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import (load_scale, load_episodes, transform, evaluate, alarms_with_reset,
                    adaptive_normalise, RES)
from detectors import default_detectors

TARGETS = [0.5, 1.0, 2.0]
TWO_SIDED = {"frac_small", "mean_pkt_per_flow", "mean_pkt_len"}   # ratios: watch both directions
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def prepare(scale, variant):
    days, cfg = load_scale(scale)
    eps = load_episodes(scale, days)
    X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
    if variant == "adaptive":
        order = [d for d in DAY_ORDER if d in X]
        X = adaptive_normalise(X, order, cfg["sec"])
    n = int(len(X["Monday"]) * 0.55)
    return days, cfg, eps, X, X["Monday"][:n], X["Monday"][n:]



def evaluate_detector(det, X, cfg, eps, Xfit, Xcal, n_h):
    test = cfg["test_days"]
    det.fit(Xfit)
    det.statistic(Xfit[:300])                                  # JIT warm-up
    t0 = time.perf_counter()
    sd = getattr(det, "set_day", lambda d: None)
    raw = {}
    for d in test:
        sd(d); raw[d] = det.statistic(X[d])                     # no-reset path (for the h grid)
    rt = (time.perf_counter() - t0) / sum(len(X[d]) for d in test) * 1e6
    allS = np.concatenate(list(raw.values()))
    allS = allS[np.isfinite(allS)]
    pos = allS[allS > 0]
    lo_h = (np.quantile(pos, 0.5) / 300) if len(pos) else 1e-3
    hs = np.unique(np.geomspace(lo_h, max(np.quantile(allS, 0.9999), lo_h * 1.01), n_h))
    test_hours = sum(len(X[d]) for d in test) * cfg["sec"] / 3600
    max_alarms = int(12 * test_hours)
    curve, alarms_at = [], {}
    for h in hs:
        A = {}
        for d in test:
            sd(d)
            a = alarms_with_reset(det, X[d], h, max_alarms=max_alarms)
            if a is None:
                A = None; break
            A[d] = a
        if A is None:
            continue
        s, _ = evaluate(raw, h, eps, cfg, alarms=A)
        curve.append(s); alarms_at[h] = A
    curve = pd.DataFrame(curve)
    # Monday calibration (reset protocol on the held-out benign part)
    cal_hours = len(Xcal) * cfg["sec"] / 3600
    sd("Monday")
    S_cal_raw = det.statistic(np.vstack([Xfit, Xcal]))[len(Xfit):]
    pc = S_cal_raw[S_cal_raw > 0]
    lo_c = np.quantile(pc, 0.3) if len(pc) else 1e-3
    hc = np.unique(np.geomspace(lo_c, max(S_cal_raw.max(), lo_c * 1.01) * 1.5, 80))
    mon_h = {}
    for tgt in TARGETS:
        lo, hi = 0, len(hc) - 1
        while lo < hi:  # smallest h with FA/h <= tgt (monotone in h)
            mid = (lo + hi) // 2
            a = alarms_with_reset(det, Xcal, hc[mid], max_alarms=int(tgt * cal_hours) + 1)
            if a is not None and len(a) / cal_hours <= tgt:
                hi = mid
            else:
                lo = mid + 1
        mon_h[tgt] = hc[lo] if lo < len(hc) else hc[-1]
    return dict(raw=raw, curve=curve, alarms_at=alarms_at, mon_h=mon_h, runtime=rt)


def run(scale, variant="static", extra_detectors=None, n_h=None, dets=None, tag=""):
    days, cfg, eps, X, Xfit, Xcal = prepare(scale, variant)
    out = os.path.join(RES, "real", f"{scale}_{variant}{tag}"); os.makedirs(out, exist_ok=True)
    n_h = n_h or (40 if cfg["sec"] >= 10 else 24)
    if callable(dets):
        dets = dets(days, cfg, eps, X)
    dets = dets or (default_detectors({60: "minute", 10: "tensec"}.get(cfg["sec"], "second")) + list(extra_detectors or []))
    mask = np.array([f in TWO_SIDED for f in cfg["feats"]])
    for det in dets:
        det.two_sided = mask
    curves, ops, per_ep, runtime, store = [], [], [], [], {}
    for det in dets:
        t0 = time.time()
        r = evaluate_detector(det, X, cfg, eps, Xfit, Xcal, n_h)
        c = r["curve"].assign(method=det.name); curves.append(c)
        runtime.append(dict(method=det.name, us_per_sample=r["runtime"]))
        store[det.name] = dict(raw=r["raw"], curve=r["curve"], mon_h=r["mon_h"])
        for tgt in TARGETS:
            ok = c[c.fa_per_hour <= tgt]
            choices = [("oracle-test", ok.h.min() if len(ok) else None), ("monday", r["mon_h"][tgt])]
            for calib, h in choices:
                if h is None:
                    continue
                A = r["alarms_at"].get(h)
                if A is None:
                    A = {}
                    for d in cfg["test_days"]:
                        getattr(det, "set_day", lambda d: None)(d)
                        A[d] = alarms_with_reset(det, X[d], h)
                s, per = evaluate(r["raw"], h, eps, cfg, alarms=A)
                s.update(method=det.name, target_fa=tgt, calib=calib); ops.append(s)
                per_ep.append(per.assign(method=det.name, target_fa=tgt, calib=calib))
                if calib == "monday" and tgt == 1.0:
                    store[det.name]["alarms_monday_1"] = A
                if calib == "oracle-test" and tgt == 1.0:
                    store[det.name]["alarms_oracle_1"] = A
        print(f"{det.name:24s} {r['runtime']:8.1f} us/sample  ({time.time()-t0:.0f}s)", flush=True)

    pd.concat(curves).to_csv(os.path.join(out, "tradeoff_curves.csv"), index=False)
    ops = pd.DataFrame(ops); ops.to_csv(os.path.join(out, "operating_points.csv"), index=False)
    pd.concat(per_ep).to_csv(os.path.join(out, "per_episode.csv"), index=False)
    pd.DataFrame(runtime).to_csv(os.path.join(out, "runtime.csv"), index=False)
    with open(os.path.join(out, "store.pkl"), "wb") as f:
        pickle.dump(store, f)
    show = ops[ops.target_fa == 1.0][["method", "calib", "fa_per_hour", "n_detected", "n_episodes",
                                      "mean_delay_s", "median_delay_s"]]
    print(show.round(2).to_string())
    return ops


if __name__ == "__main__":
    scale = sys.argv[1] if len(sys.argv) > 1 else "flow60"
    variants = sys.argv[2:] or ["static", "adaptive"]
    for v in variants:
        print("=====", scale, v, flush=True)
        run(scale, v)
