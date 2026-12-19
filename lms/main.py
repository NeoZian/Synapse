"""Authenticated FastAPI LMS foundation. Start: uvicorn lms.main:app --host 127.0.0.1 --port 8000

Requires HTTPS/proxy, production database, security review, backups and staff
policies for live multi-institution deployment. Not a certified production LMS.
"""
import json
import os
import secrets
import csv
import io
from pathlib import Path
from urllib.parse import quote
from fastapi import FastAPI,Request,Form,HTTPException
from fastapi.responses import RedirectResponse,HTMLResponse,StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from . import storage as db
from .personalisation import content as personalised_content, local_llm_draft, review_local_llm_draft, PREFERENCES
from course_bank import COURSES, COURSE_MODULES, MODULES,CATALOG

ROOT=Path(__file__).resolve().parent
app=FastAPI(title='Synapse LMS — Authenticated Foundation',docs_url=None,redoc_url=None,openapi_url=None)
secret=os.environ.get('SYNAPSE_SESSION_SECRET') or secrets.token_urlsafe(48)
app.add_middleware(SessionMiddleware,secret_key=secret,session_cookie='synapse_session',
                   same_site='lax',https_only=os.environ.get('SYNAPSE_COOKIE_SECURE')=='1',max_age=3600*12)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=os.environ.get('SYNAPSE_ALLOWED_HOSTS','127.0.0.1,localhost,testserver').split(','))
app.mount('/static',StaticFiles(directory=str(ROOT/'static')),name='static')
views=Jinja2Templates(directory=str(ROOT/'templates'))
db.init()

@app.middleware('http')
async def add_security_headers(request,call_next):
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='strict-origin-when-cross-origin'
    response.headers['Content-Security-Policy']="default-src 'self'; style-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
    response.headers['Cache-Control']='no-store'
    return response

def user(request):
    uid=request.session.get('user_id')
    item=db.get_user(user_id=uid) if uid else None
    return item if item and item['active'] else None

def require(request,roles=None):
    u=user(request)
    if not u:raise HTTPException(status_code=401,detail='Please log in.')
    if roles and u['role'] not in roles:raise HTTPException(status_code=403,detail='You do not have access to this page.')
    return u

def csrf(request):
    if 'csrf' not in request.session:request.session['csrf']=secrets.token_urlsafe(32)
    return request.session['csrf']

def validate_csrf(request,token):
    if not token or not secrets.compare_digest(token,request.session.get('csrf','')):
        raise HTTPException(status_code=403,detail='Invalid form token. Refresh and try again.')

def render(request,template,**ctx):
    return views.TemplateResponse(request,template,{'user':user(request),'csrf':csrf(request),
             'courses':COURSES,'error':None,'message':None,**ctx})

def redirect(to):return RedirectResponse(to,status_code=303)

@app.get('/',response_class=HTMLResponse)
def home(request:Request):
    return render(request,'home.html',counts={'courses':len(COURSES),'modules':len(CATALOG),'mcqs':sum(len(m['questions']) for m in CATALOG)})

@app.get('/register',response_class=HTMLResponse)
def register_get(request:Request):return render(request,'register.html')

@app.post('/register',response_class=HTMLResponse)
def register_post(request:Request,username:str=Form(...),display_name:str=Form(...),password:str=Form(...),
                  csrf_token:str=Form(...)):
    validate_csrf(request,csrf_token)
    try:uid=db.create_user(username,display_name,password)
    except ValueError as e:return render(request,'register.html',error=str(e))
    request.session.clear();request.session['user_id']=uid
    return redirect('/dashboard')

@app.get('/login',response_class=HTMLResponse)
def login_get(request:Request):return render(request,'login.html')

@app.post('/login',response_class=HTMLResponse)
def login_post(request:Request,username:str=Form(...),password:str=Form(...),csrf_token:str=Form(...)):
    validate_csrf(request,csrf_token)
    account=db.authenticate(username,password)
    if not account:return render(request,'login.html',error='Invalid username/password.')
    request.session.clear();request.session['user_id']=account['id']
    return redirect('/dashboard')

@app.post('/logout')
def logout(request:Request,csrf_token:str=Form(...)):
    validate_csrf(request,csrf_token);request.session.clear()
    return redirect('/')

@app.get('/dashboard',response_class=HTMLResponse)
def dashboard(request:Request):
    u=require(request)
    registrations=db.enrollments(u['id'])
    progress=db.best_scores(u['id'])
    recommendations=[]
    for r in registrations:
        remaining=[]
        for mod in COURSE_MODULES[r['course_id']]:
            score=progress.get(mod['module_id'],{}).get('best_score',0)
            if score<70:
                remaining.append({'module':mod,'score':score,'why':'Review this module: mastery score is below 70%.' if score else 'Not yet assessed. Start with foundational content.'})
        if remaining: recommendations.append(remaining[0])
    return render(request,'dashboard.html',enrolments=registrations,scores=progress,
                  recommendations=recommendations,activity=db.user_scores(u['id'])[:15],counts=db.platform_summary())

@app.post('/enrol/{course_id}')
def enrol(request:Request,course_id:str,csrf_token:str=Form(...)):
    u=require(request);validate_csrf(request,csrf_token)
    if course_id not in COURSES:raise HTTPException(404,'Unknown course')
    db.enroll(u['id'],course_id)
    return redirect(f'/course/{course_id}')

@app.get('/course/{course_id}',response_class=HTMLResponse)
def course_page(request:Request,course_id:str):
    u=require(request)
    if course_id not in COURSES:raise HTTPException(404,'Unknown course')
    can_view=u['role'] in ('admin','educator') or db.enrolled(u['id'],course_id)
    if not can_view:raise HTTPException(403,'Enrol first')
    return render(request,'course.html',course_id=course_id,course=COURSES[course_id],
                  weeks=COURSE_MODULES[course_id],scores=db.best_scores(u['id']),
                  approved=db.reviewed_module_ids())

@app.get('/module/{module_id}',response_class=HTMLResponse)
def module_page(request:Request,module_id:str):
    u=require(request)
    m=MODULES.get(module_id)
    if not m:raise HTTPException(404,'Unknown module')
    if u['role']=='learner' and not db.enrolled(u['id'],m['course_id']):raise HTTPException(403,'Enrol first')
    scores=db.best_scores(u['id'])
    approved=db.reviewed_module_ids()
    return render(request,'module.html',m=m,score=scores.get(module_id),resources=db.resources(module_id),
                  approved=approved.get(module_id,'draft'),staff=u['role'] in ('educator','admin'),
                  preference=db.get_preference(u['id']),
                  personalised=personalised_content(m,scores.get(module_id,{}).get('best_score',30),db.get_preference(u['id'])),
                  approved_drafts=db.drafts('approved',u['id'],module_id))

@app.post('/preference/{module_id}')
def change_preference(request:Request,module_id:str,content_format:str=Form(...),csrf_token:str=Form(...)):
    u=require(request);validate_csrf(request,csrf_token)
    if module_id not in MODULES:raise HTTPException(404,'Unknown module')
    if u['role']=='learner' and not db.enrolled(u['id'],MODULES[module_id]['course_id']):
        raise HTTPException(403,'Enrol first')
    db.save_preference(u['id'],content_format)
    return redirect(f'/module/{module_id}')

@app.post('/generate/{module_id}')
def request_local_llm(request:Request,module_id:str,model:str=Form('gemma3:1b'),csrf_token:str=Form(...)):
    u=require(request);validate_csrf(request,csrf_token)
    m=MODULES.get(module_id)
    if not m:raise HTTPException(404,'Unknown module')
    if u['role']=='learner' and not db.enrolled(u['id'],m['course_id']):raise HTTPException(403,'Enrol first')
    current=db.best_scores(u['id']).get(module_id,{}).get('best_score',30)
    pref=db.get_preference(u['id']);data=personalised_content(m,current,pref)
    try:text=local_llm_draft(m,current,pref,model)
    except (ValueError,RuntimeError) as e:
        return render(request,'module.html',error=str(e),m=m,score=db.best_scores(u['id']).get(module_id),
          resources=db.resources(module_id),approved=db.reviewed_module_ids().get(module_id,'draft'),
          staff=u['role'] in ('educator','admin'),preference=pref,personalised=data,
          approved_drafts=db.drafts('approved',u['id'],module_id))
    review=review_local_llm_draft(m,text,model)
    db.create_content_draft(u['id'],module_id,model,data['band'],text,review=review)
    return redirect(f'/module/{module_id}')

@app.get('/manage/drafts',response_class=HTMLResponse)
def manage_drafts(request:Request):
    require(request,('educator','admin'))
    return render(request,'drafts.html',drafts=db.drafts('pending'))

@app.post('/manage/drafts/{draft_id}')
def manage_draft_review(request:Request,draft_id:int,status:str=Form(...),csrf_token:str=Form(...)):
    u=require(request,('educator','admin'));validate_csrf(request,csrf_token)
    if not db.review_draft(draft_id,status,u['id']):raise HTTPException(409,'Draft not found or previously reviewed')
    return redirect('/manage/drafts')

@app.post('/quiz/start/{module_id}')
def quiz_start(request:Request,module_id:str,csrf_token:str=Form(...)):
    u=require(request);validate_csrf(request,csrf_token)
    m=MODULES.get(module_id)
    if not m:raise HTTPException(404,'Unknown module')
    if u['role']=='learner' and not db.enrolled(u['id'],m['course_id']):raise HTTPException(403,'Enrol first')
    statuses=db.reviewed_question_ids()
    reviewed=[q for q in m['questions'] if statuses.get(q['id'])=='approved']
    # Demo-safe fallback question set is available only if educator review gate not enabled.
    # Full production use: enable SYNAPSE_REQUIRE_APPROVAL=1, which blocks all unreviewed items.
    require_approval=os.environ.get('SYNAPSE_REQUIRE_APPROVAL','0')=='1'
    pool=reviewed if require_approval else [q for q in m['questions'] if statuses.get(q['id'])!='rejected']
    if len(pool)<10:raise HTTPException(409,'An educator must approve at least ten assessment items before quizzes are enabled.')
    chosen=secrets.SystemRandom().sample(pool,10)
    run_id=db.start_quiz(u['id'],module_id,[q['id'] for q in chosen])
    return redirect(f'/quiz/{run_id}')

@app.get('/quiz/{run_id}',response_class=HTMLResponse)
def quiz_show(request:Request,run_id:str):
    u=require(request);attempt=db.get_quiz(run_id)
    if not attempt or attempt['user_id']!=u['id']:raise HTTPException(404,'Quiz not found')
    if attempt['status']=='completed':return redirect(f'/result/{run_id}')
    m=MODULES[attempt['module_id']]
    lookup={q['id']:q for q in m['questions']}
    question_ids=json.loads(attempt['question_ids'])
    questions=[{'id':qid,'question':lookup[qid]['question'],'options':lookup[qid]['options']} for qid in question_ids]
    return render(request,'quiz.html',run=attempt,m=m,questions=questions)

@app.post('/quiz/{run_id}/submit')
async def quiz_submit(request:Request,run_id:str):
    u=require(request);attempt=db.get_quiz(run_id)
    if not attempt or attempt['user_id']!=u['id']:raise HTTPException(404,'Quiz not found')
    form=await request.form();validate_csrf(request,form.get('csrf_token',''))
    if attempt['status']=='completed':return redirect(f'/result/{run_id}')
    lookup={q['id']:q for q in MODULES[attempt['module_id']]['questions']}
    ids=json.loads(attempt['question_ids']);answers={}
    for qid in ids:
        raw=form.get('q_'+qid)
        if raw is None:return render(request,'quiz.html',error='Please answer every item.',run=attempt,
           m=MODULES[attempt['module_id']],questions=[{'id':qid,'question':lookup[qid]['question'],'options':lookup[qid]['options']} for qid in ids])
        try:answer=int(raw)
        except (ValueError,TypeError):raise HTTPException(400,'Invalid answer')
        if not 0<=answer<len(lookup[qid]['options']):raise HTTPException(400,'Invalid choice')
        answers[qid]=answer
    score=sum(answers[qid]==lookup[qid]['answer'] for qid in ids)
    db.submit_quiz(u['id'],run_id,answers,score,len(ids))
    return redirect(f'/result/{run_id}')

@app.get('/result/{run_id}',response_class=HTMLResponse)
def result(request:Request,run_id:str):
    u=require(request);attempt=db.get_quiz(run_id)
    if not attempt or attempt['user_id']!=u['id'] or attempt['status']!='completed':raise HTTPException(404,'Not found')
    lookup={q['id']:q for q in MODULES[attempt['module_id']]['questions']}
    answers=json.loads(attempt['answers_json'])
    feedback=[{'question':lookup[qid]['question'],'selected':lookup[qid]['options'][ans],
       'correct':lookup[qid]['options'][lookup[qid]['answer']],
       'is_correct':ans==lookup[qid]['answer'],'why':lookup[qid]['feedback']} for qid,ans in answers.items()]
    return render(request,'result.html',run=attempt,feedback=feedback,m=MODULES[attempt['module_id']])

@app.get('/gradebook.csv')
def gradebook_csv(request:Request):
    require(request,('educator','admin'))
    return StreamingResponse(iter([db.export_gradebook()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=synapse_lms_gradebook.csv'})

@app.get('/manage',response_class=HTMLResponse)
def manage(request:Request):
    u=require(request,('educator','admin'))
    statuses=db.reviewed_question_ids()
    reviews=db.reviewed_module_ids()
    counts={m['module_id']:sum(statuses.get(q['id'])=='approved' for q in m['questions']) for m in CATALOG}
    return render(request,'manage.html',counts=db.platform_summary(),modules=CATALOG,
                  review_counts=counts,reviewed=reviews,users=db.list_users() if u['role']=='admin' else [])

@app.get('/manage/{module_id}',response_class=HTMLResponse)
def manage_module(request:Request,module_id:str):
    require(request,('educator','admin'))
    m=MODULES.get(module_id)
    if not m:raise HTTPException(404,'Unknown module')
    return render(request,'manage_module.html',m=m,statuses=db.reviewed_question_ids(),
                  module_status=db.reviewed_module_ids().get(module_id,'draft'),resources=db.resources(module_id))

@app.post('/manage/answer/{question_id}')
def review_item(request:Request,question_id:str,status:str=Form(...),csrf_token:str=Form(...)):
    u=require(request,('educator','admin'));validate_csrf(request,csrf_token)
    found=next((m for m in CATALOG if any(q['id']==question_id for q in m['questions'])),None)
    if not found:raise HTTPException(404,'Unknown item')
    db.review_question(question_id,status,u['id'])
    return redirect(f'/manage/{found["module_id"]}')

@app.post('/manage/content/{module_id}')
def review_content(request:Request,module_id:str,status:str=Form(...),csrf_token:str=Form(...)):
    u=require(request,('educator','admin'));validate_csrf(request,csrf_token)
    if module_id not in MODULES:raise HTTPException(404,'Unknown module')
    db.review_module(module_id,status,u['id']);return redirect(f'/manage/{module_id}')

@app.post('/manage/resource/{module_id}')
def save_resource(request:Request,module_id:str,title:str=Form(...),url:str=Form(...),csrf_token:str=Form(...)):
    u=require(request,('educator','admin'));validate_csrf(request,csrf_token)
    if module_id not in MODULES:raise HTTPException(404,'Unknown module')
    try:db.add_resource(module_id,title.strip(),url.strip(),u['id'])
    except ValueError as e:return render(request,'manage_module.html',error=str(e),m=MODULES[module_id],
      statuses=db.reviewed_question_ids(),module_status=db.reviewed_module_ids().get(module_id,'draft'),resources=db.resources(module_id))
    return redirect(f'/manage/{module_id}')

@app.post('/admin/role/{user_id}')
def set_role(request:Request,user_id:int,role:str=Form(...),csrf_token:str=Form(...)):
    u=require(request,('admin',));validate_csrf(request,csrf_token)
    if user_id==u['id']:raise HTTPException(403,'Cannot change your own administrator role')
    if not db.get_user(user_id=user_id):raise HTTPException(404,'Unknown user')
    db.change_role(user_id,role,u['id']);return redirect('/manage')

@app.get('/certificate/{course_id}',response_class=HTMLResponse)
def certificate(request:Request,course_id:str):
    u=require(request)
    if course_id not in COURSES or not db.enrolled(u['id'],course_id):raise HTTPException(403,'Not enrolled')
    scores=db.best_scores(u['id'])
    # Clearly defined local certificate threshold, not externally accredited.
    complete=sum(scores.get(m['module_id'],{}).get('best_score',0)>=70 for m in COURSE_MODULES[course_id])
    if complete<12:raise HTTPException(403,f'Complete all 12 modules at >=70%. Current: {complete}/12.')
    return render(request,'certificate.html',course=COURSES[course_id],course_id=course_id,completed=complete)

@app.get('/workflow',response_class=HTMLResponse)
def workflow(request:Request):return render(request,'workflow.html')

@app.get('/health')
def health():return {'status':'ok','service':'synapse-lms','version':'2.0'}
