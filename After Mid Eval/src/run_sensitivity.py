"""Design-parameter sensitivity on 60-s bins (static): CUSUM delta, GLR window, NUNC window, NEWMA lambdas."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from run_real import run
from detectors import CusumGauss, GLRGauss, NUNC, NEWMA

def make(days, cfg, eps, X):
    d = [CusumGauss(delta=x, name=f"CUSUM delta={x}") for x in (0.5, 1.0, 2.0, 3.0)]
    d += [GLRGauss(window=w, name=f"GLR w={w}") for w in (5, 15, 30, 60)]
    for W in (10, 30, 60):
        n = NUNC(W=W); n.name = f"NUNC W={W}"; d.append(n)
    for lf, ls in ((0.5, 0.1), (0.2, 0.05), (0.1, 0.02)):
        n = NEWMA(lam_fast=lf, lam_slow=ls); n.name = f"NEWMA {lf}/{ls}"; d.append(n)
    return d

if __name__ == "__main__":
    run("flow60", "static", dets=make, tag="_sens")
