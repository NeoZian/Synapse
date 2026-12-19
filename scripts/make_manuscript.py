"""Create a structured, clearly labelled synthetic demonstration manuscript in DOCX."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_BREAK
from research_core import synthetic_study,group_summary,effect_table,KPI_META,consistency_factor

ROOT=Path(__file__).resolve().parents[1]
output=ROOT/'research_outputs'/'Project_Synapse_Synthetic_Manuscript_Demonstration.docx'
d=Document();sections=d.sections
for section in sections:
 section.top_margin=Inches(.72);section.bottom_margin=Inches(.72)
 section.left_margin=Inches(.83);section.right_margin=Inches(.83)
 header=section.header.paragraphs[0];header.text='PROJECT SYNAPSE  /  RESEARCH SOFTWARE DEMONSTRATION'
 header.style='Caption'
 footer=section.footer.paragraphs[0];footer.text='SYNTHETIC DATA ONLY — NOT MEASURED STUDENT EVIDENCE';footer.style='Caption'
styles=d.styles
styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(9)
styles['Normal'].paragraph_format.space_after=Pt(6)
for title,size in [('Title',21),('Heading 1',14),('Heading 2',11)]:
 s=styles[title];s.font.name='Aptos Display';s.font.size=Pt(size);s.font.bold=True;s.font.color.rgb=RGBColor(10,57,104)

p=d.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Project Synapse: A Dual-Course Personalised Learning Platform').bold=True
p=d.add_paragraph('Synthetic Research Demonstration, Evaluation Metrics, and Data-Fidelity Protocol')
p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.style='Subtitle'
p=d.add_paragraph('ILLUSTRATIVE MANUSCRIPT — NOT A REAL-WORLD EFFICACY STUDY')
p.alignment=WD_ALIGN_PARAGRAPH.CENTER
for run in p.runs:run.bold=True;run.font.color.rgb=RGBColor(178,60,25)

def para(text,style=None):return d.add_paragraph(text,style=style)
def heading(text,level=1):return d.add_heading(text,level=level)
def tbl(headers,rows,widths=None):
 table=d.add_table(rows=1,cols=len(headers));table.style='Light Shading Accent 1';table.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,x in enumerate(headers):table.rows[0].cells[i].text=str(x)
 for row in rows:
  cells=table.add_row().cells
  for i,x in enumerate(row):cells[i].text=str(x)
 for row in table.rows:
  for c in row.cells:c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 return table

heading('Abstract')
para('This article-style demonstration documents the architecture and evaluation workflow for Project Synapse, a dual-course adaptive learning system with 24 instructional modules and 1,200 structurally checked multiple-choice draft items. A reproducible simulator produces 480 entirely fictional learner records across adaptive and conventional study arms. Fifteen KPIs, an explicitly proposed synthetic-data Consistency Factor (CF), outcome tables and seven high-resolution figures are generated. A separate authenticated LMS foundation operationalises course enrolment, lessons, quizzes, tutor question review and learner progress. Crucially, the simulator encodes a positive treatment advantage, so its observed score differences, intervals and tests establish only that the software is functioning; they offer no evidence of effectiveness for human learners. A preregistered, ethically approved, adequately powered trial and independent real-data reference are necessary to evaluate the system empirically.')
para('Keywords: adaptive learning; personalised education; learning management system; synthetic data; data fidelity; consistency factor; explainable recommendations; educational analytics')
heading('1. Introduction and research objectives')
para('Project Synapse addresses the need for transparent, low-cost and instructor-supervised personalisation across Computing and Business Information Systems curricula. The research problem is how to build and evaluate a student-profile and content-recommendation pipeline without costly LLM fine-tuning or unreviewed synthetic evidence.')
for text in [
 'O1: Profile mastery and knowledge gaps from assessments and interactions; investigate a candidate predictive ML model using transparently simulated records before real-world validation.',
 'O2: Generate personalised explanations, tasks and study summaries via approved curriculum templates or optional locally hosted, pretrained prompts requiring educator review.',
 'O3: Recommend next topics and resources through transparent, prerequisite- and mastery-based ranking.',
 'O4: Evaluate learning performance against fixed-content instruction with 15 operational KPIs and a future preregistered human comparative study.']:
 para(text,'List Bullet')
heading('2. System architecture and course content')
para('The shared course bank provides Programming Skills by Python (12 weekly modules, 600 draft MCQs) and Business Information System & Management (12 weekly modules, 600 draft MCQs). Each week contains concept explanations, a worked illustration or business case, foundation/developing/stretch exercises and exactly 50 MCQs. These questions are generated from teacher-editable concept templates and inherited approved-looking drafts; no psychometric calibration has been performed.')
para('The research application uses Streamlit, pandas, SciPy, scikit-learn, Plotly and reproducible CSV outputs. The LMS uses FastAPI, SQLite, secure salted PBKDF2 password hashes, signed sessions, CSRF-checked forms, role checks and educator review controls. The operational MVP requires security, privacy, accessibility and database infrastructure hardening before use with real students.')
# Strategic Diagram SVG not supported by python-docx; embed high-quality infographic (may have conceptual overclaims; figure includes disclaimer in caption)
heading('3. Synthetic experimental method')
para('We generate 480 fictional learner rows, 240 per course and 120 per arm, with seed 20271122. Baseline marks, postmarks, retention scores, activity, study minutes, quiz accuracy, satisfaction, dropout and weekly participation are sampled from declared stochastic rules. Critically, an expected adaptive gain advantage of +8 percentage points is injected into the post-test generating equation, and additional artificial engagement differences are also introduced. Accordingly, any statistical significance is an expected property of the simulation and cannot confirm hypothesis H1 or H2 in real students.')
para('The four-group simulation is purely a test fixture. A real trial should recruit independently, conceal allocation, equate independent pre/post forms, use the same curriculum coverage and instructor access in both arms, calculate sample size and preregister a primary model, ideally baseline-adjusted ANCOVA with an intention-to-treat strategy.')
heading('4. Results: simulation only')
df=synthetic_study(240,20271122);s=group_summary(df);e=effect_table(df)
para('Table 1. Descriptive results from hypothetical learner records. All percentages and means below are simulation outputs, not observations.')
rows=[]
for r in s.itertuples():rows.append([r.course_id,r.arm,r.n,f'{r.pre_mean:.2f}',f'{r.post_mean:.2f}',f'{r.gain_mean:.2f}',f'{r.retention_mean:.2f}'])
tbl(['Course','Arm','n','Pre %','Post %','Gain pp','Retention %'],rows)
para('Table 2. Simulated between-group mean gain contrasts using two-sided Welch intervals. The generator induces these differences; reported p-values are not inferential evidence for a human population.')
rows=[]
for r in e.itertuples():rows.append([r.course_id,f'{r.difference_pp:+.2f}',f'{r.ci_low:+.2f}–{r.ci_high:+.2f}',str(r.welch_p),str(r.cohen_d)])
tbl(['Course','Delta pp','95% CI (pp)','p (sim.)','Cohen d (sim.)'],rows)

heading('5. Fifteen KPI performance measures')
para('Table 3 specifies all 15 indicators. These measures deliberately include both learning outcomes and process proxies; activity frequency is not synonymous with deep engagement, and the satisfaction mean is descriptive only for ordinal ratings.')
tbl(['KPI','Indicator','Definition'],[(k,name,desc) for k,name,desc,unit,col in KPI_META])

heading('6. Consistency Factor: a proposed transparent fidelity composite')
para('We propose CF = 100 × [0.40 × marginal distribution agreement + 0.35 × pairwise correlation agreement + 0.25 × subgroup gain-pattern agreement]. The numeric marginal subscore is 1 − KS statistic; categorical agreement is 1 − total variation distance. The correlation subscore is 1 − |r(ref) − r(syn)|/2. The subgroup subscore is 1 − min(|reference−synthetic adaptive–control gain gap|/25 percentage points, 1), averaged by course. The coefficients 0.40/0.35/0.25 and the denominator 25 are project choices requiring pre-specification, not a published universal CF standard.')
cf=consistency_factor(synthetic_study(240,20271222),df)
para(f'The two independent runs of the same generator yield an INTERNAL simulation-to-simulation CF of {cf["cf"]:.2f}/100. This is not a real-data comparison and does not validate representativeness. Real-world fidelity must be left UNEVALUATED until a lawful, representative, independent real dataset is supplied. Even a high real-reference CF does not establish privacy, fairness, usefulness for downstream prediction or causal educational validity.')
tbl(['Component','Weight','Score / 100'],[(r.component,f'{100*r.weight:.0f}%',f'{r.score_0_100:.2f}') for r in cf['components'].itertuples()])

heading('7. Figures: publication-quality simulated illustrations')
for filename,caption in [
 ('Fig_01_Pre_Post_Scores.png','Figure 1. Simulated group-level baseline and endline scores.'),
 ('Fig_03_Weekly_Engagement.png','Figure 2. Simulated participation trajectories over 12 weeks.'),
 ('Fig_05_Simulated_Effect_Forest.png','Figure 3. Programmed adaptive advantage with simulated Welch confidence intervals.'),
 ('Fig_06_Internal_CF_Not_Real.png','Figure 4. Synthetic-to-synthetic generator-consistency components, not real-world fidelity.')]:
 img=ROOT/'research_outputs'/'figures'/filename
 p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.add_run().add_picture(str(img),width=Inches(6.5))
 cap=d.add_paragraph(caption,style='Caption');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER

heading('8. Validation framework and reviewer-readiness')
for line in [
 'A true human study must receive ethics approval, document consent/privacy, pre-register endpoints, and use meaningful participant-based power and sampling calculations.',
 'Instructor review should establish learning-outcome coverage, question validity, item discrimination, accessibility and equivalent independent outcome instruments.',
 'Synthetic-to-real evaluation should report each CF component, utility on a real holdout (TSTR versus TRTR), privacy disclosure risk, subgroup-level errors, and calibration.',
 'Production deployment requires hardened session management, multi-factor staff authentication, access auditing, encryption, database backups, load testing, accessibility testing and support/incident-response procedures.',
 'A Q1-indexed journal will assess novelty, methods, real data, reproducibility and significance of contribution. The simulation-only outputs cannot substantiate a paper claiming educational effectiveness.']:
 para(line,'List Bullet')
heading('9. Limitations')
para('This manuscript is deliberately a software-and-methods demonstration. There are no real learner participants, consented comparison cohorts or actual data sources in this package. Statistical effects are introduced by code. The question bank is programmatically diversified and requires educator/psychometric review. The custom CF is a proposed weighted index and does not prove privacy or utility. The LMS is an authenticated functional foundation, not an independently certified production system.')
heading('10. Methodological references')
for ref in [
 'SDMetrics, “Quality Metrics.” https://docs.sdv.dev/sdmetrics/data-metrics/quality',
 'SDMetrics, “KSComplement.” https://docs.sdv.dev/sdmetrics/data-metrics/quality/kscomplement',
 'SDMetrics, “CorrelationSimilarity.” https://docs.sdv.dev/sdmetrics/data-metrics/quality/correlationsimilarity',
 'Financial Conduct Authority, “Synthetic Data Models in Financial Services: Governance Considerations.” https://www.fca.org.uk/publication/corporate/synthetic-data-models-financial-services-governance.pdf',
 'OWASP, “Application Security Verification Standard.” https://owasp.org/www-project-application-security-verification-standard/'
]:para(ref,'List Number')

d.save(output)
print(output)
