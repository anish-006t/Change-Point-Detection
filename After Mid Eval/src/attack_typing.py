"""P8: after an alarm, WHICH kind of change is it?  M-ary detection of known 'signals' (Kay Lec 8).

Observation after the change: u_t = C^{-1/2}(z_t) (prewhitened, Lec 7).  Over a window of n bins
the sufficient statistic for the shift vector s is the window mean  s_hat = (1/n) sum u_t.
Hypotheses H_k: s = s_k (class signature, learned from other episodes).
  * min-distance receiver (white noise, equal priors):  k* = argmin ||s_hat - s_k||^2
  * MAP with coloured noise = LDA: prewhiten by the pooled within-class covariance, add ln P(H_k)
Classes = attack mechanism, plus a 'benign surge' class (largest benign excursions) -> the
viral-video-vs-attack question from the mid-eval.
Evaluation: leave-one-EPISODE-out (signatures never use the episode being classified).
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import load_scale, load_episodes, transform, RES
from detectors import Reference

MECH = {"DoS Hulk": "flood", "DDoS": "flood", "DoS GoldenEye": "flood",
        "PortScan": "scan",
        "FTP-Patator": "brute-force", "SSH-Patator": "brute-force", "Web-Brute Force": "brute-force",
        "Web-XSS": "brute-force",
        "DoS slowloris": "slow-DoS", "DoS Slowhttptest": "slow-DoS",
        "Bot": "stealthy", "Infiltration": "stealthy", "Heartbleed": "stealthy", "Web-Sql Injection": "stealthy"}
N = 5  # bins after onset used for the decision (window of the GLR estimate)


def windows(U, s, e, n=N, step=2):
    out = []
    for a in range(s, max(s + 1, e - n + 2), step):
        out.append(U[a:a + n].mean(0))
    return out


def main():
    days, cfg = load_scale("flow60")
    eps = load_episodes("flow60", days)
    X = {d: transform(df, cfg["feats"]) for d, df in days.items()}
    ref = Reference().fit(X["Monday"][: int(len(X["Monday"]) * 0.55)])
    U = {d: ref.u(x) for d, x in X.items()}
    rows = []
    for i, e in eps[eps.main].reset_index(drop=True).iterrows():
        for w in windows(U[e.day], e.s, e.e):
            rows.append(dict(ep=i, label=e.label, cls=MECH[e.label], v=w))
    # benign surges: the largest-norm benign windows on test days (outside any episode)
    for d in cfg["test_days"]:
        m = np.ones(len(U[d]), bool)
        for _, e in eps[eps.day == d].iterrows():
            m[max(0, e.s - 10):e.e + 10] = False
        norms = np.array([np.linalg.norm(U[d][a:a + N].mean(0)) if m[a:a + N].all() else -1
                          for a in range(len(U[d]) - N)])
        top = np.argsort(norms)[::-1]
        chosen = []
        for a in top:
            if norms[a] < 0 or len(chosen) >= 6:
                break
            if all(abs(a - c) > 3 * N for c in chosen):
                chosen.append(a)
        for j, a in enumerate(chosen):
            rows.append(dict(ep=f"benign-{d}-{j}", label="benign surge", cls="benign-surge", v=U[d][a:a + N].mean(0)))
    df = pd.DataFrame(rows)
    V = np.vstack(df.v.values)
    classes = sorted(df.cls.unique())
    res = []
    for ep in df.ep.unique():
        te = (df.ep == ep).values
        tr = ~te
        sig = {c: V[tr & (df.cls == c).values].mean(0) for c in classes if (tr & (df.cls == c).values).any()}
        pri = {c: (tr & (df.cls == c).values).mean() for c in sig}
        # pooled within-class covariance -> LDA (coloured-noise MAP)
        R = np.vstack([V[tr & (df.cls == c).values] - sig[c] for c in sig])
        Cw = np.cov(R.T) + 0.1 * np.eye(V.shape[1])
        Ci = np.linalg.inv(Cw)
        for v, true in zip(V[te], df.cls[te]):
            dmin = {c: np.sum((v - s) ** 2) for c, s in sig.items()}
            dlda = {c: 0.5 * (v - s) @ Ci @ (v - s) - np.log(pri[c]) for c, s in sig.items()}
            res.append(dict(ep=ep, true=true, mindist=min(dmin, key=dmin.get), map_lda=min(dlda, key=dlda.get)))
    r = pd.DataFrame(res)
    out = os.path.join(RES, "attack_typing"); os.makedirs(out, exist_ok=True)
    r.to_csv(os.path.join(out, "loo_predictions.csv"), index=False)
    # per-episode majority vote
    ep_vote = r.groupby("ep").agg(true=("true", "first"), mindist=("mindist", lambda s: s.mode()[0]),
                                  map_lda=("map_lda", lambda s: s.mode()[0]))
    ep_vote.to_csv(os.path.join(out, "per_episode_vote.csv"))
    summ = dict(window_acc_mindist=(r.true == r.mindist).mean(), window_acc_lda=(r.true == r.map_lda).mean(),
                episode_acc_mindist=(ep_vote.true == ep_vote.mindist).mean(),
                episode_acc_lda=(ep_vote.true == ep_vote.map_lda).mean(), n_windows=len(r), n_episodes=len(ep_vote))
    pd.Series(summ).to_csv(os.path.join(out, "summary.csv"))
    for col in ["mindist", "map_lda"]:
        cm = pd.crosstab(r.true, r[col], normalize="index").round(2)
        cm.to_csv(os.path.join(out, f"confusion_{col}.csv"))
        print(col); print(cm.to_string())
    print(pd.Series(summ).round(3).to_string())
    print(ep_vote.to_string())


if __name__ == "__main__":
    main()
