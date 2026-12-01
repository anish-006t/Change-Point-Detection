"""Average detection delay vs mean shift: CUSUM vs GLR vs Kernel CUSUM, every detector at the same ARL0.

Run: python 15_delay_vs_mean_shift.py
Baseline (no-attack) traffic N(0,1); the attack raises the mean by delta.
  * CUSUM:        Gaussian LLR with a fixed design shift DESIGN = 1.5 (the attack size is not known).
  * GLR:          one-sided windowed Gaussian GLR, window 100 (estimates the shift).
  * Kernel CUSUM: Flynn & Yoo, Gaussian kernel bandwidth 1, one update per pair of new samples against a fresh
                  pair of baseline reference samples. Its delta_K is a margin, not an attack size: it gives the
                  statistic a downward drift on baseline traffic and sets the smallest change it reacts to
                  (MMD^2 > delta_K). One margin, chosen without looking at any attack: 0.06.
Fixed ARL0: each detector's threshold is set so the mean first-false-alarm time is exactly TARGET_ARL on
CAL_RUNS stored baseline runs, then checked on VERIFY_RUNS fresh baseline runs; thresholds stay fixed for all shifts.
Delay = T - gamma with the change at the first sample; runs with no alarm by DELAY_CAP count as DELAY_CAP.
All detectors are online; check_causal() verifies nothing before t changes when later samples change.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'15_delay_vs_mean_shift';OUT.mkdir(parents=True,exist_ok=True)
SEED=150150;DESIGN=1.5;WINDOW=100;TARGET_ARL=500.
SHIFTS=[.25,.5,.75,1.,1.25,1.5,1.75,2.]
CAL_RUNS=2000;VERIFY_RUNS=2000;PATH_LEN=6000;DELAY_RUNS=1000;DELAY_CAP=5000
KC_MARGINS=[.06]
def mmd2(d):return 2/np.sqrt(3)*(1-np.exp(-d**2/6))   # exact MMD² for N(0,1) vs N(d,1), bandwidth 1
CONFIGS=[('cusum',None),('glr',None)]+[('kcusum',m) for m in KC_MARGINS]
def key(c):return c[0] if c[1] is None else f'kcusum_{c[1]:g}'
LABELS={'cusum':f'CUSUM (designed for δ = {DESIGN:g})','glr':'GLR (estimates δ)'}
LABELS.update({f'kcusum_{m:g}':f'Kernel CUSUM, margin δ_K = {m:g}' for m in KC_MARGINS})
COLORS={'cusum':'#2a78d6','glr':'#1baf7a','kcusum_0.06':'#eb6834'}

def kern(a,b):return np.exp(-(a-b)**2/2)

class Detector:
    """Vectorised online detector over n parallel streams; step() sees only the newest sample."""
    def __init__(self,method,n,rng_ref,margin=None):
        self.method=method;self.t=0;self.rng_ref=rng_ref;self.margin=margin
        if method=='glr':self.rec=np.zeros((n,WINDOW));self.len=0;self.m=np.arange(1,WINDOW+1)
        else:self.z=np.zeros(n)
        if method=='kcusum':self.prev=np.zeros(n)
    def step(self,x):
        self.t+=1;n=len(x)
        if self.method=='cusum':
            self.z=np.maximum(0.,self.z+DESIGN*x-.5*DESIGN**2);return self.z
        if self.method=='glr':
            self.rec[:,1:]=self.rec[:,:-1];self.rec[:,0]=x;self.len=min(self.len+1,WINDOW)
            score=np.maximum(np.cumsum(self.rec[:,:self.len],axis=1),0.)**2/(2*self.m[:self.len])
            return score.max(axis=1)
        if self.t%2==1:                                   # Kernel CUSUM waits for a complete pair;
            self.prev=x.copy();return np.full(n,-np.inf)  # no decision at odd times
        y1,y2=self.rng_ref.normal(0.,1.,(2,n))            # fresh baseline reference pair
        v=kern(self.prev,x)+kern(y1,y2)-kern(self.prev,y2)-kern(x,y1)-self.margin
        self.z=np.maximum(0.,self.z+v);return self.z

def paths(cfg,mean,seed,runs,length):
    """Statistic of `runs` parallel streams for `length` steps (float32), shape (runs, length)."""
    rng=np.random.default_rng(seed);det=Detector(cfg[0],runs,np.random.default_rng(seed+7),cfg[1])
    out=np.empty((runs,length),np.float32)
    for t in range(length):out[:,t]=det.step(rng.normal(mean,1.,runs))
    return out

def first_passage(cummax,h):
    """Alarm time (1-based) for threshold h from running maxima; no alarm -> length+1."""
    hit=cummax>=h;t=np.argmax(hit,axis=1)+1
    t[~hit[:,-1]]=cummax.shape[1]+1;return t

def calibrate(cummax):
    """Threshold whose mean first-false-alarm time on these stored runs equals TARGET_ARL."""
    lo,hi=0.,float(cummax[:,-1].max())
    for _ in range(60):
        mid=(lo+hi)/2
        if first_passage(cummax,mid).mean()<TARGET_ARL:lo=mid
        else:hi=mid
    return hi

def stopping(cfg,h,mean,seed,runs,cap):
    rng=np.random.default_rng(seed);det=Detector(cfg[0],runs,np.random.default_rng(seed+7),cfg[1])
    alarm=np.zeros(runs,dtype=int)
    for t in range(1,cap+1):
        alarm[(alarm==0)&(det.step(rng.normal(mean,1.,runs))>=h)]=t
        if alarm.all():break
    alarm[alarm==0]=cap+1;return alarm

def check_causal(seed=SEED):
    rng=np.random.default_rng(seed);x=rng.normal(0,1,300);t0=200;y=x.copy();y[t0:]=rng.normal(4,1,len(x)-t0)
    for cfg in CONFIGS:
        p=[]
        for seq in (x,y):
            det=Detector(cfg[0],1,np.random.default_rng(1),cfg[1]);p.append([float(det.step(np.array([v]))[0]) for v in seq])
        assert p[0][:t0]==p[1][:t0],cfg
    return True

def ci(a):
    a=np.asarray(a,float);m=float(a.mean());se=float(a.std(ddof=1)/np.sqrt(len(a)))
    return m,max(0.,m-1.96*se),m+1.96*se

def main():
    print('causality check (statistic up to t unchanged when later samples change):',check_causal(),flush=True)
    th={};cal={};ver={}
    for i,cfg in enumerate(CONFIGS):
        k=key(cfg)
        cm=np.maximum.accumulate(paths(cfg,0.,SEED+10*i,CAL_RUNS,PATH_LEN),axis=1)
        th[k]=calibrate(cm);cal[k]=float(first_passage(cm,th[k]).mean());del cm
        vm=np.maximum.accumulate(paths(cfg,0.,SEED+500+10*i,VERIFY_RUNS,PATH_LEN),axis=1)
        vt=first_passage(vm,th[k]);ver[k]=ci(np.minimum(vt,PATH_LEN));censored=int((vt>PATH_LEN).sum());del vm
        print(f'{k:12s} threshold {th[k]:.4f}  ARL0 on calibration runs {cal[k]:.1f}  on fresh runs {ver[k][0]:.1f} '
              f'(95% CI {ver[k][1]:.0f}–{ver[k][2]:.0f}){f"  [{censored} fresh runs beyond {PATH_LEN}]" if censored else ""}',flush=True)
    rows=[]
    for j,s in enumerate(SHIFTS):
        for cfg in CONFIGS:
            k=key(cfg);T=stopping(cfg,th[k],s,SEED+1000+100*j,DELAY_RUNS,DELAY_CAP)   # same changed streams for all
            d,dl,dh=ci(np.minimum(T,DELAY_CAP)-1)
            rows.append(dict(shift=s,detector=k,label=LABELS[k],kcusum_margin='' if cfg[1] is None else cfg[1],threshold=th[k],
                             arl0_calibration=cal[k],arl0_fresh=ver[k][0],arl0_fresh_ci_low=ver[k][1],arl0_fresh_ci_high=ver[k][2],
                             delay=d,delay_ci_low=dl,delay_ci_high=dh,no_alarm_by_cap=int((T>DELAY_CAP).sum()),mmd2_of_shift=mmd2(s)))
        print(f'δ={s:<4g} '+'  '.join(f"{r['detector']} {r['delay']:.1f}" for r in rows[-len(CONFIGS):]),flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(design=DESIGN,window=WINDOW,kcusum_margins=KC_MARGINS,target_arl=TARGET_ARL,
        thresholds=th,arl0_calibration=cal,arl0_fresh={k:v[0] for k,v in ver.items()},runs=dict(cal=CAL_RUNS,verify=VERIFY_RUNS,
        delay=DELAY_RUNS),delay_cap=DELAY_CAP,seed=SEED,causal_check=True,rows=rows),indent=2))

    fig,ax=plt.subplots(figsize=(8.4,4.6))
    for cfg in CONFIGS:
        k=key(cfg);v=[r for r in rows if r['detector']==k];d=np.array([r['delay'] for r in v])
        ax.errorbar(SHIFTS,d,yerr=[d-np.array([r['delay_ci_low'] for r in v]),np.array([r['delay_ci_high'] for r in v])-d],
                    fmt='o-',ms=5,lw=2,capsize=3,color=COLORS[k],label=LABELS[k])
    ax.axhline(TARGET_ARL,color='#52514e',ls='--',lw=1)
    ax.text(SHIFTS[-1],TARGET_ARL*1.15,f'ARL₀ = {TARGET_ARL:.0f}: no faster than a false alarm',ha='right',fontsize=8.5,color='#52514e')
    ax.set_yscale('log');ax.set_xticks(SHIFTS);ax.set_ylim(top=TARGET_ARL*2.2)
    ax.set(xlabel='Mean shift δ of the attack',ylabel='Average detection delay (samples, log scale)',
           title=f'Delay vs mean shift, every detector at ARL₀ = {TARGET_ARL:.0f}')
    ax.grid(alpha=.18,which='both');ax.legend(fontsize=9,loc='lower left')
    fig.tight_layout();fig.savefig(OUT/'01_delay_vs_mean_shift.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE delay vs mean shift',flush=True)
if __name__=='__main__':main()
