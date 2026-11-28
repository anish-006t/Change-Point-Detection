# Data guide — using CIC-IDS-2017 in this project

This guide is for anyone who wants to run new experiments on the data. It covers:
- what the raw dataset contains and where it goes;
- the time-binned files we derived from it, and how to load them;
- the rules that keep results comparable and free of leakage.

For results, see [`FINAL_SUMMARY.md`](FINAL_SUMMARY.md). For commands, see [`README.md`](README.md).

---

## 1. The dataset in one paragraph

**CIC-IDS-2017** comes from the Canadian Institute for Cybersecurity. It is five working days
(Mon 3 Jul – Fri 7 Jul 2017) of traffic on a test network:
- **Monday** is benign only.
- **Tuesday to Friday** contain scheduled attacks: brute force, DoS/DDoS, Heartbleed, web attacks,
  infiltration, botnet and port scans.

It comes in two forms:
- **Raw packet captures (PCAP).** We build all our time series from these.
- **Flow CSVs,** made by the authors with CICFlowMeter, one row per flow with an attack label. We
  use these **only for the labels**.

---

## 2. Getting the raw data and where it goes

The raw data is **not in git** (about 52 GB). Download it from the CIC website (search
"CIC-IDS-2017") and lay it out next to this folder exactly like this:

```
SDET/
├── After Mid Eval/                      ← this project
└── CIC-IDS-2017/
    ├── PCAPs/                           49 GB
    │   ├── Monday-WorkingHours.pcap     (+ .md5)
    │   ├── Tuesday-WorkingHours.pcap
    │   ├── Wednesday-workingHours.pcap  ← lower-case "w" in the original file name
    │   ├── Thursday-WorkingHours.pcap
    │   └── Friday-WorkingHours.pcap
    └── CSVs/                            2.5 GB
        ├── GeneratedLabelledFlows/
        │   └── TrafficLabelling /       ← note the TRAILING SPACE in this folder name
        │       └── *.pcap_ISCX.csv      8 files: flows WITH IPs and timestamps (the ones we use)
        └── MachineLearningCSV/
            └── MachineLearningCVE/      same flows WITHOUT IPs and timestamps (not usable for time series)
```

Then:

1. **Verify the downloads:** `md5sum -c Monday-WorkingHours.md5` (and the same for each file).
2. **Copy the labelled CSVs into the project:** `data/raw/TrafficLabelling /` must hold the 8
   `*.pcap_ISCX.csv` files (trailing space kept). `src/data_flows.py` looks for
   `data/raw/TrafficLabelling*`.

**You only need the raw data to rebuild the binned files.** The binned files themselves (section 4)
are in git, so you can run every experiment without downloading anything.

---

## 3. Time conventions (the most common source of bugs)

- **All times are local test-bed time, ADT = UTC − 3 h.**
  - PCAP timestamps are UTC; `data_pcap.py` subtracts 3 h.
  - CSV timestamps are already local.
- **CSV timestamps are awkward.**
  - They are day-first (`3/7/2017 8:55`), on a 12-hour clock **without AM/PM**:
    `data_flows.py` adds 12 h when the hour is < 8.
  - Most have only minute resolution, which is why flow-based bins are 60 s.
- **The binned files cover 08:00:00–17:29:59 each day:** 9.5 h, i.e. 570 min, 3420 × 10 s or
  34 200 × 1 s bins per day. `load_scale()` trims each day to its first and last non-empty bin.

---

## 4. The derived files (in `data/`, tracked in git)

| file | rows | what it is | built by |
|---|---|---|---|
| `bins_pcap_1s.parquet` | 171 000 | packet features per 1-s bin, all 5 days | `src/data_pcap.py` |
| `bins_pcap_10s.parquet` | 17 100 | same, per 10-s bin | `src/data_pcap.py` |
| `bins_pcap_60s.parquet` | 2 850 | same, per 60-s bin | `src/data_pcap.py` |
| `episodes_60s.csv` | 27 | the attack episodes: ground truth | `src/data_flows.py` |
| `bins_flow_60s.parquet` | 2 722 | per-minute features from the flow CSVs, with per-label attack-flow counts | `src/data_flows.py` |

Not in git (large, rebuildable): `pkts_<Day>.npz` (per-packet arrays cached by `data_pcap.py`,
1.3 GB) and `raw/`.

### 4a. Packet bins: `bins_pcap_{1,10,60}s.parquet`. Use these.

Each row is one `(day, bin)`, with columns `day`, `time` (bin start, local), `bin` (index within
the day) and 13 features. Every feature is computed from packets that *arrived* in the bin, so they
are **causal**: known at the end of the bin.

| column | meaning |
|---|---|
| `n_packets`, `n_bytes` | packets and wire bytes in the bin |
| `n_tcp`, `n_udp` | packets by protocol |
| `n_syn`, `n_synack`, `n_fin`, `n_rst` | TCP packets with that flag pattern (`n_syn` = SYN without ACK) |
| `uniq_src`, `uniq_dst` | distinct source and destination IPv4 addresses |
| `uniq_dport` | distinct TCP destination ports |
| `syn_minus_fin` | `n_syn − n_fin`: half-open connection pressure |
| `mean_pkt_len` | mean packet length (0 for an empty bin) |

### 4b. Episodes: `episodes_60s.csv`

One row per contiguous run of attack flows of one label.

| column | meaning |
|---|---|
| `day`, `label` | attack type, as in the CSVs (web attacks renamed `Web-…`) |
| `start_time`, `end_time` | first and last minute containing attack flows (local) |
| `start_bin`, `end_bin`, `duration_bins` | the same, in 60-s bins |
| `attack_flows` | number of attack flows in the episode |
| `frac_attack_peak` | attack share of flows in the busiest minute (how "loud" it is) |

**The project scores only the 20 "main" episodes, those with `attack_flows ≥ 10`.** The other 7
are 1–7-flow fragments. They are kept out of scoring *and* out of the false-alarm count. The 20 main
episodes (local time):

| day | episodes |
|---|---|
| Tue | FTP-Patator 09:17–10:20 (7 937 flows) · SSH-Patator 14:09–15:11 (5 897) |
| Wed | DoS slowloris 09:48–10:11 (5 790) · Slowhttptest 10:15–10:37 (5 499) · Hulk 10:43–11:01 (230 928) · Hulk 11:06–11:07 (145) · GoldenEye 11:10–11:19 (10 293) · Heartbleed 15:12–15:32 (11) |
| Thu | Web Brute Force 09:15–10:00 (1 507) · XSS 10:15–10:35 (652) · SQL Injection 10:40–10:42 (21) · Infiltration 14:28–14:42 (16) · Infiltration 15:04–15:45 (18) |
| Fri | Bot 10:04–12:59 (1 964) · PortScan 13:52–14:00 (227), 14:14–14:16 (138), 14:51–14:56 (138 493), 15:08–15:13 (11 038), 15:21–15:23 (9 025) · DDoS 15:56–16:16 (128 027) |

### 4c. Flow bins: `bins_flow_60s.parquet`. Avoid them as features.

These are built from the CSVs: each flow is booked at its **start** minute with its **whole-flow**
totals. That is **look-ahead**: a bin "knows" packets that arrive later (on Wednesday, 71% of
packets are in flows longer than 60 s). They are kept for the mid-eval results only.

The `n_attack_flows` and `att_<label>` columns are **labels**. Never feed them to a detector.

---

## 5. Loading the data in code

Run from the `After Mid Eval/` folder, with the project venv.

```python
import sys; sys.path.insert(0, "src")
from common import load_scale, load_episodes, transform, adaptive_normalise, SCALES

days, cfg = load_scale("pcap10")          # "pcap1" | "pcap10" | "pcap60" | "flow60"
# days: {"Monday": DataFrame, ...}, each trimmed to its active period
# cfg:  bin seconds, feature list, scoring tolerances (see section 6)

X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
# transform: log1p on counts, signed log on syn_minus_fin -> (T, 13) float array per day

eps = load_episodes("pcap10", days)
# columns: day, label, s, e (bin indices into that day's array), flows, main (flows >= 10), start_time
main_eps = eps[eps.main]

# the "adaptive" input variant: minus a lagged rolling median / MAD baseline, days in calendar order
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
Xa = adaptive_normalise(X, order, cfg["sec"])
```

Plain pandas, without the helpers:

```python
import pandas as pd
b = pd.read_parquet("data/bins_pcap_10s.parquet")
wed = b[b.day == "Wednesday"].set_index("time")
ep = pd.read_csv("data/episodes_60s.csv", parse_dates=["start_time", "end_time"])
```

For a full experiment (splits, calibration, scoring, summaries), use `src/run_cv.py` rather than
re-implementing it. A new detector is a class with `fit(X_benign)` and `statistic(X)`, which
returns the detection statistic per bin. Add it to `classical_factories()` in `run_cv.py`; look
at `src/detectors.py` for examples.

---

## 6. Rules that keep results comparable

These are what every number in `FINAL_SUMMARY.md` follows. Keep them, or say clearly what you
changed.

1. **Split by whole days, never by random bins.**
   - Neighbouring bins are almost identical, and attacks last up to 3 h. A random 80:20 split of
     bins put 99.9% of test windows next to training data and made the error look 2.7× better.
   - Use leave-one-day-out: train on 4 days, test on the 5th. As a cross-check, use forward in
     time: train only on earlier days.
2. **Train and calibrate on benign time only.**
   - Mask attack bins plus a grace margin, and every model input window that touches them.
   - Labels may only tell you *where* attacks are, never be inputs.
3. **Fit everything on training days only:** normalisation, AR orders, thresholds.
   - Thresholds come from a 20% chunk of each training day, with a 10-min embargo on both sides.
4. **Compare methods at equal measured false alarms** (FA per benign hour on the test day), not at
   equal thresholds.
5. **Scoring, per scale** (from `SCALES` in `src/common.py`):

   | scale | bin | pre-tolerance | grace after end | alarm cooldown |
   |---|---|---|---|---|
   | pcap1 | 1 s | 60 bins (1 min) | 300 bins (5 min) | 60 bins |
   | pcap10 | 10 s | 6 bins (1 min) | 30 bins (5 min) | 6 bins |
   | pcap60 / flow60 | 60 s | 1 bin | 5 bins (5 min) | 5 bins |

   - An episode is detected if an alarm falls in `[start − pre_tol, end + grace]`.
   - Delay = alarm time − start, floored at 0.
   - Any other alarm, outside the minor fragments, is a false alarm.
6. **Check causality.** `check_causal()` in `src/forecast.py` verifies that a detector's output at time t doesn't
   change when data after t changes. Run it on any new detector.

---

## 7. Known pitfalls

- **Odd file and folder names:** `Wednesday-workingHours.pcap` (lower-case w) and the folder
  `TrafficLabelling ` (trailing space). Quote paths in the shell.
- **Monday has no attacks.** It is the only fully clean day, but it is quiet; thresholds
  calibrated on Monday alone are too low for the other days (see the forward split in
  `FINAL_SUMMARY.md` §6b).
- **Some attacks are tiny in volume:** Heartbleed (11 flows), Infiltration (16 and 18), SQL
  injection (21). Volume features barely see them.
- **The CIC-IDS-2017 labels have documented errors.** Published re-analyses of the dataset report
  mislabelled and artefact flows. Our episodes come from the original labels, so treat
  single-episode results with care.
- **Machine-specific setting:** `src/run_cv.py` pins itself to CPU cores 0–11, because cores
  12–13 on the laptop it was developed on are slow. Change the `sched_setaffinity` line in its
  `__main__` block on another machine.
- **Rebuild cost:** rebuilding the packet bins scans 49 GB of PCAPs (memory-mapped) and caches
  about 1.3 GB of per-packet `.npz` files. Later rebuilds reuse that cache.

---

## 8. Rebuilding the derived files

```bash
# 1-s and 10-s packet bins for all days (the CLI takes day names; default = all five)
.venv/bin/python src/data_pcap.py

# also the 60-s packet bins
.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import data_pcap; data_pcap.main(widths=(1, 10, 60))"

# flow bins + episode table (needs data/raw/TrafficLabelling */)
.venv/bin/python src/data_flows.py
```

`data_pcap.main(days, widths)` rewrites `bins_pcap_<w>s.parquet` with **exactly the days passed**.
Always rebuild with all five days unless you mean to drop some.

---

## 9. Ideas for further work with this data

- **Per-host or per-subnet streams** instead of whole-network totals. This would localise attacks
  and could reveal low-volume ones that totals hide.
- **Content or flow-shape features** (HTTP request rates, URL lengths, flow duration
  distributions). Needed for SQL injection and XSS, which no volume-based detector caught.
- **Benign variability:** more benign days would make threshold calibration much more reliable.
  The other CIC datasets (e.g. CSE-CIC-IDS2018) could serve as extra benign traffic.
- **The synthetic LSTM test (H1)** in `src/synthetic.py`, still open.
