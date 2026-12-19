"""Project Synapse: reproduce manuscript numerical Figures 7-14.
Place this script in the project root alongside research_core.py.
Uses the original generator, not AI image generation. No LMS credentials or real learner data.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from research_core import synthetic_study, effect_table, kpi_table, consistency_factor

FIG = Path(__file__).resolve().parent / 'publication_figures'
FIG.mkdir(exist_ok=True)
DATA = synthetic_study(240, 20271122)
REF = synthetic_study(240, 20271222)
E = effect_table(DATA)
K = kpi_table(DATA)
CF = consistency_factor(REF, DATA)
assert len(DATA) == 480
assert abs(CF['cf'] - 97.92) < 0.02
DATA.to_csv(FIG / 'synthetic_480_learners.csv', index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})
COLORS={'adaptive':'#0759a8','control':'#e3a53e'}

def save(name, fig, footer='SIMULATED FICTIONAL DATA | generator encodes an expected adaptive advantage | NOT educational evidence'):
    fig.text(.5,.012,footer,ha='center',va='bottom',fontsize=8,color='#a33122')
    for ext in ('png', 'svg'):
        fig.savefig(FIG / f'{name}.{ext}', dpi=300, bbox_inches='tight', pad_inches=.24)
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
axs[0].legend(frameon=False);fig.suptitle('Simulated learning scores by course and study arm',fontweight='bold');fig.tight_layout(rect=[0,.03,1,.92]);save('Fig_07_Pre_Post_Scores',fig)

# Fig3 weekly engagement
fig,axs=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for ax,(course,sub) in zip(axs,DATA.groupby('course_id')):
 for arm in ['adaptive','control']:
  v=sub[sub.arm==arm];y=[v[f'week_{w:02d}_events'].mean() for w in range(1,13)]
  ax.plot(range(1,13),y,marker='o',markersize=3,label=arm.title(),color=COLORS[arm])
 ax.set_xticks(range(1,13));ax.set_xlabel('Course week');ax.set_ylabel('Mean events / learner');ax.set_title(course)
axs[0].legend(frameon=False);fig.suptitle('Simulated weekly engagement trajectory',fontweight='bold');fig.tight_layout(rect=[0,.03,1,.92]);save('Fig_10_Weekly_Engagement',fig)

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
fig.suptitle('Selected KPIs from the 15-indicator measurement framework',fontsize=15,fontweight='bold',y=.995)
fig.tight_layout(rect=[0,.04,1,.91]);save('Fig_11_Selected_KPIs',fig)

# Fig5 forest simulated contrasts
fig,ax=plt.subplots(figsize=(10,4.2))
for i,r in enumerate(E.itertuples()):
 ax.errorbar(r.difference_pp,i,xerr=[[r.difference_pp-r.ci_low],[r.ci_high-r.difference_pp]],
             fmt='o',markersize=9,capsize=5,color='#115ea2',elinewidth=2)
 ax.text(r.ci_high+.35,i,f'{r.difference_pp:.2f} pp [{r.ci_low:.2f},{r.ci_high:.2f}]',va='center')
ax.axvline(0,color='black',linewidth=.8);ax.set_yticks(range(len(E)),E.course_id)
ax.set_xlim(min(0,E.ci_low.min()-1),E.ci_high.max()+5);ax.invert_yaxis();ax.set_xlabel('Adaptive minus control mean learning-gain difference (pp)')
ax.set_title('Programmed synthetic treatment effects and Welch 95% intervals',fontweight='bold')
fig.tight_layout(rect=[0,.05,1,.96]);save('Fig_12_Simulated_Effect_Forest',fig)

# Fig6 CF synthetic-to-synthetic (explicit)
fig,ax=plt.subplots(figsize=(10.8,4.4))
p=CF['components'];bars=ax.barh(p.component,p.score_0_100,color=['#1373a5','#439f8b','#b17bd1']);ax.set_xlim(0,105)
for bar,val in zip(bars,p.score_0_100):ax.text(val+1,bar.get_y()+bar.get_height()/2,f'{val:.1f}',va='center')
ax.invert_yaxis();ax.set_xlabel('Similarity score, 0–100');ax.set_title('Internal generator-consistency components (NOT real-world CF)',fontweight='bold')
fig.tight_layout(rect=[0,.05,1,.96]);save('Fig_14_Internal_CF',fig)

# Fig7 correlations preservation
cols=['pre','post','events','minutes','quiz_accuracy','completion_pct','satisfaction']
a=DATA[cols].corr().to_numpy();b=REF[cols].corr().to_numpy()
fig,axs=plt.subplots(1,3,figsize=(15,5))
for ax,mat,title in zip(axs,[a,b,a-b],['Simulation A','Simulation B','Difference A - B']):
 im=ax.imshow(mat,vmin=-1 if title!='Difference A - B' else -.4,vmax=1 if title!='Difference A - B' else .4,cmap='coolwarm')
 ax.set_xticks(range(len(cols)),cols,rotation=65,ha='right');ax.set_yticks(range(len(cols)),cols);ax.set_title(title)
fig.suptitle('Synthetic-only pairwise correlation reproducibility',fontweight='bold')
fig.tight_layout(rect=[0,.04,1,.91]);save('Fig_13_Synthetic_Correlations',fig)

# Fig8: individual learning patterns, redrawn in manuscript style.
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharex=True, sharey=True)
for ax, course, title in zip(axs, ['PYTHON','BIS'], ['Python Programming','Business Information Systems']):
    sub = DATA[DATA.course_id == course]
    for arm, label, color in [('adaptive','Adaptive','#337ab7'),('control','Conventional','#d69a42')]:
        d = sub[sub.arm == arm]
        ax.scatter(d.pre,d.post,s=17,c=color,alpha=.72,edgecolors='none',label=label)
    ax.plot([0,100],[0,100],'--',color='#777777',linewidth=1,label='No change')
    ax.set(xlim=(0,100),ylim=(0,100),xlabel='Pre-test score (%)',title=title)
    ax.grid(alpha=.2); ax.set_axisbelow(True)
axs[0].set_ylabel('Post-test score (%)')
h,l=axs[0].get_legend_handles_labels()
fig.legend(h,l,loc='upper center',ncol=3,frameon=False)
fig.tight_layout(rect=[0,.06,1,.90])
save('Fig_08_Individual_Pre_Post',fig,'SIMULATED FICTIONAL DATA | 120 records per course and condition')

# Fig9: actual difference of exported post and pre, not separately rounded stored gain.
fig,ax=plt.subplots(figsize=(9.5,4.2))
groups=[]
for course in ['PYTHON','BIS']:
    for arm in ['adaptive','control']:
        d=DATA[(DATA.course_id==course)&(DATA.arm==arm)]
        groups.append(d.post-d.pre)
positions=[1,2,3.5,4.5]
bp=ax.boxplot(groups,positions=positions,widths=.62,patch_artist=True,showmeans=True,
              meanprops=dict(marker='D',markerfacecolor='white',markeredgecolor='#333333',markersize=4),
              medianprops=dict(color='#222222',linewidth=1.5),flierprops=dict(marker='o',markersize=3,markerfacecolor='none'))
for box,color in zip(bp['boxes'],['#337ab7','#d69a42']*2):
    box.set_facecolor(color);box.set_edgecolor(color);box.set_alpha(.6)
ax.set_xticks(positions,['Python\nAdaptive','Python\nConventional','BIS\nAdaptive','BIS\nConventional'])
ax.set_ylabel('Learning gain (percentage points)'); ax.axhline(0,color='#777777',ls='--',lw=.8)
ax.set_ylim(-10,43);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
fig.tight_layout(rect=[0,.12,1,1])
save('Fig_09_Knowledge_Gain_Distribution',fig,'SIMULATED FICTIONAL DATA | diamonds = means; lines = medians')
print(f'Generated 8 numerical figures in PNG and SVG: {FIG}')
print(f'Internal CF = {CF["cf"]:.2f}/100; synthetic records = {len(DATA)}')
