"""Average detection delay versus the Poisson attack rate (normal rate 20).

Run: python 14_poisson_delay_vs_rate.py
Same detectors as Part 5.6 (8_poisson_detector_comparison.py), now over 9 attack rates:
  * Oracle Poisson CUSUM: designed for the true attack rate (recalibrated for every rate),
  * Fixed Poisson CUSUM: always designed for lambda_d = 40,
  * Poisson GLR: estimates the rate from the last WINDOW counts.
Every threshold is calibrated separately toward ARL0 ~= 200 and verified on fresh normal-only runs.
Delay = T - gamma with the change at the first sample (gamma = 1).
All detectors are online: the statistic at time t uses X_1..X_t only. check_causal() verifies this by
changing every sample after t and confirming the statistic up to t is unchanged.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'14_poisson_delay_vs_rate';OUT.mkdir(parents=True,exist_ok=True)
SEED=141414;L0=20.;RATES=[21.,22.,23.,24.,25.,27.,30.,35.,40.];DESIGN=40.;WINDOW=100
PLOT_MAX=35.   # the plot stops here; 40 is still simulated and saved
TARGET_ARL=200.;CAL=420;VERIFY=650;POST=900;MAX_STEPS=26000
LABELS={'oracle':'Oracle CUSUM (knows the rate)','fixed':'Fixed CUSUM (designed for 40)','glr':'Poisson GLR (estimates the rate)'}
COLORS={'oracle':'#2a78d6','fixed':'#eb6834','glr':'#1baf7a'}

def kl_poisson(l1,l0=L0):return l1*np.log(l1/l0)+l0-l1

def step_stat(method,design,state,x):
    """One online update from the new counts x only. Returns (new_state, statistic)."""
    if method=='glr':
        recent=state;recent[:,1:]=recent[:,:-1];recent[:,0]=x
        m=np.arange(1,WINDOW+1,dtype=float)
        sums=np.cumsum(recent,axis=1);rate=np.maximum(L0,sums/m)
        score=m*(rate*np.log(rate/L0)-rate+L0)
        return recent,np.max(score,axis=1)
    w=np.maximum(0.,state+x*np.log(design/L0)-(design-L0))
    return w,w

def init_state(method,n):
    return np.zeros((n,WINDOW)) if method=='glr' else np.zeros(n)

def stopping(method,design,threshold,rate,seed,n,max_steps=MAX_STEPS,allow_censor=False):
    rng=np.random.default_rng(seed);state=init_state(method,n);alarms=np.zeros(n,dtype=int)
    for t in range(1,max_steps+1):
        state,stat=step_stat(method,design,state,rng.poisson(rate,size=n))
        alarms[(alarms==0)&(stat>=threshold)]=t
        if np.all(alarms):return alarms
    if allow_censor:
        alarms[alarms==0]=max_steps+1;return alarms
    raise RuntimeError(f'{method} design={design}, rate={rate}: {(alarms==0).sum()} missing alarms')

def stat_path(method,design,x):
    """Statistic along one fixed count sequence (used for the causality check)."""
    state=init_state(method,1);out=[]
    for xt in x:
        state,stat=step_stat(method,design,state,np.array([xt]));out.append(float(stat[0]))
    return np.array(out)

def check_causal(seed=SEED):
    rng=np.random.default_rng(seed);x=rng.poisson(L0,400).astype(float);t0=250
    y=x.copy();y[t0:]=rng.poisson(60,len(x)-t0)          # change every sample after t0
    for method,design in (('oracle',25.),('fixed',DESIGN),('glr',None)):
        assert np.array_equal(stat_path(method,design,x)[:t0],stat_path(method,design,y)[:t0]),method
    return True

def calibrate(method,design,seed):
    low,high=.2,9.
    def arl(b):return stopping(method,design,b,L0,seed,CAL,max_steps=2800,allow_censor=True).mean()
    while arl(high)<TARGET_ARL:
        high+=3.
        if high>28:raise RuntimeError('Threshold bracket not found')
    for _ in range(9):
        mid=(low+high)/2
        if arl(mid)<TARGET_ARL:low=mid
        else:high=mid
    return (low+high)/2

def ci(a):
    m=float(a.mean());s=float(np.std(a,ddof=1)/np.sqrt(len(a)))
    return m,max(0.,m-1.96*s),m+1.96*s

def main():
    print('causality check (statistic up to t unchanged when later samples change):',check_causal(),flush=True)
    th={('fixed',DESIGN):calibrate('fixed',DESIGN,SEED+1),('glr',None):calibrate('glr',None,SEED+2)}
    for i,r in enumerate(RATES):th[('oracle',r)]=calibrate('oracle',r,SEED+10+i)
    rows=[]
    for j,rate in enumerate(RATES):
        for i,(method,design) in enumerate((('oracle',rate),('fixed',DESIGN),('glr',None))):
            b=th[(method,design)]
            arl,al,ah=ci(stopping(method,design,b,L0,SEED+5000+100*j+i,VERIFY))
            d,dl,dh=ci(stopping(method,design,b,rate,SEED+6000+100*j,POST)-1)   # same changed streams for all three
            rows.append(dict(attack_rate=rate,kl=kl_poisson(rate),method=method,label=LABELS[method],threshold=b,
                             achieved_arl0=arl,arl_ci_low=al,arl_ci_high=ah,delay=d,delay_ci_low=dl,delay_ci_high=dh))
            print(f'rate {rate:g} {method:6s} ARL0 {arl:6.1f}  delay {d:7.2f}',flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(lambda0=L0,rates=RATES,design=DESIGN,window=WINDOW,target_arl=TARGET_ARL,
        cal_trials=CAL,verify_trials=VERIFY,post_trials=POST,seed=SEED,causal_check=True,rows=rows),indent=2))

    fig,ax=plt.subplots(figsize=(8.4,4.2))  # fits the slide's left column
    for method in ('fixed','glr','oracle'):
        v=[r for r in rows if r['method']==method and r['attack_rate']<=PLOT_MAX];y=np.array([r['delay'] for r in v])
        ax.errorbar([r['attack_rate'] for r in v],y,yerr=[y-np.array([r['delay_ci_low'] for r in v]),np.array([r['delay_ci_high'] for r in v])-y],
                    fmt='o-',ms=5,lw=2,capsize=3,color=COLORS[method],label=LABELS[method])
    top=max(r['delay_ci_high'] for r in rows if r['attack_rate']<=PLOT_MAX)
    ax.set_ylim(-.05*top,1.08*top)   # lift 0 off the x-axis so near-zero delays stay visible
    ax.set(xlabel='Poisson attack rate λ₁ (normal rate = 20 counts per bin)',ylabel='Average detection delay (bins)',
           title='Weaker attacks take longer to detect; a wrong fixed design pays most')
    ax.set_xticks([21,23,25,27,30,35]);ax.set_xlim(20.3,35.7)
    ax.grid(alpha=.18);ax.legend(fontsize=9,loc='upper right')
    fig.tight_layout();fig.savefig(OUT/'01_delay_vs_attack_rate.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE Poisson delay vs rate',flush=True)
if __name__=='__main__':main()
