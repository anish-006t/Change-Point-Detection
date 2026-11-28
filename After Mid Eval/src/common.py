"""Shared loading, feature transform and evaluation protocol.

Alarm protocol (surveillance mode): the statistic path S_t is computed once per day; an alarm is
an UP-CROSSING of the threshold h (S_{t-1} < h <= S_t); alarms closer than `cooldown` bins to the
previous alarm are merged.  For CUSUM-type statistics this is equivalent to 'alarm, then keep
monitoring' and lets us sweep h for free.

Scoring:
  * main episodes  = labelled attack episodes with >= 10 attack flows
  * an episode is DETECTED if an alarm falls in [start - pre_tol, end + grace]; delay = max(0, T - start)
  * alarms outside every (episode window) and outside minor (<10-flow) episodes are FALSE ALARMS
  * FA/hour = false alarms / benign hours
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RES = os.path.join(ROOT, "results")

FLOW_FEATS = ["n_flows", "n_packets", "n_bytes", "n_syn", "n_fin", "n_rst", "uniq_src", "uniq_dst",
              "uniq_dport", "n_small", "syn_minus_fin", "frac_small", "mean_pkt_per_flow"]
PCAP_FEATS = ["n_packets", "n_bytes", "n_tcp", "n_udp", "n_syn", "n_synack", "n_fin", "n_rst",
              "uniq_src", "uniq_dst", "uniq_dport", "syn_minus_fin", "mean_pkt_len"]
COUNT_LIKE = {"n_flows", "n_packets", "n_bytes", "n_syn", "n_fin", "n_rst", "uniq_src", "uniq_dst",
              "uniq_dport", "n_small", "n_tcp", "n_udp", "n_synack", "mean_pkt_per_flow", "mean_pkt_len"}

SCALES = {
    # name: (bin seconds, data file, feature list, test days, grace bins, pre_tol bins, cooldown bins)
    "flow60": dict(sec=60, file="bins_flow_60s.parquet", feats=FLOW_FEATS,
                   test_days=["Tuesday", "Wednesday", "Thursday", "Friday"], grace=5, pre_tol=1, cooldown=5),
    # causal 60-s bins built from packets (the flow60 CSV features use whole-flow totals = look-ahead)
    "pcap60": dict(sec=60, file="bins_pcap_60s.parquet", feats=PCAP_FEATS,
                   test_days=["Tuesday", "Wednesday", "Thursday", "Friday"], grace=5, pre_tol=1, cooldown=5),
    "pcap10": dict(sec=10, file="bins_pcap_10s.parquet", feats=PCAP_FEATS,
                   test_days=["Tuesday", "Wednesday", "Thursday", "Friday"], grace=30, pre_tol=6, cooldown=6),
    "pcap1": dict(sec=1, file="bins_pcap_1s.parquet", feats=PCAP_FEATS,
                  test_days=["Tuesday", "Wednesday", "Thursday", "Friday"], grace=300, pre_tol=60, cooldown=60),
}


def transform(df, feats):
    out = []
    for f in feats:
        v = df[f].values.astype(float)
        if f == "syn_minus_fin":
            v = np.sign(v) * np.log1p(np.abs(v))
        elif f in COUNT_LIKE:
            v = np.log1p(np.maximum(v, 0))
        out.append(v)
    return np.column_stack(out)


def load_scale(scale):
    cfg = SCALES[scale]
    b = pd.read_parquet(os.path.join(DATA, cfg["file"]))
    act = "n_flows" if "n_flows" in b else "n_packets"
    days = {}
    for day, d in b.groupby("day", sort=False):
        nz = np.where(d[act].values > 0)[0]
        d = d.iloc[nz[0]:nz[-1] + 1].reset_index(drop=True)
        days[day] = d
    return days, cfg


def load_episodes(scale, days):
    ep = pd.read_csv(os.path.join(DATA, "episodes_60s.csv"), parse_dates=["start_time", "end_time"])
    cfg = SCALES[scale]
    rows = []
    for _, e in ep.iterrows():
        if e["day"] not in days:
            continue
        t = days[e["day"]]["time"]
        s = int(np.searchsorted(t.values, np.datetime64(e["start_time"])))
        en = int(np.searchsorted(t.values, np.datetime64(e["end_time"] + pd.Timedelta(seconds=59)), side="right")) - 1
        if s >= len(t):
            continue
        rows.append(dict(day=e["day"], label=e["label"], s=s, e=max(s, en), flows=e["attack_flows"],
                         main=e["attack_flows"] >= 10, start_time=e["start_time"]))
    return pd.DataFrame(rows)


def alarms_from_stat(S, h, cooldown):
    above = S >= h
    up = np.where(above & ~np.concatenate([[False], above[:-1]]))[0]
    if len(up) == 0:
        return up
    keep = [up[0]]
    for a in up[1:]:
        if a - keep[-1] >= cooldown:
            keep.append(a)
    return np.array(keep)


def alarms_with_reset(det, X, h, max_alarms=None, chunk0=128):
    """Surveillance with RESET: run the detector from a fresh state, raise an alarm at the first
    crossing of h, restart the detector right after the alarm, repeat.  The statistic is recomputed
    on growing chunks so the total cost stays ~O(T) per threshold."""
    T, t, out = len(X), 0, []
    while t < T:
        L, found = chunk0, None
        while True:
            end = min(T, t + L)
            S = det.statistic(X[t:end])
            hit = np.flatnonzero(S >= h)
            if len(hit):
                found = t + hit[0]; break
            if end == T:
                break
            L *= 4
        if found is None:
            break
        out.append(found)
        if max_alarms is not None and len(out) > max_alarms:
            return None
        t = found + 1
    return np.array(out, int)


def evaluate(stats, h, eps, cfg, alarms=None):
    """stats: {day: S array} (alarms = up-crossings) or alarms: {day: alarm idx} (+ stats for lengths).
    Returns (summary dict, per-episode DataFrame)."""
    fa, benign_bins, rows = 0, 0, []
    for day, S in stats.items():
        A = alarms[day] if alarms is not None else alarms_from_stat(S, h, cfg["cooldown"])
        E = eps[eps.day == day]
        mask = np.ones(len(S), bool)  # benign scoring zone
        for _, e in E.iterrows():
            lo = max(0, e.s - cfg["pre_tol"])
            hi = min(len(S), e.e + cfg["grace"] + 1)
            mask[lo:hi] = False
            if e.main:
                hit = A[(A >= lo) & (A < hi)]
                rows.append(dict(day=day, label=e.label, flows=e.flows, detected=len(hit) > 0,
                                 delay_bins=(max(0, hit[0] - e.s) if len(hit) else np.nan)))
        fa += int(mask[A].sum()) if len(A) else 0
        benign_bins += int(mask.sum())
    per = pd.DataFrame(rows)
    per["delay_s"] = per["delay_bins"] * cfg["sec"]
    hours = benign_bins * cfg["sec"] / 3600
    summ = dict(h=h, false_alarms=fa, fa_per_hour=fa / hours, det_rate=per.detected.mean(),
                n_detected=int(per.detected.sum()), n_episodes=len(per),
                mean_delay_s=per.delay_s.mean(), median_delay_s=per.delay_s.median())
    return summ, per


def sweep(stats, eps, cfg, n=120):
    allS = np.concatenate(list(stats.values()))
    hs = np.unique(np.quantile(allS[np.isfinite(allS)], np.linspace(0.5, 1.0, n)))
    hs = np.concatenate([hs, [allS.max() * 1.01 + 1e-9]])
    out = []
    for h in hs:
        s, _ = evaluate(stats, h, eps, cfg)
        out.append(s)
    return pd.DataFrame(out)


def pick_threshold(curve, target_fa):
    """smallest threshold whose FA/hour <= target (curve from sweep)."""
    ok = curve[curve.fa_per_hour <= target_fa]
    return ok.h.min() if len(ok) else curve.h.max()


def calib_threshold(S_cal, hours, target_fa, cooldown):
    """Threshold from benign calibration data: smallest h with (#alarms/hours) <= target."""
    hs = np.unique(np.quantile(S_cal, np.linspace(0.5, 1.0, 400)))
    for h in hs:
        if len(alarms_from_stat(S_cal, h, cooldown)) / hours <= target_fa:
            return h
    return S_cal.max() * 1.01 + 1e-9


def adaptive_normalise(Xdays, order, sec, lag_min=30, win_min=120, min_pts_min=15):
    """Rolling, lagged baseline: x_t -> (x_t - median[t-lag-win, t-lag]) / MAD-sd  (per channel).
    The lag keeps a fresh attack out of its own baseline.  Days are concatenated in calendar order
    so the morning of each day uses the previous day's evening as history (as a real sensor would)."""
    lag, win, mn = int(lag_min * 60 / sec), int(win_min * 60 / sec), int(min_pts_min * 60 / sec)
    allX = np.vstack([Xdays[d] for d in order])
    df = pd.DataFrame(allX)
    med = df.rolling(win, min_periods=mn).median().shift(lag)
    mad = (df - med).abs().rolling(win, min_periods=mn).median().shift(lag) * 1.4826
    gsd = df.std().values
    Z = (df - med) / np.maximum(mad.values, 0.25 * gsd)
    Z = Z.fillna(0.0).values
    out, i = {}, 0
    for d in order:
        n = len(Xdays[d]); out[d] = Z[i:i + n]; i += n
    return out
