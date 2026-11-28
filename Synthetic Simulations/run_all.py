"""Optional runner: all independent numbered experiments, with no extra source modules."""
import subprocess,sys
from pathlib import Path
base=Path(__file__).resolve().parent
order=['1_gaussian_eg1.py','2_gaussian_eg2.py','3_monte_carlo_arl.py',
       '5_gaussian_delay.py','4_kl_delay_verification.py','6_gaussian_glr_comparison.py',
       '7_poisson_network_example.py','8_poisson_detector_comparison.py','9_glr_window_tradeoff.py',
       '10_multi_regime_scenario.py']
for file in order:
    print(f'\n====== {file} ======',flush=True)
    subprocess.run([sys.executable,str(base/file)],check=True,cwd=str(base))
print('\nALL 5.1–5.7 EXPERIMENTS COMPLETED.',flush=True)
