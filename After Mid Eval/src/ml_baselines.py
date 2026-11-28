"""P7: ML baselines (TA: baselines to compare against, not the proposed method).

Per-bin detectors (plug into the same streaming/reset protocol as the CPD methods):
  IsoForest        unsupervised, fit on Monday benign bins; score = anomaly score (memoryless)
  Autoencoder      unsupervised, MLP reconstruction error (memoryless)
  IsoForest+CUSUM  hybrid: CUSUM accumulates the standardised IF score (ML score as LLR proxy)
All per-bin ML models get causal context features (lags 1-2, rolling mean/max of last 5 bins).
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from detectors import Detector, Reference, _cusum
from sklearn.ensemble import IsolationForest


def context(X):
    X = np.asarray(X, float)
    pad = np.vstack([np.repeat(X[:1], 4, 0), X])
    l1, l2 = pad[3:-1], pad[2:-2]
    win = np.stack([pad[i:i + len(X)] for i in range(5)], 0)
    return np.hstack([X, l1, l2, win.mean(0), win.max(0)])


class IsoForestDet(Detector):
    name = "ML: IsolationForest"

    def fit(self, Xref):
        self.ref = Reference().fit(Xref)
        self.m = IsolationForest(n_estimators=300, random_state=0, n_jobs=-1).fit(context(self.ref.z(Xref)))
        return self

    def score(self, X):
        return -self.m.score_samples(context(self.ref.z(X)))

    def statistic(self, X):
        return self.score(X)


class AutoencoderDet(Detector):
    name = "ML: Autoencoder"

    def fit(self, Xref):
        import torch
        torch.manual_seed(0)
        self.ref = Reference().fit(Xref)
        Z = torch.tensor(context(self.ref.z(Xref)), dtype=torch.float32)
        d = Z.shape[1]
        self.net = torch.nn.Sequential(torch.nn.Linear(d, 32), torch.nn.ReLU(), torch.nn.Linear(32, 6),
                                       torch.nn.ReLU(), torch.nn.Linear(6, 32), torch.nn.ReLU(), torch.nn.Linear(32, d))
        opt = torch.optim.Adam(self.net.parameters(), 1e-3, weight_decay=1e-5)
        for ep in range(400 if len(Z) < 5000 else 40):
            perm = torch.randperm(len(Z))
            for i in range(0, len(Z), 256):
                b = Z[perm[i:i + 256]]
                loss = ((self.net(b) - b) ** 2).mean()
                opt.zero_grad(); loss.backward(); opt.step()
        return self

    def statistic(self, X):
        import torch
        with torch.no_grad():
            Z = torch.tensor(context(self.ref.z(X)), dtype=torch.float32)
            return ((self.net(Z) - Z) ** 2).mean(1).numpy()


class ScoreCusumDet(Detector):
    """Hybrid: CUSUM on a standardised ML anomaly score  (W = max(0, W + s~ - k))."""

    def __init__(self, base, k=1.0):
        self.base, self.k = base, k
        self.name = base.name + " + CUSUM"

    def fit(self, Xref):
        self.base.fit(Xref)
        s = self.base.statistic(Xref)
        self.mu, self.sd = np.median(s), (np.quantile(s, 0.84) - np.quantile(s, 0.16)) / 2 + 1e-9
        return self

    def statistic(self, X):
        s = (self.base.statistic(X) - self.mu) / self.sd
        return _cusum((s - self.k)[:, None])[:, 0]


def bin_labels(days, eps):
    """1 inside main episodes, -1 inside minor episodes, 0 benign (used to mask attack bins out of training)."""
    lab = {}
    for d, df in days.items():
        y = np.zeros(len(df), int)
        for _, e in eps[eps.day == d].iterrows():
            y[e.s:e.e + 1] = 1 if e.main else -1
        lab[d] = y
    return lab
