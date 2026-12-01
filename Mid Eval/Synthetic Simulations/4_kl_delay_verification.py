"""Part 5.4: Gaussian CUSUM delay-vs-log-FAR plot with measured ARL0."""
import csv, json
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'4_kl_delay_verification';OUT.mkdir(parents=True,exist_ok=True)
DELTA=.75; D=DELTA**2/2; BS=[3.,4.,5.,6.];M0=1100;M1=2100

def run(b,seed,trials,changed,max_steps=100000):
    rng=np.random.default_rng(seed);stats=np.zeros(trials);times=np.zeros(trials,dtype=int)
    for t in range(1,max_steps+1):
        x=rng.standard_normal(trials)+(DELTA if changed else 0.)
        stats=np.maximum(0,stats+DELTA*x-D)
        new=(times==0)&(stats>=b);times[new]=t
        if (times>0).all():return times
    raise RuntimeError('Censored stopping times; increase max_steps')

def stats(xs):
    av=float(xs.mean());se=float(xs.std(ddof=1)/np.sqrt(len(xs)))
    return av,se

def main():
    rows=[]
    for i,b in enumerate(BS):
        null=run(b,5400+i,M0,False);change=run(b,5500+i,M1,True)
        arl,arlse=stats(null);delay,delayse=stats(change-1)
        rows.append(dict(threshold=b,arl0=arl,far=1/arl,neg_log_far=np.log(arl),
            delay=delay,delay_se=delayse,approximate_delay=np.log(arl)/D,delay_ratio=delay/(np.log(arl)/D),
            se_arl=arlse))
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    slope,intercept=np.polyfit(np.array([r['neg_log_far'] for r in rows]),np.array([r['delay'] for r in rows]),1)
    with (OUT/'results.json').open('w') as f:json.dump(dict(rows=rows,delta=DELTA,kl=D,leading_order_slope=1/D,empirical_fitted_slope=float(slope),empirical_fitted_intercept=float(intercept)),f,indent=2)
    x=np.array([r['neg_log_far'] for r in rows]);y=np.array([r['delay'] for r in rows]);e=np.array([r['delay_se'] for r in rows])
    fig,ax=plt.subplots(figsize=(9,5));ax.errorbar(x,y,yerr=1.96*e,fmt='o-',capsize=4,label='CUSUM Monte Carlo (95% approximate CI)')
    xx=np.linspace(min(x)-.1,max(x)+.1,100);ax.plot(xx,xx/D,'--',label=f'Leading-order scale x/D; 1/D={1/D:.3f}')
    ax.plot(xx,slope*xx+intercept,':',label=f'Linear fit slope={slope:.3f}')
    ax.set(xlabel='-log(FAR) = log(ARL0)',ylabel='Change-from-start mean delay (samples)',title='01: The KL scale is asymptotic, not an exact finite threshold identity');ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'01_empirical_vs_kl_delay.png',dpi=165);plt.close(fig)
    print('PART 5.4 KL',D,'theoretical 1/KL',1/D,'fitted slope',round(slope,3),'intercept',round(intercept,3))
    for r in rows:print(f"b={r['threshold']}: ARL={r['arl0']:.1f} delay={r['delay']:.2f} vs KL scale={r['approximate_delay']:.2f}, ratio={r['delay_ratio']:.3f}")
if __name__=='__main__':main()
