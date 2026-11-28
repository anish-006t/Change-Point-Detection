"""Part 5.6: one Poisson network-event rate-change trajectory with known-rate CUSUM.

Run: python 7_poisson_network_example.py
Synthetic observations only (NOT collected from network traffic).
"""
import csv,json
from pathlib import Path
import numpy as np
from scipy.stats import poisson
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'7_poisson_network_example';OUT.mkdir(parents=True,exist_ok=True)
LAMBDA0=20.;LAMBDA1=27.;GAMMA=501;N=1000;THRESHOLD=8.;SEED=565601

def cusum(x):
    llr=x*np.log(LAMBDA1/LAMBDA0)-(LAMBDA1-LAMBDA0)
    w=np.zeros(len(x));v=0.;first=None
    for t,l in enumerate(llr,start=1):
        v=max(0.,v+float(l));w[t-1]=v
        if first is None and v>=THRESHOLD:first=t
    # Independently validate the recursion using cumulative minimum.
    s=np.concatenate(([0.],np.cumsum(llr)))
    np.testing.assert_allclose(w,s[1:]-np.minimum.accumulate(s)[1:],atol=1e-9)
    return llr,w,first

def save(name):
    if name not in {'01_synthetic_event_counts.png','02_poisson_cusum_alarm.png'}: plt.close();return
    plt.tight_layout();plt.savefig(OUT/name,dpi=160,bbox_inches='tight');plt.close()

def main():
    rng=np.random.default_rng(SEED)
    x=np.r_[rng.poisson(LAMBDA0,GAMMA-1),rng.poisson(LAMBDA1,N-GAMMA+1)]
    llr,w,alarm=cusum(x)
    t=np.arange(1,N+1)
    kl=LAMBDA1*np.log(LAMBDA1/LAMBDA0)+LAMBDA0-LAMBDA1
    expected_pre=LAMBDA0*np.log(LAMBDA1/LAMBDA0)-(LAMBDA1-LAMBDA0)
    expected_post=kl
    summary=dict(seed=SEED,lambda0=LAMBDA0,lambda1=LAMBDA1,threshold=THRESHOLD,gamma=GAMMA,alarm=alarm,
        kind=('false_alarm' if alarm is not None and alarm<GAMMA else ('detection' if alarm else 'no_alarm')),
        observed_delay=(alarm-GAMMA if alarm is not None and alarm>=GAMMA else None),
        pre_mean=float(np.mean(x[:GAMMA-1])),post_mean=float(np.mean(x[GAMMA-1:])),
        pre_variance=float(np.var(x[:GAMMA-1],ddof=1)),post_variance=float(np.var(x[GAMMA-1:],ddof=1)),
        theoretical_KL=kl,theoretical_mean_llr_before=expected_pre,theoretical_mean_llr_after=expected_post,
        observed_mean_llr_before=float(np.mean(llr[:GAMMA-1])),observed_mean_llr_after=float(np.mean(llr[GAMMA-1:])),
        caveat='Single uncalibrated illustrative path; not an ARL or delay estimate')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    plt.figure(figsize=(11,4.5));plt.plot(t,x,alpha=.7,lw=.75);plt.axvline(GAMMA,linestyle='--',label='Attack onset (synthetic)');plt.axhline(LAMBDA0,linestyle=':',label=f'Normal rate {LAMBDA0:g}');plt.axhline(LAMBDA1,linestyle=':',label=f'Changed rate {LAMBDA1:g}');plt.xlabel('Time bins (e.g., 1 bin = 1 second)');plt.ylabel('Simulated arrivals/bin');plt.title('01 | Poisson network-count sequence (synthetic)');plt.legend(fontsize=8,ncol=3);save('01_synthetic_event_counts.png')
    plt.figure(figsize=(11,4.5));plt.plot(t,w,lw=1.1);plt.axvline(GAMMA,linestyle=':',label='True onset');plt.axhline(THRESHOLD,linestyle='--',label=f'Threshold b={THRESHOLD:g}');
    if alarm is not None:plt.scatter([alarm],[w[alarm-1]],label=f'First alarm={alarm}',zorder=4)
    plt.xlabel('Time bin');plt.ylabel('Poisson CUSUM');plt.title('02 | Sequential evidence for elevated event rate');plt.legend();save('02_poisson_cusum_alarm.png')
    ks=np.arange(5,51);observed0=np.bincount(x[:GAMMA-1],minlength=51)/float(GAMMA-1)
    plt.figure(figsize=(10,4.8));plt.bar(ks,observed0[ks],width=.85,label='Empirical normal segment',alpha=.7);plt.plot(ks,poisson.pmf(ks,LAMBDA0),'o-',ms=3,label='True Poisson(20) PMF');plt.xlabel('Events per time bin');plt.ylabel('Probability / relative frequency');plt.title('03 | Synthetic normal-count histogram versus assumed Poisson model');plt.legend();save('03_poisson_fit_check.png')
    plt.figure(figsize=(9,4.7));labels=['Before change','After change'];positions=np.array([0,1]);width=.28
    theory=[expected_pre,expected_post];obs=[summary['observed_mean_llr_before'],summary['observed_mean_llr_after']]
    plt.bar(positions-width/2,theory,width,label='Theoretical mean LLR');plt.bar(positions+width/2,obs,width,label='Empirical mean LLR');plt.axhline(0,color='black',lw=.8);plt.xticks(positions,labels);plt.ylabel('Mean LLR per observation');plt.title('04 | KL information predicts mean evidence direction');plt.legend();save('04_poisson_llr_drift.png')
    print('PART 5.6 POISSON DEMO',summary)
if __name__=='__main__':main()
