"""Day-wise cross-validation: LSTM forecaster + classical tests vs classical detectors.

SPLITS (the unit is a whole day, so attacks of any length stay inside their test day)
  lodo     5 folds: test day d, train on the other 4 days (80:20)        -> main result
  forward  4 folds: test day d, train only on EARLIER days (Tue..Fri)     -> strict cross-check

INSIDE EVERY FOLD (identical for every contestant)
  training days -> each split into
     fit part  : used to fit the benign model (classical f0 / AR / LSTM weights / references)
     cal part  : one contiguous 20 % chunk per training day (its position rotates with the day, so
                 calibration covers every time of day); used ONLY to set the alarm threshold for a
                 target FA/hour.  EMBARGO bins on both sides of the cal chunk are dropped from fit.
     attack bins (+pre_tol/grace) are removed from fit and are not counted as false alarms in cal.
  test day  -> streamed whole, reset after every alarm, scored once.  Nothing from it is used for
               fitting, normalisation or thresholds.
Thresholds therefore come from training data only ("train-cal").  The oracle frontier (best
threshold chosen on the pooled test days) is also reported, as an upper bound, as in run_real.py.

Outputs: results/cv/<scale>_<variant>_<split>/
Usage:   python src/run_cv.py <scale> <variant> <split> [--seeds 5] [--no-lstm] [--only NAME,...]
"""
import os, sys, time, json, argparse
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load_scale, load_episodes, transform, alarms_with_reset, adaptive_normalise, RES
from run_real import TWO_SIDED, DAY_ORDER
from detectors import (Shewhart, CusumGauss, CusumPoisson, GLRGauss, MVGLR, ShiryaevRoberts, NPCusum,
                       BinaryCusum, EWMA, NEWMA, KernelCusum, NUNC, BOCPD)
from forecast import ARWhitener, Prewhitened, check_causal
from lstm_forecast import LSTMWhitener
from ml_baselines import AutoencoderDet, ScoreCusumDet
from run_compare import CFG

# FA/h targets for training-data calibration.  Each target gives one (measured FA/h, detections) point
# on the test days; together they form the train-calibrated trade-off curve used to compare methods
# at EQUAL measured false-alarm rates (interpolated in cv_summary.py).
TARGETS = [0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0]
CAL_FRAC = 0.2
EMBARGO_MIN = 10          # minutes dropped from fit on each side of the calibration chunk
LSTM_GRID = {60: [(15, 32), (30, 32)], 10: [(30, 32), (60, 32), (30, 64), (60, 64)],
             1: [(60, 32), (120, 32)]}          # (context L, hidden) candidates, chosen by val NLL


# ---------------------------------------------------------------------------------------------
# data and split
# ---------------------------------------------------------------------------------------------
def prepare(scale, variant):
    days, cfg = load_scale(scale)
    eps = load_episodes(scale, days)
    X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
    if variant == "adaptive":
        X = adaptive_normalise(X, [d for d in DAY_ORDER if d in X], cfg["sec"])
    return days, cfg, eps, X


def attack_free(n, E, cfg):
    m = np.ones(n, bool)
    for _, e in E.iterrows():
        m[max(0, e.s - cfg["pre_tol"]):min(n, e.e + cfg["grace"] + 1)] = False
    return m


def make_folds(split, order):
    if split == "lodo":
        return [(d, [x for x in order if x != d]) for d in order]
    if split == "forward":
        return [(d, order[:i]) for i, d in enumerate(order) if i > 0]
    raise ValueError(split)


def fold_parts(train_days, X, eps, cfg):
    """fit segments {key: (X, benign mask)} and calibration streams {key: (X, episodes in local idx)}."""
    E = int(EMBARGO_MIN * 60 / cfg["sec"])
    fit, cal, idx = {}, {}, {}
    for d in train_days:
        n, k = len(X[d]), DAY_ORDER.index(d)
        c0, c1 = int(n * ((k % 5) * CAL_FRAC)), int(n * ((k % 5 + 1) * CAL_FRAC))
        ok = attack_free(n, eps[eps.day == d], cfg)
        for name, (a, b) in (("a", (0, max(0, c0 - E))), ("b", (min(n, c1 + E), n))):
            if b - a > 0:
                fit[f"{d}:{name}"] = (X[d][a:b], ok[a:b])
                idx[f"fit:{d}:{name}"] = (d, a, b)
        Ed = eps[eps.day == d].copy()
        Ed["s"], Ed["e"] = Ed.s - c0, Ed.e - c0
        Ed = Ed[(Ed.e >= 0) & (Ed.s < c1 - c0)]
        cal[d] = (X[d][c0:c1], Ed)
        idx[f"cal:{d}"] = (d, c0, c1)
    return fit, cal, idx


def check_split(test_day, idx, X):
    """Hard leakage checks: no index overlap fit/cal, nothing from the test day, embargo respected."""
    used = {}
    for k, (d, a, b) in idx.items():
        assert d != test_day, f"LEAK: {k} uses the test day {test_day}"
        u = used.setdefault(d, np.zeros(len(X[d]), int))
        u[a:b] += 1
    for d, u in used.items():
        assert u.max() <= 1, f"LEAK: fit and cal overlap on {d}"
    return True


# ---------------------------------------------------------------------------------------------
# scoring (same rules as common.evaluate)
# ---------------------------------------------------------------------------------------------
def score(A, n, E, cfg, episodes="main"):
    """episodes='main': detection rows for the 20 main episodes only (original behaviour).
    episodes='all' : a detection row for EVERY episode with s >= 0 (the 7 fragments too); each row
                     then also carries the episode's start bin `s` and `main` (the safe key is
                     day|label|s).  The false-alarm count is identical in both modes: all episode
                     windows are excluded from it, as before."""
    mask = np.ones(n, bool)
    rows = []
    for _, e in E.iterrows():
        lo, hi = max(0, e.s - cfg["pre_tol"]), min(n, e.e + cfg["grace"] + 1)
        mask[lo:hi] = False
        if (e.main or episodes == "all") and e.s >= 0:
            hit = A[(A >= lo) & (A < hi)]
            row = dict(day=e.day, label=e.label, flows=e.flows, detected=len(hit) > 0,
                       delay_bins=(max(0, hit[0] - e.s) if len(hit) else np.nan))
            if episodes == "all":
                row.update(s=int(e.s), main=bool(e.main))
            rows.append(row)
    fa = int(mask[A].sum()) if len(A) else 0
    return fa, int(mask.sum()), rows


def episode_counts(P, sec):
    """20- and 27-episode detection columns from the rows of score(..., episodes='all')."""
    out = {}
    for tag, Q in (("20", P[P["main"]]), ("27", P)):
        out[f"n_detected_{tag}"] = int(Q.detected.sum())
        out[f"n_episodes_{tag}"] = len(Q)
        out[f"median_delay_s_{tag}"] = (Q.delay_bins * sec).median()
    return out


def calibrate(det, cal, cfg, n_grid=60):
    """Smallest threshold with FA/h <= target on the calibration streams (train data only)."""
    S = np.concatenate([det.statistic(x) for x, _ in cal.values()])
    S = S[np.isfinite(S)]
    pos = S[S > 0]
    lo = np.quantile(pos, 0.3) if len(pos) else 1e-3
    grid = np.unique(np.geomspace(lo, max(S.max(), lo * 1.01) * 2.0, n_grid))
    hours = sum(attack_free(len(x), E, cfg).sum() for x, E in cal.values()) * cfg["sec"] / 3600

    cap = int(max(TARGETS) * hours * 3) + 5      # abort counting far above every target
    memo = {}

    def fa_rate(i):
        if i not in memo:
            fa = 0
            for x, E in cal.values():
                A = alarms_with_reset(det, x, grid[i], max_alarms=cap)
                if A is None:
                    fa = np.inf; break
                fa += score(A, len(x), E, cfg)[0]
            memo[i] = fa / hours
        return memo[i]

    out = {}
    for tgt in TARGETS:
        lo_i, hi_i = 0, len(grid) - 1
        while lo_i < hi_i:
            mid = (lo_i + hi_i) // 2
            if fa_rate(mid) <= tgt:
                hi_i = mid
            else:
                lo_i = mid + 1
        out[tgt] = float(grid[lo_i])
    return out, hours


# ---------------------------------------------------------------------------------------------
# contestants
# ---------------------------------------------------------------------------------------------
def classical_factories(sec):
    c = CFG[sec]
    ar = lambda: ARWhitener(p_max=c["p"])
    return {
        "Shewhart": lambda: Shewhart(), "CUSUM": lambda: CusumGauss(1.0),
        "CUSUM-Poisson": lambda: CusumPoisson(1.5), "GLR-CUSUM": lambda: GLRGauss(c["w"]),
        "MV-GLR (GMF)": lambda: MVGLR(c["w"]), "Shiryaev-Roberts": lambda: ShiryaevRoberts(1.0),
        "NP-CUSUM (adaptive)": lambda: NPCusum(), "Binary-CUSUM": lambda: BinaryCusum(),
        "EWMA": lambda: EWMA(c["lam"]), "NEWMA": lambda: NEWMA(*c["nf"]),
        "Kernel-CUSUM": lambda: KernelCusum(), "NUNC-Local": lambda: NUNC(W=c["W"]),
        "AR-CUSUM": lambda: Prewhitened(CusumGauss(1.0), ar()),
        "AR-Shiryaev-Roberts": lambda: Prewhitened(ShiryaevRoberts(1.0), ar()),
        "AR-GLR-CUSUM": lambda: Prewhitened(GLRGauss(c["w"]), ar()),
        "AR-Shewhart": lambda: Prewhitened(Shewhart(), ar()),
        "AR-MV-GLR (GMF)": lambda: Prewhitened(MVGLR(c["w"]), ar()),
        "BOCPD": lambda: BOCPD(Rmax=c["R"], k=c["k"]),
        "AR-BOCPD": lambda: Prewhitened(BOCPD(Rmax=c["R"], k=c["k"]), ar()),
        "AE (unsup.)": lambda: AutoencoderDet(), "AE + CUSUM (unsup.)": lambda: ScoreCusumDet(AutoencoderDet()),
    }


LSTM_TESTS = {"LSTM-CUSUM": lambda c: CusumGauss(1.0), "LSTM-Shiryaev-Roberts": lambda c: ShiryaevRoberts(1.0),
              "LSTM-GLR-CUSUM": lambda c: GLRGauss(c["w"]), "LSTM-Shewhart": lambda c: Shewhart()}


def lstm_select(fit, sec, threads, log):
    """Pick (L, hidden) by validation NLL on the TRAINING segments only (seed 0)."""
    best = None
    Lm = max(L for L, _ in LSTM_GRID[sec])      # same training/validation targets for every candidate
    for L, hdim in LSTM_GRID[sec]:
        wh = LSTMWhitener(fit, regime="all", L=L, hidden=hdim, seed=0, threads=threads, L_mask=Lm).fit(None)
        v = wh.info["all"]["val_nll"]
        log(f"    LSTM grid L={L} hidden={hdim}: val NLL {v:.4f}  ({wh.info['all']})")
        if best is None or v < best[0]:
            best = (v, L, hdim, wh)
    return best


# ---------------------------------------------------------------------------------------------
# main loop
# ---------------------------------------------------------------------------------------------
def _versions():
    import numba, scipy, sklearn, torch
    return dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
                numba=numba.__version__, torch=torch.__version__, scipy=scipy.__version__,
                sklearn=sklearn.__version__)


def run(scale, variant, split, seeds=5, use_lstm=True, only=None, threads=8, n_h=60, skip=None,
        episodes="main", outdir="cv", cores=None):
    """episodes / outdir / cores: see the command-line help.  With the defaults ('main', 'cv') the
    behaviour and every output file are exactly as before."""
    t_all = time.time()
    days, cfg, eps, X = prepare(scale, variant)
    sec = cfg["sec"]
    out = os.path.join(RES, outdir, f"{scale}_{variant}_{split}"); os.makedirs(out, exist_ok=True)
    allmode = episodes == "all"
    artefacts = outdir != "cv"          # save models / alarms / statistic paths (new result folders only)
    logf = open(os.path.join(out, "log.txt"), "a")

    def log(msg):
        print(msg, flush=True); logf.write(msg + "\n"); logf.flush()

    order = [d for d in DAY_ORDER if d in X]
    folds = make_folds(split, order)
    two_sided = np.array([f in TWO_SIDED for f in cfg["feats"]])
    log(f"===== {scale} {variant} {split}: folds {[(t, tr) for t, tr in folds]}")

    # ---- build fold data + leakage checks
    F = []
    for test_day, train_days in folds:
        fit, cal, idx = fold_parts(train_days, X, eps, cfg)
        check_split(test_day, idx, X)
        Xfit = np.vstack([x[m] for x, m in fit.values()])
        F.append(dict(test=test_day, train=train_days, fit=fit, cal=cal, Xfit=Xfit))
        log(f"  fold test={test_day}: fit bins {len(Xfit)} benign, cal {sum(len(x) for x, _ in cal.values())} bins, "
            f"test {len(X[test_day])} bins, {int(eps[(eps.day == test_day) & eps.main].shape[0])} episodes")

    # ---- contestants: (name, seed, factory(fold) -> fitted detector)
    facs = classical_factories(sec)
    contest = [(n, None, None) for n in facs]
    lstm_cache = {}

    def save_model(fi, seed):
        """models/<test_day>_seed<k>.pt: state_dict + input standardisation + architecture."""
        import torch
        wh = lstm_cache[(fi, seed)]
        net, mu, sd = wh.models["all"]
        os.makedirs(os.path.join(out, "models"), exist_ok=True)
        torch.save(dict(state_dict=net.state_dict(), mu=mu, sd=sd, L=wh.L, hidden=wh.hidden,
                        d=int(len(mu)), info=wh.info["all"]),
                   os.path.join(out, "models", f"{F[fi]['test']}_seed{seed}.pt"))

    def lstm_whitener(fi, seed):
        key = (fi, seed)
        if key not in lstm_cache:
            f = F[fi]
            if "sel" not in f:
                t0 = time.time()
                v, L, hdim, wh0 = lstm_select(f["fit"], sec, threads, log)
                f["sel"] = (L, hdim)
                lstm_cache[(fi, 0)] = wh0
                if artefacts:
                    save_model(fi, 0)
                log(f"    fold {f['test']}: selected L={L} hidden={hdim} ({time.time() - t0:.0f}s)")
            if key not in lstm_cache:
                L, hdim = f["sel"]
                t0 = time.time()
                lstm_cache[key] = LSTMWhitener(f["fit"], regime="all", L=L, hidden=hdim, seed=seed,
                                               threads=threads,
                                               L_mask=max(l for l, _ in LSTM_GRID[sec])).fit(None)
                if artefacts:
                    save_model(fi, seed)
                log(f"    fold {f['test']}: LSTM seed {seed} trained ({time.time() - t0:.0f}s) {lstm_cache[key].info['all']}")
        return lstm_cache[key]

    if use_lstm:
        for seed in range(seeds):
            for tname, tf in LSTM_TESTS.items():
                contest.append((tname, seed, None))
    if only:
        contest = [c for c in contest if c[0] in only]
    if skip:
        contest = [c for c in contest if c[0] not in skip]
        log(f"  skipped (not run at this scale): {skip}")

    ops, per, frontier, thr, runtime = [], [], [], [], []
    causal_ok = {}
    # --only reruns some methods: keep every other method's existing rows
    keep = {}
    if only:
        for fn in ("operating_points", "per_episode", "frontier", "thresholds", "runtime"):
            p = os.path.join(out, fn + ".csv")
            if os.path.exists(p):
                x = pd.read_csv(p); keep[fn] = x[~x.method.isin(only)]
        log(f"  rerunning only {only}; keeping {len(keep.get('operating_points', []))} existing operating-point rows")

    def _w(rows, fn, concat=False):
        new = pd.concat(rows) if concat else pd.DataFrame(rows)
        if fn in keep:
            new = pd.concat([keep[fn], new], ignore_index=True)
        new.to_csv(os.path.join(out, fn + ".csv"), index=False)

    # artefacts (new result folders only): alarm indices and test-day statistic paths; an --only rerun
    # keeps the entries of every method it does not rerun
    stores = {}
    if artefacts:
        for fn in ("alarms", "stats"):
            p = os.path.join(out, fn + ".npz")
            stores[fn] = {}
            if only and os.path.exists(p):
                with np.load(p) as z:
                    stores[fn] = {k: z[k] for k in z.files if k.split("|")[0] not in only}
    for name, seed, fac in contest:
        t0 = time.time()
        fitted, raw = [], []
        for fi, f in enumerate(F):
            if seed is None:
                det = facs[name]()
                det.two_sided = two_sided
                det.fit(f["Xfit"])
            else:
                det = Prewhitened(LSTM_TESTS[name](CFG[sec]), lstm_whitener(fi, seed), prefix="LSTM-")
                det.two_sided = two_sided
                det.fit(f["Xfit"])
            h_cal, cal_hours = calibrate(det, f["cal"], cfg)
            t1 = time.perf_counter()
            S = det.statistic(X[f["test"]])
            us = (time.perf_counter() - t1) / len(S) * 1e6
            fitted.append(det); raw.append(S)
            if artefacts:
                stores["stats"][f"{name}|{seed}|{f['test']}"] = np.asarray(S, np.float32)
            thr.append(dict(method=name, seed=seed, test_day=f["test"], cal_hours=cal_hours,
                            **{f"h@{t:g}": h for t, h in h_cal.items()}))
            f.setdefault("h", {})[(name, seed)] = h_cal
            runtime.append(dict(method=name, seed=seed, test_day=f["test"], us_per_sample=us))
            if fi == 0 and (name, seed) not in causal_ok:
                causal_ok[(name, seed)] = check_causal(det, X[f["test"]][:2000])
                assert causal_ok[(name, seed)], f"NON-CAUSAL detector {name}"
        # ---- operating points: thresholds from training data only
        for tgt in TARGETS:
            FA = BB = 0; rows = []
            for f, det in zip(F, fitted):
                d = f["test"]
                A = alarms_with_reset(det, X[d], f["h"][(name, seed)][tgt])
                if artefacts:
                    stores["alarms"][f"{name}|{seed}|{d}|{tgt:g}"] = np.asarray(A, np.int64)
                fa, bb, r = score(A, len(X[d]), eps[eps.day == d], cfg, episodes=episodes)
                FA += fa; BB += bb; rows += r
            P = pd.DataFrame(rows); P["delay_s"] = P.delay_bins * sec
            per.append(P.assign(method=name, seed=seed, target_fa=tgt, calib="train-cal"))
            P20 = P[P["main"]] if allmode else P        # original columns = 20 main episodes
            ops.append(dict(method=name, seed=seed, target_fa=tgt, calib="train-cal",
                            fa_per_hour=FA / (BB * sec / 3600), n_detected=int(P20.detected.sum()),
                            n_episodes=len(P20), median_delay_s=P20.delay_s.median(), mean_delay_s=P20.delay_s.mean(),
                            **(episode_counts(P, sec) if allmode else {})))
        # ---- oracle frontier on the pooled test days (upper bound, same as run_real 'oracle-test')
        allS = np.concatenate(raw); allS = allS[np.isfinite(allS)]
        pos = allS[allS > 0]
        lo_h = (np.quantile(pos, 0.5) / 300) if len(pos) else 1e-3
        hs = np.unique(np.geomspace(lo_h, max(np.quantile(allS, 0.9999), lo_h * 1.01), n_h))
        test_hours = sum(len(X[f["test"]]) for f in F) * sec / 3600
        for h in hs:
            FA = BB = 0; rows = []; bad = False
            for f, det in zip(F, fitted):
                d = f["test"]
                A = alarms_with_reset(det, X[d], h, max_alarms=int(12 * test_hours))
                if A is None:
                    bad = True; break
                fa, bb, r = score(A, len(X[d]), eps[eps.day == d], cfg, episodes=episodes)
                FA += fa; BB += bb; rows += r
            if bad:
                continue
            P = pd.DataFrame(rows)
            P20 = P[P["main"]] if allmode else P
            frontier.append(dict(method=name, seed=seed, h=h, fa_per_hour=FA / (BB * sec / 3600),
                                 n_detected=int(P20.detected.sum()),
                                 median_delay_s=(P20.delay_bins * sec).median(),
                                 **(episode_counts(P, sec) if allmode else {})))
        o = [x for x in ops if x["method"] == name and x["seed"] == seed and x["target_fa"] == 1.0][0]
        log(f"  {name:24s} seed={seed}  train-cal@1/h: det {o['n_detected']}/{o['n_episodes']}  "
            f"FA/h {o['fa_per_hour']:.2f}  med delay {o['median_delay_s']:.0f}s   ({time.time() - t0:.0f}s)")
        # write as we go (a crash keeps everything finished so far)
        _w(ops, "operating_points"); _w(per, "per_episode", concat=True); _w(frontier, "frontier")
        _w(thr, "thresholds"); _w(runtime, "runtime")
        for fn, st in stores.items():
            np.savez_compressed(os.path.join(out, fn + ".npz"), **st)

    info ={f"{F[fi]['test']}|seed{s}": {**wh.info["all"], "L": wh.L, "hidden": wh.hidden}
            for (fi, s), wh in lstm_cache.items()}
    old = {}
    if only and os.path.exists(os.path.join(out, "info.json")):
        old = json.load(open(os.path.join(out, "info.json")))
        info = {**old.get("lstm", {}), **info}
        causal_ok = {**{tuple(k.split("|")): v for k, v in old.get("causal", {}).items()}, **causal_ok}
    extra = {}
    if allmode or artefacts:             # new keys only for the new result folders (default output unchanged)
        extra = dict(episodes_mode=episodes, threads=threads,
                     cores=sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
                     versions=_versions())
        if only:
            extra["runs"] = old.get("runs", []) + [dict(only=only, threads=threads, minutes=round((time.time() - t_all) / 60, 1))]
    json.dump(dict(lstm=info, causal={f"{k[0]}|{k[1]}": v for k, v in causal_ok.items()},
                   folds=[(f["test"], f["train"]) for f in F], cal_frac=CAL_FRAC, embargo_min=EMBARGO_MIN,
                   split_checks="passed", minutes=round((time.time() - t_all) / 60, 1) + old.get("minutes", 0),
                   **extra),
              open(os.path.join(out, "info.json"), "w"), indent=1, default=str)
    log(f"done in {(time.time() - t_all) / 60:.1f} min")


def parse_cores(s):
    """'0-11' or '0,2,4-7' -> set of CPU ids."""
    out = set()
    for part in s.split(","):
        a, _, b = part.partition("-")
        out |= set(range(int(a), int(b or a) + 1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scale"); ap.add_argument("variant"); ap.add_argument("split")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--no-lstm", action="store_true")
    ap.add_argument("--only", default=None)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--n_h", type=int, default=60)
    ap.add_argument("--skip", default=None)
    ap.add_argument("--episodes", choices=["main", "all"], default="main",
                    help="main: score the 20 main episodes (original); all: also the 7 fragments (27)")
    ap.add_argument("--outdir", default="cv", help="results go to results/<outdir>/<run>/ (default cv)")
    ap.add_argument("--cores", default="0-11",
                    help="CPU cores to run on, e.g. 0-11 or 0,2,4-7 (default 0-11, the original setting)")
    a = ap.parse_args()
    # keep off the slow low-power cores (original laptop, Core Ultra 5 225H: cores 12-13);
    # set before torch/numba start their thread pools, which inherit the affinity
    try:
        os.sched_setaffinity(0, parse_cores(a.cores) & os.sched_getaffinity(0))
    except (AttributeError, OSError):
        pass
    # one-time start delay: if results/cv/.delay_next_start exists, wait that many seconds, then remove it
    flag = os.path.join(RES, "cv", ".delay_next_start")
    if os.path.exists(flag):
        sec = int(open(flag).read().strip() or 600)
        os.remove(flag)
        print(f"waiting {sec}s before starting (requested delay)", flush=True)
        time.sleep(sec)
    run(a.scale, a.variant, a.split, seeds=a.seeds, use_lstm=not a.no_lstm,
        only=a.only.split(",") if a.only else None, threads=a.threads, n_h=a.n_h,
        skip=a.skip.split(",") if a.skip else None, episodes=a.episodes, outdir=a.outdir, cores=a.cores)
