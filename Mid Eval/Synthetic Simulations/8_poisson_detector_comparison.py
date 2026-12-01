"""Part 5.6: ARL-calibrated Poisson oracle / mismatched / windowed GLR.

Run: python 8_poisson_detector_comparison.py
All synthetic counts, independent null calibration and held-out null verification.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'8_poisson_detector_comparison';OUT.mkdir(parents=True,exist_ok=True)
SEED=566161;L0=20.;ACTUAL=[23.,27.,40.];DESIGN=40.;WINDOW=100
TARGET_ARL=200.;CAL=420;VERIFY=650;POST=900;MAX_STEPS=26000

def kl_poisson(l1,l0=L0):return l1*np.log(l1/l0)+l0-l1

def stopping(method,design,threshold,actual,seed,n,max_steps=MAX_STEPS,allow_censor=False):
    rng=np.random.default_rng(seed)
    w=np.zeros(n);alarms=np.zeros(n,dtype=int)
    if method=='glr':
        recent=np.zeros((n,WINDOW));lengths=np.arange(1,WINDOW+1,dtype=float)
    for t in range(1,max_steps+1):
        x=rng.poisson(actual,size=n)
        if method=='glr':
            recent[:,1:]=recent[:,:-1]
            recent[:,0]=x
            segment_sums=np.cumsum(recent,axis=1)
            fitted=np.maximum(L0,segment_sums/lengths)
            score=lengths*(fitted*np.log(fitted/L0)-fitted+L0)
            stat=np.max(score,axis=1)
        else:
            w=np.maximum(0.,w+x*np.log(design/L0)-(design-L0))
            stat=w
        new=(alarms==0)&(stat>=threshold)
        alarms[new]=t
        if np.all(alarms):return alarms
    if allow_censor:
        alarms[alarms==0]=max_steps+1
        return alarms
    raise RuntimeError(f'{method} design={design}, actual={actual}: {(alarms==0).sum()} missing alarms in {max_steps} steps')

def calibrate(method,design,seed):
    low,high=.2,9.0
    def arl(b):return stopping(method,design,b,L0,seed,CAL,max_steps=2800,allow_censor=True).mean()
    while arl(high)<TARGET_ARL:
        high+=3.
        if high>28:raise RuntimeError('Threshold bracket not found')
    for _ in range(9):
        mid=(low+high)/2
        if arl(mid)<TARGET_ARL:low=mid
        else:high=mid
    return (low+high)/2

def ci(arr):
    mid=float(arr.mean());s=float(np.std(arr,ddof=1)/np.sqrt(len(arr)))
    return mid,max(0,mid-1.96*s),mid+1.96*s

def save(p):
    if p not in {'01_poisson_achieved_arl.png','02_poisson_delay_vs_attack_rate.png'}: plt.close();return
    plt.tight_layout();plt.savefig(OUT/p,dpi=165,bbox_inches='tight');plt.close()

def validate_glr_math():
    seq=np.array([18,21,26,34]);m=np.arange(1,len(seq)+1,dtype=float)
    sums=np.cumsum(seq[::-1]);rates=np.maximum(L0,sums/m)
    scores=m*(rates*np.log(rates/L0)-rates+L0)
    direct=[]
    for k in range(len(seq)):
        segment=seq[k:];rate=max(L0,float(np.mean(segment)))
        direct.append(float(np.sum(segment)*np.log(rate/L0)-len(segment)*(rate-L0)))
    np.testing.assert_allclose(max(scores),max(direct),atol=1e-12)

def main():
    validate_glr_math()
    methods=[('oracle',a,'Oracle Poisson CUSUM') for a in ACTUAL]+[('fixed',DESIGN,'Mismatched Poisson CUSUM'),('glr',None,'Poisson GLR')]
    thresholds={}
    for i,(kind,design,label) in enumerate(methods):
        thresholds[(kind,design)]=calibrate(kind,design,SEED+100*i)
        print('threshold',kind,design,round(thresholds[(kind,design)],3),flush=True)
    rows=[]
    for j,l1 in enumerate(ACTUAL):
        for i,(kind,design,label) in enumerate([('oracle',l1,'Oracle Poisson CUSUM'),('fixed',DESIGN,'Mismatched Poisson CUSUM'),('glr',None,'Poisson GLR')]):
            b=thresholds[(kind,design)]
            null=stopping(kind,design,b,L0,SEED+5000+100*j+i,VERIFY)
            post=stopping(kind,design,b,l1,SEED+6000+100*j,POST)-1
            arl,low,high=ci(null);delay,dl,dh=ci(post)
            rows.append(dict(real_lambda=l1,method=label,design_lambda='' if design is None else design,
                glr_window=WINDOW if kind=='glr' else '',threshold=b,achieved_arl0=arl,
                arl_ci_low=low,arl_ci_high=high,achieved_far=1/arl,
                mean_delay=delay,delay_ci_low=dl,delay_ci_high=dh,
                poisson_KL=kl_poisson(l1),kl_delay_leading_scale=np.log(arl)/kl_poisson(l1),
                verification_trials=VERIFY,postchange_trials=POST))
            print('result lambda',l1,label,'ARL',round(arl,1),'delay',round(delay,1),flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(lambda0=L0,actual_lambda=ACTUAL,design_lambda=DESIGN,window=WINDOW,
      target_arl=TARGET_ARL,cal_trials=CAL,verify_trials=VERIFY,post_trials=POST,seed=SEED,rows=rows),indent=2))
    labels=['Oracle Poisson CUSUM','Mismatched Poisson CUSUM','Poisson GLR'];colors=['#356DA0','#D48B54','#618776']
    xs=np.arange(len(ACTUAL));width=.24;fig,ax=plt.subplots(figsize=(10,5))
    for i,label in enumerate(labels):
        v=[r for r in rows if r['method']==label];x=xs+(i-1)*width;y=[r['achieved_arl0'] for r in v]
        ax.bar(x,y,width,color=colors[i],label=label)
        ax.errorbar(x,y,yerr=[[r['achieved_arl0']-r['arl_ci_low'] for r in v],[r['arl_ci_high']-r['achieved_arl0'] for r in v]],fmt='none',capsize=3,ecolor='#383838')
    ax.axhline(TARGET_ARL,linestyle='--',color='#444',label=f'Target ARL {TARGET_ARL:g}')
    ax.set_xticks(xs,[str(v) for v in ACTUAL]);ax.set(xlabel='Actual event rate after change',ylabel='Verified ARL0, 95% approx CI',title='01 | False-alarm verification on separate normal-only runs');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.18);save('01_poisson_achieved_arl.png')
    fig,ax=plt.subplots(figsize=(10,5))
    for i,label in enumerate(labels):
        v=[r for r in rows if r['method']==label]
        ax.errorbar(ACTUAL,[r['mean_delay'] for r in v],
            yerr=[[r['mean_delay']-r['delay_ci_low'] for r in v],[r['delay_ci_high']-r['mean_delay'] for r in v]],
            marker='o',capsize=3,color=colors[i],label=label)
    ax.set(xlabel='Actual Poisson event rate after change (normal rate = 20)',ylabel='Mean detection delay, change at t=1',title='02 | Detecting unknown synthetic traffic-rate increases');ax.legend();ax.grid(alpha=.2);save('02_poisson_delay_vs_attack_rate.png')
    fig,ax=plt.subplots(figsize=(10,5));reference={r['real_lambda']:r['mean_delay'] for r in rows if r['method']==labels[0]}
    for i,label in enumerate(labels):
        v=[r for r in rows if r['method']==label]
        ax.plot(ACTUAL,[r['mean_delay']/reference[r['real_lambda']] for r in v],marker='o',label=label,color=colors[i])
    ax.axhline(1,color='#444',linestyle='--');ax.set(xlabel='Actual Poisson event rate',ylabel='Mean delay / oracle mean delay',title='03 | Sensitivity to incorrect fixed attack intensity');ax.legend();ax.grid(alpha=.2);save('03_poisson_relative_delay_penalty.png')
    plt.figure(figsize=(9,4.7));lams=np.linspace(20.25,42,100);plt.plot(lams,[kl_poisson(v) for v in lams],label='Exact Poisson KL');plt.scatter(ACTUAL,[kl_poisson(v) for v in ACTUAL],color='#CC7B49',label='Simulated intensities');plt.xlabel('Post-change event rate (normal=20)');plt.ylabel('KL divergence per time bin');plt.title('04 | Larger rate changes carry more information per observation');plt.legend();plt.grid(alpha=.2);save('04_poisson_kl_information.png')
    print('DONE 5.6',flush=True)
if __name__=='__main__':main()
