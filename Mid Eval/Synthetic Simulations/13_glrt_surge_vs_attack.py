"""GLRT on the multi-regime stream: when does each change start, when is it detected, surge or attack?

Run: python 13_glrt_surge_vs_attack.py   (after 10_multi_regime_scenario.py, which writes the dataset)
Stream: mean 0 -> 0.75 (benign surge: a famous creator releases a video) -> 0 -> 3 -> 0 -> 6 -> 0 -> 2.5 (attacks).
Detector: one-sided windowed Gaussian GLR (slide 28), G_t = max_k max(0, S_{k:t})^2 / (2m), window W = 100,
alarm when G_t >= H, then restart. At an alarm the GLR also estimates
  * the change start k_hat (the maximising k) and
  * the change size mu_hat = mean of X over [k_hat, T + CONFIRM], computed at time T + CONFIRM (the verdict
    waits CONFIRM samples after the alarm; no sample is read before it arrives).
Verdict: mu_hat >= TAU -> attack, otherwise benign surge. Both are changes; only their size separates them,
so an attack with a small enough shift is indistinguishable from creator traffic.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE=Path(__file__).resolve().parent
DATA=BASE/'results'/'10_multi_regime_scenario'/'dataset.csv'
OUT=BASE/'results'/'13_glrt_surge_vs_attack';OUT.mkdir(parents=True,exist_ok=True)
SEED=1313;W=100;H=7.;TAU=2.5;CONFIRM=10
NULL_TRIALS=300;MC_TRIALS=500;MC_SHIFTS=[.5,.75,1.,1.5,2.,2.5,3.,3.5,4.,5.,6.]
INK='#0b0b0b';MUTED='#52514e';BASELINE='#2a78d6';SURGE='#1baf7a';ATTACK='#e34948'

def glr_alarms(x,h=H,window=W,confirm=CONFIRM):
    """Online renewal windowed GLR on one stream. Returns statistic and, per alarm, (T, k_hat, mu_hat).
    Strictly causal: at time t only x_1..x_t have been read. The size estimate for an alarm at T is
    finalised at time T + confirm (or at the end of the stream), from the samples seen by then."""
    seen=[];hist=[];G=np.zeros(len(x));alarms=[];pending=[]
    for t in range(1,len(x)+1):
        seen.append(x[t-1])                           # the only place a new sample is read
        hist.append(x[t-1]);hist=hist[-window:]
        s=np.cumsum(hist[::-1]);m=np.arange(1,len(hist)+1)
        score=np.maximum(s,0.)**2/(2*m);j=int(np.argmax(score));G[t-1]=score[j]
        if score[j]>=h:
            pending.append((t,t-j));hist=[]           # k_hat = first sample of the estimated changed segment
        while pending and (t>=pending[0][0]+confirm or t==len(x)):
            T,k_hat=pending.pop(0)
            alarms.append((T,k_hat,float(np.mean(seen[k_hat-1:t]))))
    return G,alarms

def check_causal(seed=SEED):
    """Changing every sample after t0 must leave G up to t0, and every verdict finalised by t0, unchanged."""
    rng=np.random.default_rng(seed);x=np.r_[rng.normal(0,1,300),rng.normal(3,1,200)];t0=360
    y=x.copy();y[t0:]=rng.normal(-5,1,len(x)-t0)
    Gx,ax_=glr_alarms(x);Gy,ay=glr_alarms(y)
    done=lambda al:[a for a in al if a[0]+CONFIRM<=t0]
    assert np.array_equal(Gx[:t0],Gy[:t0]) and done(ax_)==done(ay)
    return True

def null_arl(h,trials=NULL_TRIALS,max_steps=30000,seed=SEED):
    """Vectorised first-alarm time of the same GLR on N(0,1) data (false-alarm check)."""
    rng=np.random.default_rng(seed);rec=np.zeros((trials,W));n=np.zeros(trials,dtype=int)
    m=np.arange(1,W+1);T=np.zeros(trials,dtype=int)
    for t in range(1,max_steps+1):
        rec[:,1:]=rec[:,:-1];rec[:,0]=rng.standard_normal(trials);n=np.minimum(n+1,W)
        score=np.maximum(np.cumsum(rec,axis=1),0.)**2/(2*m);score[m[None,:]>n[:,None]]=0.
        T[(T==0)&(score.max(axis=1)>=h)]=t
        if T.all():return T
    raise RuntimeError('censored null runs')

def plot_stream(path,x,mu,G,regime,events,figsize,detailed):
    t_axis=np.arange(1,len(x)+1)
    fig,(ax1,ax2)=plt.subplots(2,1,figsize=figsize,sharex=True,gridspec_kw=dict(height_ratios=[1,1.1]))
    colour={'baseline':BASELINE,'benign':SURGE,'attack':ATTACK}
    for kind,label in (('baseline','normal traffic'),('benign','benign surge (creator video)'),('attack','attack')):
        sel=np.array([r==kind for r in regime])
        ax1.scatter(t_axis[sel],x[sel],s=3,color=colour[kind],label=label)
    ax1.step(t_axis,mu,where='post',color=INK,lw=1.2,label='true mean')
    ax1.set_ylabel('$X_n$');ax1.legend(fontsize=8 if detailed else 8.5,loc='upper left',ncol=4,markerscale=3)
    ax1.set_ylim(x.min()-.8,x.max()+(4 if detailed else 4.6))
    if detailed:ax1.set_title('GLRT on the synthetic stream: when each change starts, when it is detected, and what it is called',fontsize=11)
    # square-root axis: shows the full height of every attack while the surge and threshold stay readable
    ax2.set_yscale('function',functions=(lambda v:np.sqrt(np.maximum(v,0)),lambda v:np.square(v)))
    gmax=float(G.max());label_y=1.25*gmax
    ax2.plot(t_axis,G,color='#5a8f7b',lw=.9,label='GLR statistic $G_n$')
    ax2.axhline(H,color=INK,ls='--',lw=1,label=f'detection threshold H = {H:g}')
    for ev in events:
        if ev['kind']=='baseline':continue
        for ax in (ax1,ax2):ax.axvline(ev['start'],color=MUTED,ls=':',lw=1)
        if ev['detected_at'] is None:continue
        attack=ev['verdict']=='attack';c=ATTACK if attack else SURGE
        ax2.scatter([ev['detected_at']],[H],marker='v' if attack else 'X',s=90,color=c,edgecolor='white',zorder=5)
        txt=(f"starts n={ev['start']}\ndetected n={ev['detected_at']} (delay {ev['delay']})\n"
             f"$\\hat\\mu$={ev['mu_hat']:.2f} → {'ATTACK' if attack else 'ignored: surge'}") if detailed else \
            ('attack' if attack else 'surge: ignored')
        ax2.annotate(txt,(ev['detected_at'],H),xytext=(ev['start']+18,label_y),fontsize=8 if detailed else 9,color=c,va='bottom',
                     bbox=dict(boxstyle='round,pad=.3',fc='white',ec=c,lw=.6),arrowprops=dict(arrowstyle='-',color=c,lw=.8))
    ax2.set_ylim(0,1.75*gmax);ax2.set_yticks([0,H,15,30,45] if gmax>30 else [0,H,15,30])
    ax2.set_ylabel('$G_n$ (square-root scale)' if detailed else '$G_n$ (√ scale)');ax2.set_xlabel('observation index n')
    # one legend row for both panels (top panel), so the bottom panel keeps its space for the labels
    h1,l1=ax1.get_legend_handles_labels();h2,l2=ax2.get_legend_handles_labels()
    h2.append(plt.Line2D([],[],color=MUTED,ls=':',lw=1));l2.append('true change start $\\gamma$')
    ax1.legend(h1+h2,l1+l2,fontsize=8 if detailed else 8.5,loc='upper left',ncol=7 if not detailed else 4,markerscale=3)
    fig.tight_layout();fig.savefig(path,dpi=165,bbox_inches='tight');plt.close(fig)


def main():
    if not DATA.exists():raise SystemExit(f'Missing {DATA}: run 10_multi_regime_scenario.py first')
    rows=list(csv.DictReader(DATA.open()))
    x=np.array([float(r['x']) for r in rows]);mu=np.array([float(r['true_mean']) for r in rows])
    regime=[r['regime'] for r in rows];t_axis=np.arange(1,len(x)+1)
    print('causality check (nothing before t changes when later samples change):',check_causal(),flush=True)
    arl0=float(null_arl(H).mean());print(f'GLR window {W}, threshold H={H}: measured ARL0 ~ {arl0:.0f}',flush=True)

    G,alarms=glr_alarms(x)
    # regimes = maximal runs of constant true mean
    starts=[0]+[i for i in range(1,len(mu)) if mu[i]!=mu[i-1]]
    bounds=[(s+1,(starts[k+1] if k+1<len(starts) else len(mu))) for k,s in enumerate(starts)]
    events=[]
    for a,b in bounds:
        kind=regime[a-1];inside=[e for e in alarms if a<=e[0]<=b]
        first=inside[0] if inside else None
        ev=dict(start=a,end=b,true_mean=float(mu[a-1]),kind=kind,alarms=len(inside),
                detected_at=first[0] if first else None,k_hat=first[1] if first else None,
                mu_hat=first[2] if first else None,delay=(first[0]-a) if first else None,
                verdict=('none' if not first else 'attack' if first[2]>=TAU else 'benign surge'))
        events.append(ev)
        print(f"{kind:9s} mean {mu[a-1]:<4g} starts {a:5d} | first alarm {ev['detected_at']} (delay {ev['delay']}),"
              f" est. start {ev['k_hat']}, mu_hat {ev['mu_hat'] if first is None else round(first[2],2)} -> {ev['verdict']}",flush=True)
    with (OUT/'events.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(events[0]));w.writeheader();w.writerows(events)

    # Monte Carlo: how often is a change of a given size called an attack?
    rng=np.random.default_rng(SEED+1);mc=[]
    for shift in MC_SHIFTS:
        calls=[]
        for _ in range(MC_TRIALS):
            _,al=glr_alarms(rng.normal(shift,1.,300))
            calls.append(bool(al) and al[0][2]>=TAU)
        mc.append(dict(true_shift=shift,p_called_attack=float(np.mean(calls))))
        print(f'shift {shift}: P(called attack) = {mc[-1]["p_called_attack"]:.3f}',flush=True)
    (OUT/'results.json').write_text(json.dumps(dict(window=W,threshold=H,tau=TAU,confirm=CONFIRM,measured_arl0=arl0,
        events=events,monte_carlo=mc,mc_trials=MC_TRIALS),indent=2))

    # ---- Plot 1: slide-5 style, observations on top, GLR statistic below ----
    plot_stream(OUT/'01_glrt_surge_vs_attack.png',x,mu,G,regime,events,figsize=(11,6.4),detailed=True)
    # Slide version: wider aspect, short labels (the numbers go in the slide's table).
    plot_stream(OUT/'03_slide_glrt_stream.png',x,mu,G,regime,events,figsize=(13,3.9),detailed=False)

    # ---- Plot 2: probability a change is called an attack, by its true size ----
    fig,ax=plt.subplots(figsize=(8.4,4.2))
    sh=[r['true_shift'] for r in mc];p=[r['p_called_attack'] for r in mc]
    ax.axvspan(1.5,3.,color=ATTACK,alpha=.08,lw=0)
    ax.text(1.88,.8,'grey zone:\nsmall attacks are\noften called\ncreator traffic',ha='center',va='center',fontsize=9,color=MUTED)
    ax.plot(sh,p,'o-',color=BASELINE,lw=2,ms=6)
    ax.axvline(TAU,color=INK,ls='--',lw=1,label=f'attack cut-off $\\hat\\mu$ ≥ {TAU:g}')
    ax.annotate('creator video\n(μ = 0.75)',(.75,p[MC_SHIFTS.index(.75)]),xytext=(.6,.35),fontsize=9,color=SURGE,
                arrowprops=dict(arrowstyle='->',color=SURGE))
    ax.set(xlabel='true mean shift of the change',ylabel='P(change is called an attack)',ylim=(-.03,1.05),
           title='Only the size separates a surge from an attack')
    ax.grid(alpha=.18);ax.legend(fontsize=9,loc='lower right')
    fig.tight_layout();fig.savefig(OUT/'02_p_called_attack_vs_shift.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE GLRT surge vs attack',flush=True)
if __name__=='__main__':main()
