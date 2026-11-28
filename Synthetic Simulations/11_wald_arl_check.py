"""Slide 20: CUSUM measured ARL0 at 8 thresholds versus Wald's identity and Lorden's bound.

Run: python 11_wald_arl_check.py
CUSUM restarts from 0, so it is a sequence of SPRT cycles on (0, b). Wald's identity plus
E_inf[e^l] = 1 (l is an LLR) and a renewal argument give
    ARL0 ~= (e^b - b - 1) / D(f0||f1),   D = delta^2/2.
Plain Wald ignores the overshoot of b; Siegmund's correction b -> b + 2*0.583*delta fixes it.
Lorden's bound ARL0 >= e^b (Ville's inequality + regeneration) is rigorous but distribution-free, hence loose.
b = 3, 4, 5, 6 reuse the Part 5.3 seeds (3_monte_carlo_arl.py), so they reproduce slide 19 exactly.
"""
import csv,json
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'11_wald_arl_check';OUT.mkdir(parents=True,exist_ok=True)
SEED=530311;DELTA=.75;D=DELTA**2/2;M=1400;RHO=.583
PART_5_3_THRESHOLDS=[3.,4.,5.,6.]
THRESHOLDS=[2.5,3.,3.5,4.,4.5,5.,5.5,6.]

def no_change_stopping_times(b,seed,trials=M,delta=DELTA,max_steps=100000):
    # Identical to 3_monte_carlo_arl.py, so shared seeds give identical stopping times.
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

def lorden(b):return np.exp(b)
def wald(b):return (np.exp(b)-b-1)/D
def wald_overshoot(b):return wald(b+2*RHO*DELTA)

def main():
    rows=[]
    for k,b in enumerate(THRESHOLDS):
        seed=SEED+PART_5_3_THRESHOLDS.index(b) if b in PART_5_3_THRESHOLDS else SEED+100+k
        t=no_change_stopping_times(b,seed)
        m=float(t.mean());se=float(t.std(ddof=1)/np.sqrt(len(t)));cr=float(student_t.ppf(.975,len(t)-1))
        rows.append(dict(b=b,seed=seed,measured_arl0=m,ci_low=m-cr*se,ci_high=m+cr*se,
                         lorden=lorden(b),measured_over_lorden=m/lorden(b),wald=wald(b),wald_overshoot=wald_overshoot(b),
                         measured_over_wald=m/wald(b),overshoot_rel_error=wald_overshoot(b)/m-1))
        print(f"b={b}: measured {m:.1f}  Lorden e^b {lorden(b):.1f} (x{m/lorden(b):.2f})  Wald {wald(b):.1f} (x{m/wald(b):.2f})  "
              f"Wald+overshoot {wald_overshoot(b):.1f} ({100*(wald_overshoot(b)/m-1):+.1f}%)",flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(delta=DELTA,kl=D,trials=M,rho=RHO,rows=rows),indent=2))

    fig,ax=plt.subplots(figsize=(8.4,4.75));bb=np.linspace(2.3,6.2,200)
    ax.plot(bb,lorden(bb),'--',color='#52514e',lw=1.6,label="Lorden lower bound  $e^b$")
    ax.plot(bb,wald(bb),':',color='#2a78d6',lw=2,label="Wald  $(e^b-b-1)/D$")
    ax.plot(bb,wald_overshoot(bb),'-',color='#2a78d6',lw=2,label="Wald + overshoot  $b\\to b+1.166\\,\\delta$")
    y=np.array([r['measured_arl0'] for r in rows])
    ax.errorbar(THRESHOLDS,y,yerr=[y-np.array([r['ci_low'] for r in rows]),np.array([r['ci_high'] for r in rows])-y],
                fmt='o',color='#0b0b0b',ms=7,capsize=3,zorder=5,label=f'Measured ARL$_0$ ({M:,} runs each, 95% CI)')
    ax.set_yscale('log');ax.set(xlabel='CUSUM threshold b',ylabel='ARL$_0$ (samples, log scale)',
        title="CUSUM ($\\delta$=0.75): measured ARL$_0$ vs Lorden's bound and Wald's identity")
    ax.grid(alpha=.18,which='both');ax.legend(fontsize=9,loc='upper left')
    fig.tight_layout();fig.savefig(OUT/'01_wald_arl_check.png',dpi=165,bbox_inches='tight');plt.close(fig)

    # Slide 20 version: measured vs plain Wald only (no Lorden line, no overshoot correction).
    fig,ax=plt.subplots(figsize=(8.4,5.15))  # matches the slide's left column
    ax.plot(bb,wald(bb),'-',color='#2a78d6',lw=2,label="Wald  $(e^b-b-1)/D$")
    ax.errorbar(THRESHOLDS,y,yerr=[y-np.array([r['ci_low'] for r in rows]),np.array([r['ci_high'] for r in rows])-y],
                fmt='o',color='#0b0b0b',ms=7,capsize=3,zorder=5,label='Measured ARL$_0$')
    ax.set_yscale('log');ax.set(xlabel='CUSUM threshold b',ylabel='ARL$_0$ (samples, log scale)',
        title="CUSUM ($\\delta$=0.75): measured ARL$_0$ vs Wald's identity")
    ax.grid(alpha=.18,which='both');ax.legend(fontsize=9,loc='upper left')
    fig.tight_layout();fig.savefig(OUT/'02_slide20_wald.png',dpi=165,bbox_inches='tight');plt.close(fig)
    print('DONE Wald ARL check',flush=True)
if __name__=='__main__':main()
