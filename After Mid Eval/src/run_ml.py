"""Run the per-bin ML baselines through the same streaming protocol -> results/real/<scale>_<variant>_ml/"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from run_real import run
from ml_baselines import IsoForestDet, AutoencoderDet, ScoreCusumDet


def make(days, cfg, eps, X):
    return [IsoForestDet(), ScoreCusumDet(IsoForestDet()), AutoencoderDet(), ScoreCusumDet(AutoencoderDet())]


if __name__ == "__main__":
    scale = sys.argv[1] if len(sys.argv) > 1 else "flow60"
    for v in sys.argv[2:] or ["static"]:
        print("=====", scale, v, flush=True)
        run(scale, v, dets=make, tag="_ml")
