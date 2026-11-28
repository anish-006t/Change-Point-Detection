"""P4: online change-point detectors.

Every detector is causal: S[t] depends only on X[0..t].
Interface:   det.fit(Xref)            -- learn the benign reference (pre-change model)
             S = det.statistic(X)     -- statistic path, shape (T,)
Alarms are raised when S crosses a threshold h (see evaluate.py).

Inputs X are (T, d) arrays of *transformed* features (log1p counts).  The Reference class
standardises them with the benign mean/std (Gaussian model) and whitens with C^{-1/2}
(prewhitening / generalised matched filter, Kay Lec 7).
"""
import numpy as np
from numba import njit


# ----------------------------------------------------------------------------------------------
# Reference model (benign f0)
# ----------------------------------------------------------------------------------------------
class Reference:
    def __init__(self, ridge=1e-3):
        self.ridge = ridge

    def fit(self, X):
        X = np.asarray(X, float)
        self.mu = X.mean(0)
        self.sd = X.std(0) + 1e-6
        Z = (X - self.mu) / self.sd
        C = np.cov(Z.T) + self.ridge * np.eye(X.shape[1])
        w, V = np.linalg.eigh(C)
        self.W = V @ np.diag(1.0 / np.sqrt(np.maximum(w, 1e-6))) @ V.T  # C^{-1/2}
        self.Zref = Z
        self.Uref = Z @ self.W.T
        return self

    def z(self, X):
        return (np.asarray(X, float) - self.mu) / self.sd

    def u(self, X):
        return self.z(X) @ self.W.T


def _signed(Z, two_sided):
    """Charts to run: +z for every channel, -z only for two-sided channels (ratios).
    Count channels are monitored for INCREASES only (attacks add traffic)."""
    if two_sided is None:
        return np.hstack([Z, -Z])
    return np.hstack([Z, -Z[:, two_sided]])


class Detector:
    name = "base"
    multivariate = True
    two_sided = None   # boolean mask over channels; None -> all channels two-sided

    def fit(self, Xref):
        self.ref = Reference().fit(Xref)
        return self

    def statistic(self, X):
        raise NotImplementedError


# ----------------------------------------------------------------------------------------------
# numba kernels
# ----------------------------------------------------------------------------------------------
@njit(cache=True)
def _cusum(L):
    """L: (T, c) LLR increments; returns per-chart CUSUM paths."""
    T, c = L.shape
    W = np.zeros((T, c))
    w = np.zeros(c)
    for t in range(T):
        for j in range(c):
            w[j] = max(0.0, w[j] + L[t, j])
            W[t, j] = w[j]
    return W


@njit(cache=True)
def _sr_log(L, cap):
    """Shiryaev-Roberts in log domain: R_t = (1+R_{t-1}) exp(l_t).  Returns log R."""
    T, c = L.shape
    out = np.zeros((T, c))
    lr = np.full(c, -np.inf)
    for t in range(T):
        for j in range(c):
            a = lr[j]
            l1p = np.log1p(np.exp(a)) if a < 30 else a  # log(1+R)
            lr[j] = min(l1p + L[t, j], cap)
            out[t, j] = lr[j]
    return out


@njit(cache=True)
def _ewma(Z, lam):
    T, d = Z.shape
    E = np.zeros((T, d))
    e = np.zeros(d)
    for t in range(T):
        for j in range(d):
            e[j] = (1 - lam) * e[j] + lam * Z[t, j]
            E[t, j] = e[j]
    return E


@njit(cache=True)
def _np_cusum_adaptive(Z, beta, a, warm):
    """Non-parametric CUSUM (Wang-Zhang-Shin CPM / Tartakovsky): y_t = (x_t - m_t)/s - a,
    m_t = EWMA of past values, frozen while the statistic is > 0 (so the attack is not absorbed)."""
    T, d = Z.shape
    S = np.zeros((T, d))
    m = np.zeros(d)
    s = np.zeros(d)
    for j in range(d):
        m[j] = Z[:warm, j].mean()
    for t in range(T):
        for j in range(d):
            y = Z[t, j] - m[j] - a
            s[j] = max(0.0, s[j] + y)
            S[t, j] = s[j]
            if s[j] == 0.0:
                m[j] = (1 - beta) * m[j] + beta * Z[t, j]
    return S


@njit(cache=True)
def _cross_entropy(F):
    out = 0.0
    if F > 0 and F < 1:
        out = F * np.log(F) + (1 - F) * np.log(1 - F)
    return out


@njit(cache=True)
def _nunc_local(x, W, K, qref):
    """NUNC-Local (Austin, Romano, Eckley, Fearnhead 2023) on a univariate stream.
    At each t, use the last W points; for every split tau compare the ECDF of the two parts
    at K fixed quantiles (from the reference) with a binomial log-likelihood ratio.
    Returns max over splits of the cost (0 until W points are available)."""
    T = x.shape[0]
    S = np.zeros(T)
    for t in range(W - 1, T):
        win = x[t - W + 1:t + 1]
        # indicator matrix  I[i,k] = 1{x_i <= q_k}
        best = 0.0
        tot = np.zeros(K)
        for i in range(W):
            for k in range(K):
                if win[i] <= qref[k]:
                    tot[k] += 1
        pre = np.zeros(K)
        for tau in range(1, W):
            for k in range(K):
                if win[tau - 1] <= qref[k]:
                    pre[k] += 1
            c = 0.0
            for k in range(K):
                Fa = pre[k] / tau
                Fb = (tot[k] - pre[k]) / (W - tau)
                Ff = tot[k] / W
                c += tau * _cross_entropy(Fa) + (W - tau) * _cross_entropy(Fb) - W * _cross_entropy(Ff)
            if c > best:
                best = c
        S[t] = best
    return S


@njit(cache=True)
def _kcusum(U, Yref, sig2, delta, B, seed):
    """Kernel CUSUM (Flynn & Yoo 2019).  Update at every second sample with the MMD^2 linear-time
    estimate between the new pair (x_{n-1}, x_n) and B random reference pairs, minus delta."""
    np.random.seed(seed)
    T, d = U.shape
    n_ref = Yref.shape[0]
    S = np.zeros(T)
    z = 0.0
    for t in range(T):
        if t % 2 == 1:
            v = 0.0
            x1 = U[t - 1]
            x2 = U[t]
            kxx = np.exp(-np.sum((x1 - x2) ** 2) / (2 * sig2))
            for b in range(B):
                i = np.random.randint(n_ref)
                k = np.random.randint(n_ref)
                y1 = Yref[i]
                y2 = Yref[k]
                kyy = np.exp(-np.sum((y1 - y2) ** 2) / (2 * sig2))
                kxy = np.exp(-np.sum((x1 - y2) ** 2) / (2 * sig2))
                kyx = np.exp(-np.sum((x2 - y1) ** 2) / (2 * sig2))
                v += kxx + kyy - kxy - kyx
            v = v / B - delta
            z = max(0.0, z + v)
        S[t] = z
    return S


def _glr_window(C, w):
    """Gaussian GLR-CUSUM, window w, from prefix sums C (T+1, d) of unit-variance data.
    Returns (T, d) per-channel statistic max_l (C_t - C_{t-l})^2 / (2 l) -- two-sided."""
    T = C.shape[0] - 1
    out = np.zeros((T, C.shape[1]))
    for l in range(1, w + 1):
        seg = C[l:] - C[:-l]                # sums over windows ending at t (index t = l-1 .. T-1)
        val = seg ** 2 / (2 * l)
        np.maximum(out[l - 1:], val, out=out[l - 1:])
    return out


# ----------------------------------------------------------------------------------------------
# Detectors
# ----------------------------------------------------------------------------------------------
class Shewhart(Detector):
    """Per-bin Neyman-Pearson test: largest |z| over channels (no memory)."""
    name = "Shewhart"

    def statistic(self, X):
        return _signed(self.ref.z(X), self.two_sided).max(1)


class CusumGauss(Detector):
    """Two-sided multi-chart Gaussian CUSUM with a designed shift delta (in benign sd units).
    channels=None -> all channels (multi-chart, Tartakovsky 2006); else a list of indices."""

    def __init__(self, delta=1.0, channels=None, name=None):
        self.delta, self.channels = delta, channels
        self.name = name or ("CUSUM" if channels is None else "CUSUM-1ch")

    def statistic(self, X):
        Z = _signed(self.ref.z(X), self.two_sided)
        d = self.delta
        return _cusum(d * Z - d * d / 2).max(1)


class CusumPoisson(Detector):
    """Poisson CUSUM on raw count channels (rate lambda0 -> rho*lambda0), multi-chart.
    Needs X_counts (untransformed) -> pass expm1 of the log1p features."""
    name = "CUSUM-Poisson"

    def __init__(self, rho=1.5, channels=None):
        self.rho, self.channels = rho, channels

    def fit(self, Xref):
        Xc = np.expm1(np.asarray(Xref, float))
        if self.channels is not None:
            Xc = Xc[:, self.channels]
        self.lam0 = Xc.mean(0) + 1e-3
        return self

    def statistic(self, X):
        Xc = np.expm1(np.asarray(X, float))
        if self.channels is not None:
            Xc = Xc[:, self.channels]
        l0, l1 = self.lam0, self.rho * self.lam0
        L = Xc * np.log(l1 / l0) - (l1 - l0)
        return _cusum(L).max(1)


class GLRGauss(Detector):
    """Window-limited Gaussian GLR-CUSUM per channel (unknown shift size and sign), max over channels."""

    def __init__(self, window=30, name=None):
        self.window = window
        self.name = name or "GLR-CUSUM"

    def statistic(self, X):
        Z = _signed(self.ref.z(X), self.two_sided)
        C = np.vstack([np.zeros((1, Z.shape[1])), np.cumsum(Z, 0)])
        # one-sided GLR: only windows whose mean moved in the monitored direction count
        S = np.zeros(len(Z))
        for l in range(1, self.window + 1):
            seg = C[l:] - C[:-l]
            val = np.where(seg > 0, seg ** 2 / (2 * l), 0.0).max(1)
            np.maximum(S[l - 1:], val, out=S[l - 1:])
        return S


class MVGLR(Detector):
    """Multivariate GLR / generalised matched filter: prewhiten with C^{-1/2} (Kay Lec 7),
    then GLR for an unknown mean-shift vector s:  max_l ||sum_{t-l+1..t} u||^2 / (2l)
    (= Hotelling-type statistic; for known s it is the GMF  x^T C^{-1} s)."""
    name = "MV-GLR (GMF)"

    def __init__(self, window=30):
        self.window = window

    def statistic(self, X):
        U = self.ref.u(X)
        C = np.vstack([np.zeros((1, U.shape[1])), np.cumsum(U, 0)])
        T = U.shape[0]
        out = np.zeros(T)
        for l in range(1, self.window + 1):
            seg = C[l:] - C[:-l]
            val = (seg ** 2).sum(1) / (2 * l)
            np.maximum(out[l - 1:], val, out=out[l - 1:])
        return out


class ShiryaevRoberts(Detector):
    """Shiryaev-Roberts (Bayesian quickest detection with a flat/geometric prior limit), log R_t,
    same two-sided multi-chart Gaussian LLR as CUSUM."""
    name = "Shiryaev-Roberts"

    def __init__(self, delta=1.0):
        self.delta = delta

    def statistic(self, X):
        Z = _signed(self.ref.z(X), self.two_sided)
        d = self.delta
        return _sr_log(d * Z - d * d / 2, 700.0).max(1)


class NPCusum(Detector):
    """Non-parametric CUSUM with adaptive baseline (Wang, Zhang & Shin 2004 CPM; Tartakovsky 2006)."""
    name = "NP-CUSUM (adaptive)"

    def __init__(self, a=0.5, beta=0.02, warm=10):
        self.a, self.beta, self.warm = a, beta, warm

    def statistic(self, X):
        Zs = _signed(self.ref.z(X), self.two_sided)
        return _np_cusum_adaptive(Zs, self.beta, self.a, self.warm).max(1)


class BinaryCusum(Detector):
    """Binary-quantised CUSUM (Tartakovsky 2006): b_t = 1{z_t beyond the benign q-quantile};
    Bernoulli LLR p0 -> p1.  Robust to heavy tails / wrong Gaussian model."""
    name = "Binary-CUSUM"

    def __init__(self, q=0.95, p1=0.4):
        self.q, self.p1 = q, p1

    def fit(self, Xref):
        super().fit(Xref)
        Z = self.ref.Zref
        self.hi = np.quantile(Z, self.q, axis=0)
        self.lo = np.quantile(Z, 1 - self.q, axis=0)
        return self

    def statistic(self, X):
        Z = self.ref.z(X)
        lo_part = (Z < self.lo) if self.two_sided is None else (Z < self.lo)[:, self.two_sided]
        B = np.hstack([(Z > self.hi), lo_part]).astype(float)
        p0, p1 = 1 - self.q, self.p1
        L = B * np.log(p1 / p0) + (1 - B) * np.log((1 - p1) / (1 - p0))
        return _cusum(L).max(1)


class EWMA(Detector):
    """EWMA control chart per channel, normalised by its stationary sd; max |.| over channels."""
    name = "EWMA"

    def __init__(self, lam=0.1):
        self.lam = lam

    def statistic(self, X):
        E = _ewma(self.ref.z(X), self.lam)
        return _signed(E, self.two_sided).max(1) / np.sqrt(self.lam / (2 - self.lam))


class NEWMA(Detector):
    """NEWMA (Keriven, Garreau, Poli 2020): two EWMAs of random Fourier features with different
    forgetting factors; statistic = ||z_fast - z_slow||.  Model-free, O(m d) per sample."""
    name = "NEWMA"

    def __init__(self, lam_fast=0.2, lam_slow=0.05, m=300, seed=0):
        self.lf, self.ls, self.m, self.seed = lam_fast, lam_slow, m, seed

    def fit(self, Xref):
        super().fit(Xref)
        U = self.ref.Uref
        rng = np.random.default_rng(self.seed)
        idx = rng.choice(len(U), size=min(len(U), 1000), replace=False)
        D = np.sqrt(((U[idx, None, :] - U[None, idx, :]) ** 2).sum(-1))
        self.sigma = np.median(D[D > 0])
        d = U.shape[1]
        self.Wf = rng.normal(0, 1 / self.sigma, size=(d, self.m))
        self.bf = rng.uniform(0, 2 * np.pi, size=self.m)
        self.init = (np.sqrt(2 / self.m) * np.cos(U @ self.Wf + self.bf)).mean(0)
        return self

    def statistic(self, X):
        U = self.ref.u(X)
        P = np.sqrt(2 / self.m) * np.cos(U @ self.Wf + self.bf)
        init = self.init
        A = _ewma(P - init, self.lf)
        Bm = _ewma(P - init, self.ls)
        return np.sqrt(((A - Bm) ** 2).sum(1))


class KernelCusum(Detector):
    """Kernel CUSUM (Flynn & Yoo 2019) on whitened vectors; RBF bandwidth = median heuristic."""
    name = "Kernel-CUSUM"

    def __init__(self, delta_q=0.95, B=20, seed=0):
        self.delta_q, self.B, self.seed = delta_q, B, seed

    def fit(self, Xref):
        super().fit(Xref)
        U = self.ref.Uref
        rng = np.random.default_rng(self.seed)
        idx = rng.choice(len(U), size=min(len(U), 800), replace=False)
        D2 = ((U[idx, None, :] - U[None, idx, :]) ** 2).sum(-1)
        self.sig2 = np.median(D2[D2 > 0])
        # choose delta so that the benign increment has negative drift: a quantile of the
        # benign per-update increments (computed on the reference itself)
        n = (len(U) // 2) * 2
        v = []
        for t in range(1, n, 2):
            x1, x2 = U[t - 1], U[t]
            i, k = rng.integers(len(U), size=2)
            y1, y2 = U[i], U[k]
            kf = lambda a, b: np.exp(-((a - b) ** 2).sum() / (2 * self.sig2))
            v.append(kf(x1, x2) + kf(y1, y2) - kf(x1, y2) - kf(x2, y1))
        self.delta = max(1e-3, float(np.quantile(v, self.delta_q)) / np.sqrt(self.B))
        return self

    def statistic(self, X):
        return _kcusum(np.ascontiguousarray(self.ref.u(X)), np.ascontiguousarray(self.ref.Uref),
                       self.sig2, self.delta, self.B, self.seed)


class NUNC(Detector):
    """NUNC-Local, run on every channel (multi-chart) and maxed.  Quantiles fixed from benign
    reference (K ~ 4 log W as suggested by the paper)."""
    name = "NUNC-Local"

    def __init__(self, W=30, K=None):
        self.W = W
        self.K = K or max(4, int(round(4 * np.log(W))))

    def fit(self, Xref):
        super().fit(Xref)
        Z = self.ref.Zref
        probs = (np.arange(self.K) + 0.5) / self.K
        self.Q = np.quantile(Z, probs, axis=0)  # (K, d)
        return self

    def statistic(self, X):
        Z = self.ref.z(X)
        S = np.zeros(len(Z))
        for j in range(Z.shape[1]):
            S = np.maximum(S, _nunc_local(np.ascontiguousarray(Z[:, j]), self.W, self.K,
                                          np.ascontiguousarray(self.Q[:, j])))
        return S


class ScoreCusum(Detector):
    """Wrap any anomaly score s_t (e.g. from an ML model): standardise on the reference and run a
    one-sided CUSUM with drift k.  Used for the hybrid 'ML score + CUSUM' baseline."""

    def __init__(self, k=0.5, name="Score-CUSUM"):
        self.k, self.name = k, name

    def fit_scores(self, sref):
        self.m, self.s = np.mean(sref), np.std(sref) + 1e-9
        return self

    def statistic_scores(self, s):
        L = ((np.asarray(s) - self.m) / self.s - self.k)[:, None]
        return _cusum(L)[:, 0]


@njit(cache=True)
def _bocpd(Z, hazard, Rmax, k, mu0, kappa0, alpha0, beta0):
    """Bayesian Online Change-Point Detection (Adams & MacKay 2007), truncated at Rmax run lengths.
    One shared run length; independent Normal-Inverse-Gamma segment models per channel with a
    Student-t predictive.  Returns -log P(r_t > k | x_1..t) = -log(1 - P(change in the last k bins))
    for every t (r_t = time since last change), computed in log space (no saturation)."""
    T, d = Z.shape
    R = Rmax + 1
    logp = np.full(R, -np.inf)          # log P(r_{t-1} = r, x_{1:t-1}) normalised
    mu = np.empty((R, d)); ka = np.empty((R, d)); al = np.empty((R, d)); be = np.empty((R, d))
    for r in range(R):
        for j in range(d):
            mu[r, j] = mu0; ka[r, j] = kappa0; al[r, j] = alpha0; be[r, j] = beta0
    # start inside a long benign run (as a sensor that has been running): the last slot is an
    # absorbing "long run" whose NIG posterior is seeded with Rmax benign samples (mean 0, var 1)
    for j in range(d):
        ka[R - 1, j] = kappa0 + Rmax; al[R - 1, j] = alpha0 + 0.5 * Rmax; be[R - 1, j] = beta0 + 0.5 * Rmax
    logp[R - 1] = 0.0
    n_act = R                            # active run lengths 0..n_act-1
    out = np.zeros(T)
    lH, l1H = np.log(hazard), np.log(1.0 - hazard)
    pred = np.empty(R)
    newp = np.empty(R)
    for t in range(T):
        # predictive log-density of x_t under every active run length
        for r in range(n_act):
            s = 0.0
            for j in range(d):
                nu = 2.0 * al[r, j]
                sc2 = be[r, j] * (ka[r, j] + 1.0) / (al[r, j] * ka[r, j])
                zz = (Z[t, j] - mu[r, j]) ** 2 / (nu * sc2)
                s += (_lgamma((nu + 1.0) / 2.0) - _lgamma(nu / 2.0)
                      - 0.5 * np.log(nu * np.pi * sc2) - (nu + 1.0) / 2.0 * np.log1p(zz))
            pred[r] = s
        # change-point mass (to r=0) and growth (r -> r+1), with truncation at Rmax
        m = -np.inf
        for r in range(n_act):
            v = logp[r] + pred[r]
            if v > m:
                m = v
        cp = 0.0
        for r in range(n_act):
            cp += np.exp(logp[r] + pred[r] - m)
        newp[0] = m + np.log(cp) + lH
        n_new = min(n_act + 1, R)
        for r in range(1, n_new):
            newp[r] = logp[r - 1] + pred[r - 1] + l1H
        if n_act + 1 > R:                # fold the mass of the dropped longest run into the last slot
            a, b = newp[R - 1], logp[R - 1] + pred[R - 1] + l1H
            mx = max(a, b)
            newp[R - 1] = mx + np.log(np.exp(a - mx) + np.exp(b - mx))
        # normalise
        m = -np.inf
        for r in range(n_new):
            if newp[r] > m:
                m = newp[r]
        tot = 0.0
        for r in range(n_new):
            tot += np.exp(newp[r] - m)
        lz = m + np.log(tot)
        # statistic = -log P(r_t > k): computed in log space, so it never saturates
        mt = -np.inf
        for r in range(n_new):
            logp[r] = newp[r] - lz
            if r > k and logp[r] > mt:
                mt = logp[r]
        if mt == -np.inf:
            out[t] = 700.0
        else:
            tl = 0.0
            for r in range(k + 1, n_new):
                tl += np.exp(logp[r] - mt)
            out[t] = max(0.0, -(mt + np.log(tl)))
        # update NIG posteriors: run r+1 <- run r updated with x_t ; run 0 <- prior.
        # When truncated, the last slot is absorbing: it is updated from ITSELF with x_t.
        top = n_new - 1
        if n_act == R:
            for j in range(d):
                x = Z[t, j]
                mu_o, ka_o, al_o, be_o = mu[R - 1, j], ka[R - 1, j], al[R - 1, j], be[R - 1, j]
                mu[R - 1, j] = (ka_o * mu_o + x) / (ka_o + 1.0)
                ka[R - 1, j] = ka_o + 1.0
                al[R - 1, j] = al_o + 0.5
                be[R - 1, j] = be_o + ka_o * (x - mu_o) ** 2 / (2.0 * (ka_o + 1.0))
            top = R - 2
        for r in range(top, 0, -1):
            for j in range(d):
                x = Z[t, j]
                mu_o, ka_o, al_o, be_o = mu[r - 1, j], ka[r - 1, j], al[r - 1, j], be[r - 1, j]
                mu[r, j] = (ka_o * mu_o + x) / (ka_o + 1.0)
                ka[r, j] = ka_o + 1.0
                al[r, j] = al_o + 0.5
                be[r, j] = be_o + ka_o * (x - mu_o) ** 2 / (2.0 * (ka_o + 1.0))
        for j in range(d):
            mu[0, j] = mu0; ka[0, j] = kappa0; al[0, j] = alpha0; be[0, j] = beta0
        n_act = n_new
    return out


@njit(cache=True)
def _lgamma(x):
    """log Gamma(x) for x >= 0.5 (Lanczos, g=7); here x = nu/2 >= alpha0 >= 0.5 always."""
    g = 7.0
    c = (0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313,
         -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6,
         1.5056327351493116e-7)
    x -= 1.0
    a = c[0]
    tt = x + g + 0.5
    for i in range(1, 9):
        a += c[i] / (x + i)
    return 0.5 * np.log(2 * np.pi) + (x + 0.5) * np.log(tt) - tt + np.log(a)


class BOCPD(Detector):
    """BOCPD on standardised (or whitened) channels.  Statistic = -log(1 - P(r_t <= k)): the posterior
    probability that a change happened within the last k bins.  The variance prior is tight (inputs
    are standardised) so single outliers do not look like change points.  Gated so
    that one-sided (count) channels only alarm on INCREASES: the alarm is suppressed unless the
    recent k-bin mean of some monitored signed channel is positive."""
    name = "BOCPD"

    def __init__(self, lam=500, Rmax=300, k=50, prior=(0.0, 1.0, 10.0, 10.0)):
        self.lam, self.Rmax, self.k, self.prior = lam, Rmax, k, prior

    def statistic(self, X):
        Z = np.ascontiguousarray(self.ref.z(X))
        S = _bocpd(Z, 1.0 / self.lam, self.Rmax, self.k, *self.prior)
        Zs = _signed(Z, self.two_sided)
        c = np.vstack([np.zeros((1, Zs.shape[1])), np.cumsum(Zs, 0)])
        kk = self.k + 1
        rec = np.empty_like(Zs)
        rec[kk - 1:] = (c[kk:] - c[:-kk]) / kk
        for t in range(min(kk - 1, len(Zs))):
            rec[t] = c[t + 1] / (t + 1)
        gate = rec.max(1) > 0
        return np.where(gate, S, 0.0)


def default_detectors(scale="minute"):
    """Detector suite with windows/forgetting factors tuned to the time scale of a bin."""
    if scale == "minute":       # 60-s bins: windows of ~30 min
        w, W, lf, ls, lam = 30, 30, 0.2, 0.05, 0.2
    elif scale == "tensec":     # 10-s bins: windows of ~10 min
        w, W, lf, ls, lam = 60, 40, 0.15, 0.03, 0.1
    else:                       # 1-s bins: windows of ~2 min
        w, W, lf, ls, lam = 120, 60, 0.1, 0.01, 0.05
    return [
        Shewhart(),
        CusumGauss(delta=1.0),
        CusumPoisson(rho=1.5),
        GLRGauss(window=w),
        MVGLR(window=w),
        ShiryaevRoberts(delta=1.0),
        NPCusum(),
        BinaryCusum(),
        EWMA(lam=lam),
        NEWMA(lam_fast=lf, lam_slow=ls),
        KernelCusum(),
        NUNC(W=W),
    ]
