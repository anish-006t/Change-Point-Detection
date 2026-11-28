"""CUSUM trade-off: probability of false alarm versus average detection delay.

Run: python 12_far_vs_delay.py
Gaussian CUSUM N(0,1) -> N(0.75,1) at the same 8 thresholds as 11_wald_arl_check.py.
  * Probability of false alarm = FAR = 1/ARL0 (false alarms per benign sample), from benign runs.
  * Average detection delay = mean(T - gamma) with the change at the first sample (gamma = 1).
ARL0 runs reuse the seeds of 11_wald_arl_check.py, so ARL0 matches slide 20 exactly.
"""
import csv,json
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'12_far_vs_delay';OUT.mkdir(parents=True,exist_ok=True)
SEED=530311;DELTA=.75;M=1400
PART_5_3_THRESHOLDS=[3.,4.,5.,6.]
THRESHOLDS=[2.5,3.,3.5,4.,4.5,5.,5.5,6.]

def stopping_times(b,seed,mean,trials=M,delta=DELTA,max_steps=100000):
    # Same recursion and RNG use as 3_monte_carlo_arl.py / 11_wald_arl_check.py.
    rng=np.random.default_rng(seed)
    stats=np.zeros(trials)
    alarm=np.zeros(trials,dtype=int)
    for time in range(1,max_steps+1):
        x=rng.standard_normal(trials)+mean
        stats=np.maximum(0,stats+delta*x-0.5*delta**2)
        new=(alarm==0)&(stats>=b)
        alarm[new]=time
        if (alarm>0).all():return alarm
    raise RuntimeError(f'{(alarm==0).sum()} runs censored at {max_steps}; increase budget')

def ci(a):
    m=float(np.mean(a));se=float(np.std(a,ddof=1)/np.sqrt(len(a)));cr=float(student_t.ppf(.975,len(a)-1))
    return m,m-cr*se,m+cr*se

def main():
    rows=[]
    for k,b in enumerate(THRESHOLDS):
        null_seed=SEED+PART_5_3_THRESHOLDS.index(b) if b in PART_5_3_THRESHOLDS else SEED+100+k
        arl,arl_lo,arl_hi=ci(stopping_times(b,null_seed,0.))
        delay,d_lo,d_hi=ci(stopping_times(b,SEED+200+k,DELTA)-1)  # change at first sample: delay = T - 1
        rows.append(dict(b=b,arl0=arl,arl0_ci_low=arl_lo,arl0_ci_high=arl_hi,
                         far=1/arl,far_ci_low=1/arl_hi,far_ci_high=1/arl_lo,
                         delay=delay,delay_ci_low=d_lo,delay_ci_high=d_hi))
        print(f"b={b}: ARL0 {arl:.1f}  FAR {1/arl:.5f}  mean delay {delay:.2f}",flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(delta=DELTA,trials=M,rows=rows),indent=2))

    far=np.array([r['far'] for r in rows]);d=np.array([r['delay'] for r in rows])
    fig,ax=plt.subplots(figsize=(8.4,4.55))  # fits the slide's left column
    ax.plot(far,d,'-',color='#2a78d6',lw=2,zorder=2)
    ax.errorbar(far,d,xerr=[far-np.array([r['far_ci_low'] for r in rows]),np.array([r['far_ci_high'] for r in rows])-far],
                yerr=[d-np.array([r['delay_ci_low'] for r in rows]),np.array([r['delay_ci_high'] for r in rows])-d],
                fmt='o',color='#0b0b0b',ms=7,capsize=3,zorder=3,label='CUSUM, one point per threshold b')
    for r in rows:
        ax.annotate(f"b={r['b']:g}",(r['far'],r['delay']),textcoords='offset points',xytext=(8,6),fontsize=9,color='#52514e')
    ax.set_xscale('log')
    ax.set(xlabel='Probability of false alarm per sample,  FAR = 1/ARL$_0$  (log scale)',ylabel='Average detection delay (samples)',
           title='CUSUM ($\\delta$=0.75): fewer false alarms cost detection delay')
    ax.text(.02,.04,'Moving left (larger b): rarer false alarms, slower detection.\n'
            'Moving right (smaller b): faster detection, more false alarms.',
            transform=ax.transAxes,fontsize=9.5,color='#52514e',ha='left',va='bottom',
            bbox=dict(boxstyle='round,pad=.4',fc='white',ec='#d5dce6'))
    ax.grid(alpha=.18,which='both');ax.legend(fontsize=9,loc='upper right')
    fig.tight_layout();fig.savefig(OUT/'01_far_vs_delay.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE FAR vs delay',flush=True)
if __name__=='__main__':main()
