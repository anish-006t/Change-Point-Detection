"""Part 5.3: uncensored Gaussian CUSUM null stopping times and uncertainty."""
import csv, json
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent/'results'/'3_monte_carlo_arl'
OUT.mkdir(parents=True,exist_ok=True)
SEED=530311
DELTA=0.75
THRESHOLDS=[3.,4.,5.,6.]
M=1400

def no_change_stopping_times(b, seed, trials=M, delta=DELTA, max_steps=100000):
    rng=np.random.default_rng(seed)
    stats=np.zeros(trials)
    alarm=np.zeros(trials,dtype=int)
    for time in range(1,max_steps+1):
        x=rng.standard_normal(trials)
        stats=np.maximum(0,stats+delta*x-0.5*delta**2)
        new=(alarm==0)&(stats>=b)
        alarm[new]=time
        if (alarm>0).all():return alarm
    raise RuntimeError(f'{(alarm==0).sum()} null runs censored at {max_steps}; increase budget')

def describe(xs):
    mean=float(np.mean(xs));se=float(np.std(xs,ddof=1)/np.sqrt(len(xs)))
    critical=float(student_t.ppf(.975,len(xs)-1))
    lower=max(1e-12,mean-critical*se);upper=mean+critical*se
    return dict(arl=mean,se=se,arl_ci_low=lower,arl_ci_high=upper,
                far=1/mean,far_ci_low=1/upper,far_ci_high=1/lower,
                n=int(len(xs)),min=int(np.min(xs)),max=int(np.max(xs)))

def main():
    rows=[]; samples={}
    for i,b in enumerate(THRESHOLDS):
        times=no_change_stopping_times(b,SEED+i)
        samples[b]=times
        rows.append(dict(threshold=b,**describe(times)))
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    with (OUT/'results.json').open('w') as f:json.dump(dict(seed=SEED,delta=DELTA,rows=rows,units='per observation'),f,indent=2)
    plt.figure(figsize=(9,5));plt.errorbar([r['threshold'] for r in rows],[r['arl'] for r in rows],
      yerr=[[r['arl']-r['arl_ci_low'] for r in rows],[r['arl_ci_high']-r['arl'] for r in rows]],fmt='o-',capsize=4)
    plt.yscale('log');plt.xlabel('CUSUM threshold b');plt.ylabel('ARL0 (log scale)');plt.title('01: Higher thresholds postpone false alarms');plt.grid(alpha=.22);plt.tight_layout();plt.savefig(OUT/'01_threshold_vs_arl.png',dpi=165);plt.close()
    print('PART 5.3 - uncensored Monte Carlo, n=',M)
    for row in rows:print(f"b={row['threshold']:.1f}: ARL0={row['arl']:.1f} [95% CI {row['arl_ci_low']:.1f},{row['arl_ci_high']:.1f}], FAR={row['far']:.5f}")
if __name__=='__main__':main()
