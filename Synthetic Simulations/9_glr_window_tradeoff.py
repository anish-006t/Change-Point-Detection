"""Part 5.7 — Gaussian one-sided GLR window size / full-history comparison.

Synthetic Gaussian X~N(0,1) before the change, X~N(delta,1) afterward.
Every candidate-window and full-history GLR detector is calibrated separately
on independent benign streams to the same nominal average run length.

Research outputs: independently verified null ARL, average post-change delay
with approximate Monte Carlo confidence intervals, and measured serial runtime.
"""
import csv
import json
import time
from collections import deque
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'/'9_glr_window_tradeoff'
OUT.mkdir(parents=True,exist_ok=True)
SEED=571027
WINDOWS=[10,25,50,100,200,None]
TARGET_ARL=180.0
CAL_TRIALS=550
VERIFY_TRIALS=750
CHANGE_TRIALS=650
SHIFTS=[0.40,0.75]
MAX_STEPS=8000


def run_stopping_times(window, threshold, mean, seed, trials, max_steps=MAX_STEPS, allow_censor=False):
    """Independent normal streams, first crossing; no premature truncation."""
    rng=np.random.default_rng(seed)
    alarms=np.zeros(trials,dtype=np.int32)
    if window is None:
        # Full-history: prefix sums for every observation since stream start.
        prefix=np.zeros((trials,max_steps+1),dtype=np.float64)
    else:
        # Finite-window streaming state: only W recent observations.
        recent=np.zeros((trials,window),dtype=np.float64)
        lengths=np.arange(1,window+1,dtype=np.float64)
    for t in range(1,max_steps+1):
        x=rng.standard_normal(trials)+mean
        if window is None:
            # A stopped trajectory never needs its history inspected again.
            active=np.flatnonzero(alarms==0)
            prefix[active,t]=prefix[active,t-1]+x[active]
            m=np.arange(t,0,-1,dtype=np.float64)
            sums=prefix[active,t,None]-prefix[active,:t]
            stat=np.max(np.maximum(sums,0)**2/(2*m),axis=1)
            alarms[active[stat>=threshold]]=t
        else:
            recent[:,1:]=recent[:,:-1]
            recent[:,0]=x
            m=lengths[:min(t,window)]
            sums=np.cumsum(recent[:,:len(m)],axis=1)
            stat=np.max(np.maximum(sums,0)**2/(2*m),axis=1)
            newly=(alarms==0)&(stat>=threshold)
            alarms[newly]=t
        if np.all(alarms): return alarms
    if allow_censor:
        alarms[alarms==0]=max_steps+1
        return alarms
    raise RuntimeError(f'Unalarmed null/changed sequences window={window}, mean={mean}, residual={(alarms==0).sum()}')


def calibrate(window,seed):
    lo,hi=.2,4.5
    def arl(b):
        return float(run_stopping_times(window,b,0.,seed,CAL_TRIALS,max_steps=2300,allow_censor=True).mean())
    while arl(hi)<TARGET_ARL:
        hi+=3.
        if hi>30:raise RuntimeError('Could not bracket target ARL')
    for _ in range(10):
        mid=(lo+hi)/2
        if arl(mid)<TARGET_ARL:lo=mid
        else:hi=mid
    return (lo+hi)/2


def summarize(values):
    a=np.asarray(values,dtype=np.float64)
    mean=float(a.mean()); sem=float(a.std(ddof=1)/np.sqrt(len(a)))
    return mean,mean-1.96*sem,mean+1.96*sem


def single_sequence_glr(x,window):
    """Exact streaming GLR scan to benchmark per-observation CPU work."""
    memory=deque(maxlen=window)
    results=np.zeros(len(x))
    for i,xi in enumerate(x):
        memory.append(float(xi))
        recent=np.fromiter(reversed(memory),dtype=np.float64)
        m=np.arange(1,len(recent)+1,dtype=np.float64)
        s=np.cumsum(recent)
        results[i]=float(np.max(np.maximum(s,0)**2/(2*m)))
    return results


def benchmark(window,seed,repeats=9,n=4000):
    data=np.random.default_rng(seed).normal(0,1,n)
    # Repeat same observations, including no alarms, for a comparable total-work benchmark.
    elapsed=[]; reference=None
    for _ in range(repeats):
        tick=time.perf_counter(); values=single_sequence_glr(data,window)
        elapsed.append(time.perf_counter()-tick)
        if reference is None:reference=values
        else:np.testing.assert_allclose(values,reference,atol=1e-12)
    return float(np.median(elapsed)*1000),n


def check_math():
    x=np.array([.3, -.5, 1.4, .7])
    for window in (2,4,None):
        result=single_sequence_glr(x,window)[-1]
        direct=[]
        for start in range(len(x)):
            seg=x[start:]
            if window is not None and len(seg)>window:continue
            fitted=max(0.,float(seg.mean()))
            direct.append(float(fitted*seg.sum()-len(seg)*fitted**2/2))
        np.testing.assert_allclose(result,max(direct),atol=1e-12)
    # W >= t equals full history for every t.
    arr=np.random.default_rng(17).standard_normal(37)
    np.testing.assert_allclose(single_sequence_glr(arr,37),single_sequence_glr(arr,None),atol=1e-12)


def save(name):
    plt.tight_layout();plt.savefig(OUT/name,dpi=165,bbox_inches='tight');plt.close()


def main():
    check_math()
    rows=[]
    for i,window in enumerate(WINDOWS):
        name='Full history' if window is None else f'W={window}'
        threshold=calibrate(window,SEED+100*i)
        null=run_stopping_times(window,threshold,0.,SEED+10000+i,VERIFY_TRIALS)
        arl,arl_low,arl_high=summarize(null)
        cpu_ms,n_timed=benchmark(window,SEED+9999)
        print(f'{name}: b={threshold:.3f} achieved ARL={arl:.1f} cpu={cpu_ms:.1f}ms/{n_timed}',flush=True)
        for j,delta in enumerate(SHIFTS):
            # Same post-change random seed for each detector with the same delta.
            changed=run_stopping_times(window,threshold,delta,SEED+20000+10*j,CHANGE_TRIALS)-1
            delay,low,high=summarize(changed)
            rows.append(dict(window='full' if window is None else window,label=name,threshold=threshold,
                achieved_arl0=arl,arl_ci_low=arl_low,arl_ci_high=arl_high,far=1/arl,
                shift=delta,mean_delay=delay,delay_ci_low=low,delay_ci_high=high,
                benchmark_ms=cpu_ms,benchmark_observations=n_timed,
                null_trials=VERIFY_TRIALS,change_trials=CHANGE_TRIALS))
            print(f'  change delta={delta:.2f}, delay={delay:.2f}',flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(
        config=dict(seed=SEED,target_arl=TARGET_ARL,windows=['full' if w is None else w for w in WINDOWS],
        shifts=SHIFTS,cal_trials=CAL_TRIALS,verify_trials=VERIFY_TRIALS,change_trials=CHANGE_TRIALS,
        benchmark_n=4000,benchmark_repeats=9),rows=rows),indent=2))
    uniq=[r for r in rows if r['shift']==SHIFTS[0]]
    labels=[r['label'] for r in uniq]; xx=np.arange(len(labels))
    fig,ax=plt.subplots(figsize=(10,5));val=[r['achieved_arl0'] for r in uniq]
    ax.errorbar(xx,val,yerr=[[r['achieved_arl0']-r['arl_ci_low'] for r in uniq],
        [r['arl_ci_high']-r['achieved_arl0'] for r in uniq]],fmt='o',capsize=4)
    ax.axhline(TARGET_ARL,color='#555555',linestyle='--',label=f'Nominal ARL = {TARGET_ARL:g}')
    ax.set_xticks(xx,labels);ax.set(ylabel='Verified mean first false-alarm time (ARL0)',
        title='5.7 | Verify false-alarm constraint across GLR windows');ax.grid(alpha=.2);ax.legend();save('01_achieved_arl_across_windows.png')
    fig,ax=plt.subplots(figsize=(10,5))
    for d in SHIFTS:
        selected=[r for r in rows if r['shift']==d]
        ax.errorbar(xx,[r['mean_delay'] for r in selected],
            yerr=[[r['mean_delay']-r['delay_ci_low'] for r in selected],
                  [r['delay_ci_high']-r['mean_delay'] for r in selected]],
            marker='o',capsize=4,label=f'Actual mean increase δ={d:g}')
    ax.set_xticks(xx,labels);ax.set(xlabel='GLR candidate-history window',ylabel='Average detection delay (samples)',
        title='5.7 | Window size versus weak/strong change delay');ax.grid(alpha=.2);ax.legend();save('02_delay_vs_window.png')
    fig,ax=plt.subplots(figsize=(10,5));runtime=[r['benchmark_ms'] for r in uniq]
    ax.plot(xx,runtime,marker='o');ax.set_xticks(xx,labels)
    ax.set(xlabel='Candidate-history window',ylabel='Median execution time (ms / 4,000 samples)',
        title='5.7 | Observed serial CPU cost of GLR scan (same synthetic stream)')
    ax.grid(alpha=.2);save('03_runtime_vs_window.png')
    print('5.7 COMPLETE',flush=True)

if __name__=='__main__':main()
