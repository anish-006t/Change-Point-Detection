"""Multi-regime Gaussian scenario: benign traffic surge versus genuine attacks.

Run: python 10_multi_regime_scenario.py
Mean sequence 0 -> 0.75 -> 0 -> 3 -> 0 -> 6 -> 0 -> 2.5. The 0.75 regime is a BENIGN surge
(e.g. a popular creator releasing a video): a real distribution change, but not an attack, so an
alarm there is an operational false alarm. Two renewal CUSUMs (reset to 0 after every alarm) are
calibrated separately to the same benign ARL0:
  * sensitive CUSUM, designed for delta_d=0.75  -> flags any rise, including the benign surge;
  * attack-tuned CUSUM, designed for delta_d=2.5 (smallest attack of interest).
Under the surge, E[l] = delta_d*0.75 - delta_d^2/2 = -1.25 for the attack-tuned design, so evidence
drifts down on average; but its large per-sample LLR variance makes single spikes cross b, and the
surge raises that spike rate. Over a long surge it still alarms, only later and less often.
"""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent/'results'/'10_multi_regime_scenario';OUT.mkdir(parents=True,exist_ok=True)
SEED=1010;TARGET_ARL=2000.;CAL_TRIALS=400;VERIFY_TRIALS=650;SCENARIO_TRIALS=1000
SEG_LEN=300
# (true mean, kind, display label)
SEGMENTS=[(0.,'baseline','Baseline'),(.75,'benign','Benign surge\n(video release)'),(0.,'baseline','Baseline'),
          (3.,'attack','Attack'),(0.,'baseline','Baseline'),(6.,'attack','Attack'),
          (0.,'baseline','Baseline'),(2.5,'attack','Attack')]
DETECTORS=[('sensitive',.75,'Sensitive CUSUM (designed for 0.75)','#2a78d6'),
           ('attack_tuned',2.5,'Attack-tuned CUSUM (designed for 2.5)','#eb6834')]
SHADE={'baseline':None,'benign':'#1baf7a','attack':'#e34948'}
INK='#0b0b0b';MUTED='#52514e'

def scenario_means():
    return np.concatenate([np.full(SEG_LEN,m) for m,_,_ in SEGMENTS])

def segment_bounds():
    # 1-indexed observation numbers [start,end] per segment.
    return [(1+i*SEG_LEN,(i+1)*SEG_LEN) for i in range(len(SEGMENTS))]

def run_cusum(x,design,threshold):
    """Renewal CUSUM over rows of x (trials x T). Returns statistic and boolean alarm matrix."""
    w=np.zeros(x.shape[0]);W=np.zeros(x.shape);alarms=np.zeros(x.shape,dtype=bool)
    for t in range(x.shape[1]):
        w=np.maximum(0.,w+design*x[:,t]-.5*design**2)
        fired=w>=threshold
        W[:,t]=w;alarms[:,t]=fired;w[fired]=0.
    return W,alarms

def null_stopping_times(design,threshold,seed,trials,max_steps,allow_censored=False):
    rng=np.random.default_rng(seed)
    w=np.zeros(trials);alarm=np.zeros(trials,dtype=np.int64)
    for t in range(1,max_steps+1):
        w=np.maximum(0.,w+design*rng.normal(0.,1.,size=trials)-.5*design**2)
        alarm[(alarm==0)&(w>=threshold)]=t
        if np.all(alarm):return alarm
    if allow_censored:
        alarm[alarm==0]=max_steps+1
        return alarm
    raise RuntimeError(f'design={design}: {(alarm==0).sum()} censored stopping times')

def calibrate(design,seed):
    # Fixed seed across thresholds keeps the mean stopping time monotone in b.
    lo,hi=.5,12.
    def mean_at(b):return null_stopping_times(design,b,seed,CAL_TRIALS,max_steps=int(6*TARGET_ARL),allow_censored=True).mean()
    while mean_at(hi)<TARGET_ARL:
        hi+=4.
        if hi>40:raise RuntimeError('Could not bracket target ARL')
    for _ in range(10):
        mid=(lo+hi)/2
        if mean_at(mid)<TARGET_ARL:lo=mid
        else:hi=mid
    return (lo+hi)/2

def ci(a):
    a=np.asarray(a,dtype=float)
    if len(a)<2:return (float(a.mean()) if len(a) else float('nan'),float('nan'),float('nan'))
    m=float(a.mean());se=float(a.std(ddof=1)/np.sqrt(len(a)))
    return m,max(0.,m-1.96*se),m+1.96*se

def shade_segments(ax,label_y=None):
    for (start,end),(mean,kind,label) in zip(segment_bounds(),SEGMENTS):
        if SHADE[kind]:ax.axvspan(start-.5,end+.5,color=SHADE[kind],alpha=.12,lw=0)
        if label_y is not None:
            ax.text((start+end)/2,label_y,f'{label}\nμ={mean:g}',ha='center',va='top',fontsize=8,color=INK if kind!='baseline' else MUTED,
                    transform=ax.get_xaxis_transform())
    for start,_ in segment_bounds()[1:]:ax.axvline(start-.5,color=MUTED,lw=.6,alpha=.5)

def segment_stats(alarms):
    """Per segment: P(any alarm), first-alarm delay among runs that alarmed, mean alarm count."""
    out=[]
    for i,((start,end),(mean,kind,label)) in enumerate(zip(segment_bounds(),SEGMENTS)):
        block=alarms[:,start-1:end];hit=block.any(axis=1)
        delays=np.argmax(block[hit],axis=1)  # first changed observation alarm = delay 0
        d,dl,dh=ci(delays)
        out.append(dict(segment=i+1,kind=kind,true_mean=mean,start=start,end=end,
                        p_alarm=float(hit.mean()),mean_alarm_count=float(block.sum(axis=1).mean()),
                        first_alarm_delay=d,delay_ci_low=dl,delay_ci_high=dh,runs_alarmed=int(hit.sum())))
    return out

def save(name):
    plt.tight_layout();plt.savefig(OUT/name,dpi=165,bbox_inches='tight');plt.close()

def main():
    mu=scenario_means();T=len(mu);t_axis=np.arange(1,T+1)
    thresholds={};achieved={}
    for i,(key,design,label,_) in enumerate(DETECTORS):
        b=calibrate(design,SEED+100*i)
        null=null_stopping_times(design,b,SEED+500+i,VERIFY_TRIALS,max_steps=int(40*TARGET_ARL))
        thresholds[key]=b;achieved[key]=ci(null)
        print('calibrated',key,'b=',round(b,3),'achieved ARL0',round(achieved[key][0],1),flush=True)

    # One seeded realisation: the published dataset and the illustrative trajectory.
    rng=np.random.default_rng(SEED);x=mu+rng.normal(0.,1.,size=T)
    kinds=np.concatenate([[k]*SEG_LEN for _,k,_ in SEGMENTS])
    with (OUT/'dataset.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['t','x','true_mean','regime','is_attack'])
        for t,xi,m,k in zip(t_axis,x,mu,kinds):wr.writerow([t,f'{xi:.6f}',m,k,int(k=='attack')])
    single={}
    for key,design,_,_ in DETECTORS:
        W,al=run_cusum(x[None,:],design,thresholds[key]);single[key]=(W[0],al[0])

    # Monte Carlo over independent realisations of the whole scenario.
    mc_x=mu+np.random.default_rng(SEED+9000).normal(0.,1.,size=(SCENARIO_TRIALS,T))
    rows=[];any_baseline={}
    base_cols=np.concatenate([np.arange(a-1,b) for (a,b),(_,k,_) in zip(segment_bounds(),SEGMENTS) if k=='baseline'])
    for key,design,label,_ in DETECTORS:
        _,al=run_cusum(mc_x,design,thresholds[key])
        any_baseline[key]=float(al[:,base_cols].any(axis=1).mean())
        for r in segment_stats(al):
            rows.append(dict(detector=label,design_shift=design,threshold=thresholds[key],
                             achieved_arl0=achieved[key][0],**r))
        surge=[r for r in rows if r['design_shift']==design and r['kind']=='benign'][0]
        print(key,'surge P(alarm)=',round(surge['p_alarm'],3),'any-baseline P(alarm)=',round(any_baseline[key],3),flush=True)
    with (OUT/'summary.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(dict(config=dict(segments=[dict(mean=m,kind=k) for m,k,_ in SEGMENTS],
        segment_length=SEG_LEN,target_arl=TARGET_ARL,calibration_trials=CAL_TRIALS,verify_trials=VERIFY_TRIALS,
        scenario_trials=SCENARIO_TRIALS,seed=SEED),
        detectors={k:dict(design_shift=d,threshold=thresholds[k],achieved_arl0=achieved[k][0],
                          arl_ci_low=achieved[k][1],arl_ci_high=achieved[k][2],
                          p_any_baseline_false_alarm=any_baseline[k],
                          expected_llr_under_surge=d*.75-.5*d*d) for k,d,_,_ in DETECTORS},rows=rows),indent=2))

    # Plot 1: the dataset itself.
    fig,ax=plt.subplots(figsize=(12,4.6))
    shade_segments(ax,label_y=.98)
    ax.plot(t_axis,x,color='#8a8984',lw=.6,label='Observation $X_t$')
    ax.plot(t_axis,mu,color=INK,lw=2,label='True mean (unknown to detector)')
    ax.set_ylim(x.min()-1,x.max()+4.5)
    ax.set(xlabel='Observation number',ylabel='$X_t$',title='01 | Synthetic stream: benign surge (green) versus attacks (red)')
    ax.legend(loc='upper left',bbox_to_anchor=(0,.8),fontsize=8);ax.grid(alpha=.15);save('01_scenario_observations.png')

    # Plot 2: both detectors on the same realisation.
    fig,axes=plt.subplots(2,1,figsize=(12,6.8),sharex=True)
    for ax,(key,design,label,color) in zip(axes,DETECTORS):
        W,al=single[key];b=thresholds[key]
        shade_segments(ax)
        ax.plot(t_axis,W,color=color,lw=.7)
        ax.axhline(b,color=INK,ls='--',lw=1)
        for (start,end),(_,kind,_) in zip(segment_bounds(),SEGMENTS):
            idx=np.flatnonzero(al[start-1:end])
            if len(idx):
                first=start+idx[0]
                marker={'attack':'v','benign':'X','baseline':'X'}[kind]
                mcolor={'attack':INK,'benign':'#1baf7a','baseline':'#e34948'}[kind]
                ax.scatter([first],[b*1.3],marker=marker,s=70,color=mcolor,zorder=5,edgecolor='white',linewidth=.8)
            ax.text((start+end)/2,1.01,f'{len(idx)} alarm{"s" if len(idx)!=1 else ""}',ha='center',va='bottom',fontsize=8,
                    color=INK if len(idx) else MUTED,transform=ax.get_xaxis_transform())
        ax.set_ylim(0,b*1.45);ax.set_ylabel('$W_t$')
        ax.set_title(f'{label}: calibrated threshold b={b:.2f}',fontsize=10,loc='left',pad=16);ax.grid(alpha=.15)
    handles=[plt.Line2D([],[],color=DETECTORS[0][3],lw=1.5),plt.Line2D([],[],color=DETECTORS[1][3],lw=1.5),plt.Line2D([],[],color=INK,ls='--'),
             plt.Line2D([],[],marker='v',ls='',color=INK,ms=8),plt.Line2D([],[],marker='X',ls='',color='#1baf7a',ms=8),
             plt.Line2D([],[],marker='X',ls='',color='#e34948',ms=8)]
    labels=['Sensitive CUSUM $W_t$ (resets after each alarm)','Attack-tuned CUSUM $W_t$ (resets after each alarm)','Threshold b',
            'First alarm in attack (detection)','First alarm in benign surge (operational false alarm)','First alarm in baseline (false alarm)']
    fig.legend(handles,labels,loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(.5,-.06),frameon=False)
    axes[-1].set_xlabel('Observation number')
    fig.suptitle('02 | Same stream, two designs: who alarms on the benign surge?',fontsize=12);save('02_cusum_two_detectors.png')

    # Plot 3: Monte Carlo P(any alarm) and alarm rate in each regime.
    nonbase=[i for i,(_,k,_) in enumerate(SEGMENTS) if k!='baseline']
    names=[f'{"Surge" if SEGMENTS[i][1]=="benign" else "Attack"} μ={SEGMENTS[i][0]:g}' for i in nonbase]
    base_rate={key:float(np.mean([row['mean_alarm_count'] for row in rows if row['design_shift']==d and row['kind']=='baseline']))*100/SEG_LEN
               for key,d,_,_ in DETECTORS}
    fig,(ax1,ax2)=plt.subplots(1,2,figsize=(13,4.8));width=.36
    for k,(key,design,label,color) in enumerate(DETECTORS):
        r=[row for row in rows if row['design_shift']==design]
        ys=[r[i]['p_alarm'] for i in nonbase]+[any_baseline[key]];xx=np.arange(len(ys))+(k-.5)*width
        ax1.bar(xx,ys,width*.94,color=color,label=label)
        for xb,y in zip(xx,ys):ax1.text(xb,y+.015,f'{y:.2f}',ha='center',fontsize=8,color=INK)
        rates=[r[i]['mean_alarm_count']*100/SEG_LEN for i in nonbase]+[base_rate[key]];xx=np.arange(len(rates))+(k-.5)*width
        ax2.bar(xx,rates,width*.94,color=color,label=label)
        for xb,y in zip(xx,rates):ax2.text(xb,y*1.12,f'{y:.2g}',ha='center',fontsize=8,color=INK)
    ax1.set_xticks(np.arange(len(names)+1),names+['Any baseline\nsegment']);ax1.set_ylim(0,1.12)
    ax1.set(ylabel=f'P(at least one alarm in regime)\n{SCENARIO_TRIALS} simulated streams',title='Does the detector alarm at all?')
    ax2.set_xticks(np.arange(len(names)+1),names+['Baseline\n(average)']);ax2.set_yscale('log')
    ax2.set(ylabel='Alarms per 100 samples (log scale)\nrenewal CUSUM, reset after each alarm',title='How often does it keep alarming?')
    for ax in (ax1,ax2):ax.grid(axis='y',alpha=.18)
    ax1.legend(fontsize=8,loc='lower left')
    fig.suptitle('03 | Both designs eventually alarm on the benign surge; alarm rate separates it from attacks',fontsize=12)
    save('03_alarm_probability_and_rate_by_regime.png')

    # Plot 4: first-alarm delay in each non-baseline regime.
    fig,ax=plt.subplots(figsize=(10,4.8))
    for k,(key,design,label,color) in enumerate(DETECTORS):
        r=[row for row in rows if row['design_shift']==design]
        for j,i in enumerate(nonbase):
            row=r[i];xb=j+(k-.5)*width
            if row['runs_alarmed']<20:
                ax.text(xb,.5,f'alarmed in\n{row["runs_alarmed"]}/{SCENARIO_TRIALS}\nruns',ha='center',fontsize=7,color=MUTED);continue
            ax.bar(xb,row['first_alarm_delay'],width*.94,color=color,label=label if j==0 else None)
            ax.errorbar(xb,row['first_alarm_delay'],yerr=[[row['first_alarm_delay']-row['delay_ci_low']],[row['delay_ci_high']-row['first_alarm_delay']]],
                        fmt='none',ecolor=INK,capsize=3)
            ax.text(xb,row['delay_ci_high']+.4,f'{row["first_alarm_delay"]:.1f}',ha='center',fontsize=8,color=INK)
    ax.set_xticks(np.arange(len(nonbase)),names)
    ax.set(ylabel='Mean first-alarm delay (samples)\namong runs that alarmed (95% approx. CI)',
           title='04 | Attack-tuned design delays the surge alarm; attacks are caught in a few samples')
    ax.legend(fontsize=8);ax.grid(axis='y',alpha=.18);save('04_first_alarm_delay_by_regime.png')
    print('DONE multi-regime scenario',flush=True)
if __name__=='__main__':main()
