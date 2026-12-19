"""SQLite persistence with salted PBKDF2 hashes. Appropriate as a local MVP,
not a substitute for professionally operated identity, backup, monitoring and DB.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path

DB_PATH=Path(os.environ.get('SYNAPSE_LMS_DB',str(Path(__file__).parent/'data'/'lms.sqlite3')))
DB_PATH.parent.mkdir(parents=True,exist_ok=True)
ROLES=('learner','educator','admin')

def timestamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')

@contextmanager
def connect():
    conn=sqlite3.connect(DB_PATH,timeout=30)
    conn.row_factory=sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    conn.execute('PRAGMA busy_timeout=30000')
    try:
        yield conn;conn.commit()
    except Exception:
        conn.rollback();raise
    finally:conn.close()

def init():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT UNIQUE NOT NULL,display_name TEXT NOT NULL,passhash TEXT NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('learner','educator','admin')),
          active INTEGER NOT NULL DEFAULT 1,created_utc TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS enrolments(id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          course_id TEXT NOT NULL,arm TEXT NOT NULL DEFAULT 'adaptive'
          CHECK(arm IN ('adaptive','control')),
          enrolled_utc TEXT NOT NULL,UNIQUE(user_id,course_id));
        CREATE TABLE IF NOT EXISTS quiz_runs(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),
          module_id TEXT NOT NULL,question_ids TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'started',
          started_utc TEXT NOT NULL,submitted_utc TEXT,score INTEGER,total INTEGER,
          answers_json TEXT NOT NULL DEFAULT '{}');
        CREATE TABLE IF NOT EXISTS material_reviews(module_id TEXT PRIMARY KEY,
          content_status TEXT NOT NULL CHECK(content_status IN ('draft','approved')),
          reviewer_id INTEGER REFERENCES users(id),reviewed_utc TEXT);
        CREATE TABLE IF NOT EXISTS question_reviews(question_id TEXT PRIMARY KEY,
          status TEXT NOT NULL CHECK(status IN ('draft','approved','rejected')),
          reviewer_id INTEGER REFERENCES users(id),reviewed_utc TEXT);
        CREATE TABLE IF NOT EXISTS educator_resources(id INTEGER PRIMARY KEY AUTOINCREMENT,
          module_id TEXT NOT NULL,title TEXT NOT NULL,url TEXT NOT NULL,added_by INTEGER REFERENCES users(id),
          created_utc TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS activity_log(id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER REFERENCES users(id),action TEXT NOT NULL,metadata TEXT NOT NULL DEFAULT '',
          created_utc TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS content_drafts(id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          module_id TEXT NOT NULL,model TEXT NOT NULL,band TEXT NOT NULL,
          content TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
          created_utc TEXT NOT NULL,reviewed_by INTEGER REFERENCES users(id),reviewed_utc TEXT,
          review_json TEXT);
        CREATE TABLE IF NOT EXISTS learner_prefs(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
          content_format TEXT NOT NULL DEFAULT 'Step-by-step');
        CREATE INDEX IF NOT EXISTS idx_run_user ON quiz_runs(user_id,module_id,status);
        CREATE INDEX IF NOT EXISTS idx_log_user ON activity_log(user_id);
        ''')
        # Existing databases retain every draft; legacy reviews remain NULL.
        if 'review_json' not in {row['name'] for row in db.execute('PRAGMA table_info(content_drafts)')}:
            db.execute('ALTER TABLE content_drafts ADD COLUMN review_json TEXT')

def hash_password(password):
    if len(password)<12 or len(password)>256:raise ValueError('Password must have 12–256 characters.')
    salt=secrets.token_bytes(16);rounds=390000
    digest=hashlib.pbkdf2_hmac('sha256',password.encode('utf-8'),salt,rounds)
    return f'pbkdf2_sha256${rounds}${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}'

def verify_password(password,encoded):
    try:
        method,rounds,salt,digest=encoded.split('$')
        if method!='pbkdf2_sha256':return False
        result=hashlib.pbkdf2_hmac('sha256',password.encode(),base64.b64decode(salt),int(rounds))
        return hmac.compare_digest(result,base64.b64decode(digest))
    except (ValueError,TypeError):return False

def create_user(username,display_name,password,role='learner'):
    username=username.strip().lower();display_name=display_name.strip()
    if not re.fullmatch('[a-z0-9_.-]{3,40}',username):raise ValueError('Username must be 3–40 lowercase letters, digits or _.–')
    if not 2<=len(display_name)<=90:raise ValueError('Display name must be 2–90 characters.')
    if role not in ROLES:raise ValueError('Invalid role')
    encoded=hash_password(password)
    with connect() as db:
        try:
            cur=db.execute('INSERT INTO users(username,display_name,passhash,role,created_utc) VALUES(?,?,?,?,?)',
                           (username,display_name,encoded,role,timestamp()))
        except sqlite3.IntegrityError as e:raise ValueError('Username is already registered.') from e
        audit(db,cur.lastrowid,'account_created',role)
        return int(cur.lastrowid)

def get_user(username=None,user_id=None):
    if username is None and user_id is None:return None
    with connect() as db:
        row=db.execute('SELECT * FROM users WHERE username=?' if username is not None else 'SELECT * FROM users WHERE id=?',
                       (username if username is not None else user_id,)).fetchone()
    return dict(row) if row else None

def authenticate(username,password):
    user=get_user(username=username.strip().lower())
    if not user or not user['active'] or not verify_password(password,user['passhash']):return None
    return user

def audit(db,user_id,action,metadata=''):
    db.execute('INSERT INTO activity_log(user_id,action,metadata,created_utc) VALUES(?,?,?,?)',
               (user_id,action,str(metadata)[:150],timestamp()))

def enroll(user_id,course_id):
    with connect() as db:
        db.execute('INSERT OR IGNORE INTO enrolments(user_id,course_id,enrolled_utc) VALUES(?,?,?)',
                   (user_id,course_id,timestamp()))
        audit(db,user_id,'enrolment',course_id)

def enrolled(user_id,course_id):
    with connect() as db:
        return db.execute('SELECT 1 FROM enrolments WHERE user_id=? AND course_id=?',(user_id,course_id)).fetchone() is not None

def enrollments(user_id):
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT * FROM enrolments WHERE user_id=? ORDER BY enrolled_utc',(user_id,))]

def start_quiz(user_id,module_id,ids):
    import json
    runid=secrets.token_urlsafe(20)
    with connect() as db:
        db.execute('INSERT INTO quiz_runs(id,user_id,module_id,question_ids,started_utc) VALUES(?,?,?,?,?)',
                   (runid,user_id,module_id,json.dumps(ids),timestamp()))
        audit(db,user_id,'quiz_started',module_id)
    return runid

def get_quiz(run_id):
    with connect() as db:
        row=db.execute('SELECT * FROM quiz_runs WHERE id=?',(run_id,)).fetchone()
        return dict(row) if row else None

def submit_quiz(user_id,run_id,answers,score,total):
    import json
    with connect() as db:
        result=db.execute('''UPDATE quiz_runs SET status='completed',submitted_utc=?,score=?,total=?,answers_json=?
          WHERE id=? AND user_id=? AND status='started' ''',
          (timestamp(),score,total,json.dumps(answers),run_id,user_id))
        if result.rowcount!=1:raise ValueError('Quiz already submitted or does not belong to you.')
        audit(db,user_id,'quiz_completed',f'{run_id}: {score}/{total}')

def user_scores(user_id):
    with connect() as db:
        return [dict(r) for r in db.execute('''SELECT module_id,score,total,submitted_utc FROM quiz_runs
            WHERE user_id=? AND status='completed' ORDER BY submitted_utc DESC''',(user_id,))]

def best_scores(user_id):
    with connect() as db:
        rows=db.execute('''SELECT module_id,MAX(100.0*score/total) AS best_score,COUNT(*) attempts FROM quiz_runs
           WHERE user_id=? AND status='completed' GROUP BY module_id''',(user_id,)).fetchall()
        return {r['module_id']:dict(r) for r in rows}

def review_question(question_id,status,reviewer):
    if status not in ('approved','rejected','draft'):raise ValueError('Invalid review status')
    with connect() as db:
        db.execute('''INSERT INTO question_reviews VALUES(?,?,?,?)
            ON CONFLICT(question_id) DO UPDATE SET status=excluded.status,reviewer_id=excluded.reviewer_id,
              reviewed_utc=excluded.reviewed_utc''',(question_id,status,reviewer,timestamp()))
        audit(db,reviewer,'question_review',f'{question_id}: {status}')

def reviewed_question_ids():
    with connect() as db:
        return {r['question_id']:r['status'] for r in db.execute('SELECT question_id,status FROM question_reviews')}

def review_module(module_id,status,reviewer):
    if status not in ('draft','approved'):raise ValueError('Invalid review status')
    with connect() as db:
        db.execute('''INSERT INTO material_reviews VALUES(?,?,?,?)
            ON CONFLICT(module_id) DO UPDATE SET content_status=excluded.content_status,
            reviewer_id=excluded.reviewer_id,reviewed_utc=excluded.reviewed_utc''',
            (module_id,status,reviewer,timestamp()))
        audit(db,reviewer,'module_review',f'{module_id}:{status}')

def reviewed_module_ids():
    with connect() as db:
        return {r['module_id']:r['content_status'] for r in db.execute('SELECT module_id,content_status FROM material_reviews')}

def add_resource(module_id,title,url,added_by):
    if not 3<=len(title)<=120 or len(url)>600 or not url.startswith('https://'):
        raise ValueError('Title 3–120 characters and https:// URL required.')
    with connect() as db:
        db.execute('INSERT INTO educator_resources(module_id,title,url,added_by,created_utc) VALUES(?,?,?,?,?)',
                   (module_id,title,url,added_by,timestamp()))
        audit(db,added_by,'resource_added',module_id)

def resources(module_id):
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT * FROM educator_resources WHERE module_id=? ORDER BY id DESC',(module_id,))]

def list_users():
    with connect() as db:
        return [dict(r) for r in db.execute('SELECT id,username,display_name,role,active,created_utc FROM users ORDER BY id DESC')]

def change_role(user_id,role,actor):
    if role not in ROLES:raise ValueError('Invalid role')
    with connect() as db:
        db.execute('UPDATE users SET role=? WHERE id=?',(role,user_id))
        audit(db,actor,'role_changed',f'{user_id}:{role}')

def platform_summary():
    with connect() as db:
        return dict(users=db.execute('SELECT COUNT(*) FROM users').fetchone()[0],
              enrolments=db.execute('SELECT COUNT(*) FROM enrolments').fetchone()[0],
              attempts=db.execute("SELECT COUNT(*) FROM quiz_runs WHERE status='completed'").fetchone()[0],
              approved_questions=db.execute("SELECT COUNT(*) FROM question_reviews WHERE status='approved'").fetchone()[0])

def export_gradebook():
    import csv,io
    result=io.StringIO(); writer=csv.writer(result)
    writer.writerow(['learner_username','course_id','module_id','score','total','submitted_utc'])
    with connect() as db:
        rows=db.execute('''SELECT u.username,r.module_id,r.score,r.total,r.submitted_utc
          FROM quiz_runs r JOIN users u ON u.id=r.user_id
          WHERE r.status='completed' ORDER BY r.submitted_utc DESC''').fetchall()
    for r in rows:
        mid=r['module_id'];writer.writerow([r['username'],'PYTHON' if mid.startswith('PY') else 'BIS',mid,r['score'],r['total'],r['submitted_utc']])
    return result.getvalue()

def get_preference(user_id):
    with connect() as db:
        row=db.execute('SELECT content_format FROM learner_prefs WHERE user_id=?',(user_id,)).fetchone()
    return row['content_format'] if row else 'Step-by-step'

def save_preference(user_id,value):
    from .personalisation import PREFERENCES
    if value not in PREFERENCES:raise ValueError('Invalid presentation preference')
    with connect() as db:
        db.execute("""INSERT INTO learner_prefs VALUES(?,?) ON CONFLICT(user_id)
          DO UPDATE SET content_format=excluded.content_format""",(user_id,value))
        audit(db,user_id,'preference_changed',value)

def create_content_draft(user_id,module_id,model,band,content,review=None):
    with connect() as db:
        cur=db.execute('''INSERT INTO content_drafts
            (user_id,module_id,model,band,content,created_utc,review_json) VALUES(?,?,?,?,?,?,?)''',
            (user_id,module_id,model,band,content,timestamp(),
             json.dumps(review,ensure_ascii=False) if review is not None else None))
        audit(db,user_id,'llm_draft_generated',module_id)
        return cur.lastrowid

def drafts(status=None,user_id=None,module_id=None):
    query='SELECT * FROM content_drafts WHERE 1=1';params=[]
    if status:query+=' AND status=?';params.append(status)
    if user_id:query+=' AND user_id=?';params.append(user_id)
    if module_id:query+=' AND module_id=?';params.append(module_id)
    query+=' ORDER BY id DESC LIMIT 100'
    with connect() as db:
        rows=[dict(r) for r in db.execute(query,params)]
        for row in rows:
            row['review']=None
            if row['review_json']:
                try:
                    report=json.loads(row['review_json'])
                    if isinstance(report,dict):row['review']=report
                except (ValueError,TypeError):pass
        return rows

def review_draft(draft_id,status,reviewer):
    if status not in ('approved','rejected'):raise ValueError('Invalid draft decision')
    with connect() as db:
        result=db.execute('''UPDATE content_drafts SET status=?,reviewed_by=?,reviewed_utc=?
           WHERE id=? AND status='pending' ''',(status,reviewer,timestamp(),draft_id))
        audit(db,reviewer,'llm_draft_review',f'{draft_id}:{status}')
        return result.rowcount==1
