"""Project Synapse V2 — interactive STREAMLIT research demonstration.
Run from project root: streamlit run app.py. No student code is executed.
"""
import os
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from course_bank import COURSES, COURSE_MODULES, CATALOG, validate_bank
from research_core import (SYNTHETIC_SEED, KPI_META, synthetic_study, group_summary, kpi_table,
                           effect_table, consistency_factor,internal_consistency_rules,
                           train_synthetic_test_real)

st.set_page_config(page_title='Project Synapse | Research Studio',layout='wide',page_icon='🧪')
st.markdown('''<style>.block-container{max-width:1450px;padding-top:1.2rem}.banner{background:linear-gradient(105deg,#092c53,#1259a6);color:white;padding:24px;border-radius:13px}.banner h1{color:white;margin:0}.banner p{color:#e1edff}.tiny{font-size:.83rem}</style>''',unsafe_allow_html=True)
st.markdown('''<div class="banner"><h1>Project Synapse | Research Studio V2</h1><p>Two complete 12-week courses · 1,200 draft MCQs · Four objectives · 15 KPIs · Experimental methodology and Consistency Factor</p></div>''',unsafe_allow_html=True)
st.error('RESEARCH DEMONSTRATION — outcomes in the bundled datasets are entirely SYNTHETIC. The adaptive benefit is programmed into the generator; synthetic effect estimates, p-values and confidence intervals are NOT evidence that Synapse works on actual students.')

@st.cache_data
# Cache the same seeded synthetic data in all pages.
def load_sample(n,seed): return synthetic_study(n,seed)

with st.sidebar:
    st.subheader('Research navigation')
    page=st.radio('Choose area',['🏠 Strategic overview','📚 Courses & 1,200 MCQs',
                   '🔬 Experiment designer','🧠 Learner profiling & ML','📈 Interactive KPI dashboard',
                   '⚖️ Consistency Factor (CF)','📄 Paper-ready results','🧭 Workflow Study Guide'],
                   label_visibility='collapsed')
    st.divider()
    n=st.select_slider('Fictional learners per course',options=[60,120,240,400,600,1000],value=240)
    seed=st.number_input('Simulation random seed',value=SYNTHETIC_SEED,step=1)
    st.caption('For every course, 50% are assigned adaptive and 50% conventional control.')
    st.link_button('Open LMS locally (after starting FastAPI)','http://127.0.0.1:8000')
    st.caption('LMS uses a separate authenticated database and user workflow.')

synthetic=load_sample(int(n),int(seed))
if page.startswith('🏠'):
    st.header('Strategic framework: one content bank, two applications')
    st.image(str(ROOT/'docs'/'Strategic_Framework.png'))
    st.markdown('''**Shared educational core** → weekly course content and draft assessment items → **LMS** (authenticated learners, enrolments, lessons, quizzes, instructor review) and **Research Studio** (synthetic experiments, ML-readiness, 15 KPIs, fidelity validation, methods documentation).''')
    a,b,c,d=st.columns(4)
    a.metric('Courses',len(COURSES));b.metric('Weekly modules',len(CATALOG));c.metric('Draft MCQs',sum(len(x['questions']) for x in CATALOG));d.metric('KPIs',len(KPI_META))
    st.info('Objective 1: data-informed mastery/knowledge gaps and optional ML forecasts; Objective 2: teacher-checked templates or grounded pre-trained LLM prompts; Objective 3: transparent prerequisite-based recommendations; Objective 4: controlled comparison and reporting. A fitted model trained on synthetic outcomes is a development test, not real predictive validity.')
    st.markdown('### Deployment separation')
    st.write('**Research Studio:** simulation and hypothesis checks only. **LMS:** registered users, enrolments, gradebook, educator content approval, certificates and exports. Neither should be used to claim learning gains without a genuine, ethically approved human comparison.')

elif page.startswith('📚'):
    st.header('Course and question-bank explorer')
    course=st.selectbox('Select course',list(COURSES),format_func=lambda x: COURSES[x]['title'])
    mlist=COURSE_MODULES[course]
    st.write(COURSES[course]['description'])
    st.dataframe(pd.DataFrame([{'Week':m['week'],'Module ID':m['module_id'],'Module title':m['title'],'MCQs':len(m['questions']),'Practice tasks':sum(len(v) for v in m['practice'].values())} for m in mlist]),use_container_width=True,hide_index=True)
    m=st.selectbox('Inspect weekly module',mlist,format_func=lambda x:f"Week {x['week']:02d} • {x['title']}")
    st.markdown(f"**Learning objective:** {m['objective']}")
    with st.expander('Teaching notes, summary and practice',expanded=True):
        for line in m['theory']:st.markdown('- '+line)
        st.markdown('**Worked illustration**');st.code(m['code'],language='python' if course=='PYTHON' else 'text')
        for level,tasks in m['practice'].items():st.markdown(f'**{level}:** '+ '; '.join(tasks))
    query=st.text_input('Search within these 50 MCQs')
    level=st.selectbox('Difficulty',['All','Foundation','Developing','Stretch'])
    questions=[q for q in m['questions'] if (not query or query.lower() in (q['question']+' '+q['feedback']).lower()) and (level=='All' or q['difficulty']==level)]
    st.caption(f'{len(questions)} question(s) match the current filters.')
    for idx,q in enumerate(questions[:20],1):
        with st.expander(f"{q['id']} | {q['question']}"):
            st.radio('Options',q['options'],index=None,key='bank_'+q['id'])
            st.write(f"**Key:** {q['options'][q['answer']]}")
            st.caption(q['feedback']+' · '+q['origin'])
    bank_rows=[dict(course_id=course,module_id=m['module_id'],week=m['week'],question_id=q['id'],
        question=q['question'],**{f'option_{i+1}':q['options'][i] if i<len(q['options']) else '' for i in range(4)},
        correct_option=q['answer']+1,explanation=q['feedback'],difficulty=q['difficulty'],origin=q['origin']) for m in mlist for q in m['questions']]
    st.download_button('Download this course’s 600-item MCQ bank (CSV)',pd.DataFrame(bank_rows).to_csv(index=False),f'synapse_{course.lower()}_600_mcqs.csv','text/csv')
    st.warning('These items are educator-editable research drafts. Concept-template variations revisit the same knowledge; use blueprinting, human review, difficulty calibration and independent pre/post test forms before rigorous examinations.')

elif page.startswith('🔬'):
    st.header('Experiment planning and evidence boundaries')
    st.subheader('Reproducible fictional cohort')
    x1,x2,x3=st.columns(3)
    x1.metric('Synthetic participants',f'{len(synthetic):,}');x2.metric('Adaptive arm',int(synthetic.arm.eq('adaptive').sum()));x3.metric('Fixed-material control',int(synthetic.arm.eq('control').sum()))
    st.markdown('**Generator assumptions:** +8 percentage points in expected learning gain for adaptive learners before noise; higher simulated participation and satisfaction; 12 weeks per course. Effect estimates follow from these assumptions and therefore cannot validate H1 or H2.')
    st.dataframe(synthetic[['learner_id','course_id','arm','pre','post','gain','retention','events','completion_pct','satisfaction','source']].head(30),use_container_width=True,hide_index=True)
    st.download_button('Download synthetic participants (CSV)',synthetic.to_csv(index=False),'synapse_2courses_synthetic_study.csv','text/csv')
    st.subheader('Study design and analysis plan')
    st.markdown('''- **Primary question (H1):** Does adaptive instruction increase the mean pre-to-post knowledge gain in a genuinely randomised cohort? Use baseline-adjusted ANCOVA for a real trial; descriptive mean gains and exploratory Welch tests are shown for simulation QA only.
- **H2 secondary/exploratory:** Compare recorded activity events, course completion, time-on-task and survey feedback; report measurement error and multiplicity.
- **Study arms:** adaptive presentation/recommendations versus static materials, with consistent subject matter, assessments, instructor attention and timetable.
- **Bias controls:** conceal allocation, pre-register protocols and primary endpoint, conduct a power analysis, equate forms, limit attrition and contamination, and use an intention-to-treat plan.
- **Real-world validation:** ethics and privacy approval, real learner observations, external data fidelity, subgroup fairness, TSTR testing and independent replication.''')
    st.subheader('Data plausibility checks')
    st.dataframe(internal_consistency_rules(synthetic),hide_index=True,use_container_width=True)

elif page.startswith('🧠'):
    st.header('Objective 1 — Knowledge-gap profiling and synthetic ML predictions')
    st.write('Mastery and knowledge-gap estimates are based on observed quiz-score proxies. The optional RandomForest model is trained only on simulated outcomes; its accuracy is not validated on human learners.')
    try:
        from engines import get_model,FEATURES
        source=get_model()
        features=pd.DataFrame({
            'mastery_pct':synthetic.quiz_accuracy,
            'recent_quiz_pct':synthetic.quiz_accuracy,
            'baseline_pct':synthetic.pre,
            'attempts':synthetic.quiz_attempts,
            'completed_ratio':synthetic.completion_pct/100,
            'events':synthetic.events,
            'minutes':synthetic.minutes,
            'days_inactive':synthetic.inactive_days
        })
        synthetic_pred=synthetic[['learner_id','course_id','arm','quiz_accuracy','pre']].copy()
        synthetic_pred['predicted_next_quiz_pct']=source['model'].predict(features[FEATURES]).round(1)
        synthetic_pred['support_flag']=synthetic_pred.predicted_next_quiz_pct<60
        st.error('IMPORTANT: the predictor was trained on completely SYNTHETIC labels. Its holdout metrics demonstrate software function, NOT predictive accuracy on actual students.')
        info=source['metrics'];a,b,c=st.columns(3)
        a.metric('Synthetic holdout MAE',info.get('mae'))
        b.metric('Synthetic holdout R²',info.get('r2'))
        c.metric('Students flagged in fiction',int(synthetic_pred.support_flag.sum()))
        subset=st.selectbox('View one fictional learner',synthetic_pred.learner_id.tolist())
        st.dataframe(synthetic_pred[synthetic_pred.learner_id==subset],hide_index=True,use_container_width=True)
        st.download_button('Export fictional ML predictions',synthetic_pred.to_csv(index=False),'synthetic_ml_profiling.csv','text/csv')
        importance=pd.DataFrame({'Feature':FEATURES,'Importance':source['model'].feature_importances_})
        st.plotly_chart(px.bar(importance.sort_values('Importance'),x='Importance',y='Feature',orientation='h',title='Feature importance learned from simulated training rules'),use_container_width=True)
        st.markdown('**Interpretable recommendation logic:** Prioritise a course module whose last quiz is below 70%; after a retry, update mastery and recommend targeted worked examples, guided practice or stretch exercises. These scores are evidence of assessment performance, not a fixed learning-style diagnosis.')
    except Exception as e:
        st.warning('The synthetic-trained predictor is optional and could not be loaded in this environment: '+str(e))

elif page.startswith('📈'):
    st.header('Interactive 15-KPI evaluation dashboard')
    c1,c2=st.columns(2)
    chosen=c1.multiselect('Filter course',['PYTHON','BIS'],default=['PYTHON','BIS'])
    arms=c2.multiselect('Study groups',['adaptive','control'],default=['adaptive','control'])
    filtered=synthetic[synthetic.course_id.isin(chosen)&synthetic.arm.isin(arms)]
    if filtered.empty:st.info('Select at least one course and one arm.');st.stop()
    kt=kpi_table(filtered)
    st.subheader('All 15 indicators with operational definitions')
    st.dataframe(kt[['course_id','arm','kpi','name','value','unit','definition','n']],hide_index=True,use_container_width=True)
    st.download_button('Export 15 KPIs (CSV)',kt.to_csv(index=False),'synapse_15_kpis.csv','text/csv')
    selected=st.selectbox('Chart KPI',KPI_META,format_func=lambda v:f'{v[0]} · {v[1]}')
    kp=kt[kt.kpi==selected[0]]
    fig=px.bar(kp,x='course_id',y='value',color='arm',barmode='group',text='value',
               labels={'value':f'{selected[1]} ({selected[3]})','course_id':'Course'},title=selected[2],color_discrete_sequence=['#155eae','#f3ae40'])
    st.plotly_chart(fig,use_container_width=True)
    p1,p2=st.columns(2)
    p1.plotly_chart(px.box(filtered,x='course_id',y='gain',color='arm',points='outliers',title='Knowledge gains: distribution (percentage points)'),use_container_width=True)
    p2.plotly_chart(px.scatter(filtered,x='pre',y='post',color='arm',facet_col='course_id',opacity=.55,title='Individual pre/post patterns'),use_container_width=True)
    week=[f'week_{w:02d}_events' for w in range(1,13)]
    weekly=filtered.groupby(['course_id','arm'])[week].mean().reset_index().melt(id_vars=['course_id','arm'],value_name='events',var_name='week')
    weekly['week']=weekly.week.str.extract(r'(\d+)').astype(int)
    st.plotly_chart(px.line(weekly,x='week',y='events',color='arm',facet_col='course_id',markers=True,title='Mean recorded learning events per week'),use_container_width=True)
    st.subheader('Course-by-arm results')
    st.dataframe(group_summary(filtered),hide_index=True,use_container_width=True)
    st.subheader('Primary model demonstration: between-arm gain differences')
    eff=effect_table(synthetic[synthetic.course_id.isin(chosen)])
    st.dataframe(eff,hide_index=True,use_container_width=True)
    st.error('Any small p-value or large Cohen d in these results reflects generator assumptions and is not an educational intervention finding.')

elif page.startswith('⚖️'):
    st.header('Consistency Factor (CF) — real-reference validation gate')
    st.latex(r'CF=100\left(0.40F_{marginal}+0.35F_{pairwise}+0.25F_{subgroup}\right)')
    st.markdown('''**Our proposed operational definition:** marginal fidelity uses 1−KS distance for numerical data and 1−total-variation distance for categories; pairwise fidelity uses 1−|r_reference−r_synthetic|/2; subgroup agreement compares adaptive-control mean learning-gain gaps on each course with a predeclared 25-point scale. Weights 40/35/25 are *project choices*, **not an internationally accepted standard CF formula**. Scores range 0–100; this is not a probability or a causal-effect validity score.''')
    st.info('A real-world CF requires an independent, ethically sourced real-data reference with matching columns. The default synthetic-vs-synthetic comparison BELOW only checks whether our generator reproduces its own assumptions.')
    upload=st.file_uploader('Upload real, de-identified reference CSV (optional)',type='csv')
    if upload is not None:
        try:
            ref=pd.read_csv(upload)
            ref_source='USER-SUPPLIED reference — authenticity NOT verified'
            st.warning('Reference file supplied. Verify origin, consent, representative sampling and independently held-out status before calling this a real-world CF.')
        except Exception as e:st.error(f'Cannot read CSV: {e}');st.stop()
    else:
        ref=synthetic_study(int(n),int(seed)+100)
        ref_source='SECOND INDEPENDENT SYNTHETIC RUN — NOT REAL-WORLD CF'
    st.markdown(f'**Reference source:** {ref_source}')
    try:
        result=consistency_factor(ref,synthetic)
        if result['cf'] is None:st.error(result['warning'])
        else:
            st.metric('CF composite (0–100)',f"{result['cf']:.2f}")
            st.dataframe(result['components'],hide_index=True,use_container_width=True)
            st.plotly_chart(px.bar(result['components'],x='component',y='score_0_100',text='score_0_100',range_y=[0,100],title='CF components: fidelity only'),use_container_width=True)
            st.dataframe(result['details'],hide_index=True,use_container_width=True)
            st.download_button('Download CF diagnostics (CSV)',result['details'].to_csv(index=False),'synapse_cf_details.csv','text/csv')
            st.warning(result['warning'])
        with st.expander('Privacy and utility evaluation (separate from CF)'):
            st.markdown('''A high CF does not prove that synthetic records preserve **subgroup fairness, prediction utility, identity privacy or educational efficacy**. For independent real held-out data, use train-on-synthetic/test-on-real (TSTR) against train-on-real/test-on-real (TRTR). A suitable external dataset should be at least ~100 labelled records with target variation for the demonstration routine, and much larger for reliable research estimates. Do not upload identifiable learner records to an unapproved system.''')
            if upload is not None and st.button('Run exploratory TSTR/TRTR dropout prediction'):
                st.dataframe(train_synthetic_test_real(synthetic,ref),hide_index=True,use_container_width=True)
    except Exception as e:st.error(f'CF could not be computed safely: {e}')

elif page.startswith('📄'):
    st.header('Paper-style results — synthetic simulation, not publishable empirical findings')
    st.markdown('**Table 1.** Descriptive outcomes by course and study arm (fictional learners only).')
    summary=group_summary(synthetic);st.dataframe(summary,hide_index=True,use_container_width=True)
    st.markdown('**Table 2.** Synthetic group differences in knowledge gain; confidence intervals and p-values are generator checks, not hypothesis confirmation.')
    eff=effect_table(synthetic);st.dataframe(eff,hide_index=True,use_container_width=True)
    st.markdown('**Table 3.** Fifteen operationalised KPI metrics; export the complete CSV.')
    metrics=kpi_table(synthetic)
    st.dataframe(metrics,hide_index=True,use_container_width=True)
    st.download_button('Download summary CSV',summary.to_csv(index=False),'table_1_descriptive.csv','text/csv')
    st.download_button('Download effect estimates CSV',eff.to_csv(index=False),'table_2_simulated_effects.csv','text/csv')
    st.download_button('Download all KPI metrics CSV',metrics.to_csv(index=False),'table_3_15_kpis.csv','text/csv')
    dashboard_html=ROOT/'research_outputs'/'Interactive_Research_Dashboard.html'
    if dashboard_html.exists():
        st.download_button('Download standalone OFFLINE interactive HTML dashboard',
               dashboard_html.read_bytes(),'Interactive_Research_Dashboard.html','text/html')
    st.subheader('Publication-quality figures (300 DPI, static demonstrations)')
    for path in sorted((ROOT/'research_outputs'/'figures').glob('*.png')):
        st.image(str(path),caption=path.stem.replace('_',' ').title())
    st.markdown('For a genuine Q1 submission, replace all simulated efficacy tables and figures with an ethical, preregistered human-study dataset and independent validation; clearly declare any simulation-only development results.')

else:
    st.header('Workflow Study Guide — end-to-end experiment & LMS management')
    steps=[
      ('01 · Installation','Create Python virtual environment, install requirements, run Streamlit (8501) and FastAPI LMS (8000) in separate terminals. Initialise an administrator with the provided CLI script; do not expose development settings publicly.'),
      ('02 · Curriculum governance','Review both 12-week syllabi and every MCQ; validate distractors, subject accuracy, learning outcomes, assessments and accessibility. Educators can approve/edit production-visible item text and external resources.'),
      ('03 · LMS accounts','Administrator creates tutors; learners register with strong passwords and log in, enrol in a course, view weekly lessons, complete formative quizzes and track their grades.'),
      ('04 · Adaptive assistance','Use mastery percentage, prerequisites and correct/incorrect feedback to decide a suggested next module. Optional grounded LLM drafts require instructor review; no AI-generated question is graded automatically.'),
      ('05 · Simulation setup','Choose participants per course and a deterministic seed; assign arms evenly; preserve generator assumptions and random seed in analysis metadata.'),
      ('06 · Experimental comparison','Set the single primary endpoint (pre/post gain), compare arms by course, inspect descriptive data, CI, Cohen d, weekly engagement and all 15 operational metrics.'),
      ('07 · Consistency Factor','Run simulated-vs-simulated checks first. With ethics and a separately gathered representative real reference, compute marginal, pairwise and subgroup components. Missing evidence means no real-world CF claim.'),
      ('08 · Utility and privacy','For representative real data, evaluate TSTR vs TRTR on independent human held-out labels, check subgroup performance and document disclosure/re-identification risks separately.'),
      ('09 · Tables and figures','Export descriptives, 15 KPI table, effects CSV, fidelity components and publication-resolution figures; include the source labels and generator assumptions.'),
      ('10 · Formal human trial','Ethics approval, consent, power analysis, pre-registration, concealed randomisation, calibrated pre/post forms, privacy governance, intention-to-treat and longitudinal follow-up.'),
      ('11 · Production hardening','Configure HTTPS reverse proxy, PostgreSQL, secrets management, backups, role permissions, rate limiting, audit log monitoring and infrastructure security review before actual enrolments.'),
      ('12 · Q1 manuscript readiness','Report actual registered study results with uncertainty, null findings if present, fidelity/utility/privacy limitations, independent replication and compliance with the target journal’s author instructions.')]
    for heading,body in steps:
        with st.expander(heading,expanded=heading.startswith('01')):st.write(body)
    st.subheader('Files included in the deliverable')
    st.code('''app.py                  Research Studio (Streamlit)
lms/main.py              Authenticated LMS (FastAPI)
course_bank.py           2 × 12 weekly curriculum and 1,200 draft MCQs
research_core.py         Cohort simulation, 15 KPIs, CF, TSTR
research_outputs/       CSV results, 300-DPI PNG figures
scripts/build_outputs.py Recreate all research outputs
scripts/create_admin.py  Secure initial administrator creation
docs/WORKFLOW_GUIDE.html Navigation and workflow manual
docs/RESEARCH_METHODS.md Statistical protocol and scientific safeguards''',language='text')
