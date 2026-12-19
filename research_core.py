"""Reproducible synthetic research sandbox, metrics and transparent fidelity checks.

All generated data are synthetic. They MUST NEVER be represented as real student
observations, evidence of efficacy, or measured real-world fidelity.
"""
from __future__ import annotations
import io
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy import stats

SYNTHETIC_SEED=20271122
FEATURES_NUMERIC=['pre','post','gain','retention','events','minutes','satisfaction','completion_pct',
                  'quiz_accuracy','active_days','recommendation_uptake','learning_efficiency',
                  'weekly_engagement','risk_score']
CF_NUMERIC=['pre','post','events','minutes','completion_pct','quiz_accuracy','satisfaction','active_days']
CF_CATEGORICAL=['course_id','arm','dropout']
PAIR_FIELDS=['pre','post','events','minutes','quiz_accuracy','completion_pct','satisfaction']

def synthetic_study(n_per_course=240, seed=SYNTHETIC_SEED):
    """Generate fictional RCT-like records per course. Assumed uplift is coded in.

    Reproducible and realistic-looking *patterns* are not a real-data reference.
    """
    if n_per_course<20 or n_per_course%2:raise ValueError('Need an even >=20 per course')
    rng=np.random.default_rng(seed)
    rows=[]
    for course,base in [('PYTHON',51),('BIS',55)]:
        group=np.array(['adaptive']*(n_per_course//2)+['control']*(n_per_course//2))
        rng.shuffle(group)
        n=len(group)
        adaptive=(group=='adaptive')
        prior=rng.normal(0,1,n)
        pre=np.clip(base+11*prior+rng.normal(0,8,n),8,92)
        weeks=np.arange(1,13)
        # Simulated course participation curve, attenuating mildly over time.
        weekly=np.maximum(0,np.rint(np.clip(2.2+adaptive[:,None]*0.8+0.025*pre[:,None]
              -0.09*weeks[None,:]+rng.normal(0,1.2,(n,12)),0,8))).astype(int)
        active_days=np.minimum(84,np.maximum(1,weekly.sum(axis=1)+rng.poisson(3,n)))
        events=np.maximum(1,weekly.sum(axis=1)+rng.poisson(8,n))
        minutes=np.clip(events*rng.normal(6.0,0.8,n)+rng.normal(0,28,n),12,1100)
        completion=np.clip((weekly>0).sum(axis=1)/12*100+rng.normal(0,5,n),0,100)
        # The +8 point adaptive gain is a GENERATOR ASSUMPTION, not a finding.
        gain_raw=10+8*adaptive+0.1*(55-pre)+0.05*(completion-50)+rng.normal(0,7.2,n)
        post=np.clip(pre+gain_raw,0,100)
        followup=np.clip(post-rng.normal(6.0-1.7*adaptive,4.7,n),0,100)
        satisfaction=np.clip(np.rint(rng.normal(3.35+0.48*adaptive,0.72,n)),1,5)
        quiz_accuracy=np.clip(0.55*post+0.45*pre+rng.normal(0,7,n),0,100)
        attempted=np.maximum(3,(weekly.sum(axis=1)*1.4).astype(int))
        rec_shown=np.where(adaptive,np.maximum(2,(weekly.sum(axis=1)*0.6).astype(int)),0)
        rec_clicked=np.array([rng.binomial(int(shown),0.51) for shown in rec_shown])
        inactivity=np.maximum(0,np.rint(8-(active_days/12)+rng.normal(0,2,n))).astype(int)
        risk=np.clip(0.8*(100-completion)+0.15*(100-quiz_accuracy)+inactivity*1.4,0,100)
        dropout=((completion<60)&(inactivity>=5)) | (rng.random(n)<0.035)
        for idx in range(n):
            uid=f'SYN-{course}-{idx+1:04d}'
            row=dict(learner_id=uid,course_id=course,arm=group[idx],
                pre=round(float(pre[idx]),2),post=round(float(post[idx]),2),
                gain=round(float(post[idx]-pre[idx]),2),
                retention=round(float(followup[idx]),2),
                events=int(events[idx]),minutes=round(float(minutes[idx]),1),
                satisfaction=int(satisfaction[idx]),completion_pct=round(float(completion[idx]),2),
                quiz_accuracy=round(float(quiz_accuracy[idx]),2),quiz_attempts=int(attempted[idx]),
                active_days=int(active_days[idx]),recommendation_shown=int(rec_shown[idx]),
                recommendation_clicks=int(rec_clicked[idx]),
                recommendation_uptake=round(100*rec_clicked[idx]/rec_shown[idx],2) if rec_shown[idx] else np.nan,
                inactive_days=int(inactivity[idx]),dropout=int(dropout[idx]),
                weekly_engagement=int(weekly[idx].sum()),
                risk_score=round(float(risk[idx]),2),
                learning_efficiency=round(float((post[idx]-pre[idx])/(minutes[idx]/60)),3),
                source='SYNTHETIC_SIMULATION',simulation_seed=seed)
            for w in weeks: row[f'week_{w:02d}_events']=int(weekly[idx,w-1])
            rows.append(row)
    return pd.DataFrame(rows)

KPI_META=[
 ('K01','Learning gain','Mean post-test − pre-test','pp','gain'),
 ('K02','Post-test achievement','Mean post-test score','%','post'),
 ('K03','Baseline knowledge','Mean pre-test score','%','pre'),
 ('K04','Knowledge retention','Mean delayed retention-test score','%','retention'),
 ('K05','Module completion','Mean of 12-module completion rate','%','completion_pct'),
 ('K06','Quiz accuracy','Mean percentage correct across quizzes','%','quiz_accuracy'),
 ('K07','Activity frequency','Mean recorded study events','events','events'),
 ('K08','Study time','Mean tracked time on learning tasks','minutes','minutes'),
 ('K09','Active learning days','Mean days with learning activity','days','active_days'),
 ('K10','Satisfaction','Mean 1–5 learner survey score','/5','satisfaction'),
 ('K11','Dropout','Percent marked dropout (lower is preferable)','%','dropout'),
 ('K12','Recommendation uptake','Clicks / recommendation impressions, adaptive arm only','%','recommendation_uptake'),
 ('K13','Learning efficiency','Mean gain points per recorded study hour','pp/hour','learning_efficiency'),
 ('K14','At-risk prevalence','Percent with simulated risk score >= 60','%','risk_score'),
 ('K15','Weekly participation','Mean total week-level recorded events','events','weekly_engagement')]

def kpi_table(df):
    data=df.copy()
    if 'gain' not in data.columns:data['gain']=data['post']-data['pre']
    if 'learning_efficiency' not in data.columns:
        data['learning_efficiency']=data['gain']/(data['minutes']/60).replace(0,np.nan)
    if 'recommendation_uptake' not in data.columns and {'recommendation_clicks','recommendation_shown'}<=set(data):
        data['recommendation_uptake']=np.where(data['recommendation_shown']>0,100*data['recommendation_clicks']/data['recommendation_shown'],np.nan)
    out=[]
    for (course,arm),sub in data.groupby(['course_id','arm'],sort=True):
        for code,name,definition,unit,col in KPI_META:
            if col not in sub: val=np.nan
            elif code=='K11':val=100*pd.to_numeric(sub[col],errors='coerce').mean()
            elif code=='K14':val=100*(pd.to_numeric(sub[col],errors='coerce')>=60).mean()
            else: val=pd.to_numeric(sub[col],errors='coerce').mean()
            out.append(dict(course_id=course,arm=arm,kpi=code,name=name,definition=definition,
                            value=round(float(val),2) if pd.notna(val) else np.nan,unit=unit,n=len(sub)))
    return pd.DataFrame(out)

def group_summary(df):
    x=df.copy();x['gain']=x['post']-x['pre']
    return x.groupby(['course_id','arm'],as_index=False).agg(
        n=('learner_id','count'),pre_mean=('pre','mean'),post_mean=('post','mean'),
        gain_mean=('gain','mean'),gain_sd=('gain','std'),retention_mean=('retention','mean'),
        completion_mean=('completion_pct','mean'),satisfaction_mean=('satisfaction','mean'),
        events_mean=('events','mean'),minutes_mean=('minutes','mean'),dropout_pct=('dropout',lambda s: 100*s.mean())
    ).round(2)

def effect_table(df):
    """One pre-specified primary gain contrast per course; others exploratory."""
    results=[]
    for course,sub in df.groupby('course_id'):
        a=sub.loc[sub.arm=='adaptive','post'].to_numpy()-sub.loc[sub.arm=='adaptive','pre'].to_numpy()
        c=sub.loc[sub.arm=='control','post'].to_numpy()-sub.loc[sub.arm=='control','pre'].to_numpy()
        a=a[np.isfinite(a)];c=c[np.isfinite(c)]
        if len(a)<2 or len(c)<2:continue
        diff=float(a.mean()-c.mean());varA=a.var(ddof=1);varC=c.var(ddof=1)
        se=np.sqrt(varA/len(a)+varC/len(c))
        dof=(varA/len(a)+varC/len(c))**2/((varA/len(a))**2/(len(a)-1)+(varC/len(c))**2/(len(c)-1)) if se>0 else np.nan
        t=stats.t.ppf(.975,dof) if np.isfinite(dof) else 0
        p=stats.ttest_ind(a,c,equal_var=False).pvalue if se>0 else float(diff!=0)
        sd=np.sqrt(((len(a)-1)*varA+(len(c)-1)*varC)/(len(a)+len(c)-2))
        d=diff/sd if sd>0 else np.nan
        results.append(dict(course_id=course,primary_outcome='Pre/post gain difference',
          n_adaptive=len(a),n_control=len(c),difference_pp=round(diff,3),
          ci_low=round(float(diff-t*se),3),ci_high=round(float(diff+t*se),3),
          welch_p=round(float(p),6),cohen_d=round(float(d),3),
          caveat='SIMULATED EFFECT PROGRAMMED INTO GENERATOR'))
    return pd.DataFrame(results)

def internal_consistency_rules(df):
    tests={
        'all_marks_between_0_and_100': bool(df[['pre','post','retention','quiz_accuracy','completion_pct']].apply(pd.to_numeric).ge(0).all().all() and df[['pre','post','retention','quiz_accuracy','completion_pct']].apply(pd.to_numeric).le(100).all().all()),
        'correct_gain_arithmetic': bool(np.allclose(df['gain'],df['post']-df['pre'],atol=.011)),
        'recommendation_clicks_do_not_exceed_impressions':bool((df.recommendation_clicks<=df.recommendation_shown).all()),
        'each_course_has_both_arms':bool(all(set(g.arm)=={'adaptive','control'} for _,g in df.groupby('course_id'))),
        'no_duplicate_participant_ids':not bool(df.learner_id.duplicated().any()),
        'positive_activity_durations':bool((df.minutes>=0).all()),
        'source_labelled_synthetic':bool(df.source.eq('SYNTHETIC_SIMULATION').all())}
    return pd.DataFrame([{'rule':k,'passed':v} for k,v in tests.items()])

def _numeric_fidelity(ref,syn,columns):
    result=[]
    for col in columns:
        if col not in ref or col not in syn:continue
        x=pd.to_numeric(ref[col],errors='coerce').dropna().to_numpy()
        y=pd.to_numeric(syn[col],errors='coerce').dropna().to_numpy()
        if len(x)>3 and len(y)>3:
            result.append({'field':col,'score':max(0,1-float(stats.ks_2samp(x,y).statistic)), 'method':'1 - KS distance'})
    return result

def _categorical_fidelity(ref,syn,columns):
    result=[]
    for col in columns:
        if col not in ref or col not in syn:continue
        a=ref[col].astype(str).value_counts(normalize=True)
        b=syn[col].astype(str).value_counts(normalize=True)
        categories=set(a.index)|set(b.index)
        tvd=.5*sum(abs(a.get(k,0)-b.get(k,0)) for k in categories)
        result.append({'field':col,'score':max(0,1-float(tvd)), 'method':'1 - total variation distance'})
    return result

def _corr_fidelity(ref,syn,columns):
    available=[k for k in columns if k in ref and k in syn]
    if len(available)<2:return []
    a=ref[available].apply(pd.to_numeric,errors='coerce').corr()
    b=syn[available].apply(pd.to_numeric,errors='coerce').corr()
    result=[]
    for i,ki in enumerate(available):
        for kj in available[i+1:]:
            ar=a.loc[ki,kj];br=b.loc[ki,kj]
            if pd.notna(ar) and pd.notna(br):
                result.append({'field':f'{ki} × {kj}', 'score':max(0,1-min(1,abs(float(ar-br))/2)), 'method':'1 - |r_ref - r_syn|/2'})
    return result

def _patterns(ref,syn):
    required={'course_id','arm','pre','post'}
    if not required<=set(ref) or not required<=set(syn):return []
    def gains(frame):
        tmp=frame.copy();tmp['change']=pd.to_numeric(tmp['post'],errors='coerce')-pd.to_numeric(tmp['pre'],errors='coerce')
        return tmp.groupby(['course_id','arm']).change.mean()
    a=gains(ref);b=gains(syn);out=[]
    for course in set(a.index.get_level_values(0))&set(b.index.get_level_values(0)):
        x={(course,arm) for arm in ('adaptive','control')}
        if x<=set(a.index) and x<=set(b.index):
            delta1=a.loc[course,'adaptive']-a.loc[course,'control']
            delta2=b.loc[course,'adaptive']-b.loc[course,'control']
            out.append({'field':f'{course} adaptive-control gain gap',
                'score':max(0,1-min(1,abs(float(delta1-delta2))/25)),
                'method':'1 - min(|difference-in-gaps|/25pp, 1)'})
    return out

def consistency_factor(reference,synthetic):
    """PROPOSED PROJECT-SPECIFIC CF: reference must be real for real-world claims.
    Weighted scores are a transparent research convention, NOT a validated standard.
    No aggregate if one component is missing; never imply 100 means real-world proof.
    """
    fidelity=pd.DataFrame(_numeric_fidelity(reference,synthetic,CF_NUMERIC)+_categorical_fidelity(reference,synthetic,CF_CATEGORICAL))
    relations=pd.DataFrame(_corr_fidelity(reference,synthetic,PAIR_FIELDS))
    patterns=pd.DataFrame(_patterns(reference,synthetic))
    if any(x.empty for x in (fidelity,relations,patterns)):
        return {'cf':None,'components':pd.DataFrame(),'details':pd.concat([x for x in (fidelity,relations,patterns) if not x.empty],ignore_index=True),
                'warning':'Not enough comparable variables for all three CF components.'}
    vals=[('Marginal fidelity',.40,float(fidelity.score.mean())),
          ('Pairwise dependence',.35,float(relations.score.mean())),
          ('Subgroup treatment-pattern agreement',.25,float(patterns.score.mean()))]
    components=pd.DataFrame([dict(component=name,weight=weight,score_0_100=round(score*100,2),
                                  weighted_contribution=round(100*weight*score,2)) for name,weight,score in vals])
    return {'cf':round(100*sum(w*v for _,w,v in vals),2),'components':components,
            'details':pd.concat([fidelity.assign(component='marginal'),relations.assign(component='pairwise'),patterns.assign(component='pattern')],ignore_index=True),
            'warning':'A proposed fidelity composite, not an accepted standard nor proof of utility, safety or causal validity.'}

def train_synthetic_test_real(synthetic,real,target='dropout'):
    """Optional utility comparison; never use training data as the real holdout.
    Caller must supply independent real held-out labels with compatible columns.
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score, balanced_accuracy_score
    from sklearn.model_selection import train_test_split
    cols=['pre','events','minutes','completion_pct','quiz_accuracy']
    if not set(cols+[target])<=set(synthetic)&set(real):
        raise ValueError('Required columns for TSTR: '+', '.join(cols+[target]))
    s=synthetic.dropna(subset=cols+[target]);r=real.dropna(subset=cols+[target])
    if len(r)<100 or len(s)<100 or r[target].nunique()<2 or s[target].nunique()<2:
        raise ValueError('Need >=100 complete independent real rows with both target labels and >=100 synthetic rows.')
    # Real holdout is untouched: baseline comparator trains on a separate real split.
    x_train,x_hold,y_train,y_hold=train_test_split(r[cols],r[target],test_size=.30,
                                                  stratify=r[target],random_state=42)
    def run(x,y):
        m=RandomForestClassifier(n_estimators=80,max_depth=7,min_samples_leaf=4,random_state=42)
        m.fit(x,y)
        prob=m.predict_proba(x_hold)[:,1];pred=m.predict(x_hold)
        return {'balanced_accuracy':round(float(balanced_accuracy_score(y_hold,pred)),3),
                'roc_auc':round(float(roc_auc_score(y_hold,prob)),3)}
    return pd.DataFrame([dict(protocol='TSTR (synthetic training / real held-out test)',**run(s[cols],s[target])),
                         dict(protocol='TRTR (real training / SAME real held-out test)',**run(x_train,y_train))])

if __name__=='__main__':
    df=synthetic_study()
    print(df.shape,group_summary(df).to_string(index=False),effect_table(df).to_string(index=False))
    print('KPIs',len(KPI_META),'rules',internal_consistency_rules(df).passed.all())
