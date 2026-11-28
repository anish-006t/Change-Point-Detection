"""Trade-off curves: average detection delay vs false-alarm rate for CUSUM, GLR and Kernel CUSUM.

Run: python 16_tradeoff_curves.py
Same detectors as 15_delay_vs_mean_shift.py; baseline traffic N(0,1), attack N(SHIFT,1).
  * CUSUM:        Gaussian LLR designed for delta = 1.5.
  * GLR:          one-sided windowed Gaussian GLR, window 100.
  * Kernel CUSUM: Gaussian kernel bandwidth 1, pairs of new samples vs fresh baseline reference pairs, margin 0.06.
No ARL0 is fixed: every run tracks a whole grid of thresholds at once, so each threshold gives one
(false-alarm rate, delay) point and the points of one detector form its trade-off curve.
FAR = 1/ARL0 from baseline runs; delay = T - gamma with the change at the first sample.
All detectors are online; check_causal() verifies nothing before t changes when later samples change.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'16_tradeoff_curves';OUT.mkdir(parents=True,exist_ok=True)
SEED=160160;DESIGN=1.5;WINDOW=100;MARGIN=.06;SHIFT=1.
NULL_RUNS=1000;NULL_CAP=30000;DELAY_RUNS=1000;DELAY_CAP=3000
ARL_RANGE=(50.,3000.)          # points outside this ARL0 range are not plotted
GRIDS={'cusum':np.linspace(1.,8.,36),'glr':np.linspace(2.,9.,36),'kcusum':np.linspace(1.,10.,46)}
ORDER=('cusum','glr','kcusum')
LABELS={'cusum':f'CUSUM (designed for δ = {DESIGN:g})','glr':'GLR (estimates δ)','kcusum':f'Kernel CUSUM (margin δ_K = {MARGIN:g})'}
COLORS={'cusum':'#2a78d6','glr':'#1baf7a','kcusum':'#eb6834'}
READ_AT=[100.,500.,2000.]      # ARL0 values read off the curves for the slide table

def kern(a,b):return np.exp(-(a-b)**2/2)

class Detector:
    """Vectorised online detector over n parallel streams; step() sees only the newest sample."""
    def __init__(self,method,n,rng_ref):
        self.method=method;self.t=0;self.rng_ref=rng_ref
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
        if self.t%2==1:                                   # waits for a complete pair: no decision at odd times
            self.prev=x.copy();return np.full(n,-np.inf)
        y1,y2=self.rng_ref.normal(0.,1.,(2,n))
        v=kern(self.prev,x)+kern(y1,y2)-kern(self.prev,y2)-kern(x,y1)-MARGIN
        self.z=np.maximum(0.,self.z+v);return self.z

def alarm_times(method,grid,mean,seed,runs,cap):
    """First alarm time for every (run, threshold) pair; cap+1 where no alarm by cap."""
    rng=np.random.default_rng(seed);det=Detector(method,runs,np.random.default_rng(seed+7))
    T=np.zeros((runs,len(grid)),dtype=int)
    for t in range(1,cap+1):
        s=det.step(rng.normal(mean,1.,runs))
        T[(T==0)&(s[:,None]>=grid[None,:])]=t
        if T.all():break
    T[T==0]=cap+1;return T

def check_causal(seed=SEED):
    rng=np.random.default_rng(seed);x=rng.normal(0,1,300);t0=200;y=x.copy();y[t0:]=rng.normal(4,1,len(x)-t0)
    for method in ORDER:
        p=[]
        for seq in (x,y):
            det=Detector(method,1,np.random.default_rng(1));p.append([float(det.step(np.array([v]))[0]) for v in seq])
        assert p[0][:t0]==p[1][:t0],method
    return True

def main():
    print('causality check (statistic up to t unchanged when later samples change):',check_causal(),flush=True)
    rows=[]
    for i,method in enumerate(ORDER):
        g=GRIDS[method]
        T0=alarm_times(method,g,0.,SEED+10*i,NULL_RUNS,NULL_CAP)
        T1=alarm_times(method,g,SHIFT,SEED+1000,DELAY_RUNS,DELAY_CAP)-1     # same changed streams for all three
        for j,h in enumerate(g):
            cens0=int((T0[:,j]>NULL_CAP).sum());arl=float(np.minimum(T0[:,j],NULL_CAP).mean())
            d=T1[:,j].astype(float);cens1=int((d>=DELAY_CAP).sum())
            rows.append(dict(method=method,threshold=float(h),arl0=arl,far=1/arl,null_censored=cens0,
                             delay=float(d.mean()),delay_se=float(d.std(ddof=1)/np.sqrt(len(d))),delay_censored=cens1,
                             in_range=bool(ARL_RANGE[0]<=arl<=ARL_RANGE[1] and cens0==0 and cens1==0)))
        print(f"{method:6s} usable thresholds: {sum(r['in_range'] for r in rows if r['method']==method)}",flush=True)
    # delay read off each curve at a few ARL0 values (interpolated on log ARL0 between neighbouring thresholds)
    read={}
    for method in ORDER:
        v=[r for r in rows if r['method']==method and r['in_range']]
        la=np.log([r['arl0'] for r in v]);d=[r['delay'] for r in v];o=np.argsort(la)
        read[method]={a:float(np.interp(np.log(a),la[o],np.array(d)[o])) for a in READ_AT}
        print(method,{int(a):round(x,1) for a,x in read[method].items()},flush=True)
    with (OUT/'curves.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(shift=SHIFT,design=DESIGN,window=WINDOW,margin=MARGIN,arl_range=ARL_RANGE,
        runs=dict(null=NULL_RUNS,delay=DELAY_RUNS),caps=dict(null=NULL_CAP,delay=DELAY_CAP),seed=SEED,causal_check=True,
        read_at={m:{str(int(a)):x for a,x in v.items()} for m,v in read.items()},rows=rows),indent=2))

    fig,ax=plt.subplots(figsize=(8.4,4.6))
    for method in ORDER:
        v=sorted([r for r in rows if r['method']==method and r['in_range']],key=lambda r:r['far'])
        far=np.array([r['far'] for r in v]);d=np.array([r['delay'] for r in v]);se=np.array([r['delay_se'] for r in v])
        ax.fill_between(far,d-1.96*se,d+1.96*se,color=COLORS[method],alpha=.18,lw=0)
        ax.plot(far,d,'-',lw=2.2,color=COLORS[method],label=LABELS[method])
    for a in READ_AT:ax.axvline(1/a,color='#52514e',ls=':',lw=.9)
    ax.set_xscale('log');ax.set_yscale('log');ax.invert_xaxis()
    ax.set(xlabel='False-alarm rate per sample, FAR = 1/ARL₀ (log scale; fewer false alarms to the right)',
           ylabel='Average detection delay (samples, log scale)',title=f'Trade-off curves at mean shift δ = {SHIFT:g} (lower is better)')
    ticks=[1/50,1/100,1/200,1/500,1/1000,1/2000];ax.set_xticks(ticks,[f'1/{int(round(1/t))}' for t in ticks]);ax.minorticks_off()
    ax.grid(alpha=.18,which='both');ax.legend(fontsize=9,loc='upper left')
    fig.tight_layout();fig.savefig(OUT/'01_tradeoff_curves.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE trade-off curves',flush=True)
if __name__=='__main__':main()
