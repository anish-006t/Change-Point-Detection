"""P2: pcapng (CIC-IDS-2017, Mon-Fri) -> 1-s and 10-s packet-level feature streams.

A numba JIT scanner walks the Enhanced Packet Blocks of a memory-mapped pcapng file and
extracts (timestamp, wire length, IPv4 src/dst, protocol, TCP dst port, TCP flags).
Packets are then binned per second (local time = UTC - 3 h, ADT).  All features are causal:
they are known the moment the packets arrive.

Output: data/bins_pcap_1s.parquet, data/bins_pcap_10s.parquet  (day, time, bin, features...)
        data/pkts_<Day>.npz (raw per-packet arrays, cached)
"""
import glob, os, struct, sys, time
import numpy as np
import pandas as pd
from numba import njit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCAP_DIR = os.path.join(os.path.dirname(ROOT), "CIC-IDS-2017", "PCAPs")
OUT = os.path.join(ROOT, "data")
TZ_OFFSET_S = 3 * 3600  # ADT = UTC-3


def tsresol(path):
    """Read the first Interface Description Block and return the timestamp resolution (seconds per tick)."""
    with open(path, "rb") as f:
        hdr = f.read(1 << 16)
    off = 0
    while off < len(hdr) - 12:
        btype, blen = struct.unpack_from("<II", hdr, off)
        if btype == 1:  # IDB
            linktype = struct.unpack_from("<H", hdr, off + 8)[0]
            o = off + 16
            res = 1e-6
            while o < off + blen - 4:
                code, ln = struct.unpack_from("<HH", hdr, o)
                if code == 0:
                    break
                if code == 9:
                    v = hdr[o + 4]
                    res = 2.0 ** -(v & 0x7F) if v & 0x80 else 10.0 ** -v
                o += 4 + ((ln + 3) // 4) * 4
            return linktype, res
        off += blen
    return 1, 1e-6


@njit(cache=True)
def count_epb(buf):
    n = buf.shape[0]
    off = 0
    c = 0
    while off + 12 <= n:
        btype = buf[off] | (buf[off + 1] << 8) | (buf[off + 2] << 16) | (np.uint32(buf[off + 3]) << 24)
        blen = buf[off + 4] | (buf[off + 5] << 8) | (buf[off + 6] << 16) | (np.uint32(buf[off + 7]) << 24)
        if blen < 12:
            break
        if btype == 6:
            c += 1
        off += blen
    return c


@njit(cache=True)
def u32(buf, o):
    return np.uint32(buf[o]) | (np.uint32(buf[o + 1]) << 8) | (np.uint32(buf[o + 2]) << 16) | (np.uint32(buf[o + 3]) << 24)


@njit(cache=True)
def be32(buf, o):
    return (np.uint32(buf[o]) << 24) | (np.uint32(buf[o + 1]) << 16) | (np.uint32(buf[o + 2]) << 8) | np.uint32(buf[o + 3])


@njit(cache=True)
def scan(buf, npk, ts, wlen, src, dst, proto, dport, flags):
    n = buf.shape[0]
    off = 0
    i = 0
    while off + 12 <= n and i < npk:
        btype = u32(buf, off)
        blen = u32(buf, off + 4)
        if blen < 12:
            break
        if btype == 6:
            hi = np.uint64(u32(buf, off + 12))
            lo = np.uint64(u32(buf, off + 16))
            ts[i] = np.int64((hi << np.uint64(32)) | lo)
            cap = u32(buf, off + 20)
            wlen[i] = u32(buf, off + 24)
            d = off + 28
            proto[i] = 0
            if cap >= 34:
                et = (np.uint32(buf[d + 12]) << 8) | buf[d + 13]
                l2 = 14
                if et == 0x8100 and cap >= 38:
                    et = (np.uint32(buf[d + 16]) << 8) | buf[d + 17]
                    l2 = 18
                if et == 0x0800:
                    ip = d + l2
                    ihl = (buf[ip] & 0x0F) * 4
                    proto[i] = buf[ip + 9]
                    src[i] = be32(buf, ip + 12)
                    dst[i] = be32(buf, ip + 16)
                    l4 = ip + ihl
                    if (proto[i] == 6 or proto[i] == 17) and l4 + 4 <= d + cap:
                        dport[i] = (np.uint32(buf[l4 + 2]) << 8) | buf[l4 + 3]
                    if proto[i] == 6 and l4 + 14 <= d + cap:
                        flags[i] = buf[l4 + 13]
            i += 1
        off += blen
    return i


def extract(day):
    cache = os.path.join(OUT, f"pkts_{day}.npz")
    if os.path.exists(cache):
        return dict(np.load(cache))
    # file names differ in case (Wednesday-workingHours.pcap)
    hits = [f for f in glob.glob(os.path.join(PCAP_DIR, "*.pcap")) if os.path.basename(f).lower() == f"{day}-workinghours.pcap".lower()]
    if not hits:
        raise FileNotFoundError(f"no PCAP for {day} in {PCAP_DIR}")
    path = hits[0]
    linktype, res = tsresol(path)
    print(day, "linktype", linktype, "tsresol", res, flush=True)
    buf = np.memmap(path, dtype=np.uint8, mode="r")
    t = time.time()
    npk = count_epb(buf)
    print(day, "packets", npk, f"{time.time()-t:.1f}s", flush=True)
    ts = np.zeros(npk, np.int64); wlen = np.zeros(npk, np.uint32)
    src = np.zeros(npk, np.uint32); dst = np.zeros(npk, np.uint32)
    proto = np.zeros(npk, np.uint8); dport = np.zeros(npk, np.uint16); flags = np.zeros(npk, np.uint8)
    k = scan(buf, npk, ts, wlen, src, dst, proto, dport, flags)
    print(day, "scanned", k, f"{time.time()-t:.1f}s", flush=True)
    sec = (ts.astype(np.float64) * res).astype(np.int64) - TZ_OFFSET_S
    d = dict(sec=sec, wlen=wlen, src=src, dst=dst, proto=proto, dport=dport, flags=flags)
    np.savez(cache, **d)
    return d


def nuniq_per_bin(b, v, nb):
    key = (b.astype(np.int64) << 32) | v.astype(np.int64)
    u = np.unique(key)
    return np.bincount((u >> 32).astype(np.int64), minlength=nb)


def bin_day(day, d, width=1):
    sec = d["sec"]
    # keep working hours window (local 08:00 - 17:30)
    day0 = (np.median(sec) // 86400) * 86400
    lo, hi = day0 + 8 * 3600, day0 + 17 * 3600 + 1800
    m = (sec >= lo) & (sec < hi)
    sec = sec[m]; d = {k: v[m] for k, v in d.items() if k != "sec"}
    b = ((sec - lo) // width).astype(np.int64)
    nb = int((hi - lo) // width)
    fl = d["flags"].astype(np.int64)
    tcp = d["proto"] == 6
    syn = tcp & ((fl & 0x02) > 0) & ((fl & 0x10) == 0)  # SYN without ACK = connection attempt
    synack = tcp & ((fl & 0x12) == 0x12)
    fin = tcp & ((fl & 0x01) > 0)
    rst = tcp & ((fl & 0x04) > 0)
    bc = lambda w=None: np.bincount(b, weights=w, minlength=nb)[:nb]
    f = pd.DataFrame({
        "n_packets": bc(),
        "n_bytes": bc(d["wlen"].astype(np.float64)),
        "n_tcp": bc(tcp.astype(float)), "n_udp": bc((d["proto"] == 17).astype(float)),
        "n_syn": bc(syn.astype(float)), "n_synack": bc(synack.astype(float)),
        "n_fin": bc(fin.astype(float)), "n_rst": bc(rst.astype(float)),
        "uniq_src": nuniq_per_bin(b, d["src"], nb)[:nb],
        "uniq_dst": nuniq_per_bin(b, d["dst"], nb)[:nb],
        "uniq_dport": nuniq_per_bin(b, d["dport"], nb)[:nb],
    })
    f["syn_minus_fin"] = f["n_syn"] - f["n_fin"]
    f["mean_pkt_len"] = f["n_bytes"] / f["n_packets"].clip(lower=1)
    f.insert(0, "bin", np.arange(nb))
    f.insert(0, "time", pd.to_datetime(lo + f["bin"] * width, unit="s"))
    f.insert(0, "day", day)
    return f


ALL_DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")


def main(days=ALL_DAYS, widths=(1, 10)):
    """Bins every day in `days` and REWRITES the parquet files with exactly those days,
    so always pass the full set of days you want to keep."""
    out = {w: [] for w in widths}
    for day in days:
        d = extract(day)
        for w in widths:
            out[w].append(bin_day(day, d, width=w))
        del d
        print(day, "binned", flush=True)
    for w in widths:
        pd.concat(out[w], ignore_index=True).to_parquet(os.path.join(OUT, f"bins_pcap_{w}s.parquet"))


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ALL_DAYS)
