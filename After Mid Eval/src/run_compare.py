"""N6 / plan_next_steps.md §6: LSTM-CUSUM (learned f0) vs classical detectors, identical protocol.

Every contestant goes through run_real.run(): same features, same reset-after-alarm streaming, same
threshold sweep, same Monday calibration, same scoring.  Only the model of benign traffic differs.

Regimes (applied to ALL contestants in a run):
  R1  fit on the Monday reference part (current protocol)        -> results/real/<scale>_<variant>_cmpR1/
  R2  benign-LODO: for test day d, fit on the attack-free bins of every OTHER day
                                                                  -> results/real/<scale>_<variant>_cmpR2/
R1 classical rows already exist in results/real/<scale>_<variant>/ (run_real.py); cmpR1 adds the
new contestants only.  R2 refits everything.

Usage: python src/run_compare.py <scale> <variant> <R1|R2> [--fast]
"""
import os, sys, copy, time, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from run_real import run
from detectors import (Shewhart, CusumGauss, CusumPoisson, GLRGauss, MVGLR, ShiryaevRoberts, NPCusum,
                       BinaryCusum, EWMA, NEWMA, KernelCusum, NUNC, BOCPD)
from forecast import ARWhitener, Prewhitened
from lstm_forecast import LSTMWhitener

# per-scale settings: GLR window w, AR p_max, LSTM context L, BOCPD (Rmax, k), EWMA lam, NUNC W, NEWMA
CFG = {60: dict(w=30, p=5, L=30, R=120, k=20, lam=0.2, W=30, nf=(0.2, 0.05)),
       10: dict(w=60, p=30, L=60, R=300, k=50, lam=0.1, W=40, nf=(0.15, 0.03)),
       1: dict(w=120, p=60, L=120, R=600, k=100, lam=0.05, W=60, nf=(0.1, 0.01))}


def benign_masks(X, eps, cfg):
    out = {}
    for d, Xd in X.items():
        m = np.ones(len(Xd), bool)
        for _, e in eps[eps.day == d].iterrows():
            m[max(0, e.s - cfg["pre_tol"]):min(len(Xd), e.e + cfg["grace"] + 1)] = False
        out[d] = m
    return out


class LODO:
    """Refit a detector, for each test day, on the benign bins of every other day."""

    def __init__(self, factory, benign_days):
        self.factory, self.bd = factory, benign_days
        self.name = factory().name
        self._ts, self.models, self.cur = None, {}, None

    @property
    def two_sided(self):
        return self._ts

    @two_sided.setter
    def two_sided(self, v):
        self._ts = v
        for m in self.models.values():
            m.two_sided = v

    def fit(self, Xref):
        self.set_day("Monday")
        return self

    def set_day(self, d):
        if d not in self.models:
            m = self.factory()
            m.two_sided = self._ts
            m.fit(np.vstack([X[msk] for dd, (X, msk) in self.bd.items() if dd != d]))
            self.models[d] = m
        self.cur = self.models[d]
        getattr(self.cur, "set_day", lambda d: None)(d)

    def statistic(self, X):
        return self.cur.statistic(X)


def contestants(regime, sec, benign_days, fast=False):
    c = CFG[sec]
    ar = lambda: ARWhitener(p_max=c["p"])
    # one shared LSTM whitener per regime: trained once per held-out day, reused by every wrapper
    lstm = LSTMWhitener(benign_days, regime="monday" if regime == "R1" else "lodo", L=c["L"],
                        epochs=25 if fast else 60, verbose=True)
    L = lambda det: Prewhitened(det, lstm, prefix="LSTM-")
    new = [  # factories of the NEW contestants (AR, BOCPD)
        lambda: Prewhitened(CusumGauss(1.0), ar()), lambda: Prewhitened(ShiryaevRoberts(1.0), ar()),
        lambda: Prewhitened(GLRGauss(c["w"]), ar()), lambda: Prewhitened(Shewhart(), ar()),
        lambda: Prewhitened(MVGLR(c["w"]), ar()),
        lambda: BOCPD(Rmax=c["R"], k=c["k"]),
        lambda: Prewhitened(BOCPD(Rmax=c["R"], k=c["k"]), ar()),
    ]
    classical = [
        lambda: Shewhart(), lambda: CusumGauss(1.0), lambda: CusumPoisson(1.5), lambda: GLRGauss(c["w"]),
        lambda: MVGLR(c["w"]), lambda: ShiryaevRoberts(1.0), lambda: NPCusum(), lambda: BinaryCusum(),
        lambda: EWMA(c["lam"]), lambda: KernelCusum(),
    ] + ([] if fast else [lambda: NEWMA(*c["nf"]), lambda: NUNC(W=c["W"])])
    # ML contestants: learned benign model -> classical tests.  'LSTM-Shewhart' = raw residual
    # threshold (the "just ML" ablation, no accumulation)
    ml = [L(CusumGauss(1.0)), L(ShiryaevRoberts(1.0)), L(GLRGauss(c["w"])), L(Shewhart())]
    if regime == "R1":
        return [f() for f in new] + ml
    return [LODO(f, benign_days) for f in classical + new] + ml


def main(scale, variant, regime, fast=False):
    t0 = time.time()

    def make(days, cfg, eps, X):
        m = benign_masks(X, eps, cfg)
        bd = {d: (X[d], m[d]) for d in X}
        return contestants(regime, cfg["sec"], bd, fast)

    ops = run(scale, variant, dets=make, tag=f"_cmp{regime}")
    print(f"done in {time.time() - t0:.0f}s")
    return ops


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(a[0] if a else "pcap10", a[1] if len(a) > 1 else "static", a[2] if len(a) > 2 else "R1",
         fast="--fast" in sys.argv)
