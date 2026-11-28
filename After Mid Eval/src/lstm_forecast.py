"""N3: LSTM forecaster of BENIGN traffic -> standardised innovations -> any classical detector.

The ML model never sees attack labels as targets.  It learns the conditional benign density
    p(x_t | x_{t-L}, ..., x_{t-1}) = N(mu_t, diag(sigma_t^2))
with a Gaussian negative log-likelihood, and outputs innovations
    r_t = (x_t - mu_t) / sigma_t        (~ white N(0,1) if the learned model is right).
The DECISION is still a classical sequential test (CUSUM / SR / GLR) on r_t at a calibrated
false-alarm rate: ML estimates f0, detection theory makes the decision.

Leave-one-day-out (regime R2): for test day d the forecaster is trained on the benign bins of
every other day (bins inside or near an attack episode are masked out of the TARGETS and of the
INPUT windows).  Regime R1: trained on the Monday reference part only.

LSTMWhitener plugs into forecast.Prewhitened exactly like ARWhitener:
    Prewhitened(CusumGauss(), LSTMWhitener(...), prefix="LSTM-")
Causal: r_t uses x_{t-L..t} only; history before the start of a stream is the benign mean (0).
"""
import copy
import numpy as np
import torch
from torch import nn


class Forecaster(nn.Module):
    def __init__(self, d, hidden=48, layers=1, cell="lstm"):
        super().__init__()
        rnn = nn.LSTM if cell == "lstm" else nn.GRU
        self.rnn = rnn(d, hidden, num_layers=layers, batch_first=True)
        self.head = nn.Linear(hidden, 2 * d)
        self.d = d

    def forward(self, w):                    # w: (B, L, d) -> mu, logvar (B, d)
        h, _ = self.rnn(w)
        o = self.head(h[:, -1])
        mu, lv = o[:, :self.d], o[:, self.d:]
        return mu, lv.clamp(-6.0, 4.0)


def windows(Z, L):
    """(T, d) -> (T, L, d): window t holds Z[t-L..t-1] (zero-padded); target is Z[t]."""
    T, d = Z.shape
    pad = np.vstack([np.zeros((L, d)), Z])
    idx = np.arange(T)[:, None] + np.arange(L)[None, :]
    return pad[idx]


def valid_targets(mask_benign, L):
    """t is a training target iff x_t and its whole input window x_{t-L..t-1} are benign."""
    bad = np.concatenate([np.zeros(L, bool), ~mask_benign])
    c = np.concatenate([[0], np.cumsum(bad)])
    T = len(mask_benign)
    t = np.arange(T)
    win_bad = c[t + L + 1] - c[t]            # bad count over padded positions t .. t+L
    return win_bad == 0


def train_forecaster(Zs, masks, L=60, hidden=48, epochs=60, lr=2e-3, batch=256, patience=6,
                     seed=0, val_frac=0.15, threads=4, verbose=False, L_mask=None):
    """Zs: list of standardised (T_i, d) day arrays; masks: list of benign masks (T_i,).
    L_mask >= L: targets are those valid for a context of L_mask, so models with different L are
    trained and validated on exactly the same targets (fair hyperparameter selection)."""
    torch.manual_seed(seed); np.random.seed(seed)
    torch.set_num_threads(threads)
    Wtr, Ytr, Wva, Yva = [], [], [], []
    for Z, m in zip(Zs, masks):
        W, ok = windows(Z, L), valid_targets(m, max(L, L_mask or L))
        idx = np.flatnonzero(ok)
        cut = int(len(idx) * (1 - val_frac))  # last part of each day = validation (time order kept)
        Wtr.append(W[idx[:cut]]); Ytr.append(Z[idx[:cut]])
        Wva.append(W[idx[cut:]]); Yva.append(Z[idx[cut:]])
    f = lambda a: torch.tensor(np.concatenate(a), dtype=torch.float32)
    Wtr, Ytr, Wva, Yva = f(Wtr), f(Ytr), f(Wva), f(Yva)
    net = Forecaster(Zs[0].shape[1], hidden)
    opt = torch.optim.Adam(net.parameters(), lr, weight_decay=1e-5)
    nll = nn.GaussianNLLLoss(eps=1e-4)
    best, best_state, bad = np.inf, None, 0
    hist = []
    for ep in range(epochs):
        net.train()
        perm = torch.randperm(len(Wtr))
        for i in range(0, len(perm), batch):
            b = perm[i:i + batch]
            mu, lv = net(Wtr[b])
            loss = nll(mu, Ytr[b], lv.exp())
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        net.eval()
        with torch.no_grad():
            mu, lv = net(Wva)
            v = float(nll(mu, Yva, lv.exp()))
        hist.append(v)
        if verbose:
            print(f"  epoch {ep:3d}  val NLL {v:.4f}", flush=True)
        if v < best - 1e-4:
            best, best_state, bad = v, copy.deepcopy(net.state_dict()), 0
        else:
            bad += 1
            if bad >= patience:
                break
    net.load_state_dict(best_state)
    net.eval()
    return net, dict(val_nll=best, epochs=len(hist), n_train=len(Wtr), n_val=len(Wva))


class LSTMWhitener:
    """Per-day forecasters (LODO) or one Monday-only forecaster (R1).

    benign_days: {day: (X_transformed, benign_mask)} of every day available for training.
    regime 'lodo'  : model for day d trained on all other days' benign bins
           'monday': one model trained on `Xref` passed to fit() (all treated as benign)
           'all'   : one model trained on every (X, mask) in benign_days (used by run_cv.py,
                     which passes only the training segments of the current fold)
    """

    def __init__(self, benign_days=None, regime="lodo", L=60, hidden=48, seed=0, epochs=60, threads=4,
                 verbose=False, L_mask=None):
        self.L_mask = L_mask
        self.benign_days, self.regime = benign_days, regime
        self.L, self.hidden, self.seed, self.epochs, self.threads = L, hidden, seed, epochs, threads
        self.verbose = verbose
        self.models, self.info, self.day = {}, {}, None

    # standardisation of the inputs: benign mean/sd of the training data of each model
    def _train(self, key, Xs, masks):
        cat = np.vstack([X[m] for X, m in zip(Xs, masks)])
        mu, sd = cat.mean(0), cat.std(0) + 1e-6
        Zs = [(X - mu) / sd for X in Xs]
        net, info = train_forecaster(Zs, masks, L=self.L, hidden=self.hidden, epochs=self.epochs,
                                     seed=self.seed, threads=self.threads, verbose=self.verbose,
                                     L_mask=self.L_mask)
        self.models[key] = (net, mu, sd)
        self.info[key] = info
        if self.verbose:
            print(f"  LSTM[{key}] {info}", flush=True)

    def fit(self, Xref):
        if self.regime == "monday" and "monday" not in self.models:
            X = np.asarray(Xref, float)
            self._train("monday", [X], [np.ones(len(X), bool)])
        if self.regime == "all" and "all" not in self.models:   # train on every segment given
            keys = list(self.benign_days)
            self._train("all", [self.benign_days[k][0] for k in keys], [self.benign_days[k][1] for k in keys])
        return self

    def set_day(self, d):
        self.day = d
        if self.regime == "lodo" and d not in self.models:
            others = [k for k in self.benign_days if k != d]
            self._train(d, [self.benign_days[k][0] for k in others], [self.benign_days[k][1] for k in others])

    def _key(self):
        if self.regime in ("monday", "all"):
            return self.regime
        if self.day is None:
            self.set_day("Monday")
        return self.day

    def predict(self, X):
        net, mu, sd = self.models[self._key()]
        Z = (np.asarray(X, float) - mu) / sd
        out_mu, out_sd = np.empty_like(Z), np.empty_like(Z)
        with torch.no_grad():
            W_all = windows(Z, self.L)
            for i in range(0, len(Z), 4096):
                m, lv = net(torch.tensor(W_all[i:i + 4096], dtype=torch.float32))
                out_mu[i:i + 4096] = m.numpy(); out_sd[i:i + 4096] = np.exp(0.5 * lv.numpy())
        return Z, out_mu, out_sd

    def transform(self, X):
        Z, m, s = self.predict(X)
        return (Z - m) / s
