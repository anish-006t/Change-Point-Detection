"""Part 5.5: independently ARL-calibrated Gaussian oracle / mismatched / windowed GLR.

Run: python 6_gaussian_glr_comparison.py
Each numerical result is computed using the actual stopping time, not a fixed-horizon proxy.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'6_gaussian_glr_comparison';OUT.mkdir(parents=True,exist_ok=True)
SEED=551234;TARGET_ARL=250.;WINDOW=80; CAL_TRIALS=420; VERIFY_TRIALS=650;DELAY_TRIALS=900
ACTUAL_SHIFTS=[.3,.4,.5,.6,.75,.9,1.,1.25,1.5];FIXED_DESIGN=1.25;MAX_STEPS=20000
# The original study used shifts [.4,.75,1.25]; their seeds are kept so those results reproduce exactly.
ORIGINAL_SHIFTS=[.4,.75,1.25]
def shift_index(a):return ORIGINAL_SHIFTS.index(a) if a in ORIGINAL_SHIFTS else 10+ACTUAL_SHIFTS.index(a)

def stopping_times(method,design,threshold,mean,seed,trials,max_steps=MAX_STEPS,allow_censored=False):
    rng=np.random.default_rng(seed)
    w=np.zeros(trials);alarm=np.zeros(trials,dtype=np.int32)
    if method=='glr':
        recent=np.zeros((trials,WINDOW));m=np.arange(1,WINDOW+1,dtype=float)
    for t in range(1,max_steps+1):
        x=rng.normal(mean,1.,size=trials)
        if method=='glr':
            recent[:,1:]=recent[:,:-1]
            recent[:,0]=x
            sums=np.cumsum(recent,axis=1)
            val=np.max(np.maximum(sums,0.)**2/(2*m),axis=1)
        else:
            w=np.maximum(0.,w+design*x-.5*design**2)
            val=w
        newly=(alarm==0)&(val>=threshold)
        alarm[newly]=t
        if np.all(alarm):return alarm
    if allow_censored:
        alarm[alarm==0]=max_steps+1
        return alarm
    raise RuntimeError(f'{method} design={design}, change={mean}: {(alarm==0).sum()} censored stopping times')

def calibrate(method,design,seed):
    # Fixed seeds across threshold trials produce monotone mean stopping times.
    lo,hi=.5,8.
    def mean_at(b):return stopping_times(method,design,b,0.,seed,CAL_TRIALS,max_steps=2500,allow_censored=True).mean()
    while mean_at(hi)<TARGET_ARL:
        hi+=3.
        if hi>32:raise RuntimeError('Could not bracket target ARL')
    for _ in range(9):
        mid=(lo+hi)/2
        if mean_at(mid)<TARGET_ARL:lo=mid
        else:hi=mid
    return (lo+hi)/2

def ci(a):
    m=float(np.mean(a));se=float(np.std(a,ddof=1)/np.sqrt(len(a)))
    return m,max(0.,m-1.96*se),m+1.96*se

def save(name):
    if name not in {'01_actual_arl_matching.png','02_delay_vs_actual_shift.png'}: plt.close();return
    plt.tight_layout();plt.savefig(OUT/name,dpi=160,bbox_inches='tight');plt.close()

def validate_glr_math():
    # Direct candidate enumeration versus vectorized positive-mean segment GLR.
    seq=np.array([.25,-.50,1.5, .30]);m=np.arange(1,len(seq)+1)
    left=np.cumsum(seq[::-1]);scores=np.maximum(left,0)**2/(2*m)
    direct=[]
    for k in range(len(seq)):
        segment=seq[k:];m0=len(segment);estimated=max(0.,float(np.mean(segment)))
        direct.append(float(estimated*np.sum(segment)-.5*m0*estimated**2))
    np.testing.assert_allclose(max(scores),max(direct),atol=1e-12)

def main():
    validate_glr_math()
    # calibration seeds follow the original method order: oracle(.4), oracle(.75), oracle(1.25), fixed, glr
    calib_index={('oracle',a):shift_index(a) for a in ACTUAL_SHIFTS}
    calib_index.update({('fixed',FIXED_DESIGN):3,('glr',None):4})
    thresholds={}
    for key,i in sorted(calib_index.items(),key=lambda kv:kv[1]):
        thresholds[key]=calibrate(key[0],key[1],SEED+100*i)
        print('calibrated',key[0],key[1],'b=',round(thresholds[key],3),flush=True)
    rows=[]
    for actual in ACTUAL_SHIFTS:
        j=shift_index(actual)
        for i,(method,design,label) in enumerate([('oracle',actual,'Oracle CUSUM'),('fixed',FIXED_DESIGN,'Mismatched CUSUM'),('glr',None,'Windowed GLR')]):
            b=thresholds[(method,design)]
            null=stopping_times(method,design,b,0.,SEED+2000+10*j+i,VERIFY_TRIALS)
            # The same post-change RNG sequence for all three methods at a given strength.
            post=stopping_times(method,design,b,actual,SEED+3000+100*j,DELAY_TRIALS)-1
            arl,al,ah=ci(null);delay,dl,dh=ci(post)
            rows.append(dict(actual_shift=actual,method=label,design_shift='' if design is None else design,
                window=WINDOW if method=='glr' else '',threshold=b,
                achieved_arl0=arl,arl_ci_low=al,arl_ci_high=ah,achieved_far=1/arl,
                delay=delay,delay_ci_low=dl,delay_ci_high=dh,
                monte_carlo_null=VERIFY_TRIALS,monte_carlo_change=DELAY_TRIALS))
            print('result shift',actual,label,'ARL',round(arl,1),'delay',round(delay,1),flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(config=dict(target_arl=TARGET_ARL,window=WINDOW,actual_shifts=ACTUAL_SHIFTS,
      fixed_design=FIXED_DESIGN,calibration_trials=CAL_TRIALS,verify_trials=VERIFY_TRIALS,delay_trials=DELAY_TRIALS),rows=rows),indent=2))
    labels=['Oracle CUSUM','Mismatched CUSUM','Windowed GLR'];colors=['#356DA0','#D48B54','#618776']
    # Plot 1: actual verified ARL: fairness not merely intended targets.
    fig,ax=plt.subplots(figsize=(12,5));xx=np.arange(len(ACTUAL_SHIFTS));width=.26
    for k,label in enumerate(labels):
        group=[r for r in rows if r['method']==label]
        offset=xx+(k-1)*width;ys=[r['achieved_arl0'] for r in group]
        ax.bar(offset,ys,width,label=label,color=colors[k]);ax.errorbar(offset,ys,
          yerr=[[r['achieved_arl0']-r['arl_ci_low'] for r in group],[r['arl_ci_high']-r['achieved_arl0'] for r in group]],fmt='none',ecolor='#333333',capsize=3)
    ax.axhline(TARGET_ARL,linestyle='--',color='#444444',label=f'Target ARL={TARGET_ARL:g}')
    ax.set_xticks(xx, [str(x) for x in ACTUAL_SHIFTS]);ax.set(xlabel='Actual mean shift',ylabel='Verified ARL0 (95% approx. CI)',title='01 | Check achieved false-alarm constraint before comparing delay');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.18);save('01_actual_arl_matching.png')
    # Plot 2: detection delay comparisons (linear axis, 0 lifted off the x-axis; sized for the slide)
    fig,ax=plt.subplots(figsize=(8.4,4.2))
    for k,label in enumerate(labels):
        group=[r for r in rows if r['method']==label]
        ax.errorbar(ACTUAL_SHIFTS,[r['delay'] for r in group],
            yerr=[[r['delay']-r['delay_ci_low'] for r in group],[r['delay_ci_high']-r['delay'] for r in group]],
            fmt='o-',ms=5,lw=2,capsize=3,label=label,color=colors[k])
    top=max(r['delay_ci_high'] for r in rows)
    ax.set_ylim(-.05*top,1.08*top);ax.set_xticks(ACTUAL_SHIFTS);ax.tick_params(axis='x',labelsize=9)
    ax.axvline(FIXED_DESIGN,color='#52514e',ls=':',lw=1)
    ax.text(FIXED_DESIGN+.02,.55*top,f'mismatched design\nδ = {FIXED_DESIGN:g}',fontsize=8.5,color='#52514e')
    ax.set(xlabel='Actual Gaussian mean shift δ',ylabel='Average detection delay (samples)',title='02 | Unknown shift: GLR versus wrong fixed-design CUSUM')
    ax.grid(alpha=.2);ax.legend(fontsize=9,loc='upper right');save('02_delay_vs_actual_shift.png')
    # Plot 3: relative slowdown compared with oracle; mark reference.
    fig,ax=plt.subplots(figsize=(10,5));oracle={r['actual_shift']:r['delay'] for r in rows if r['method']=='Oracle CUSUM'}
    for k,label in enumerate(labels):
        group=[r for r in rows if r['method']==label]
        ax.plot(ACTUAL_SHIFTS,[r['delay']/oracle[r['actual_shift']] for r in group],marker='o',label=label,color=colors[k])
    ax.axhline(1,color='#444444',linestyle='--');ax.set(xlabel='Actual Gaussian mean shift',ylabel='Delay / oracle delay (1=oracle)',title='03 | Relative delay penalty for missing the true attack magnitude');ax.grid(alpha=.2);ax.legend();save('03_delay_relative_to_oracle.png')
    print('DONE 5.5',flush=True)
if __name__=='__main__':main()
