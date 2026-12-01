"""Driver for the 27-episode CV reruns (PROMPT_rescore_27_episodes.md §7).

Runs the chains below with at most --parallel chains at a time (longest first), each command as
  .venv/bin/python src/run_cv.py <args> --episodes all --outdir cv27 --cores <cores>
with its log in results/cv27/logs/<name>.log.  After a run's chain finishes it runs
src/check_cv27.py <run> (output in logs/<run>.check.txt) and applies the §6/§7 rules:
  * deterministic mismatch  -> STOP: no new chains are started (running ones finish), STOP file written
  * torch FAIL              -> rerun only the torch methods with --threads 2, then --threads 4 (--only);
                               keep the first that passes; if none passes -> STOP
  * crash (exit != 0)       -> rerun only the missing methods once (--only); same crash again -> STOP
State (start/end/exit/check of every step) goes to logs/driver_state.json, events to logs/driver.log.
Usage (from After Mid Eval/):  .venv/bin/python scripts/run_cv27_all.py [--parallel 3] [--pause 0]
                                [--cores 0-11] [--runs 7,1,2,3,4,6]
"""
import os, sys, json, time, argparse, subprocess, threading
import pandas as pd

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PROJ, ".venv", "bin", "python")
OUT = os.path.join(PROJ, "results", "cv27")
LOGS = os.path.join(OUT, "logs")
REF = os.path.join(PROJ, "results", "cv")

# (chain id, run folder, [(step name, run_cv args)])   -- order = launch order (longest first)
CHAINS = {
    "7": ("pcap1_static_lodo", [
        ("pcap1_static_lodo__7a", ["pcap1", "static", "lodo", "--no-lstm", "--skip", "NUNC-Local", "--n_h", "20",
                                   "--threads", "3"]),
        ("pcap1_static_lodo__7b", ["pcap1", "static", "lodo", "--seeds", "2", "--only",
                                   "LSTM-CUSUM,LSTM-Shiryaev-Roberts,LSTM-GLR-CUSUM,LSTM-Shewhart", "--n_h", "20",
                                   "--threads", "4"])]),
    "1": ("pcap10_static_lodo", [("pcap10_static_lodo", ["pcap10", "static", "lodo", "--seeds", "5", "--threads", "3"])]),
    "2": ("pcap10_adaptive_lodo", [("pcap10_adaptive_lodo", ["pcap10", "adaptive", "lodo", "--seeds", "5", "--threads", "3"])]),
    "3": ("pcap10_static_forward", [("pcap10_static_forward", ["pcap10", "static", "forward", "--seeds", "5", "--threads", "3"])]),
    "4": ("pcap10_adaptive_forward", [("pcap10_adaptive_forward", ["pcap10", "adaptive", "forward", "--seeds", "5", "--threads", "3"])]),
    "5": ("pcap60_static_lodo", [("pcap60_static_lodo", ["pcap60", "static", "lodo", "--seeds", "5", "--threads", "3"])]),
    "6": ("pcap60_adaptive_lodo", [("pcap60_adaptive_lodo", ["pcap60", "adaptive", "lodo", "--seeds", "5", "--threads", "3"])]),
}

lock = threading.Lock()
state = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "steps": [], "checks": {}, "stop": None}


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    with lock:
        print(line, flush=True)
        open(os.path.join(LOGS, "driver.log"), "a").write(line + "\n")
        json.dump(state, open(os.path.join(LOGS, "driver_state.json"), "w"), indent=1)


def is_torch(m):
    return m.startswith("LSTM-") or m.startswith("AE")


def run_step(name, args, cores, logname=None):
    cmd = [PY, "src/run_cv.py", *args, "--episodes", "all", "--outdir", "cv27", "--cores", cores]
    rec = dict(step=name, cmd=" ".join(cmd), start=time.strftime("%Y-%m-%d %H:%M:%S"))
    with lock:
        state["steps"].append(rec)
    log(f"START {name}: {' '.join(cmd)}")
    t0 = time.time()
    with open(os.path.join(LOGS, (logname or name) + ".log"), "a") as fh:
        rc = subprocess.run(cmd, cwd=PROJ, stdout=fh, stderr=subprocess.STDOUT).returncode
    rec.update(end=time.strftime("%Y-%m-%d %H:%M:%S"), minutes=round((time.time() - t0) / 60, 1), exit=rc)
    log(f"END   {name}: exit {rc}, {rec['minutes']} min")
    return rc


def missing_methods(run, expected):
    p = os.path.join(OUT, run, "operating_points.csv")
    if not os.path.exists(p):
        return sorted(expected)
    new = pd.read_csv(p)
    ref = pd.read_csv(os.path.join(REF, run, "operating_points.csv"))
    miss = []
    for m in expected:
        if len(new[new.method == m]) < len(ref[ref.method == m]):
            miss.append(m)
    return miss


def run_with_crash_rule(name, args, run, expected, cores):
    rc = run_step(name, args, cores)
    if rc == 0:
        return True
    miss = missing_methods(run, expected)
    log(f"CRASH {name}: missing methods {miss}; rerunning them once with --only")
    a = [x for x in args]
    if "--only" in a:
        i = a.index("--only"); del a[i:i + 2]
    if "--skip" in a:
        i = a.index("--skip"); del a[i:i + 2]
    if "--no-lstm" in a and any(m.startswith("LSTM-") for m in miss):
        a.remove("--no-lstm")
    rc = run_step(name + "__retry", a + ["--only", ",".join(miss)], cores, logname=name)
    if rc != 0:
        state["stop"] = f"same crash twice in {name}"
        log(f"STOP: {state['stop']}")
        return False
    return True


def check(run):
    r = subprocess.run([PY, "src/check_cv27.py", run], cwd=PROJ, capture_output=True, text=True)
    open(os.path.join(LOGS, f"{run}.check.txt"), "a").write(r.stdout + r.stderr + "\n")
    det = "PASS" if "DETERMINISTIC: PASS" in r.stdout else "FAIL"
    torch_st = next((ln.split(":")[1].strip() for ln in r.stdout.splitlines() if ln.startswith("TORCH:")), "FAIL")
    return det, torch_st


def torch_retry_args(steps):
    """base args of the run for an --only rerun of its torch methods (seeds / n_h kept, no --skip/--no-lstm)."""
    base = steps[-1][1] if len(steps) > 1 else steps[0][1]
    a = []
    skip_next = False
    for i, x in enumerate(base):
        if skip_next:
            skip_next = False; continue
        if x in ("--only", "--skip", "--threads"):
            skip_next = True; continue
        if x == "--no-lstm":
            continue
        a.append(x)
    return a


def chain(cid, cores):
    run, steps = CHAINS[cid]
    ref_methods = list(dict.fromkeys(pd.read_csv(os.path.join(REF, run, "operating_points.csv")).method))
    for name, args in steps:
        if state["stop"]:
            log(f"SKIP {name}: stopped ({state['stop']})"); return
        if "--only" in args:
            expected = args[args.index("--only") + 1].split(",")
        elif "--no-lstm" in args:
            expected = [m for m in ref_methods if not m.startswith("LSTM-")]
        else:
            expected = ref_methods
        if not run_with_crash_rule(name, args, run, expected, cores):
            return
    det, ts = check(run)
    state["checks"][run] = dict(deterministic=det, torch=ts, threads="as run")
    log(f"CHECK {run}: deterministic {det}, torch {ts}")
    if det != "PASS":
        state["stop"] = f"deterministic mismatch in {run}"
        log(f"STOP: {state['stop']}"); return
    if ts == "FAIL":
        torch_methods = [m for m in ref_methods if is_torch(m)]
        for t in ("2", "4"):
            a = torch_retry_args(steps) + ["--only", ",".join(torch_methods), "--threads", t]
            if run_step(f"{run}__torch_threads{t}", a, cores, logname=f"{run}__torch_retry") != 0:
                continue
            det, ts = check(run)
            state["checks"][run] = dict(deterministic=det, torch=ts, threads=f"torch rerun --threads {t}")
            log(f"CHECK {run} after torch rerun --threads {t}: deterministic {det}, torch {ts}")
            if ts != "FAIL":
                return
        state["stop"] = f"torch FAIL after both thread retries in {run}"
        log(f"STOP: {state['stop']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--pause", type=int, default=0, help="seconds to wait before each new chain")
    ap.add_argument("--cores", default="0-11")
    ap.add_argument("--runs", default="7,1,2,3,4,6", help="chain ids in launch order")
    a = ap.parse_args()
    os.makedirs(LOGS, exist_ok=True)
    order = a.runs.split(",")
    log(f"driver start: chains {order}, parallel {a.parallel}, pause {a.pause}s, cores {a.cores}")
    threads = []
    for cid in order:
        while sum(t.is_alive() for t in threads) >= a.parallel:
            time.sleep(10)
        if state["stop"]:
            log(f"not starting chain {cid}: stopped ({state['stop']})"); continue
        if a.pause and threads:
            time.sleep(a.pause)
        t = threading.Thread(target=chain, args=(cid, a.cores), daemon=False)
        t.start(); threads.append(t)
    for t in threads:
        t.join()
    state["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    log(f"driver done; stop = {state['stop']}; checks = {state['checks']}")
    sys.exit(1 if state["stop"] else 0)


if __name__ == "__main__":
    main()
