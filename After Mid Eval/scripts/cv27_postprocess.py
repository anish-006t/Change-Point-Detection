"""Post-processing of the 27-episode reruns (PROMPT_rescore_27_episodes.md §8).

Steps (all outputs under results/cv27/; nothing under results/cv/ is written):
  summaries   cv_summary.py --root cv27 --episodes 27 / 20 for every run;
              delay_analysis.py --root cv27 --episodes 27 / 20 (default run list)
  repro       REPRODUCTION_CHECK.md: the 20-episode summaries of cv27 vs results/cv/
              (summary_table rows, paired tests, per-group table, delay table)
              deterministic rows must be identical; torch rows within the §6 tolerance
  fragments   fragment_detections.csv: one row per run x method (seed majority) x fragment
              at matched FA (loosest train-cal target with seed-mean measured FA/h <= 1)
Usage: .venv/bin/python scripts/cv27_postprocess.py [summaries] [repro] [fragments]   (default: all)
"""
import os, sys, re, subprocess, io
import numpy as np
import pandas as pd

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "src"))
from common import load_scale, load_episodes, SCALES

PY = os.path.join(PROJ, ".venv", "bin", "python")
OUT = os.path.join(PROJ, "results", "cv27")
REF = os.path.join(PROJ, "results", "cv")
RUNS = ["pcap10_static_lodo", "pcap10_adaptive_lodo", "pcap10_static_forward", "pcap10_adaptive_forward",
        "pcap60_static_lodo", "pcap60_adaptive_lodo", "pcap1_static_lodo"]


def is_torch(m):
    return m.startswith("LSTM-") or m.startswith("AE")


# ------------------------------------------------------------------------------------------------
def summaries():
    for ep in ("27", "20"):
        for r in RUNS:
            subprocess.run([PY, "src/cv_summary.py", r, "--root", "cv27", "--episodes", ep], cwd=PROJ, check=True,
                           stdout=subprocess.DEVNULL)
            print(f"summary {r} {ep}", flush=True)
        subprocess.run([PY, "src/delay_analysis.py", "--root", "cv27", "--episodes", ep], cwd=PROJ, check=True,
                       stdout=subprocess.DEVNULL)
        print(f"delay {ep}", flush=True)


# ------------------------------------------------------------------------------------------------
def md_tables(path):
    """markdown file -> {section heading: DataFrame} for the pipe tables in it."""
    txt = open(path).read()
    parts = re.split(r"\n## ", "\n" + txt)
    out = {}
    for i, p in enumerate(parts):
        head = "main" if i == 0 else p.split("\n", 1)[0].strip()
        lines = [ln for ln in p.split("\n") if ln.startswith("|")]
        if len(lines) >= 2:
            body = [ln for j, ln in enumerate(lines) if j != 1]
            rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in body]
            if all(len(x) == len(rows[0]) for x in rows):     # skips tables with '|' inside cells (LSTM index)
                out[head] = pd.DataFrame(rows[1:], columns=rows[0])
    return out


def num(x):
    m = re.search(r"-?\d+(\.\d+)?", str(x))
    return float(m.group()) if m else np.nan


def compare_rows(R, N, keycols, label, lines, skipcols=()):
    """deterministic rows identical; torch rows: report numeric differences. Returns (det_ok, worst_torch_delta)."""
    det_ok, worst = True, 0.0
    R = R.set_index(keycols); N = N.set_index(keycols)
    for k in R.index:
        m = k if isinstance(k, str) else k[0]
        torch_row = any(is_torch(str(x)) for x in (k if isinstance(k, tuple) else (k,)))
        if k not in N.index:
            lines.append(f"- {label} `{k}`: **missing** in cv27"); det_ok &= torch_row; continue
        a = R.loc[k].drop([c for c in skipcols if c in R.columns], errors="ignore")
        b = N.loc[k].drop([c for c in skipcols if c in N.columns], errors="ignore")
        diff = [c for c in a.index if str(a[c]) != str(b[c])]
        if not diff:
            continue
        if not torch_row:
            det_ok = False
            lines.append(f"- {label} `{k}` (deterministic) DIFFERS in {diff}: ref {[a[c] for c in diff]} vs cv27 {[b[c] for c in diff]}")
        else:
            for c in diff:
                da, db = num(a[c]), num(b[c])
                if "det" in c.lower() or c in ("A_only", "B_only", "both", "detected", "total") or c in (
                        "flood", "scan", "brute force", "slow DoS", "stealthy"):
                    if not (np.isnan(da) or np.isnan(db)):
                        worst = max(worst, abs(da - db))
            lines.append(f"- {label} `{k}` (torch) differs in {diff}: ref {[a[c] for c in diff]} vs cv27 {[b[c] for c in diff]}")
    return det_ok, worst


def repro():
    md = ["# Reproduction check: 20-episode summaries of the rerun (`results/cv27`) vs the reference (`results/cv`)\n",
          "Validity check of the rerun only (not a comparison of findings). For every run the 20-episode outputs "
          "of `cv_summary.py --root cv27 --episodes 20` and `delay_analysis.py --root cv27 --episodes 20` are compared "
          "with the reference files. Deterministic rows must be identical; torch-based rows (LSTM-*, AE*) may differ "
          "within the §6 tolerance (PASS if every detection count differs by ≤ 1, WARN ≤ 2, FAIL > 2). "
          "The `µs/sample` column (timing) and the run-time line are not compared.\n"]
    summary = []
    for r in RUNS:
        lines, det_ok, worst = [], True, 0.0
        # summary table
        R = pd.read_csv(os.path.join(REF, r, "summary_table.csv")).astype(str)
        N = pd.read_csv(os.path.join(OUT, r, "summary_table_20.csv")).astype(str)
        ok, w = compare_rows(R, N, ["method"], "summary_table", lines, skipcols=("µs/sample",))
        det_ok &= ok; worst = max(worst, w)
        # paired tests + per-group tables from the markdown
        tr, tn = md_tables(os.path.join(REF, f"summary_{r}.md")), md_tables(os.path.join(OUT, f"summary_{r}_20.md"))
        for h in tr:
            if h.startswith("Pre-specified paired"):
                hn = [x for x in tn if x.startswith("Pre-specified paired")][0]
                ok, w = compare_rows(tr[h].astype(str), tn[hn].astype(str), ["A", "B"], "paired test", lines)
                det_ok &= ok; worst = max(worst, w)
            if h.startswith("Detected per attack group"):
                hn = [x for x in tn if x.startswith("Detected per attack group")][0]
                ok, w = compare_rows(tr[h].astype(str), tn[hn].astype(str), ["method"], "per-group", lines)
                det_ok &= ok; worst = max(worst, w)
        # delay table (runs in the delay_analysis default list)
        pr = os.path.join(REF, f"delay_{r}.csv")
        if os.path.exists(pr):
            R = pd.read_csv(pr).astype(str); N = pd.read_csv(os.path.join(OUT, f"delay_{r}_20.csv")).astype(str)
            ok, w = compare_rows(R, N, ["method"], "delay table", lines)
            det_ok &= ok; worst = max(worst, w)
        torch_st = "PASS" if worst <= 1.0 else ("WARN" if worst <= 2.0 else "FAIL")
        verdict = "FAIL" if not det_ok or torch_st == "FAIL" else ("WARN" if torch_st == "WARN" else "PASS")
        summary.append((r, "identical" if det_ok else "DIFFERENT", torch_st, worst, verdict))
        md += [f"\n## {r}: **{verdict}**\n",
               f"- deterministic rows: {'identical' if det_ok else '**DIFFERENT**'}",
               f"- torch rows: {torch_st} (largest difference of a detection count in these tables: {worst:g})"]
        md += lines if lines else ["- no differences in any compared table"]
    # delay tests file (all runs of the default list)
    R = pd.read_csv(os.path.join(REF, "delay_tests.csv")).astype(str)
    N = pd.read_csv(os.path.join(OUT, "delay_tests_20.csv")).astype(str)
    lines = []
    ok, w = compare_rows(R, N, ["run", "A", "B"], "delay test", lines)
    md += [f"\n## delay_tests (all runs): deterministic pairs {'identical' if ok else '**DIFFERENT**'}; "
           f"largest difference of a count in torch pairs {w:g}\n"] + (lines or ["- no differences"])
    md.insert(2, "\n| run | deterministic | torch | largest torch count diff | verdict |\n|---|---|---|---|---|\n" +
              "\n".join(f"| {a} | {b} | {c} | {d:g} | **{e}** |" for a, b, c, d, e in summary) + "\n")
    open(os.path.join(OUT, "REPRODUCTION_CHECK.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:3]))


# ------------------------------------------------------------------------------------------------
def fragments():
    rows = []
    for r in RUNS:
        scale = r.split("_")[0]
        cfg = SCALES[scale]; sec = cfg["sec"]
        days, _ = load_scale(scale)
        eps = load_episodes(scale, days)
        frag = eps[~eps.main].sort_values("start_time").reset_index(drop=True)
        frag["fragment_id"] = np.arange(1, len(frag) + 1)
        near_bins = int(10 * 60 / sec)
        d = os.path.join(OUT, r)
        ops = pd.read_csv(os.path.join(d, "operating_points.csv"))
        per = pd.read_csv(os.path.join(d, "per_episode.csv"))
        per = per[per["main"].astype(str) == "False"]
        alarms = np.load(os.path.join(d, "alarms.npz"))
        for m in ops.method.unique():
            fa = ops[ops.method == m].groupby("target_fa").fa_per_hour.mean()
            ok = [t for t in fa.index if fa[t] <= 1.0 + 1e-9]
            for _, f in frag.iterrows():
                base = dict(run=r, method=m, fragment_id=int(f.fragment_id), day=f.day, label=f.label,
                            flows=int(f.flows))
                if not ok:
                    rows.append({**base, "detected": "n/r", "delay_s": "n/r", "near_main_episode": "n/r",
                                 "target_fa": "n/r", "fa_per_hour": "n/r", "seeds": ""}); continue
                t = max(ok)
                q = per[(per.method == m) & (per.target_fa == t) & (per.day == f.day) & (per.s == f.s)]
                det_seeds = q[q.detected.astype(str) == "True"]
                detected = len(det_seeds) / max(len(q), 1) >= 0.5
                delay = float(det_seeds.delay_s.median()) if detected else np.nan
                # near a main episode: first alarm inside the fragment window, per detecting seed
                lo, hi = max(0, f.s - cfg["pre_tol"]), f.e + cfg["grace"]
                mains = eps[(eps.day == f.day) & eps.main]
                near = []
                skey = lambda s: "None" if pd.isna(s) else str(int(s))     # alarms.npz seed key
                qsk = q.seed.map(skey)
                for sk in qsk.unique() if detected else []:
                    A = alarms[f"{m}|{sk}|{f.day}|{t:g}"]
                    hit = A[(A >= lo) & (A <= hi)]
                    if not len(q[(qsk == sk) & (q.detected.astype(str) == "True")]) or not len(hit):
                        continue
                    a = int(hit[0])
                    dist = [max(0, (me.s - cfg["pre_tol"]) - a, a - (me.e + cfg["grace"])) for _, me in mains.iterrows()]
                    near.append(bool(dist) and min(dist) <= near_bins)
                rows.append({**base, "detected": bool(detected), "delay_s": delay,
                             "near_main_episode": (sum(near) / len(near) >= 0.5) if near else (False if detected else np.nan),
                             "target_fa": t, "fa_per_hour": round(float(fa[t]), 4), "seeds": len(q)})
        print(f"fragments {r}", flush=True)
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(OUT, "fragment_detections.csv"), index=False)
    print(f"fragment_detections.csv: {len(T)} rows")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["summaries", "repro", "fragments"]
    for s in steps:
        {"summaries": summaries, "repro": repro, "fragments": fragments}[s]()
