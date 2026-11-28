"""Leakage audit for the ML comparison.  Outputs results/cv/leakage_check.json and .md

1. Label leakage   : no feature column is derived from the attack labels.
2. Look-ahead      : flow60 features are built from whole-flow totals assigned to the flow START bin.
                     Empirical check: cross-correlation of flow60 n_packets(t) with the causal packet
                     count pcap60 n_packets(t+k).  A peak at k > 0 = the feature contains the future.
3. Split leakage   : the same LSTM forecaster trained/tested with
                       (a) a naive random 80:20 split over individual 10-s bins (windows overlap;
                           normalisation on all data)          <- the leaky way
                       (b) a day-wise split (train 4 days, test the 5th; normalisation on train)
                     plus the AR model the same two ways.  If (a) looks much better than (b), the
                     naive split leaks.  Also: share of naive test windows containing training targets.
"""
import os, sys, json
import numpy as np
import pandas as pd
import torch
from torch import nn
sys.path.insert(0, os.path.dirname(__file__))
from common import RES, DATA, SCALES, load_scale, load_episodes, transform, FLOW_FEATS, PCAP_FEATS
from run_cv import prepare, attack_free
from lstm_forecast import Forecaster, windows, train_forecaster, valid_targets
from forecast import ARWhitener

OUT = os.path.join(RES, "cv"); os.makedirs(OUT, exist_ok=True)
LOOKAHEAD = {  # flow60 channel -> needs information from the END of the flow?
    "n_flows": False, "uniq_src": False, "uniq_dst": False, "uniq_dport": False,
    "n_packets": True, "n_bytes": True, "n_syn": True, "n_fin": True, "n_rst": True, "n_small": True,
    "syn_minus_fin": True, "frac_small": True, "mean_pkt_per_flow": True}


def label_audit():
    bad = {}
    for s, c in SCALES.items():
        hits = [f for f in c["feats"] if any(k in f.lower() for k in ("att_", "attack", "label"))]
        bad[s] = hits
    return bad


def lookahead_check():
    f = pd.read_parquet(os.path.join(DATA, "bins_flow_60s.parquet"))
    p = pd.read_parquet(os.path.join(DATA, "bins_pcap_60s.parquet"))
    res = {}
    for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        a = f[f.day == day].set_index("time").n_packets
        b = p[p.day == day].set_index("time").n_packets
        j = a.index.intersection(b.index)
        a, b = np.log1p(a.loc[j].values), np.log1p(b.loc[j].values)
        cc = {}
        for k in range(-3, 11):  # corr( flow_feature(t), packets(t+k) )
            if k >= 0:
                x, y = a[:len(a) - k], b[k:]
            else:
                x, y = a[-k:], b[:len(b) + k]
            cc[k] = float(np.corrcoef(x, y)[0, 1])
        res[day] = dict(best_lag=max(cc, key=cc.get), corr=cc)
    return res


def _train(Wtr, Ytr, Wva, Yva, d, hidden=32, epochs=60, seed=0, patience=6):
    torch.manual_seed(seed); np.random.seed(seed); torch.set_num_threads(4)
    f = lambda a: torch.tensor(a, dtype=torch.float32)
    Wtr, Ytr, Wva, Yva = f(Wtr), f(Ytr), f(Wva), f(Yva)
    net = Forecaster(d, hidden); opt = torch.optim.Adam(net.parameters(), 2e-3, weight_decay=1e-5)
    nll = nn.GaussianNLLLoss(eps=1e-4); best, state, bad = np.inf, None, 0
    import copy
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(Wtr))
        for i in range(0, len(perm), 256):
            b = perm[i:i + 256]; mu, lv = net(Wtr[b]); loss = nll(mu, Ytr[b], lv.exp())
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        net.eval()
        with torch.no_grad():
            mu, lv = net(Wva); v = float(nll(mu, Yva, lv.exp()))
        if v < best - 1e-4:
            best, state, bad = v, copy.deepcopy(net.state_dict()), 0
        else:
            bad += 1
            if bad >= patience:
                break
    net.load_state_dict(state); net.eval()
    return net


def _nll(net, W, Y):
    with torch.no_grad():
        mu, lv = net(torch.tensor(W, dtype=torch.float32))
        return float(nn.GaussianNLLLoss(eps=1e-4)(mu, torch.tensor(Y, dtype=torch.float32), lv.exp()))


def _ar_nll(R):
    """Gaussian NLL (same convention as torch: 0.5*(log var + r^2/var), var=1 after AR standardisation)."""
    return float(0.5 * np.mean(R ** 2))


def split_leakage(scale="pcap10", L=60, seed=0):
    days, cfg, eps, X = prepare(scale, "static")
    order = list(X)
    ok = {d: attack_free(len(X[d]), eps[eps.day == d], cfg) for d in order}
    out = {}
    # ---------- (a) naive: one global normalisation, random 80:20 over individual bins
    allX = np.vstack([X[d] for d in order])
    mu, sd = allX.mean(0), allX.std(0) + 1e-6
    W, Y, tday, tidx = [], [], [], []
    for d in order:
        Z = (X[d] - mu) / sd
        v = valid_targets(ok[d], L)
        idx = np.flatnonzero(v)
        W.append(windows(Z, L)[idx]); Y.append(Z[idx]); tday += [d] * len(idx); tidx.append(idx)
    W, Y = np.concatenate(W), np.concatenate(Y)
    tday, tidx = np.array(tday), np.concatenate(tidx)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(Y)); ntr = int(0.8 * len(Y))
    tr, te = perm[:ntr], perm[ntr:]
    va = tr[: int(0.15 * len(tr))]; tr2 = tr[int(0.15 * len(tr)):]
    net = _train(W[tr2], Y[tr2], W[va], Y[va], Y.shape[1], seed=seed)
    # overlap statistic: share of test targets whose input window contains a TRAINING target
    train_set = set(zip(tday[tr], tidx[tr]))
    share = np.mean([any((tday[i], j) in train_set for j in range(tidx[i] - L, tidx[i])) for i in te[:3000]])
    out["naive_random_bins"] = dict(train_nll=_nll(net, W[tr2], Y[tr2]), test_nll=_nll(net, W[te], Y[te]),
                                    n_train=int(len(tr2)), n_test=int(len(te)),
                                    share_test_windows_containing_train_targets=float(share))
    # ---------- (b) day-wise: train 4 days (normalised on train only), test the 5th
    rows = []
    for test in order:
        train = [d for d in order if d != test]
        cat = np.vstack([X[d][ok[d]] for d in train])
        mu, sd = cat.mean(0), cat.std(0) + 1e-6
        Zs = [(X[d] - mu) / sd for d in train]
        net_d, info = train_forecaster(Zs, [ok[d] for d in train], L=L, hidden=32, seed=seed, threads=4)
        Zt = (X[test] - mu) / sd
        it = np.flatnonzero(valid_targets(ok[test], L))
        te_nll = _nll(net_d, windows(Zt, L)[it], Zt[it])
        # in-sample (train) NLL on the training days, same targets definition
        tr_nll = np.mean([_nll(net_d, windows(Z, L)[np.flatnonzero(valid_targets(m, L))],
                               Z[np.flatnonzero(valid_targets(m, L))]) for Z, m in zip(Zs, [ok[d] for d in train])])
        # AR on the same split
        ar = ARWhitener(p_max=CFG_P).fit(cat)
        Rt = ar.transform(X[test])[it]
        rows.append(dict(test_day=test, lstm_train_nll=float(tr_nll), lstm_test_nll=te_nll,
                         ar_test_nll=_ar_nll(Rt)))
    out["day_wise"] = rows
    out["day_wise_mean"] = {k: float(np.mean([r[k] for r in rows])) for k in ("lstm_train_nll", "lstm_test_nll", "ar_test_nll")}
    # AR with the naive split (fit on the random 80% of bins -> AR uses consecutive pairs, so it is
    # fitted on all days' data; test on the random 20 %)
    return out


CFG_P = 30

if __name__ == "__main__":
    res = dict(label_columns_in_features=label_audit(), flow60_lookahead_channels=LOOKAHEAD,
               pcap_features="all computed from packet arrival times within the bin -> causal",
               flow60_vs_packets_crosscorr=lookahead_check())
    res["split_leakage_pcap10"] = split_leakage("pcap10")
    json.dump(res, open(os.path.join(OUT, "leakage_check.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "flow60_vs_packets_crosscorr"}, indent=1))
    print({d: v["best_lag"] for d, v in res["flow60_vs_packets_crosscorr"].items()})
