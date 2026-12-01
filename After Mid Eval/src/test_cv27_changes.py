"""Regression check for the 27-episode changes (PROMPT_rescore_27_episodes.md §5.3).

1. score(): on the pcap60 episodes and 200 random alarm arrays per day, score(..., episodes="main")
   must give exactly the rows and FA of the ORIGINAL function (frozen copy below); episodes="all"
   must give the same FA and a superset of the rows (+ fields s, main).
2. Summary scripts: results/cv/ is copied to a temporary folder OUTSIDE the repository;
   cv_summary.py and delay_analysis.py run there with --root <copy> and default episodes, and every
   regenerated summary_*.md, summary_table.csv, delay_*.csv, delay_tests.* must be byte-identical to
   the committed file in results/cv/ (figures skipped).  With a non-default root the scripts add the
   suffix _20; the comparison maps those names back to the committed names.
Exits non-zero on any difference.
Usage: python src/test_cv27_changes.py [--tmp DIR]
"""
import os, sys, shutil, filecmp, subprocess, tempfile, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import load_scale, load_episodes, RES, SCALES
from run_cv import score

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
RUNS = ["pcap10_static_lodo", "pcap10_adaptive_lodo", "pcap10_static_forward", "pcap10_adaptive_forward",
        "pcap60_static_lodo", "pcap60_adaptive_lodo", "pcap1_static_lodo"]


def score_old(A, n, E, cfg):
    """FROZEN copy of run_cv.score as committed in b852d91 (before the 27-episode change)."""
    mask = np.ones(n, bool)
    rows = []
    for _, e in E.iterrows():
        lo, hi = max(0, e.s - cfg["pre_tol"]), min(n, e.e + cfg["grace"] + 1)
        mask[lo:hi] = False
        if e.main and e.s >= 0:
            hit = A[(A >= lo) & (A < hi)]
            rows.append(dict(day=e.day, label=e.label, flows=e.flows, detected=len(hit) > 0,
                             delay_bins=(max(0, hit[0] - e.s) if len(hit) else np.nan)))
    fa = int(mask[A].sum()) if len(A) else 0
    return fa, int(mask.sum()), rows


def same_rows(r1, r2):
    if len(r1) != len(r2):
        return False
    for a, b in zip(r1, r2):
        if a.keys() != b.keys():
            return False
        for k in a:
            x, y = a[k], b[k]
            if isinstance(x, float) and np.isnan(x):
                if not (isinstance(y, float) and np.isnan(y)):
                    return False
            elif x != y or type(x) is not type(y):
                return False
    return True


def test_score():
    days, cfg = load_scale("pcap60")
    eps = load_episodes("pcap60", days)
    rng = np.random.default_rng(12345)
    n_checks, fails = 0, []
    for d, df in days.items():
        n, E = len(df), eps[eps.day == d]
        for i in range(200):
            k = int(rng.integers(0, 60))
            A = np.sort(rng.choice(n, size=min(k, n), replace=False)).astype(int)
            if i % 50 == 0:          # also alarms placed inside every episode window
                A = np.unique(np.concatenate([A, E.s.values.astype(int)]))
            old = score_old(A, n, E, cfg)
            new = score(A, n, E, cfg, episodes="main")
            dflt = score(A, n, E, cfg)
            allm = score(A, n, E, cfg, episodes="all")
            ok = (old[0] == new[0] == dflt[0] == allm[0] and old[1] == new[1] == dflt[1] == allm[1]
                  and same_rows(old[2], new[2]) and same_rows(old[2], dflt[2]))
            # superset: the main rows of 'all' (without s/main) equal the old rows
            main_all = [{k: v for k, v in r.items() if k not in ("s", "main")} for r in allm[2] if r["main"]]
            ok = ok and same_rows(old[2], main_all) and len(allm[2]) >= len(old[2])
            ok = ok and all(("s" in r and "main" in r) for r in allm[2])
            ok = ok and len(allm[2]) == int((E.s >= 0).sum())
            n_checks += 1
            if not ok:
                fails.append((d, i))
    print(f"[score] {n_checks} alarm arrays checked over {len(days)} days; failures: {len(fails)} {fails[:5]}")
    return not fails


def test_summaries(tmp):
    src = os.path.join(RES, "cv")
    copy = os.path.join(tmp, "cv_copy")
    if os.path.exists(copy):
        shutil.rmtree(copy)
    shutil.copytree(src, copy)
    py = sys.executable
    for r in RUNS:
        subprocess.run([py, os.path.join(HERE, "cv_summary.py"), r, "--root", copy], check=True,
                       cwd=PROJ, stdout=subprocess.DEVNULL)
    subprocess.run([py, os.path.join(HERE, "delay_analysis.py"), "--root", copy], check=True,
                   cwd=PROJ, stdout=subprocess.DEVNULL)
    pairs = [(f"summary_{r}_20.md", f"summary_{r}.md") for r in RUNS]
    pairs += [(f"{r}/summary_table_20.csv", f"{r}/summary_table.csv") for r in RUNS]
    pairs += [(f.replace(".csv", "_20.csv"), f) for f in os.listdir(src)
              if f.startswith("delay_") and f.endswith(".csv") and f != "delay_tests.csv"]
    pairs += [("delay_tests_20.csv", "delay_tests.csv"), ("delay_tests_20.md", "delay_tests.md")]
    bad = []
    for new, ref in pairs:
        p = os.path.join(copy, new)
        if not os.path.exists(p) or not filecmp.cmp(p, os.path.join(src, ref), shallow=False):
            bad.append(new)
    print(f"[summaries] {len(pairs)} regenerated files compared with results/cv/; differing or missing: {bad}")
    return not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tmp", default=None, help="temporary folder outside the repository")
    a = ap.parse_args()
    tmp = a.tmp or tempfile.mkdtemp(prefix="cv27_regress_")
    assert not os.path.abspath(tmp).startswith(os.path.dirname(PROJ) + os.sep), "tmp must be outside the repo"
    ok1 = test_score()
    ok2 = test_summaries(tmp)
    print("REGRESSION CHECK:", "PASS" if ok1 and ok2 else "FAIL")
    sys.exit(0 if ok1 and ok2 else 1)
