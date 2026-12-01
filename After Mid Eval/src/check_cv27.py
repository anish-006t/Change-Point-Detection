"""Reproduction check of a 27-episode rerun against the reference run (PROMPT_rescore_27_episodes.md §6).

Compares results/cv27/<run>/ with results/cv/<run>/.
  Deterministic methods (everything except LSTM-* and AE*):
    thresholds.csv equal to rel. tol 1e-9; operating_points fa_per_hour equal to 1e-9;
    n_detected_20 == reference n_detected exactly; 20-episode per_episode rows (detected, delay)
    identical; frontier h / fa_per_hour (1e-9) and n_detected_20 identical.
  Torch-based methods (LSTM-*, AE (unsup.), AE + CUSUM (unsup.)):
    max relative threshold difference; per target, max |delta| of the seed-mean n_detected_20 and
    of the seed-mean fa_per_hour.  PASS if every |delta n_detected_20| <= 1, WARN if <= 2, else FAIL.
Prints a table and the lines  DETERMINISTIC: PASS|FAIL  and  TORCH: PASS|WARN|FAIL.
Exit 0 (PASS or WARN) or 1 (any deterministic mismatch, torch FAIL, or a missing method).
Usage: python src/check_cv27.py <run> [--root cv27] [--methods NAME,...]
"""
import os, sys, argparse
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import RES

TOL = 1e-9


def is_torch(m):
    return m.startswith("LSTM-") or m.startswith("AE")


def rel_close(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    both_nan = np.isnan(a) & np.isnan(b)
    return bool(np.all(both_nan | (np.abs(a - b) <= TOL * np.maximum(np.abs(b), 1e-300))))


def seed_key(s):
    return "none" if pd.isna(s) else str(int(s))


def load(d):
    r = {f: pd.read_csv(os.path.join(d, f + ".csv")) for f in
         ("thresholds", "operating_points", "per_episode", "frontier")}
    for x in r.values():
        x["sk"] = x.seed.map(seed_key)
    return r


def check(run, root="cv27", methods=None):
    ref, new = load(os.path.join(RES, "cv", run)), load(os.path.join(RES, root, run))
    hcols = [c for c in ref["thresholds"].columns if c.startswith("h@")]
    pn = new["per_episode"]
    if "main" in pn.columns:
        pn = pn[pn["main"].astype(str) == "True"]
    rows, det_ok, torch_status = [], True, "PASS"
    all_methods = list(dict.fromkeys(ref["operating_points"].method))
    if methods:
        all_methods = [m for m in all_methods if m in methods]
    for m in all_methods:
        R = {k: v[v.method == m] for k, v in ref.items()}
        N = {k: v[v.method == m] for k, v in new.items()}
        if len(N["operating_points"]) == 0:
            rows.append(dict(method=m, kind="torch" if is_torch(m) else "deterministic", result="MISSING"))
            det_ok = False if not is_torch(m) else det_ok
            torch_status = "FAIL" if is_torch(m) else torch_status
            continue
        # thresholds
        t = R["thresholds"].merge(N["thresholds"], on=["sk", "test_day"], suffixes=("_r", "_n"), how="outer",
                                  indicator=True)
        hr, hn = t[[c + "_r" for c in hcols]].values, t[[c + "_n" for c in hcols]].values
        thr_rel = float(np.nanmax(np.abs(hn - hr) / np.maximum(np.abs(hr), 1e-300))) if len(t) else np.nan
        thr_same = (t._merge == "both").all() and rel_close(hn, hr)
        # operating points
        o = R["operating_points"].merge(N["operating_points"], on=["sk", "target_fa"], suffixes=("_r", "_n"),
                                        how="outer", indicator=True)
        nd_new = "n_detected_20_n" if "n_detected_20_n" in o.columns else "n_detected_n"
        if "n_detected_20" in o.columns:      # merge suffixes only apply to shared columns
            nd_new = "n_detected_20"
        if is_torch(m):
            g = o.groupby("target_fa").agg(nr=("n_detected_r", "mean"), nn=(nd_new, "mean"),
                                           fr=("fa_per_hour_r", "mean"), fn=("fa_per_hour_n", "mean"))
            dn = float((g.nn - g.nr).abs().max()); dfa = float((g.fn - g.fr).abs().max())
            st = "PASS" if dn <= 1.0 else ("WARN" if dn <= 2.0 else "FAIL")
            if (o._merge != "both").any():
                st = "FAIL"
            if st == "FAIL" or (st == "WARN" and torch_status == "PASS"):
                torch_status = st
            rows.append(dict(method=m, kind="torch", result=st, max_rel_thr_diff=thr_rel,
                             max_abs_d_mean_det20=dn, max_abs_d_mean_fa=dfa))
            continue
        fa_same = (o._merge == "both").all() and rel_close(o.fa_per_hour_n, o.fa_per_hour_r)
        nd_same = (o._merge == "both").all() and bool((o[nd_new].values == o.n_detected_r.values).all())
        # per-episode rows (20 main episodes)
        key = ["sk", "target_fa", "day", "label", "flows"]
        p = R["per_episode"].merge(pn[pn.method == m], on=key, suffixes=("_r", "_n"), how="outer", indicator=True)
        pe_same = ((p._merge == "both").all() and bool((p.detected_r == p.detected_n).all())
                   and rel_close(p.delay_bins_n, p.delay_bins_r))
        # frontier
        fr_r, fr_n = R["frontier"].reset_index(drop=True), N["frontier"].reset_index(drop=True)
        fcol = "n_detected_20" if "n_detected_20" in fr_n.columns else "n_detected"
        fr_same = (len(fr_r) == len(fr_n) and rel_close(fr_n.h, fr_r.h) and rel_close(fr_n.fa_per_hour, fr_r.fa_per_hour)
                   and bool((fr_n[fcol].values == fr_r.n_detected.values).all()))
        ok = thr_same and fa_same and nd_same and pe_same and fr_same
        det_ok &= ok
        rows.append(dict(method=m, kind="deterministic", result="PASS" if ok else "FAIL", max_rel_thr_diff=thr_rel,
                         thresholds=thr_same, fa_per_hour=fa_same, n_detected_20=nd_same, per_episode=pe_same,
                         frontier=fr_same))
    T = pd.DataFrame(rows)
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(f"=== check {root}/{run} vs cv/{run}")
        print(T.to_string(index=False))
    print("DETERMINISTIC:", "PASS" if det_ok else "FAIL")
    print("TORCH:", torch_status)
    return det_ok, torch_status, T


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--root", default="cv27")
    ap.add_argument("--methods", default=None)
    a = ap.parse_args()
    det_ok, ts, _ = check(a.run, a.root, a.methods.split(",") if a.methods else None)
    sys.exit(0 if det_ok and ts != "FAIL" else 1)
