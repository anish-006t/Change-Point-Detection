"""P1: CIC-IDS-2017 labelled flow CSVs -> per-bin feature streams + attack episode table.

Each flow is assigned to the bin of its START time (known when the flow begins -> causal for counts).
Timestamps: local time (ADT), day-first, 12-h clock without AM/PM (hour < 8 -> +12).
Most files have minute resolution, so the bin width is 60 s.

Outputs (in data/):
  bins_flow_60s.parquet   one row per (day, bin): feature counts + attack flow counts per label
  episodes_60s.csv        contiguous attack episodes (label, day, start_bin, end_bin, times)
"""
import glob, os, re
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = glob.glob(os.path.join(ROOT, "data", "raw", "TrafficLabelling*"))[0]
OUT = os.path.join(ROOT, "data")
BIN = 60  # seconds

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
USECOLS = ["Source IP", "Destination IP", "Destination Port", "Protocol", "Timestamp",
           "Total Fwd Packets", "Total Backward Packets", "Total Length of Fwd Packets",
           "Total Length of Bwd Packets", "SYN Flag Count", "FIN Flag Count", "RST Flag Count",
           "Label"]


def clean_label(s):
    s = str(s).replace("\x96", "-").replace("–", "-").strip()
    s = re.sub(r"\s+", " ", s)
    return s.replace("Web Attack - ", "Web-")


def parse_ts(ts):
    t = pd.to_datetime(ts, dayfirst=True, format="mixed")
    h = t.dt.hour
    t = t + pd.to_timedelta(np.where(h < 8, 12, 0), unit="h")
    return t


def load_file(path):
    df = pd.read_csv(path, encoding="latin1", low_memory=False, skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    df = df[USECOLS].dropna(subset=["Timestamp", "Label"])
    df["t"] = parse_ts(df["Timestamp"])
    df["Label"] = df["Label"].map(clean_label)
    return df.drop(columns=["Timestamp"])


def bin_day(df, day):
    t0 = df["t"].min().floor("h")
    df = df.copy()
    df["bin"] = ((df["t"] - t0).dt.total_seconds() // BIN).astype(int)
    pk = df["Total Fwd Packets"] + df["Total Backward Packets"]
    by = df["Total Length of Fwd Packets"] + df["Total Length of Bwd Packets"]
    df["pk"], df["by"] = pk, by
    df["small"] = (pk <= 2).astype(int)
    df["syn"] = (df["SYN Flag Count"] > 0).astype(int)
    df["fin"] = (df["FIN Flag Count"] > 0).astype(int)
    df["rst"] = (df["RST Flag Count"] > 0).astype(int)
    g = df.groupby("bin")
    feat = pd.DataFrame({
        "n_flows": g.size(),
        "n_packets": g["pk"].sum(),
        "n_bytes": g["by"].sum(),
        "n_syn": g["syn"].sum(),
        "n_fin": g["fin"].sum(),
        "n_rst": g["rst"].sum(),
        "uniq_src": g["Source IP"].nunique(),
        "uniq_dst": g["Destination IP"].nunique(),
        "uniq_dport": g["Destination Port"].nunique(),
        "n_small": g["small"].sum(),
    })
    nb = int(df["bin"].max()) + 1
    feat = feat.reindex(range(nb), fill_value=0)
    feat["syn_minus_fin"] = feat["n_syn"] - feat["n_fin"]
    feat["frac_small"] = feat["n_small"] / feat["n_flows"].clip(lower=1)
    feat["mean_pkt_per_flow"] = feat["n_packets"] / feat["n_flows"].clip(lower=1)
    att = df[df["Label"] != "BENIGN"]
    lab = att.groupby(["bin", "Label"]).size().unstack(fill_value=0)
    lab = lab.reindex(range(nb), fill_value=0)
    lab.columns = ["att_" + c for c in lab.columns]
    out = pd.concat([feat, lab], axis=1).fillna(0)
    out["n_attack_flows"] = lab.sum(axis=1) if lab.shape[1] else 0
    out.insert(0, "bin", range(nb))
    out.insert(0, "time", t0 + pd.to_timedelta(out["bin"] * BIN, unit="s"))
    out.insert(0, "day", day)
    return out.reset_index(drop=True)


def episodes(bins, gap=2, min_flows=1):
    rows = []
    for day, d in bins.groupby("day", sort=False):
        for c in [c for c in d.columns if c.startswith("att_")]:
            act = np.where(d[c].values >= min_flows)[0]
            if len(act) == 0:
                continue
            start = prev = act[0]
            for a in list(act[1:]) + [None]:
                if a is not None and a - prev <= gap + 1:
                    prev = a
                    continue
                seg = d.iloc[start:prev + 1]
                rows.append(dict(day=day, label=c[4:], start_bin=int(start), end_bin=int(prev),
                                 start_time=d["time"].iloc[start], end_time=d["time"].iloc[prev],
                                 duration_bins=int(prev - start + 1),
                                 attack_flows=int(seg[c].sum()),
                                 frac_attack_peak=float((seg[c] / seg["n_flows"].clip(lower=1)).max())))
                if a is not None:
                    start = prev = a
    return pd.DataFrame(rows)


def main():
    files = sorted(glob.glob(os.path.join(RAW, "*.csv")))
    per_day = {}
    for f in files:
        day = os.path.basename(f).split("-")[0]
        print("loading", os.path.basename(f))
        per_day.setdefault(day, []).append(load_file(f))
    allb = []
    for day in DAY_ORDER:
        df = pd.concat(per_day[day], ignore_index=True)
        b = bin_day(df, day)
        print(day, "bins", len(b), b["time"].min(), b["time"].max(), "attack flows", int(b["n_attack_flows"].sum()))
        allb.append(b)
    bins = pd.concat(allb, ignore_index=True).fillna(0)
    for c in bins.columns:
        if c.startswith("att_"):
            bins[c] = bins[c].astype(int)
    bins.to_parquet(os.path.join(OUT, "bins_flow_60s.parquet"))
    ep = episodes(bins)
    ep.to_csv(os.path.join(OUT, "episodes_60s.csv"), index=False)
    print(ep.to_string())


if __name__ == "__main__":
    main()
