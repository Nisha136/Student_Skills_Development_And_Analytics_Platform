from datetime import datetime, timedelta, timezone
from typing import Optional
import random
import os, hashlib, hmac, secrets, json, subprocess, tempfile, pathlib, textwrap, time, re

from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from competency_engine import EvidencePoint, estimate_competency, development_priority

def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)

DB_URL = os.environ.get('SKILLS_DATABASE_URL', 'sqlite:///./skills_platform.db')
engine = create_engine(DB_URL, connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
# PBKDF2 password hashing avoids an optional passlib dependency.
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 310000)
    return 'pbkdf2_sha256$310000$%s$%s' % (salt.hex(), digest.hex())

def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, rounds, salt_hex, digest_hex = stored.split('$', 3)
        if scheme != 'pbkdf2_sha256': return False
        digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt_hex), int(rounds))
        return hmac.compare_digest(digest.hex(), digest_hex)
    except Exception:
        return False

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    role = Column(String, default='student')
    email = Column(String, default='')
    department = Column(String, default='Computer Engineering')

class Skill(Base):
    __tablename__ = 'skills'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text, default='')

class Evidence(Base):
    __tablename__ = 'evidence'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    skill_id = Column(Integer, ForeignKey('skills.id'))
    source = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    max_score = Column(Float, default=100)
    details = Column(Text, default='')
    verified = Column(Boolean, default=False)
    assessor_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    student = relationship('User', foreign_keys=[student_id])
    skill = relationship('Skill')
    assessor = relationship('User', foreign_keys=[assessor_id])

class Question(Base):
    __tablename__ = 'questions'
    id = Column(Integer, primary_key=True)
    skill_id = Column(Integer, ForeignKey('skills.id'))
    text = Column(Text, nullable=False)
    options = Column(Text, nullable=False) # pipe-separated options
    answer = Column(String, nullable=False)
    explanation = Column(Text, default='')
    skill = relationship('Skill')

class AssessmentAttempt(Base):
    __tablename__ = 'attempts'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    score = Column(Float, default=0)
    total = Column(Float, default=0)
    events = Column(Text, default='')
    created_at = Column(DateTime, default=utcnow)

class HelpRequest(Base):
    __tablename__ = 'help_requests'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    skill_id = Column(Integer, ForeignKey('skills.id'))
    title = Column(String, nullable=False)
    description = Column(Text, default='')
    status = Column(String, default='Open')
    created_at = Column(DateTime, default=utcnow)
    student = relationship('User')
    skill = relationship('Skill')


class CodingChallenge(Base):
    __tablename__ = 'coding_challenges'
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    skill_id = Column(Integer, ForeignKey('skills.id'), nullable=False)
    starter_code = Column(Text, default='')
    test_cases = Column(Text, nullable=False, default='[]')
    sample_cases = Column(Text, nullable=False, default='[]')
    created_by = Column(Integer, ForeignKey('users.id'))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utcnow)
    skill = relationship('Skill')

class CodeSubmission(Base):
    __tablename__ = 'code_submissions'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    challenge_id = Column(Integer, ForeignKey('coding_challenges.id'), nullable=False)
    language = Column(String, default='python')
    source_code = Column(Text, nullable=False)
    status = Column(String, default='Submitted')
    passed = Column(Integer, default=0)
    total = Column(Integer, default=0)
    feedback = Column(Text, default='')
    module_id = Column(Integer, ForeignKey('path_modules.id'), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    student = relationship('User')
    challenge = relationship('CodingChallenge')

class HelpReply(Base):
    __tablename__ = 'help_replies'
    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, ForeignKey('help_requests.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)
    user = relationship('User')

class FacultyPathAssignment(Base):
    __tablename__ = 'faculty_path_assignments'
    id = Column(Integer, primary_key=True)
    faculty_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    path_id = Column(Integer, ForeignKey('career_paths.id'), nullable=False)
    assigned_at = Column(DateTime, default=utcnow)
    faculty = relationship('User')
    path = relationship('CareerPath')

class DirectMessage(Base):
    __tablename__ = 'direct_messages'
    id = Column(Integer, primary_key=True)
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    receiver_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)
    read_at = Column(DateTime, nullable=True)
    sender = relationship('User', foreign_keys=[sender_id])
    receiver = relationship('User', foreign_keys=[receiver_id])

class DiscussionGroup(Base):
    __tablename__ = 'discussion_groups'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, default='')
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=utcnow)
    creator = relationship('User')

class GroupMembership(Base):
    __tablename__ = 'group_memberships'
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey('discussion_groups.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    joined_at = Column(DateTime, default=utcnow)
    group = relationship('DiscussionGroup')
    user = relationship('User')

class GroupPost(Base):
    __tablename__ = 'group_posts'
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey('discussion_groups.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)
    user = relationship('User')

class CareerPath(Base):
    __tablename__ = 'career_paths'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, default='')
    published = Column(Boolean, default=True)

class PathModule(Base):
    __tablename__ = 'path_modules'
    id = Column(Integer, primary_key=True)
    path_id = Column(Integer, ForeignKey('career_paths.id'), nullable=False)
    skill_id = Column(Integer, ForeignKey('skills.id'), nullable=False)
    sequence_no = Column(Integer, nullable=False)
    objective = Column(Text, default='')
    learning_material = Column(Text, default='')
    practice = Column(Text, default='')
    mcq_bank = Column(Text, default='[]')
    practical_task = Column(Text, default='')
    active = Column(Boolean, default=True)
    path = relationship('CareerPath')
    skill = relationship('Skill')

class PathEnrollment(Base):
    __tablename__ = 'path_enrollments'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    path_id = Column(Integer, ForeignKey('career_paths.id'), nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utcnow)
    student = relationship('User')
    path = relationship('CareerPath')

class ModuleProgress(Base):
    __tablename__ = 'module_progress'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    module_id = Column(Integer, ForeignKey('path_modules.id'), nullable=False)
    mcq_best = Column(Float, default=0)
    mcq_passed = Column(Boolean, default=False)
    practical_status = Column(String, default='Not submitted')
    practical_feedback = Column(Text, default='')
    practical_score = Column(Float, default=0)
    verified_score = Column(Float, default=0)
    practical_submission = Column(Text, default='')
    practical_reviewer_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    completed = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=utcnow)
    module = relationship('PathModule')
    student = relationship('User', foreign_keys=[student_id])

class ModuleMCQAttempt(Base):
    __tablename__ = 'module_mcq_attempts'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    module_id = Column(Integer, ForeignKey('path_modules.id'), nullable=False)
    score = Column(Integer, default=0)
    total = Column(Integer, default=0)
    percentage = Column(Float, default=0)
    passed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)
    student = relationship('User')
    module = relationship('PathModule')

Base.metadata.create_all(engine)
# Lightweight SQLite migration for databases created by earlier development builds.
with engine.begin() as conn:
    cols = [row[1] for row in conn.exec_driver_sql('PRAGMA table_info(module_progress)').fetchall()]
    if 'practical_submission' not in cols:
        conn.exec_driver_sql("ALTER TABLE module_progress ADD COLUMN practical_submission TEXT DEFAULT ''")
    if 'practical_score' not in cols:
        conn.exec_driver_sql("ALTER TABLE module_progress ADD COLUMN practical_score FLOAT DEFAULT 0")
    if 'verified_score' not in cols:
        conn.exec_driver_sql("ALTER TABLE module_progress ADD COLUMN verified_score FLOAT DEFAULT 0")
    challenge_cols = [row[1] for row in conn.exec_driver_sql('PRAGMA table_info(coding_challenges)').fetchall()]
    if 'sample_cases' not in challenge_cols:
        conn.exec_driver_sql("ALTER TABLE coding_challenges ADD COLUMN sample_cases TEXT NOT NULL DEFAULT '[]'")
    subcols = [row[1] for row in conn.exec_driver_sql('PRAGMA table_info(code_submissions)').fetchall()]
    if 'module_id' not in subcols:
        conn.exec_driver_sql('ALTER TABLE code_submissions ADD COLUMN module_id INTEGER REFERENCES path_modules(id)')
    if 'language' not in subcols:
        conn.exec_driver_sql("ALTER TABLE code_submissions ADD COLUMN language VARCHAR DEFAULT 'python'")
    path_module_cols = [row[1] for row in conn.exec_driver_sql('PRAGMA table_info(path_modules)').fetchall()]
    if 'active' not in path_module_cols:
        conn.exec_driver_sql('ALTER TABLE path_modules ADD COLUMN active BOOLEAN NOT NULL DEFAULT 1')
    career_path_cols = [row[1] for row in conn.exec_driver_sql('PRAGMA table_info(career_paths)').fetchall()]
    if 'published' not in career_path_cols:
        conn.exec_driver_sql('ALTER TABLE career_paths ADD COLUMN published BOOLEAN NOT NULL DEFAULT 1')
app = FastAPI(title='Student Skills Development and Analytics Platform')
SESSION_SECRET = os.environ.get('SKILLS_SESSION_SECRET')
if not SESSION_SECRET:
    SESSION_SECRET = 'development-only-change-this-secret-32chars'
    print('WARNING: Using development session secret. Set SKILLS_SESSION_SECRET before deployment.')
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site='lax', https_only=os.environ.get('SKILLS_HTTPS_ONLY','0')=='1')
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')

SKILLS = [
 ('Python Programming','Programming','Programming fundamentals and problem solving'),
 ('Data Structures','Computer Science','Core data structures and their applications'),
 ('Algorithms','Computer Science','Algorithm design and analysis'),
 ('Database Management','Data','Relational databases and SQL'),
 ('Machine Learning','AI & Data','Machine learning concepts and modelling'),
 ('Communication','Professional','Written and oral communication'),
 ('Teamwork','Professional','Collaborative work and peer contribution'),
 ('Software Engineering','Software','Design, testing and software lifecycle'),
 ('Cloud Computing','Infrastructure','Cloud architecture and services'),
 ('Cybersecurity','Security','Security fundamentals and practices')]

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

def seed():
    db=SessionLocal()
    if not db.query(User).first():
        db.add_all([User(username='admin',password_hash=hash_password('Admin123!'),name='Platform Administrator',role='admin'),
                    User(username='faculty',password_hash=hash_password('Faculty123!'),name='Demo Faculty',role='faculty'),
                    User(username='student',password_hash=hash_password('Student123!'),name='Demo Student',role='student')])
        db.commit()
    for name,cat,desc in SKILLS:
        if not db.query(Skill).filter_by(name=name).first(): db.add(Skill(name=name,category=cat,description=desc))
    db.commit()
    if not db.query(Question).first():
        skills={s.name:s.id for s in db.query(Skill).all()}
        qs=[('Python Programming','Which data type is immutable in Python?','List|Dictionary|Set|Tuple','Tuple','Tuples are immutable sequences.'),
            ('Python Programming','What is the output of len([2,4,6])?','2|3|4|6','3','The list contains three elements.'),
            ('Data Structures','Which structure follows FIFO?','Stack|Queue|Tree|Graph','Queue','Queue uses first-in, first-out order.'),
            ('Algorithms','Binary search requires which condition?','Sorted data|Hashing|Recursion only|A graph','Sorted data','Binary search repeatedly halves the search space.'),
            ('Database Management','Which command retrieves rows?','UPDATE|DELETE|SELECT|ALTER','SELECT','SELECT queries data from tables.'),
            ('Machine Learning','Which is a supervised learning task?','Clustering|Dimensionality reduction|Classification|Association rules','Classification','Classification learns from labelled examples.')]
        for sk,q,o,a,e in qs: db.add(Question(skill_id=skills[sk],text=q,options=o,answer=a,explanation=e))
        db.commit()
    if not db.query(CodingChallenge).first():
        sk=db.query(Skill).filter_by(name='Python Programming').first()
        db.add(CodingChallenge(title='Sum a list of integers',description='Read space-separated integers from standard input and print their sum. This same stdin/stdout contract applies to Python, Java, C and C++.',skill_id=sk.id,starter_code='import sys\nnums = list(map(int, sys.stdin.read().split()))\nprint(sum(nums))',test_cases=json.dumps([{'input':'1 2 3','expected':'6'},{'input':'','expected':'0'},{'input':'-2 5','expected':'3'}]),sample_cases=json.dumps([{'input':'1 2 3','expected':'6'}])))
        db.commit()
    db.close()
seed()

# Seed the expandable career-path catalogue and ordered skill modules.
from learning_paths import build_catalogue

def seed_learning_paths():
    db = SessionLocal()
    try:
        for item in build_catalogue():
            path = db.query(CareerPath).filter_by(name=item['name']).first()
            if not path:
                path = CareerPath(name=item['name'], description=item['description'])
                db.add(path); db.flush()
            path.published = True
            desired = item['modules']
            desired_names = [m['name'] for m in desired]
            existing_modules = db.query(PathModule).filter_by(path_id=path.id).all()
            by_name = {m.skill.name: m for m in existing_modules}
            # Keep historical progress rows but archive modules outside the agreed 10-module roadmap.
            for old in existing_modules:
                old.active = old.skill.name in desired_names
            for module in desired:
                skill = db.query(Skill).filter_by(name=module['name']).first()
                if not skill:
                    skill = Skill(name=module['name'], category=item['name'], description=module['objective'])
                    db.add(skill); db.flush()
                row = by_name.get(module['name'])
                if not row:
                    row = PathModule(path_id=path.id, skill_id=skill.id, sequence_no=module['order'], objective=module['objective'], learning_material=module['learning_material'], practice=module['practice'], mcq_bank=json.dumps(module['mcq_bank']), practical_task=module['practical_task'], active=True)
                    db.add(row)
                else:
                    row.active = True
                    row.sequence_no = module['order']
                    # Replace only the original generic seed bank; preserve any faculty-authored bank.
                    try:
                        bank = json.loads(row.mcq_bank or '[]')
                    except Exception:
                        bank = []
                    if len(bank) <= 3 and any('Which activity best demonstrates understanding' in str(q.get('question','')) for q in bank if isinstance(q,dict)):
                        row.mcq_bank = json.dumps(module['mcq_bank'])
                    # Fill missing curriculum fields without overwriting authored text.
                    if not row.objective: row.objective = module['objective']
                    if not row.learning_material: row.learning_material = module['learning_material']
                    if not row.practice: row.practice = module['practice']
                    if not row.practical_task: row.practical_task = module['practical_task']
        db.commit()
    finally:
        db.close()

seed_learning_paths()

# Demo faculty is assigned to all initial paths so the sample workflow is usable.
def seed_demo_faculty_assignments():
    db = SessionLocal()
    try:
        faculty = db.query(User).filter_by(username='faculty', role='faculty').first()
        if faculty:
            for path in db.query(CareerPath).all():
                exists = db.query(FacultyPathAssignment).filter_by(faculty_id=faculty.id, path_id=path.id).first()
                if not exists:
                    db.add(FacultyPathAssignment(faculty_id=faculty.id, path_id=path.id))
            db.commit()
        if not db.query(DiscussionGroup).first():
            group = DiscussionGroup(name='Computer Department Community', description='Department-wide peer learning and questions.', created_by=faculty.id if faculty else 1)
            db.add(group); db.flush()
            if faculty:
                db.add(GroupMembership(group_id=group.id, user_id=faculty.id))
            for student in db.query(User).filter_by(role='student').all():
                db.add(GroupMembership(group_id=group.id, user_id=student.id))
            db.commit()
    finally:
        db.close()

seed_demo_faculty_assignments()

def current_user(request: Request, db: Session):
    uid=request.session.get('uid')
    return db.query(User).filter_by(id=uid).first() if uid else None

def csrf_token(request: Request) -> str:
    token = request.session.get('csrf_token')
    if not token:
        token = secrets.token_urlsafe(32)
        request.session['csrf_token'] = token
    return token

def require_csrf(request: Request, supplied: str) -> None:
    expected = request.session.get('csrf_token')
    if not expected or not supplied or not hmac.compare_digest(str(expected), str(supplied)):
        raise HTTPException(status_code=403, detail='Invalid or expired form security token. Reload the page and try again.')

def page(request, name, user=None, **kwargs):
    return templates.TemplateResponse(request, name, {'user':user,'csrf_token':csrf_token(request),**kwargs})

@app.get('/', response_class=HTMLResponse)
def home(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    return RedirectResponse('/dashboard' if u else '/login',302)

@app.get('/login',response_class=HTMLResponse)
def login_get(request: Request): return page(request,'login.html')

LOGIN_FAILURES = {}
LOGIN_WINDOW_SECONDS = 900
LOGIN_MAX_FAILURES = 5

@app.post('/login')
def login(request: Request, username: str=Form(...), password: str=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request, csrf)
    client = request.client.host if request.client else 'unknown'
    key = (client, username.strip().lower()[:80])
    now = time.time()
    failures = [stamp for stamp in LOGIN_FAILURES.get(key, []) if now - stamp < LOGIN_WINDOW_SECONDS]
    LOGIN_FAILURES[key] = failures
    if len(failures) >= LOGIN_MAX_FAILURES:
        raise HTTPException(status_code=429, detail='Too many failed sign-in attempts. Try again in 15 minutes.')
    u=db.query(User).filter_by(username=username).first()
    if not u or not verify_password(password,u.password_hash):
        LOGIN_FAILURES[key] = failures + [now]
        return page(request,'login.html',error='Invalid username or password')
    LOGIN_FAILURES.pop(key, None)
    request.session.clear()
    request.session['uid']=u.id
    return RedirectResponse('/dashboard',302)

@app.get('/logout')
def logout(request: Request): request.session.clear(); return RedirectResponse('/login',302)

@app.get('/dashboard',response_class=HTMLResponse)
def dashboard(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    skills=db.query(Skill).order_by(Skill.category,Skill.name).all()
    if u.role=='student':
        enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
        path_summary=None
        if enrollment:
            modules=db.query(PathModule).filter_by(path_id=enrollment.path_id,active=True).order_by(PathModule.sequence_no).all()
            progress_rows=[db.query(ModuleProgress).filter_by(student_id=u.id,module_id=m.id).first() for m in modules]
            verified_rows=[pr for pr in progress_rows if pr and pr.completed]
            scores=[float(pr.verified_score or 0) for pr in verified_rows]
            path_summary={'path':enrollment.path,'total':len(modules),'completed':len(verified_rows),
                'average':round(sum(scores)/len(scores),1) if scores else 0,
                'final':round(sum(scores)/len(scores),1) if modules and len(verified_rows)==len(modules) else None,
                'next_module':next((m for m,pr in zip(modules,progress_rows) if not (pr and pr.completed)),None)}
        return page(request,'dashboard.html',u,enrollment=enrollment,path_summary=path_summary,
            total_evidence=db.query(Evidence).filter_by(student_id=u.id).count(),
            verified=db.query(Evidence).filter_by(student_id=u.id,verified=True).count(),
            attempts=db.query(ModuleMCQAttempt).filter_by(student_id=u.id).count(),
            requests=db.query(HelpRequest).filter_by(student_id=u.id).count())
    pending=db.query(Evidence).filter_by(verified=False).count()
    students=db.query(User).filter_by(role='student').count()
    return page(request,'dashboard.html',u,skills_data=[],pending=pending,students=students,skill_count=len(skills),evidence_count=db.query(Evidence).count(),help_requests=db.query(HelpRequest).count())

@app.get('/assessment',response_class=HTMLResponse)
def assessment(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    # Career-path students are assessed only after studying an individual module.
    if u.role == 'student':
        enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
        return RedirectResponse('/paths/current' if enrollment else '/paths',302)
    questions=db.query(Question).all()
    questions=random.sample(questions,min(5,len(questions)))
    request.session['assessment_started_at'] = utcnow().timestamp()
    request.session['assessment_question_ids'] = [q.id for q in questions]
    option_map = {q.id: random.sample(q.options.split('|'), len(q.options.split('|'))) for q in questions}
    return page(request,'assessment.html',u,questions=questions,option_map=option_map)

@app.post('/assessment/submit')
async def assessment_submit(request: Request, csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role!='student': return RedirectResponse('/login',302)
    # Block legacy generic assessments for students; module assessments are the only student assessment flow.
    raise HTTPException(403,'Choose a career path and complete assessments within its learning modules.')
    form=await request.form()
    started=request.session.pop('assessment_started_at', None)
    allowed_ids=request.session.pop('assessment_question_ids', [])
    if started is None or not allowed_ids or utcnow().timestamp()-float(started)>1200:
        raise HTTPException(400,'Assessment session expired. Please start a new assessment.')
    score=0
    questions=db.query(Question).filter(Question.id.in_(allowed_ids)).all()
    answers={str(q.id):q.answer for q in questions}
    attempted=0
    for q in questions:
        val=form.get(str(q.id))
        if val is not None:
            attempted+=1
            if val==q.answer: score+=1
            skill=db.query(Skill).filter_by(id=q.skill_id).first()
            db.add(Evidence(student_id=u.id,skill_id=q.skill_id,source='Platform Quiz',score=100 if val==q.answer else 0,max_score=100,details=f'Question {q.id}: submitted {val}; correct {q.answer}',verified=False))
    db.add(AssessmentAttempt(student_id=u.id,score=score,total=len(questions),events=form.get('events','')))
    db.commit()
    return page(request,'result.html',u,score=score,total=len(questions),message='Your quiz results have been recorded. Quiz evidence is awaiting faculty verification.')

@app.get('/faculty/evidence',response_class=HTMLResponse)
def evidence_list(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    evid=db.query(Evidence).filter_by(verified=False).order_by(Evidence.created_at.desc()).all()
    students=db.query(User).filter_by(role='student').all(); skills=db.query(Skill).all()
    return page(request,'faculty.html',u,evid=evid,students=students,skills=skills)

@app.post('/faculty/verify/{eid}')
def verify_evidence(eid:int, request:Request, csrf: str=Form(''), db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    ev=db.query(Evidence).filter_by(id=eid).first()
    if ev: ev.verified=True; ev.assessor_id=u.id; db.commit()
    return RedirectResponse('/faculty/evidence',302)

@app.post('/faculty/evidence')
def add_evidence(request:Request, student_id:int=Form(...),skill_id:int=Form(...),source:str=Form(...),score:float=Form(...),details:str=Form(''),csrf: str=Form(''),db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    if not db.query(User).filter_by(id=student_id,role='student').first() or not db.query(Skill).filter_by(id=skill_id).first(): raise HTTPException(400,'Invalid student or skill')
    if not (0 <= score <= 100): raise HTTPException(400,'Score must be between 0 and 100')
    db.add(Evidence(student_id=student_id,skill_id=skill_id,source=source[:80],score=score,max_score=100,details=details[:3000],verified=True,assessor_id=u.id)); db.commit()
    return RedirectResponse('/faculty/evidence',302)

@app.get('/help',response_class=HTMLResponse)
def help_page(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    requests=db.query(HelpRequest).order_by(HelpRequest.created_at.desc()).all()
    skills=db.query(Skill).all()
    return page(request,'help.html',u,requests=requests,skills=skills, replies={r.id:db.query(HelpReply).filter_by(request_id=r.id).order_by(HelpReply.created_at.asc()).all() for r in requests})

@app.post('/help')
def create_help(request:Request,skill_id:int=Form(...),title:str=Form(...),description:str=Form(''),csrf: str=Form(''),db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role!='student': return RedirectResponse('/dashboard',302)
    if not db.query(Skill).filter_by(id=skill_id).first(): raise HTTPException(400,'Invalid skill')
    if not title.strip() or len(title)>160 or len(description)>3000: raise HTTPException(400,'Invalid help request content')
    db.add(HelpRequest(student_id=u.id,skill_id=skill_id,title=title.strip(),description=description));db.commit()
    return RedirectResponse('/help',302)

@app.get('/analytics',response_class=HTMLResponse)
def analytics(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    skills=db.query(Skill).all()
    students=db.query(User).filter_by(role='student').all()
    if u.role == 'student':
        evid=db.query(Evidence).filter_by(student_id=u.id, verified=True).all()
        rows=[]
        for sk in skills:
            vals=[e.score/e.max_score*100 for e in evid if e.skill_id==sk.id]
            rows.append({'name':sk.name,'category':sk.category,'average':round(sum(vals)/len(vals),1) if vals else 0,'count':len(vals)})
        return page(request,'analytics.html',u,rows=rows,students=[])
    rows=[]
    for s in skills:
        evid=db.query(Evidence).filter_by(skill_id=s.id,verified=True).all()
        vals=[e.score/e.max_score*100 for e in evid]
        rows.append({'name':s.name,'category':s.category,'average':round(sum(vals)/len(vals),1) if vals else 0,'count':len(vals)})
    return page(request,'analytics.html',u,rows=rows,students=students)

@app.get('/export')
def export_csv(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    import csv,io
    from fastapi.responses import StreamingResponse
    buf=io.StringIO(); w=csv.writer(buf); w.writerow(['Student','Skill','Evidence Source','Score (%)','Verified','Date','Details'])
    for e in db.query(Evidence).all(): w.writerow([e.student.name,e.skill.name,e.source,e.score/e.max_score*100,e.verified,e.created_at.isoformat(),e.details])
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=skill_evidence.csv'})

@app.get('/recommendations',response_class=HTMLResponse)
def recommendations(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    evid=db.query(Evidence).filter_by(student_id=u.id,verified=True).all()
    skills=db.query(Skill).all(); out=[]
    for sk in skills:
        points=[EvidencePoint(e.score,e.max_score,e.source) for e in evid if e.skill_id==sk.id]
        estimate=estimate_competency(points)
        priority=development_priority(estimate)
        out.append({'skill':sk,'score':estimate['estimate'] if estimate['evidence_count'] else None,
                    'priority':priority['priority'],'count':estimate['evidence_count'],
                    'confidence':f"{estimate['confidence']*100:.0f}% evidence confidence" if estimate['evidence_count'] else 'No verified evidence',
                    'uncertainty':estimate['uncertainty'],'reason':priority['reason'],
                    'recommendation':f"Practice {sk.name} through a structured learning activity, an applied mini-project, and a skill-specific assessment."})
    out.sort(key=lambda x:x['priority'],reverse=True)
    return page(request,'recommendations.html',u,items=out)


@app.get('/coding', response_class=HTMLResponse)
def coding_lab(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    challenges=db.query(CodingChallenge).filter_by(active=True).order_by(CodingChallenge.created_at.desc()).all()
    submissions=db.query(CodeSubmission).filter_by(student_id=u.id).order_by(CodeSubmission.created_at.desc()).limit(20).all() if u.role=='student' else db.query(CodeSubmission).order_by(CodeSubmission.created_at.desc()).limit(50).all()
    return page(request,'coding.html',u,challenges=challenges,submissions=submissions,skills=db.query(Skill).order_by(Skill.name).all())

@app.post('/coding/challenge')
def create_challenge(request: Request, title: str=Form(...), description: str=Form(...), skill_id: int=Form(...), starter_code: str=Form(''), test_cases: str=Form('[]'), sample_cases: str=Form('[]'), hidden_cases: str=Form(''), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    try:
        hidden=json.loads(hidden_cases or test_cases)
        samples=json.loads(sample_cases)
        for cases in (hidden, samples):
            if not isinstance(cases,list) or len(cases)>50: raise ValueError()
            for case in cases:
                if not isinstance(case,dict) or not isinstance(case.get('input'),str) or not isinstance(case.get('expected'),str): raise ValueError()
        if not hidden: raise ValueError()
    except Exception:
        return RedirectResponse('/coding?error=Invalid%20test%20case%20JSON',302)
    if not db.query(Skill).filter_by(id=skill_id).first(): raise HTTPException(400,'Invalid skill')
    db.add(CodingChallenge(title=title[:160],description=description[:5000],skill_id=skill_id,starter_code=starter_code[:12000],test_cases=json.dumps(hidden),sample_cases=json.dumps(samples),created_by=u.id));db.commit()
    return RedirectResponse('/coding',302)

@app.post('/coding/run-samples/{challenge_id}')
def run_coding_samples(challenge_id:int, request:Request, source_code:str=Form(...), language:str=Form('python'), csrf:str=Form(''), db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role!='student': raise HTTPException(403,'Student access required')
    if language not in ('python','java','c','cpp'): raise HTTPException(400,'Unsupported programming language')
    if len(source_code)>20000: raise HTTPException(413,'Source code too large')
    challenge=db.query(CodingChallenge).filter_by(id=challenge_id,active=True).first()
    if not challenge: raise HTTPException(404,'Challenge not found')
    try:
        from judge.worker import evaluate
        cases=json.loads(challenge.sample_cases or '[]')
        if not cases: return {'message':'No sample test cases are configured.','passed':0,'total':0,'results':[]}
        passed,total,feedback=evaluate(source_code,cases,language=language)
        return {'passed':passed,'total':total,'feedback':feedback}
    except Exception as exc:
        return {'error':str(exc)[:500]}

@app.post('/coding/submit/{challenge_id}')
def submit_code(challenge_id:int, request:Request, source_code:str=Form(...), language:str=Form('python'), csrf: str=Form(''), db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role!='student': return RedirectResponse('/login',302)
    challenge=db.query(CodingChallenge).filter_by(id=challenge_id,active=True).first()
    if not challenge: raise HTTPException(404,'Challenge not found')
    if len(source_code)>20000: raise HTTPException(413,'Source code too large')
    if language not in ('python','java','c','cpp'): raise HTTPException(400,'Unsupported programming language')
    # Student source is never executed in the web process. A dedicated Judge0 worker handles it.
    submission=CodeSubmission(student_id=u.id,challenge_id=challenge.id,language=language,source_code=source_code,status='Queued for isolated evaluation',feedback='Queued for isolated Judge0 evaluation.')
    db.add(submission);db.commit()
    return RedirectResponse('/coding',302)

@app.post('/help/{request_id}/reply')
def reply_help(request_id:int, request:Request, message:str=Form(...), csrf: str=Form(''), db:Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    target=db.query(HelpRequest).filter_by(id=request_id).first()
    if not target: raise HTTPException(404,'Help request not found')
    if u.role=='student' and target.student_id==u.id: raise HTTPException(403,'You cannot reply to your own request')
    db.add(HelpReply(request_id=request_id,user_id=u.id,message=message[:3000]));db.commit()
    return RedirectResponse('/help',302)

@app.get('/profile',response_class=HTMLResponse)
def profile(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    return page(request,'profile.html',u)


# ---------------- Career paths and gated skill progression ----------------
def _module_progress(db, student_id, module_id):
    row = db.query(ModuleProgress).filter_by(student_id=student_id, module_id=module_id).first()
    if not row:
        row = ModuleProgress(student_id=student_id, module_id=module_id)
        db.add(row); db.commit(); db.refresh(row)
    return row

def _module_unlocked(db, enrollment, module):
    previous = db.query(PathModule).filter(PathModule.path_id==enrollment.path_id, PathModule.active==True, PathModule.sequence_no < module.sequence_no).order_by(PathModule.sequence_no.desc()).first()
    if not previous: return True
    progress = db.query(ModuleProgress).filter_by(student_id=enrollment.student_id, module_id=previous.id).first()
    return bool(progress and progress.completed)

@app.get('/paths', response_class=HTMLResponse)
def career_paths(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    paths=db.query(CareerPath).filter_by(published=True).order_by(CareerPath.name).all()
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first() if u.role=='student' else None
    return page(request,'paths.html',u,paths=paths,enrollment=enrollment)

@app.post('/paths/enrol/{path_id}')
def enrol_path(path_id:int, request:Request, csrf:str=Form(''), db:Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='student': return RedirectResponse('/dashboard',302)
    path=db.query(CareerPath).filter_by(id=path_id).first()
    if not path or not path.published: raise HTTPException(404,'Published career path not found')
    existing=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if existing and existing.path_id != path_id: existing.active=False
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,path_id=path_id).first()
    if not enrollment:
        enrollment=PathEnrollment(student_id=u.id,path_id=path_id,active=True); db.add(enrollment)
    else: enrollment.active=True
    db.commit(); return RedirectResponse('/paths/current',302)

@app.get('/paths/current', response_class=HTMLResponse)
def current_path(request:Request, db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not enrollment: return RedirectResponse('/paths',302)
    modules=db.query(PathModule).filter_by(path_id=enrollment.path_id, active=True).order_by(PathModule.sequence_no).all()
    rows=[]
    for m in modules:
        pr=db.query(ModuleProgress).filter_by(student_id=u.id,module_id=m.id).first()
        rows.append({'module':m,'progress':pr,'unlocked':_module_unlocked(db,enrollment,m)})
    completed=[r['progress'].verified_score for r in rows if r['progress'] and r['progress'].completed]
    readiness=round(sum(completed)/len(completed),2) if completed else 0
    final_readiness=readiness if len(completed)==len(rows) and rows else None
    return page(request,'path_detail.html',u,enrollment=enrollment,rows=rows,readiness=readiness,final_readiness=final_readiness,completed_count=len(completed),total_count=len(rows))

@app.get('/paths/analytics', response_class=HTMLResponse)
def path_analytics(request:Request, db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    if u.role != 'student': return RedirectResponse('/analytics',302)
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not enrollment: return RedirectResponse('/paths',302)
    modules=db.query(PathModule).filter_by(path_id=enrollment.path_id,active=True).order_by(PathModule.sequence_no).all()
    rows=[]
    for module in modules:
        pr=db.query(ModuleProgress).filter_by(student_id=u.id,module_id=module.id).first()
        rows.append({'name':module.skill.name,'sequence':module.sequence_no,
            'score':float(pr.verified_score or 0) if pr and pr.completed else None,
            'mcq':float(pr.mcq_best or 0) if pr else None,
            'practical':float(pr.practical_score or 0) if pr and pr.practical_status=='Passed' else None,
            'status':'Verified' if pr and pr.completed else ('Awaiting faculty review' if pr and pr.practical_status in ('Submitted for faculty review','Coding assessment queued','Awaiting faculty review') else ('MCQ passed' if pr and pr.mcq_passed else ('In progress' if pr else 'Not started'))),
            'feedback':pr.practical_feedback if pr else ''})
    completed=[r['score'] for r in rows if r['score'] is not None]
    avg=round(sum(completed)/len(completed),1) if completed else 0
    strongest=max((r for r in rows if r['score'] is not None),key=lambda r:r['score'],default=None)
    weakest=min((r for r in rows if r['score'] is not None),key=lambda r:r['score'],default=None)
    # Explainable, rule-based learning insights. These describe observed performance;
    # they are not predictive claims and never treat unverified modules as failures.
    for r in rows:
        if r['score'] is None:
            r['band']='Not yet verified'
            r['action']='Complete the module learning activities, then attempt its assessment.'
        elif r['score'] < 70:
            r['band']='Needs improvement'
            r['action']='Review the concepts, retry the MCQ and strengthen the practical submission.'
        elif r['score'] < 85:
            r['band']='Developing'
            r['action']='Consolidate the concepts with an applied exercise or mini-project.'
        else:
            r['band']='Strong'
            r['action']='Extend this skill with an advanced task and consider helping peers.'
    verified_count=len(completed)
    distribution={label:sum(1 for r in rows if r['band']==label) for label in ['Strong','Developing','Needs improvement','Not yet verified']}
    next_action=(weakest['action'] if weakest else 'Start with the first module in your selected roadmap.')
    return page(request,'path_analytics.html',u,path=enrollment.path,rows=rows,average=avg,
        completed=verified_count,total=len(rows),final=avg if rows and verified_count==len(rows) else None,
        strongest=strongest,weakest=weakest,distribution=distribution,next_action=next_action)


@app.get('/paths/module/{module_id}', response_class=HTMLResponse)
def path_module(request:Request,module_id:int,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    module=db.query(PathModule).filter_by(id=module_id, active=True).first()
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not module or not enrollment or module.path_id!=enrollment.path_id: raise HTTPException(404,'Module not found in your active path')
    if not _module_unlocked(db,enrollment,module): raise HTTPException(403,'Complete the previous skill before unlocking this one')
    progress=_module_progress(db,u.id,module.id)
    challenge=db.query(CodingChallenge).filter_by(skill_id=module.skill_id,active=True).order_by(CodingChallenge.created_at.desc()).first()
    submissions=db.query(CodeSubmission).filter_by(student_id=u.id,module_id=module.id).order_by(CodeSubmission.created_at.desc()).limit(5).all()
    attempts=db.query(ModuleMCQAttempt).filter_by(student_id=u.id,module_id=module.id).order_by(ModuleMCQAttempt.created_at.desc()).limit(10).all()
    return page(request,'path_module.html',u,module=module,progress=progress,questions=json.loads(module.mcq_bank or '[]'),challenge=challenge,submissions=submissions,attempts=attempts)

@app.post('/paths/module/{module_id}/mcq')
async def path_mcq_submit(request:Request,module_id:int,csrf:str=Form(''),db:Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='student': raise HTTPException(403,'Student access required')
    module=db.query(PathModule).filter_by(id=module_id, active=True).first(); enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not module or not enrollment or module.path_id!=enrollment.path_id or not _module_unlocked(db,enrollment,module): raise HTTPException(403,'Module is not available')
    form=await request.form(); questions=json.loads(module.mcq_bank or '[]'); score=0
    for i,q in enumerate(questions):
        submitted = form.get(f'q{i}')
        if submitted is not None:
            try:
                if int(submitted)==int(q['answer']): score+=1
            except (TypeError, ValueError):
                pass
    pct=round(score/max(1,len(questions))*100,1); progress=_module_progress(db,u.id,module.id)
    db.add(ModuleMCQAttempt(student_id=u.id,module_id=module.id,score=score,total=len(questions),percentage=pct,passed=pct>=70))
    progress.mcq_best=max(progress.mcq_best or 0,pct); progress.mcq_passed=progress.mcq_passed or pct>=70; progress.updated_at=utcnow()
    # If faculty approved the practical first, passing the MCQ completes the gate now.
    if progress.mcq_passed and progress.practical_status == 'Passed' and (progress.practical_score or 0) >= 70:
        progress.completed = True
        progress.verified_score = round(((progress.mcq_best or 0) + (progress.practical_score or 0)) / 2, 2)
        exists = db.query(Evidence).filter_by(student_id=u.id, skill_id=module.skill_id, source='Career Path Skill Assessment').first()
        if not exists:
            db.add(Evidence(student_id=u.id, skill_id=module.skill_id, source='Career Path Skill Assessment', score=progress.verified_score, max_score=100, details=f'Completed {module.skill.name}: MCQ and faculty-approved practical.', verified=True, assessor_id=progress.practical_reviewer_id))
    db.commit()
    return page(request,'path_mcq_result.html',u,module=module,score=score,total=len(questions),pct=pct,passed=pct>=70,already_passed=progress.mcq_passed)

@app.post('/paths/module/{module_id}/practical')
def submit_path_practical(request:Request,module_id:int,source_code:str=Form(...),csrf:str=Form(''),db:Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='student': raise HTTPException(403,'Student access required')
    module=db.query(PathModule).filter_by(id=module_id, active=True).first(); enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not module or not enrollment or module.path_id!=enrollment.path_id or not _module_unlocked(db,enrollment,module): raise HTTPException(403,'Module is not available')
    if len(source_code.strip())<10 or len(source_code)>20000: raise HTTPException(400,'Submit a practical solution between 10 and 20,000 characters')
    progress=_module_progress(db,u.id,module.id); progress.practical_submission=source_code; progress.practical_status='Submitted for faculty review'; progress.practical_feedback='Submission received. A faculty member must review and mark it as passed or request changes.'; progress.updated_at=utcnow(); db.commit()
    return RedirectResponse(f'/paths/module/{module_id}',302)

@app.post('/paths/module/{module_id}/code-submit')
def submit_module_code(request: Request, module_id: int, source_code: str=Form(...), language:str=Form('python'), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request, csrf)
    u=current_user(request,db)
    if not u or u.role!='student': raise HTTPException(403,'Student access required')
    module=db.query(PathModule).filter_by(id=module_id, active=True).first()
    enrollment=db.query(PathEnrollment).filter_by(student_id=u.id,active=True).first()
    if not module or not enrollment or module.path_id!=enrollment.path_id or not _module_unlocked(db,enrollment,module):
        raise HTTPException(403,'Module is not available')
    if len(source_code.strip())<10 or len(source_code)>20000: raise HTTPException(400,'Submit code between 10 and 20,000 characters')
    if language not in ('python','java','c','cpp'): raise HTTPException(400,'Unsupported programming language')
    challenge=db.query(CodingChallenge).filter_by(skill_id=module.skill_id,active=True).order_by(CodingChallenge.created_at.desc()).first()
    if not challenge:
        raise HTTPException(409,'No coding challenge is published for this competency yet. Ask faculty to publish one in Coding Lab; non-coding practicals can be submitted for faculty review.')
    submission=CodeSubmission(student_id=u.id,challenge_id=challenge.id,module_id=module.id,language=language,source_code=source_code,status='Queued for isolated evaluation',feedback='Queued for isolated Judge0 evaluation. Results will update this skill assessment after the worker processes the queue.')
    db.add(submission)
    progress=_module_progress(db,u.id,module.id)
    progress.practical_status='Coding assessment queued'
    progress.practical_submission=source_code
    progress.practical_feedback='Awaiting isolated coding evaluation.'
    progress.updated_at=utcnow()
    db.commit()
    return RedirectResponse(f'/paths/module/{module_id}',302)

@app.get('/faculty/path-reviews',response_class=HTMLResponse)
def path_reviews(request:Request,db:Session=Depends(get_db)):
    u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): return RedirectResponse('/dashboard',302)
    query=db.query(ModuleProgress).filter_by(practical_status='Submitted for faculty review').order_by(ModuleProgress.updated_at)
    if u.role == 'faculty':
        assigned_ids=[a.path_id for a in db.query(FacultyPathAssignment).filter_by(faculty_id=u.id).all()]
        query=query.join(PathModule, ModuleProgress.module_id==PathModule.id).filter(PathModule.path_id.in_(assigned_ids)) if assigned_ids else query.filter(False)
    pending=query.all()
    return page(request,'path_reviews.html',u,pending=pending)

@app.post('/faculty/path-reviews/{progress_id}')
def review_path_practical(progress_id:int,request:Request,decision:str=Form(...),feedback:str=Form(''),practical_score:float=Form(0),csrf:str=Form(''),db:Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role not in ('faculty','admin'): raise HTTPException(403,'Faculty access required')
    pr=db.query(ModuleProgress).filter_by(id=progress_id).first()
    if not pr: raise HTTPException(404,'Submission not found')
    if u.role == 'faculty' and not db.query(FacultyPathAssignment).filter_by(faculty_id=u.id, path_id=pr.module.path_id).first():
        raise HTTPException(403, 'This career path is not assigned to you.')
    if decision not in ('pass','revise'): raise HTTPException(400,'Invalid review decision')
    if not 0 <= practical_score <= 100: raise HTTPException(400,'Practical score must be between 0 and 100')
    if decision == 'pass' and practical_score < 70:
        raise HTTPException(400,'A practical score of at least 70 is required to approve this module.')
    was_completed = pr.completed
    pr.practical_status='Passed' if decision=='pass' else 'Changes requested'; pr.practical_feedback=feedback[:3000]; pr.practical_reviewer_id=u.id
    pr.practical_score=practical_score if decision=='pass' else 0
    pr.verified_score=round(((pr.mcq_best or 0)+pr.practical_score)/2,2) if decision=='pass' and pr.mcq_passed else 0
    pr.completed=bool(pr.mcq_passed and decision=='pass' and practical_score>=70); pr.updated_at=utcnow()
    if pr.completed and not was_completed:
        db.add(Evidence(student_id=pr.student_id,skill_id=pr.module.skill_id,source='Career Path Skill Assessment',score=pr.verified_score,max_score=100,details=f'Completed {pr.module.skill.name}: MCQ pass and faculty-approved practical.',verified=True,assessor_id=u.id))
    db.commit(); return RedirectResponse('/faculty/path-reviews',302)


# Administrator account provisioning: demo/local academic deployment only.
@app.get('/admin/users', response_class=HTMLResponse)
def admin_users(request: Request, db: Session = Depends(get_db)):
    u = current_user(request, db)
    if not u or u.role != 'admin':
        return RedirectResponse('/dashboard', 302)
    users = db.query(User).order_by(User.role, User.name).all()
    return page(request, 'admin_users.html', u, users=users)

@app.post('/admin/users')
def admin_create_user(request: Request,
                      username: str = Form(...), name: str = Form(...),
                      password: str = Form(...), role: str = Form(...),
                      email: str = Form(''), csrf: str = Form(''),
                      db: Session = Depends(get_db)):
    require_csrf(request, csrf)
    u = current_user(request, db)
    if not u or u.role != 'admin':
        return RedirectResponse('/dashboard', 302)
    username = username.strip().lower()
    name = name.strip()
    role = role.strip().lower()
    if not re.fullmatch(r'[a-z0-9_.-]{3,40}', username):
        raise HTTPException(400, 'Username must be 3-40 characters: letters, numbers, dot, underscore or hyphen.')
    if not name or len(name) > 120:
        raise HTTPException(400, 'Enter a valid display name.')
    if role not in ('student', 'faculty', 'admin'):
        raise HTTPException(400, 'Invalid account role.')
    if len(password) < 12 or not any(c.isupper() for c in password) or not any(c.islower() for c in password) or not any(c.isdigit() for c in password):
        raise HTTPException(400, 'Password must be at least 12 characters and include uppercase, lowercase and a number.')
    if db.query(User).filter_by(username=username).first():
        raise HTTPException(409, 'That username already exists.')
    db.add(User(username=username, name=name, password_hash=hash_password(password),
                role=role, email=email.strip()[:254]))
    db.commit()
    return RedirectResponse('/admin/users?created=1', 303)


# ---------------- Department community and private messaging ----------------
@app.get('/community', response_class=HTMLResponse)
def community(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    groups=db.query(DiscussionGroup).order_by(DiscussionGroup.name).all()
    peers=db.query(User).filter(User.id!=u.id, User.department=='Computer Engineering').order_by(User.name).all()
    recent=db.query(DirectMessage).filter((DirectMessage.sender_id==u.id)|(DirectMessage.receiver_id==u.id)).order_by(DirectMessage.created_at.desc()).limit(30).all()
    conversations={}
    for msg in recent:
        other=msg.receiver if msg.sender_id==u.id else msg.sender
        conversations.setdefault(other.id, {'user':other,'last':msg})
    memberships={m.group_id for m in db.query(GroupMembership).filter_by(user_id=u.id).all()}
    return page(request,'community.html',u,groups=groups,peers=peers,conversations=list(conversations.values()),memberships=memberships)

@app.post('/messages/send')
def send_message(request: Request, receiver_id: int=Form(...), body: str=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    receiver=db.query(User).filter_by(id=receiver_id, department='Computer Engineering').first()
    body=body.strip()
    if not receiver or receiver.id==u.id: raise HTTPException(400,'Choose another department member.')
    if not body or len(body)>4000: raise HTTPException(400,'Message must contain 1–4000 characters.')
    db.add(DirectMessage(sender_id=u.id,receiver_id=receiver.id,body=body)); db.commit()
    return RedirectResponse(f'/messages/{receiver.id}',303)

@app.get('/messages/{other_id}', response_class=HTMLResponse)
def message_thread(other_id: int, request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    other=db.query(User).filter_by(id=other_id,department='Computer Engineering').first()
    if not other: raise HTTPException(404,'Department member not found')
    messages=db.query(DirectMessage).filter(((DirectMessage.sender_id==u.id)&(DirectMessage.receiver_id==other.id))|((DirectMessage.sender_id==other.id)&(DirectMessage.receiver_id==u.id))).order_by(DirectMessage.created_at.asc()).limit(300).all()
    db.query(DirectMessage).filter_by(sender_id=other.id,receiver_id=u.id,read_at=None).update({DirectMessage.read_at:utcnow()})
    db.commit()
    return page(request,'messages.html',u,other=other,messages=messages)

@app.post('/groups/create')
def create_group(request: Request, name: str=Form(...), description: str=Form(''), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    name=name.strip()
    if len(name)<3 or len(name)>100: raise HTTPException(400,'Group name must be 3–100 characters.')
    group=DiscussionGroup(name=name,description=description.strip()[:1000],created_by=u.id); db.add(group); db.flush()
    db.add(GroupMembership(group_id=group.id,user_id=u.id)); db.commit()
    return RedirectResponse(f'/groups/{group.id}',303)

@app.post('/groups/{group_id}/join')
def join_group(group_id: int, request: Request, csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    group=db.query(DiscussionGroup).filter_by(id=group_id).first()
    if not group: raise HTTPException(404,'Group not found')
    if not db.query(GroupMembership).filter_by(group_id=group_id,user_id=u.id).first():
        db.add(GroupMembership(group_id=group_id,user_id=u.id)); db.commit()
    return RedirectResponse(f'/groups/{group_id}',303)

@app.get('/groups/{group_id}', response_class=HTMLResponse)
def view_group(group_id: int, request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    group=db.query(DiscussionGroup).filter_by(id=group_id).first()
    if not group: raise HTTPException(404,'Group not found')
    member=db.query(GroupMembership).filter_by(group_id=group_id,user_id=u.id).first()
    posts=db.query(GroupPost).filter_by(group_id=group_id).order_by(GroupPost.created_at.asc()).limit(300).all() if member else []
    members=db.query(GroupMembership).filter_by(group_id=group_id).count()
    return page(request,'group.html',u,group=group,member=bool(member),posts=posts,members_count=members)

@app.post('/groups/{group_id}/post')
def post_group_message(group_id: int, request: Request, body: str=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    if not db.query(GroupMembership).filter_by(group_id=group_id,user_id=u.id).first(): raise HTTPException(403,'Join this group before posting.')
    body=body.strip()
    if not body or len(body)>4000: raise HTTPException(400,'Post must contain 1–4000 characters.')
    db.add(GroupPost(group_id=group_id,user_id=u.id,body=body)); db.commit()
    return RedirectResponse(f'/groups/{group_id}',303)

# ---------------- Faculty-to-career-path assignment ----------------
@app.get('/admin/curriculum', response_class=HTMLResponse)
def admin_curriculum(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u or u.role!='admin': return RedirectResponse('/dashboard',302)
    paths=db.query(CareerPath).order_by(CareerPath.name).all()
    path_counts={p.id:db.query(PathModule).filter_by(path_id=p.id,active=True).count() for p in paths}
    modules_by_path={p.id:db.query(PathModule).filter_by(path_id=p.id,active=True).order_by(PathModule.sequence_no).all() for p in paths}
    return page(request,'admin_curriculum.html',u,paths=paths,path_counts=path_counts,modules_by_path=modules_by_path)

@app.post('/admin/curriculum/path')
def admin_create_path(request: Request, name: str=Form(...), description: str=Form(''), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    name=name.strip()
    if len(name)<3 or len(name)>120: raise HTTPException(400,'Path name must be 3–120 characters.')
    if db.query(CareerPath).filter_by(name=name).first(): raise HTTPException(409,'This career path already exists.')
    db.add(CareerPath(name=name,description=description.strip()[:2000],published=False)); db.commit()
    return RedirectResponse('/admin/curriculum',303)

@app.post('/admin/curriculum/module')
def admin_create_module(request: Request, path_id: int=Form(...), name: str=Form(...), objective: str=Form(...), learning_material: str=Form(''), practice: str=Form(''), practical_task: str=Form(...), mcq_bank: str=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    path=db.query(CareerPath).filter_by(id=path_id).first()
    if not path: raise HTTPException(404,'Career path not found')
    name=name.strip()
    if not name or len(name)>160: raise HTTPException(400,'Enter a valid module name.')
    existing=db.query(PathModule).filter_by(path_id=path_id, active=True).count()
    if existing>=10: raise HTTPException(409,'A career path can contain at most 10 modules in this initial design.')
    try:
        bank=json.loads(mcq_bank)
        if not isinstance(bank,list) or len(bank)<5: raise ValueError()
        for q in bank:
            if not isinstance(q,dict) or not q.get('question') or not isinstance(q.get('options'),list) or len(q['options'])<2 or not isinstance(q.get('answer'),int) or q['answer']<0 or q['answer']>=len(q['options']): raise ValueError()
    except Exception:
        raise HTTPException(400,'MCQ bank must be valid JSON with at least five questions, options and valid answer indexes.')
    skill=db.query(Skill).filter_by(name=name).first()
    if not skill:
        skill=Skill(name=name,category=path.name,description=objective); db.add(skill); db.flush()
    db.add(PathModule(path_id=path_id,skill_id=skill.id,sequence_no=existing+1,objective=objective[:3000],learning_material=learning_material[:3000],practice=practice[:3000],practical_task=practical_task[:3000],mcq_bank=json.dumps(bank)))
    if existing + 1 >= 8:
        path.published = True
    db.commit()
    return RedirectResponse('/admin/curriculum',303)

@app.post('/admin/curriculum/module/{module_id}/update')
def admin_update_module(module_id: int, request: Request, objective: str=Form(...), learning_material: str=Form(''), practice: str=Form(''), practical_task: str=Form(...), mcq_bank: str=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    module=db.query(PathModule).filter_by(id=module_id,active=True).first()
    if not module: raise HTTPException(404,'Active module not found')
    try:
        bank=json.loads(mcq_bank)
        if not isinstance(bank,list) or len(bank)<5: raise ValueError()
        for q in bank:
            if not isinstance(q,dict) or not q.get('question') or not isinstance(q.get('options'),list) or len(q['options'])<2 or not isinstance(q.get('answer'),int) or q['answer']<0 or q['answer']>=len(q['options']): raise ValueError()
    except Exception:
        raise HTTPException(400,'MCQ bank must be valid JSON with at least five questions and valid answer indexes.')
    module.objective=objective[:3000]; module.learning_material=learning_material[:3000]; module.practice=practice[:3000]; module.practical_task=practical_task[:3000]; module.mcq_bank=json.dumps(bank)
    db.commit()
    return RedirectResponse('/admin/curriculum',303)

@app.post('/admin/curriculum/module/{module_id}/archive')
def admin_archive_module(module_id: int, request: Request, csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    module=db.query(PathModule).filter_by(id=module_id,active=True).first()
    if not module: raise HTTPException(404,'Active module not found')
    active_count=db.query(PathModule).filter_by(path_id=module.path_id,active=True).count()
    if active_count<=8: raise HTTPException(409,'A career path must retain at least eight active modules.')
    if db.query(ModuleProgress).filter_by(module_id=module_id).first():
        raise HTTPException(409,'This module has student assessment history and cannot be archived. Preserve its academic record.')
    module.active=False; db.commit()
    return RedirectResponse('/admin/curriculum',303)

@app.get('/admin/path-assignments', response_class=HTMLResponse)
def admin_path_assignments(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u or u.role!='admin': return RedirectResponse('/dashboard',302)
    faculty=db.query(User).filter_by(role='faculty').order_by(User.name).all()
    paths=db.query(CareerPath).order_by(CareerPath.name).all()
    assignments=db.query(FacultyPathAssignment).all()
    return page(request,'path_assignments.html',u,faculty=faculty,paths=paths,assignments=assignments)

@app.post('/admin/path-assignments')
def assign_faculty_path(request: Request, faculty_id: int=Form(...), path_id: int=Form(...), csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    faculty=db.query(User).filter_by(id=faculty_id,role='faculty').first()
    path=db.query(CareerPath).filter_by(id=path_id).first()
    if not faculty or not path: raise HTTPException(400,'Select a valid faculty member and career path.')
    if not db.query(FacultyPathAssignment).filter_by(faculty_id=faculty_id,path_id=path_id).first():
        db.add(FacultyPathAssignment(faculty_id=faculty_id,path_id=path_id)); db.commit()
    return RedirectResponse('/admin/path-assignments',303)

@app.post('/admin/path-assignments/{assignment_id}/remove')
def remove_faculty_path_assignment(assignment_id: int, request: Request, csrf: str=Form(''), db: Session=Depends(get_db)):
    require_csrf(request,csrf); u=current_user(request,db)
    if not u or u.role!='admin': raise HTTPException(403,'Administrator access required')
    item=db.query(FacultyPathAssignment).filter_by(id=assignment_id).first()
    if item: db.delete(item); db.commit()
    return RedirectResponse('/admin/path-assignments',303)

@app.get('/leaderboard', response_class=HTMLResponse)
def leaderboard(request: Request, db: Session=Depends(get_db)):
    u=current_user(request,db)
    if not u: return RedirectResponse('/login',302)
    paths=db.query(CareerPath).filter_by(published=True).order_by(CareerPath.name).all()
    tables=[]
    for path in paths:
        modules=db.query(PathModule).filter_by(path_id=path.id,active=True).all()
        if not modules: continue
        entries=[]
        enrollments=db.query(PathEnrollment).filter_by(path_id=path.id,active=True).all()
        for en in enrollments:
            prs=db.query(ModuleProgress).filter(ModuleProgress.student_id==en.student_id,ModuleProgress.module_id.in_([m.id for m in modules]),ModuleProgress.completed==True).all()
            if len(prs)==len(modules):
                score=round(sum(x.verified_score or 0 for x in prs)/len(modules),2)
                entries.append({'name':en.student.name,'score':score,'student_id':en.student_id})
        entries.sort(key=lambda x:x['score'],reverse=True)
        tables.append({'path':path,'entries':entries})
    return page(request,'leaderboard.html',u,tables=tables)
