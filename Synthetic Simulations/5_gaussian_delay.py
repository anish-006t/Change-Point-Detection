"""Part 5.3: Gaussian CUSUM delay with pre-change false alarms excluded.

Run: python 5_gaussian_delay.py
Output: results/5_gaussian_delay/. One standalone experiment file.
"""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parent/'results'/'5_gaussian_delay'
OUT.mkdir(parents=True,exist_ok=True)
MU0=0.; DELTA=.75; KL=DELTA**2/2; B=5.; GAMMAS=(1,26,76,151)
TRIALS=3200; SEED=531203; MAX_TIME_AFTER_CHANGE=3000

def experiment(gamma,seed):
    rng=np.random.default_rng(seed)
    w=np.zeros(TRIALS)
    alive=np.ones(TRIALS,dtype=bool)
    delays=np.full(TRIALS,-1,dtype=int)
    # Observations t=1,...,gamma-1 are truly benign.
    for t in range(1,gamma):
        x=rng.standard_normal(TRIALS)
        w=np.maximum(0,w+DELTA*x-KL)
        alive &= (w<B)
    survived=int(alive.sum())
    # Process post-change observations. Delay 0 means alarm on the first changed observation.
    for offset in range(MAX_TIME_AFTER_CHANGE):
        if not alive.any():break
        x=rng.standard_normal(TRIALS)+DELTA
        w=np.maximum(0,w+DELTA*x-KL)
        crossed=alive & (w>=B)
        delays[crossed]=offset
        alive[crossed]=False
    else:
        if alive.any():raise RuntimeError('Post-change trials censored; extend budget')
    valid=delays>=0
    if int(valid.sum())!=survived:raise RuntimeError('Incorrect survival bookkeeping')
    return delays[valid],survived

def plot_save(name):
    if name not in {'02_conditional_delay_by_change_time.png'}:
        plt.close()
        return
    plt.tight_layout();plt.savefig(OUT/name,dpi=160,bbox_inches='tight');plt.close()

def main():
    rows=[];first=None
    for i,g in enumerate(GAMMAS):
        delays,n=experiment(g,SEED+i)
        if g==1:first=delays
        mean=float(delays.mean());se=float(delays.std(ddof=1)/np.sqrt(n))
        rows.append(dict(change_start=g,total_trials=TRIALS,surviving_trials=n,
          pre_alarm_count=TRIALS-n,survival_fraction=n/TRIALS,
          conditional_delay_mean=mean,conditional_delay_ci_low=max(0,mean-1.96*se),
          conditional_delay_ci_high=mean+1.96*se,
          conditional_delay_median=float(np.median(delays)),conditional_delay_p90=float(np.quantile(delays,.9))))
    with (OUT/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (OUT/'results.json').write_text(json.dumps({'seed':SEED,'threshold':B,'delta':DELTA,'gaussian_KL':KL,
         'note':'Condition on no false alarm before gamma. This is not an empirical WADD theorem.','rows':rows},indent=2))
    plt.figure(figsize=(9,4.8));plt.hist(first,bins=32,alpha=.77,edgecolor='white');plt.axvline(first.mean(),linestyle='--',label=f'mean={first.mean():.2f}');plt.xlabel('Delay (observations), gamma=1');plt.ylabel('Number of trials');plt.title('01 | Many runs produce different detection delays');plt.legend();plot_save('01_change_at_start_delay_histogram.png')
    x=np.array([r['change_start'] for r in rows]);y=np.array([r['conditional_delay_mean'] for r in rows]);lo=np.array([r['conditional_delay_ci_low'] for r in rows]);hi=np.array([r['conditional_delay_ci_high'] for r in rows]);
    plt.figure(figsize=(9,4.8));plt.errorbar(x,y,yerr=np.vstack([y-lo,hi-y]),fmt='o-',capsize=4);plt.xlabel('First changed observation gamma');plt.ylabel('Mean delay | no earlier alarm');plt.title('02 | Conditional delay at several attack start times');plt.grid(alpha=.2);plot_save('02_conditional_delay_by_change_time.png')
    plt.figure(figsize=(9,4.8));plt.plot(x,[r['survival_fraction'] for r in rows],'o-');plt.ylim(0,1.06);plt.xlabel('First changed observation gamma');plt.ylabel('Fraction with no pre-change alarm');plt.title('03 | Do not count pre-change false alarms as attack detection');plt.grid(alpha=.2);plot_save('03_survival_to_attack_onset.png')
    print('PART 5.3 - DELAYS, threshold=',B)
    for r in rows:print('gamma',r['change_start'],'survival',r['surviving_trials'],'/',TRIALS,'delay',round(r['conditional_delay_mean'],2),'CI',round(r['conditional_delay_ci_low'],2),round(r['conditional_delay_ci_high'],2))
if __name__=='__main__':main()
