"""Recreate two-course synthetic CSV, all KPI/results tables, and 300 DPI PNG figures."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from course_bank import CATALOG,COURSE_MODULES,validate_bank
from research_core import synthetic_study,group_summary,effect_table,kpi_table,consistency_factor,internal_consistency_rules,KPI_META

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'research_outputs';FIG=OUT/'figures'
FIG.mkdir(parents=True,exist_ok=True)

DATA=synthetic_study(240,20271122)
DATA.to_csv(OUT/'synthetic_480_learners.csv',index=False)
S=group_summary(DATA);S.to_csv(OUT/'Table_1_Synthetic_Descriptives.csv',index=False)
E=effect_table(DATA);E.to_csv(OUT/'Table_2_Simulated_Effect_Estimates.csv',index=False)
K=kpi_table(DATA);K.to_csv(OUT/'Table_3_15_KPIs.csv',index=False)
internal_consistency_rules(DATA).to_csv(OUT/'Table_4_Synthetic_Constraint_Checks.csv',index=False)
REF=synthetic_study(240,20271222)
CF=consistency_factor(REF,DATA)
CF['components'].to_csv(OUT/'Table_5_Internal_CF_Components_Not_Real.csv',index=False)
CF['details'].to_csv(OUT/'Table_6_Internal_CF_Diagnostics_Not_Real.csv',index=False)
qrows=[]
for m in CATALOG:
 for q in m['questions']:
  qrows.append({'course_id':m['course_id'],'week':m['week'],'module_id':m['module_id'],
   'module':m['title'],'question_id':q['id'],'stem':q['question'],
   **{f'option_{i+1}':q['options'][i] if i<len(q['options']) else '' for i in range(4)},
   'correct_option_1based':q['answer']+1,'rationale':q['feedback'],
   'concept':q.get('concept'),'difficulty':q['difficulty'],'origin':q['origin']})
pd.DataFrame(qrows).to_csv(OUT/'Full_Bank_1200_Draft_MCQs.csv',index=False)
pd.DataFrame([{'course_id':m['course_id'],'week':m['week'],'module_id':m['module_id'],
              'title':m['title'],'learning_objective':m['objective'],'MCQs':len(m['questions'])} for m in CATALOG]).to_csv(OUT/'Curriculum_24_Weeks.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
COLORS={'adaptive':'#0759a8','control':'#e3a53e'}

def save(name,fig):
 fig.text(.5,.012,'SIMULATED FICTIONAL DATA | generator encodes an expected adaptive advantage | NOT educational evidence',
       ha='center',va='bottom',fontsize=8,color='#a33122')
 fig.savefig(FIG/name,dpi=300,bbox_inches='tight',pad_inches=.24)
 plt.close(fig)

# Fig1: pre/post
fig,axs=plt.subplots(1,2,figsize=(11.5,4.6),sharey=True)
for ax,(course,sub) in zip(axs,DATA.groupby('course_id')):
 d=sub.groupby('arm')[['pre','post']].mean().reindex(['adaptive','control'])
 x=np.arange(len(d));w=.35
 ax.bar(x-w/2,d.pre,width=w,label='Pre',color='#7fb6e5')
 ax.bar(x+w/2,d.post,width=w,label='Post',color='#155aa2')
 ax.set_xticks(x,['Adaptive','Conventional']);ax.set_ylim(0,100);ax.set_ylabel('Mean score (%)');ax.set_title(course)
 for k in range(len(d)):
  for v,dx in [(d.pre.iloc[k],-w/2),(d.post.iloc[k],w/2)]:ax.text(k+dx,v+1,f'{v:.1f}',ha='center',fontsize=9)
axs[0].legend(frameon=False);fig.suptitle('Figure 1. Simulated learning scores by course and study arm',fontweight='bold');fig.tight_layout(rect=[0,.03,1,.92]);save('Fig_01_Pre_Post_Scores.png',fig)

# Fig2 distribution
fig,axs=plt.subplots(1,2,figsize=(11.5,4.5),sharey=True)
for ax,(course,sub) in zip(axs,DATA.groupby('course_id')):
 a=sub[sub.arm=='adaptive'].gain;c=sub[sub.arm=='control'].gain
 bp=ax.boxplot([a,c],patch_artist=True,tick_labels=['Adaptive','Conventional'],widths=.52,showmeans=True)
 for patch,color in zip(bp['boxes'],[COLORS['adaptive'],COLORS['control']]):patch.set_facecolor(color);patch.set_alpha(.7)
 ax.axhline(0,color='gray',linewidth=.5);ax.set_title(course);ax.set_ylabel('Post minus pre (percentage points)')
fig.suptitle('Figure 2. Simulated score-gain distributions',fontweight='bold');fig.tight_layout(rect=[0,.04,1,.92]);save('Fig_02_Learning_Gain_Distribution.png',fig)

# Fig3 weekly engagement
fig,axs=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for ax,(course,sub) in zip(axs,DATA.groupby('course_id')):
 for arm in ['adaptive','control']:
  v=sub[sub.arm==arm];y=[v[f'week_{w:02d}_events'].mean() for w in range(1,13)]
  ax.plot(range(1,13),y,marker='o',markersize=3,label=arm.title(),color=COLORS[arm])
 ax.set_xticks(range(1,13));ax.set_xlabel('Course week');ax.set_ylabel('Mean events / learner');ax.set_title(course)
axs[0].legend(frameon=False);fig.suptitle('Figure 3. Simulated weekly engagement trajectory',fontweight='bold');fig.tight_layout(rect=[0,.03,1,.92]);save('Fig_03_Weekly_Engagement.png',fig)

# Fig4 15 KPI small-multiples abbreviated focus 8 primary KPIs
focus=['K01','K02','K04','K05','K06','K07','K09','K10']
fig,axs=plt.subplots(2,4,figsize=(15,7.5))
for ax,code in zip(axs.flat,focus):
 k=K[K.kpi==code];p=k.pivot(index='course_id',columns='arm',values='value').reindex(['PYTHON','BIS'])
 x=np.arange(len(p));w=.32
 for shift,arm in [(-.5,'adaptive'),(.5,'control')]:ax.bar(x+shift*w,p[arm],width=w,color=COLORS[arm],label=arm.title())
 ax.set_xticks(x,['Python','BIS']);ax.set_title(f'{code}: {k.iloc[0]["name"]}',fontsize=10)
 ax.grid(axis='y',alpha=.2)
handles,labels=axs.flat[0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',ncol=2,bbox_to_anchor=(.5,.945),frameon=False)
fig.suptitle('Figure 4. Selected KPIs from the 15-indicator measurement framework',fontsize=15,fontweight='bold',y=.995)
fig.tight_layout(rect=[0,.04,1,.91]);save('Fig_04_Selected_15_KPIs.png',fig)

# Fig5 forest simulated contrasts
fig,ax=plt.subplots(figsize=(10,4.2))
for i,r in enumerate(E.itertuples()):
 ax.errorbar(r.difference_pp,i,xerr=[[r.difference_pp-r.ci_low],[r.ci_high-r.difference_pp]],
             fmt='o',markersize=9,capsize=5,color='#115ea2',elinewidth=2)
 ax.text(r.ci_high+.35,i,f'{r.difference_pp:.2f} pp [{r.ci_low:.2f},{r.ci_high:.2f}]',va='center')
ax.axvline(0,color='black',linewidth=.8);ax.set_yticks(range(len(E)),E.course_id)
ax.set_xlim(min(0,E.ci_low.min()-1),E.ci_high.max()+5);ax.invert_yaxis();ax.set_xlabel('Adaptive minus control mean learning-gain difference (pp)')
ax.set_title('Figure 5. Programmed synthetic treatment effects and Welch 95% intervals',fontweight='bold')
fig.tight_layout(rect=[0,.05,1,.96]);save('Fig_05_Simulated_Effect_Forest.png',fig)

# Fig6 CF synthetic-to-synthetic (explicit)
fig,ax=plt.subplots(figsize=(10.8,4.4))
p=CF['components'];bars=ax.barh(p.component,p.score_0_100,color=['#1373a5','#439f8b','#b17bd1']);ax.set_xlim(0,105)
for bar,val in zip(bars,p.score_0_100):ax.text(val+1,bar.get_y()+bar.get_height()/2,f'{val:.1f}',va='center')
ax.invert_yaxis();ax.set_xlabel('Similarity score, 0–100');ax.set_title('Figure 6. Internal generator-consistency components (NOT real-world CF)',fontweight='bold')
fig.tight_layout(rect=[0,.05,1,.96]);save('Fig_06_Internal_CF_Not_Real.png',fig)

# Fig7 correlations preservation
cols=['pre','post','events','minutes','quiz_accuracy','completion_pct','satisfaction']
a=DATA[cols].corr().to_numpy();b=REF[cols].corr().to_numpy()
fig,axs=plt.subplots(1,3,figsize=(15,5))
for ax,mat,title in zip(axs,[a,b,a-b],['Simulation A','Simulation B','Difference A - B']):
 im=ax.imshow(mat,vmin=-1 if title!='Difference A - B' else -.4,vmax=1 if title!='Difference A - B' else .4,cmap='coolwarm')
 ax.set_xticks(range(len(cols)),cols,rotation=65,ha='right');ax.set_yticks(range(len(cols)),cols);ax.set_title(title)
fig.suptitle('Figure 7. Synthetic-only pairwise correlation reproducibility',fontweight='bold')
fig.tight_layout(rect=[0,.04,1,.91]);save('Fig_07_Synthetic_Correlations.png',fig)

report=f'''# Project Synapse — Research Results Demonstration (Synthetic Only)

**Generated:** reproducible seed 20271122. **Participants:** 480 fictional records; 240 per course, 120 per arm.

> **ABSOLUTE CAUTION:** This generator explicitly adds an 8-percentage-point expected mean improvement to adaptive learners before noise and modifies engagement and satisfaction. The outputs, effect sizes and p-values are FOR SOFTWARE VALIDATION ONLY, not evidence that personalised learning works on real students.

## Table 1. Simulated descriptive outcomes

{S.to_markdown(index=False)}

## Table 2. Simulated mean gain contrasts — exploratory Welch intervals

{E.to_markdown(index=False)}

## Fifteen operational indicators

{pd.DataFrame(KPI_META,columns=['ID','Metric','Operational definition','Unit','Source variable']).drop(columns='Source variable').to_markdown(index=False)}

## Consistency Factor (CF) — proposed composite

CF = 100 × (0.40 × marginal similarity + 0.35 × pairwise dependence similarity + 0.25 × subgroup-treatment-pattern similarity).

These weights, and the 25-percentage-point subgroup scaling constant, are project-specific design choices. They must be prespecified and defended, not presented as an established universal CF formula.

**Internal simulated-vs-simulated CF = {CF['cf']:.2f} / 100. This is NOT a real-world fidelity assessment.**

{CF['components'].to_markdown(index=False)}

A **real-world** CF requires an independent representative real reference dataset, compatible variables, independent holdout and formal data-governance approvals. Even a high score cannot demonstrate causal efficacy, safeguard privacy, or guarantee downstream predictive utility. Examine TSTR/TRTR, calibration, subgroup fairness, disclosure risk, construct validity and data leakage separately.

## Proposed empirical methods for potential Q1 journal submission

Two 12-week courses; preregister learner-level trial with balanced randomisation and carefully matched content/instructor access. Prespecify a baseline-adjusted post-test endpoint (ANCOVA), sample size/power and intention-to-treat analysis. Validate assessment forms, capture participation measures, protect learners' data, and report null findings as well as effect uncertainty. Collect a delayed retention measure. Include learner and educator usability studies plus qualitative interviews if feasible. The platform simulator alone does NOT satisfy these requirements.

## Reproducibility & reporting constraints

- The random seed and input generator are preserved in `research_core.py`.
- Synthetic results are explicitly labelled in all plots and tables.
- Correlation preservation here is simulation-to-simulation, not synthetic-to-real.
- Generated concept-variant MCQs require independent educator checking and psychometric calibration.
- Sources: SDMetrics fidelity methodology (column shapes and column-pair trends), FCA synthetic-data governance guidance (TSTR), and relevant educational research practice.
'''
(OUT/'SYNTHETIC_RESEARCH_RESULTS.md').write_text(report,encoding='utf-8')
print('OUTPUT BUILT:',len(CATALOG),'modules',len(qrows),'MCQs',len(DATA),'synthetic participants','CF-internal',CF['cf'],'FIGS',len(list(FIG.glob('*.png'))))
if issues:=validate_bank():raise RuntimeError(issues)
