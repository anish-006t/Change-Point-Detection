"""N2: forecast-residual (prewhitening) front end for any detector.

ARWhitener  per-channel AR(p) model of benign traffic, fitted by least squares, order by BIC.
            transform(X) returns standardised one-step-ahead innovations
                r_t = (z_t - sum_i a_i z_{t-i}) / sigma_e,
            which are ~ white N(0,1) under the benign model (Kay Lec 6-7: the AR inverse filter is
            the whitening filter for coloured noise; the residuals are the innovations).
Prewhitened wrapper: Prewhitened(det, ARWhitener(p_max)) fits the whitener on the benign reference,
            then runs `det` unchanged on the innovations.  For a mean shift D starting at gamma the
            innovation mean becomes theta = D (1 - sum a_i) / sigma_e, so a Gaussian CUSUM on r_t is
            the exact CUSUM of the AR model.

Causal: r_t uses z_t, ..., z_{t-p} only.  Samples before the start of a stream are taken at the
benign mean (z = 0).
"""
import numpy as np


class ARWhitener:
    def __init__(self, p_max=5, p=None):
        self.p_max, self.p_fixed = p_max, p

    @staticmethod
    def _lagged(z, p):
        """Design matrix of lags 1..p (zero pre-history) and target, for one channel."""
        T = len(z)
        pad = np.concatenate([np.zeros(p), z])
        L = np.column_stack([pad[p - i:p - i + T] for i in range(1, p + 1)]) if p else np.zeros((T, 0))
        return L, z

    def fit(self, Xref):
        X = np.asarray(Xref, float)
        self.mu = X.mean(0)
        self.sd = X.std(0) + 1e-6
        Z = (X - self.mu) / self.sd
        d = Z.shape[1]
        self.coef, self.order, self.sig_e, self.bic = [], np.zeros(d, int), np.ones(d), []
        for j in range(d):
            z = Z[:, j]
            best = None
            orders = [self.p_fixed] if self.p_fixed is not None else range(0, self.p_max + 1)
            for p in orders:
                L, y = self._lagged(z, self.p_max if self.p_fixed is None else p)
                L = L[:, :p]
                # fit on samples with a full real history so every order uses the same rows
                rows = slice(self.p_max if self.p_fixed is None else p, None)
                A, y_ = L[rows], y[rows]
                a = np.linalg.lstsq(A, y_, rcond=None)[0] if p else np.zeros(0)
                res = y_ - A @ a
                s2 = max(res.var(), 1e-8)
                n = len(y_)
                bic = n * np.log(s2) + p * np.log(n)
                if best is None or bic < best[0]:
                    best = (bic, p, a, np.sqrt(s2))
            self.bic.append(best[0])
            self.order[j], self.sig_e[j] = best[1], best[3]
            self.coef.append(best[2])
        self.persistence = np.array([a.sum() if len(a) else 0.0 for a in self.coef])  # sum a_i
        return self

    def transform(self, X):
        Z = (np.asarray(X, float) - self.mu) / self.sd
        R = np.empty_like(Z)
        for j in range(Z.shape[1]):
            p, a = self.order[j], self.coef[j]
            if p == 0:
                R[:, j] = Z[:, j] / self.sig_e[j]
                continue
            L, y = self._lagged(Z[:, j], p)
            R[:, j] = (y - L @ a) / self.sig_e[j]
        return R

    def summary(self, names=None):
        names = names or [f"ch{j}" for j in range(len(self.order))]
        return [dict(channel=n, order=int(p), sum_a=float(s), sigma_e=float(e))
                for n, p, s, e in zip(names, self.order, self.persistence, self.sig_e)]


class Prewhitened:
    """Run any detector on AR innovations instead of the raw standardised features."""

    def __init__(self, det, whitener, prefix="AR-"):
        self.det, self.wh = det, whitener
        self.name = prefix + det.name

    # the benchmark sets `two_sided` on every detector after construction -> forward it
    @property
    def two_sided(self):
        return self.det.two_sided

    @two_sided.setter
    def two_sided(self, v):
        self.det.two_sided = v

    def set_day(self, d):
        getattr(self.wh, "set_day", lambda d: None)(d)
        getattr(self.det, "set_day", lambda d: None)(d)

    def fit(self, Xref):
        self.wh.fit(Xref)
        self.det.fit(self.wh.transform(Xref))
        return self

    def statistic(self, X):
        return self.det.statistic(self.wh.transform(X))


def check_causal(det, X, t=None, seed=0):
    """True if S[:t+1] is unchanged when every sample after t is replaced by noise."""
    rng = np.random.default_rng(seed)
    t = t if t is not None else len(X) // 2
    S1 = det.statistic(X)
    X2 = np.array(X, float, copy=True)
    X2[t + 1:] = rng.normal(size=X2[t + 1:].shape) * 5
    S2 = det.statistic(X2)
    return bool(np.allclose(S1[:t + 1], S2[:t + 1], equal_nan=True))
