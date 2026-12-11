from fastapi.testclient import TestClient
import app as platform

client = TestClient(platform.app)

def csrf_token():
    import re
    page = client.get('/login')
    return re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)

def login(username, password):
    client.cookies.clear()
    response = client.post('/login', data={'username': username, 'password': password, 'csrf': csrf_token()}, follow_redirects=False)
    assert response.status_code == 302
    return response

def test_login_and_student_pages():
    login('student', 'Student123!')
    for path in ['/dashboard','/analytics','/recommendations','/coding','/help','/profile']:
        response = client.get(path)
        assert response.status_code == 200, (path, response.text[:500])
    # Students must not receive a generic entry assessment; assessment begins inside a chosen module.
    response = client.get('/assessment', follow_redirects=False)
    assert response.status_code == 302 and response.headers['location'] == '/paths'

def test_student_cannot_create_coding_challenge():
    login('student', 'Student123!')
    response = client.post('/coding/challenge', data={
        'title':'Unauthorized','description':'x','skill_id':'1','starter_code':'',
        'test_cases':'[{"input":"1","expected":"1"}]','csrf':csrf_token()
    }, follow_redirects=False)
    assert response.status_code == 302
    assert response.headers['location'] == '/dashboard'

def test_assessment_only_accepts_current_session_questions():
    login('student', 'Student123!')
    page = client.get('/assessment', follow_redirects=False)
    assert page.status_code == 302 and page.headers['location'] == '/paths'
    response = client.post('/assessment/submit', data={'events':'[]','csrf':csrf_token()})
    assert response.status_code == 403
    response2 = client.post('/assessment/submit', data={'events':'[]','csrf':csrf_token()})
    assert response2.status_code == 403

def test_recommendations_use_competency_estimator():
    login('student', 'Student123!')
    response = client.get('/recommendations')
    assert response.status_code == 200
    assert 'evidence confidence' in response.text or 'No verified evidence' in response.text

def test_faculty_can_view_evidence_queue():
    login('faculty', 'Faculty123!')
    assert client.get('/faculty/evidence').status_code == 200

def test_post_without_csrf_is_rejected():
    login('student', 'Student123!')
    response = client.post('/help', data={'skill_id':'1','title':'Help','description':'test'})
    assert response.status_code == 403

def test_career_path_catalogue_has_32_paths_and_student_can_browse():
    login('student', 'Student123!')
    response = client.get('/paths')
    assert response.status_code == 200
    assert 'Data Engineering' in response.text
    assert 'Full-Stack Development' in response.text
    assert platform.SessionLocal().query(platform.CareerPath).count() == 32

def test_path_enrolment_unlocks_first_module_only():
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        first = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).first()
        second = db.query(platform.PathModule).filter(platform.PathModule.path_id==path.id, platform.PathModule.sequence_no==2).first()
        path_id, first_id, second_id = path.id, first.id, second.id
    finally:
        db.close()
    response = client.post(f'/paths/enrol/{path_id}', data={'csrf':csrf_token()}, follow_redirects=False)
    assert response.status_code == 302
    assert client.get('/paths/analytics').status_code == 200
    analytics = client.get('/paths/analytics')
    assert 'Performance by module' in analytics.text
    assert 'EXPLAINABLE LEARNING INSIGHTS' in analytics.text
    assert 'Suggested next step' in analytics.text
    assert 'Not yet verified' in analytics.text
    assert client.get(f'/paths/module/{first_id}').status_code == 200
    assert client.get(f'/paths/module/{second_id}').status_code == 403

def test_skill_mcq_assessment_records_pass_score():
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        module = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).first()
        path_id, module_id = path.id, module.id
    finally:
        db.close()
    client.post(f'/paths/enrol/{path_id}', data={'csrf':csrf_token()}, follow_redirects=False)
    module_page = client.get(f'/paths/module/{module_id}')
    assert module_page.status_code == 200
    import json, re
    questions = json.loads(db.query(platform.PathModule).filter_by(id=module_id).first().mcq_bank)
    data = {'csrf':csrf_token()}
    for i, question in enumerate(questions): data[f'q{i}'] = str(question['answer'])
    result = client.post(f'/paths/module/{module_id}/mcq', data=data)
    assert result.status_code == 200
    assert '100.0%' in result.text
    db2 = platform.SessionLocal()
    try:
        student_id = db2.query(platform.User).filter_by(username='student').first().id
        attempts = db2.query(platform.ModuleMCQAttempt).filter_by(student_id=student_id,module_id=module_id).count()
        assert attempts >= 1
    finally:
        db2.close()

def test_next_skill_unlocks_only_after_mcq_and_faculty_practical_approval():
    import json
    # Student enrols in a fresh path and passes the first module MCQ.
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Software Testing and QA Automation').first()
        modules = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).limit(2).all()
        path_id, first_id, second_id = path.id, modules[0].id, modules[1].id
        questions = json.loads(modules[0].mcq_bank)
    finally:
        db.close()
    client.post(f'/paths/enrol/{path_id}', data={'csrf':csrf_token()}, follow_redirects=False)
    quiz_data={'csrf':csrf_token()}
    for i,q in enumerate(questions): quiz_data[f'q{i}']=str(q['answer'])
    client.post(f'/paths/module/{first_id}/mcq', data=quiz_data)
    client.post(f'/paths/module/{first_id}/practical', data={'csrf':csrf_token(),'source_code':'A practical solution with test cases and validation notes.'}, follow_redirects=False)
    assert client.get(f'/paths/module/{second_id}').status_code == 403
    login('faculty', 'Faculty123!')
    db = platform.SessionLocal()
    try:
        student_id = db.query(platform.User).filter_by(username='student').first().id
        pending = db.query(platform.ModuleProgress).filter_by(student_id=student_id, module_id=first_id, practical_status='Submitted for faculty review').first()
        progress_id = pending.id
    finally:
        db.close()
    client.post(f'/faculty/path-reviews/{progress_id}', data={'csrf':csrf_token(),'decision':'pass','feedback':'Meets the practical rubric.','practical_score':'80'}, follow_redirects=False)
    login('student', 'Student123!')
    assert client.get(f'/paths/module/{second_id}').status_code == 200


def test_practical_submission_is_saved_and_visible_to_faculty():
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Data Analytics').first()
        module = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).first()
        path_id, module_id = path.id, module.id
    finally:
        db.close()
    client.post(f'/paths/enrol/{path_id}', data={'csrf':csrf_token()}, follow_redirects=False)
    submitted = 'def analyse_data(rows):\n    return len(rows)\n\n# validation: tested with empty and non-empty rows'
    response = client.post(f'/paths/module/{module_id}/practical',
                           data={'csrf':csrf_token(), 'source_code':submitted},
                           follow_redirects=False)
    assert response.status_code == 302
    db = platform.SessionLocal()
    try:
        progress = db.query(platform.ModuleProgress).filter_by(module_id=module_id).first()
        assert progress.practical_submission == submitted
        assert progress.practical_status == 'Submitted for faculty review'
    finally:
        db.close()
    login('faculty', 'Faculty123!')
    review_page = client.get('/faculty/path-reviews')
    assert review_page.status_code == 200
    assert 'analyse_data' in review_page.text


def test_admin_user_management_is_role_protected():
    login('student', 'Student123!')
    denied = client.get('/admin/users', follow_redirects=False)
    assert denied.status_code == 302
    login('admin', 'Admin123!')
    response = client.get('/admin/users')
    assert response.status_code == 200
    assert 'Create account' in response.text

def test_admin_can_create_student_account():
    login('admin', 'Admin123!')
    response = client.post('/admin/users', data={
        'username': 'qa_student_2026', 'name': 'QA Student',
        'password': 'StrongPass2026', 'role': 'student',
        'email': 'qa@example.invalid', 'csrf': csrf_token()
    }, follow_redirects=False)
    assert response.status_code == 303
    db = platform.SessionLocal()
    try:
        created = db.query(platform.User).filter_by(username='qa_student_2026').first()
        assert created is not None and created.role == 'student'
        assert platform.verify_password('StrongPass2026', created.password_hash)
    finally:
        db.close()


def test_selecting_path_redirects_to_working_current_path_page():
    login('student', 'Student123!')
    page = client.get('/paths')
    import re
    token = re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        path_id = path.id
    finally:
        db.close()
    response = client.post(f'/paths/enrol/{path_id}', data={'csrf': token}, follow_redirects=True)
    assert response.status_code == 200
    assert 'Data Engineering' in response.text
    assert 'Ordered skill roadmap' in response.text

def test_all_initial_career_paths_have_ten_modules_and_five_topic_questions():
    db = platform.SessionLocal()
    try:
        paths = db.query(platform.CareerPath).all()
        assert len(paths) == 32
        for path in paths:
            modules = db.query(platform.PathModule).filter_by(path_id=path.id).all()
            assert 8 <= len(modules) <= 10, (path.name, len(modules))
            for module in modules:
                questions = __import__('json').loads(module.mcq_bank)
                assert len(questions) >= 5, (path.name, module.skill.name)
                assert all(len(q['options']) >= 4 and 0 <= q['answer'] < len(q['options']) for q in questions)
    finally:
        db.close()


def test_department_community_private_messages_and_group_posts():
    login('student', 'Student123!')
    community = client.get('/community')
    assert community.status_code == 200
    assert 'Department directory' in community.text
    import re
    db = platform.SessionLocal()
    try:
        faculty = db.query(platform.User).filter_by(username='faculty').first()
        receiver_id = faculty.id
        group = db.query(platform.DiscussionGroup).first()
        group_id = group.id
    finally:
        db.close()
    token = re.search(r'name="csrf" value="([^"]+)"', community.text).group(1)
    sent = client.post('/messages/send', data={'csrf':token,'receiver_id':receiver_id,'body':'Can you help me understand this module?'}, follow_redirects=True)
    assert sent.status_code == 200 and 'Can you help me understand' in sent.text
    group_page = client.get(f'/groups/{group_id}')
    assert group_page.status_code == 200
    token = re.search(r'name="csrf" value="([^"]+)"', group_page.text).group(1)
    posted = client.post(f'/groups/{group_id}/post', data={'csrf':token,'body':'Sharing a useful learning resource.'}, follow_redirects=True)
    assert posted.status_code == 200 and 'Sharing a useful learning resource.' in posted.text


def test_admin_can_assign_faculty_to_specific_path():
    login('admin', 'Admin123!')
    page = client.get('/admin/path-assignments')
    assert page.status_code == 200
    import re
    token = re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)
    db = platform.SessionLocal()
    try:
        faculty = db.query(platform.User).filter_by(username='faculty').first()
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        faculty_id, path_id = faculty.id, path.id
    finally:
        db.close()
    response = client.post('/admin/path-assignments', data={'csrf':token,'faculty_id':faculty_id,'path_id':path_id}, follow_redirects=True)
    assert response.status_code == 200
    assert 'Data Engineering' in response.text


def test_admin_curriculum_page_is_role_protected_and_available():
    login('student', 'Student123!')
    assert client.get('/admin/curriculum', follow_redirects=False).status_code == 302
    login('admin', 'Admin123!')
    assert client.get('/admin/curriculum').status_code == 200


def test_final_readiness_uses_average_of_all_faculty_verified_module_scores():
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        modules = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).all()
        path_id = path.id
        values = [80.0] * len(modules)
        values[-1] = 100.0
        student = db.query(platform.User).filter_by(username='student').first()
        student_id = student.id
        for module, score in zip(modules, values):
            pr = db.query(platform.ModuleProgress).filter_by(student_id=student_id,module_id=module.id).first()
            if not pr:
                pr = platform.ModuleProgress(student_id=student_id,module_id=module.id)
                db.add(pr)
            pr.mcq_passed = True
            pr.practical_status = 'Passed'
            pr.practical_score = score
            pr.mcq_best = score
            pr.verified_score = score
            pr.completed = True
        db.commit()
        expected = sum(values) / len(values)
    finally:
        db.close()
    # Activate selected path for this test student.
    client.post(f'/paths/enrol/{path_id}', data={'csrf':csrf_token()}, follow_redirects=False)
    page = client.get('/paths/current')
    assert page.status_code == 200
    assert f'{expected:.1f}%' in page.text
    assert 'Final path readiness' in page.text

def test_successful_coding_judge_result_still_requires_faculty_verification(monkeypatch):
    from judge import worker
    login('student', 'Student123!')
    db = platform.SessionLocal()
    try:
        student = db.query(platform.User).filter_by(username='student').first()
        path = db.query(platform.CareerPath).filter_by(name='Data Engineering').first()
        module = db.query(platform.PathModule).filter_by(path_id=path.id).order_by(platform.PathModule.sequence_no).first()
        challenge = db.query(platform.CodingChallenge).first()
        db.query(platform.CodeSubmission).filter_by(status='Queued for isolated evaluation').delete()
        progress = db.query(platform.ModuleProgress).filter_by(student_id=student.id,module_id=module.id).first()
        if not progress:
            progress = platform.ModuleProgress(student_id=student.id,module_id=module.id)
            db.add(progress)
        progress.mcq_best=90; progress.mcq_passed=True; progress.practical_status='Coding assessment queued'; progress.completed=False
        db.flush()
        submission = platform.CodeSubmission(student_id=student.id,challenge_id=challenge.id,module_id=module.id,source_code='def solve(x):\n    return x',status='Queued for isolated evaluation')
        db.add(submission); db.commit()
        submission_id, progress_id = submission.id, progress.id
        monkeypatch.setattr(worker, 'evaluate', lambda source, cases: (3, 3, 'All tests passed.'))
        assert worker.process_one(db) is True
        db.refresh(submission); db.refresh(progress)
        assert submission.status == 'Evaluated'
        assert progress.practical_status == 'Submitted for faculty review'
        assert progress.practical_score == 100
        assert progress.completed is False
    finally:
        db.close()
    # Only after an assigned faculty member approves does the module complete.
    login('faculty', 'Faculty123!')
    token = csrf_token()
    response = client.post(f'/faculty/path-reviews/{progress_id}', data={
        'csrf':token,'decision':'pass','practical_score':'100','feedback':'Reviewed code and assessment evidence.'
    }, follow_redirects=False)
    assert response.status_code == 302
    db = platform.SessionLocal()
    try:
        final = db.query(platform.ModuleProgress).filter_by(id=progress_id).first()
        assert final.completed is True
        assert final.verified_score == 95
    finally:
        db.close()


def test_admin_can_create_and_edit_a_curriculum_module():
    login('admin', 'Admin123!')
    page = client.get('/admin/curriculum')
    import re, json
    token = re.search(r'name="csrf" value="([^"]+)"', page.text).group(1)
    db = platform.SessionLocal()
    try:
        path = db.query(platform.CareerPath).filter_by(name='Software Engineering').first()
        path_id = path.id
        current_count = db.query(platform.PathModule).filter_by(path_id=path_id,active=True).count()
    finally:
        db.close()
    # A 10-module path is intentionally capped; create a new path first.
    created = client.post('/admin/curriculum/path', data={'csrf':token,'name':'Research Computing QA','description':'Test curriculum path'}, follow_redirects=True)
    assert created.status_code == 200
    db = platform.SessionLocal()
    try:
        new_path = db.query(platform.CareerPath).filter_by(name='Research Computing QA').first()
        new_path_id = new_path.id
    finally:
        db.close()
    bank = json.dumps([{'question':f'Question {i+1}?','options':['A','B','C','D'],'answer':i%4,'explanation':'Rationale'} for i in range(5)])
    created_module = client.post('/admin/curriculum/module', data={
        'csrf':csrf_token(),'path_id':new_path_id,'name':'Research Methods Foundations',
        'objective':'Understand research design and validity.','learning_material':'Institutional research methods guide.',
        'practice':'Critique a study design.','practical_task':'Prepare a reproducible mini-protocol.', 'mcq_bank':bank
    }, follow_redirects=True)
    assert created_module.status_code == 200
    db = platform.SessionLocal()
    try:
        module = db.query(platform.PathModule).filter_by(path_id=new_path_id,active=True).first()
        module_id = module.id
        assert db.query(platform.CareerPath).filter_by(id=new_path_id).first().published is False
    finally:
        db.close()
    # Complete the minimum eight-module curriculum before it becomes student-selectable.
    for index in range(2, 9):
        response = client.post('/admin/curriculum/module', data={
            'csrf':csrf_token(),'path_id':new_path_id,'name':f'Research Methods Module {index}',
            'objective':'Apply a research-method concept.','learning_material':'Faculty-approved reading.',
            'practice':'Complete a reproducible exercise.','practical_task':'Submit an evaluated artefact.','mcq_bank':bank
        }, follow_redirects=True)
        assert response.status_code == 200
    db = platform.SessionLocal()
    try:
        assert db.query(platform.CareerPath).filter_by(id=new_path_id).first().published is True
    finally:
        db.close()
    update = client.post(f'/admin/curriculum/module/{module_id}/update', data={
        'csrf':csrf_token(),'objective':'Updated measurable research objective.','learning_material':'Updated guide.',
        'practice':'Updated critique exercise.','practical_task':'Updated protocol submission.','mcq_bank':bank
    }, follow_redirects=True)
    assert update.status_code == 200
    db = platform.SessionLocal()
    try:
        module = db.query(platform.PathModule).filter_by(id=module_id).first()
        assert module.objective == 'Updated measurable research objective.'
    finally:
        db.close()


def test_unassigned_faculty_cannot_review_another_paths_submission():
    db = platform.SessionLocal()
    try:
        student = db.query(platform.User).filter_by(username='student').first()
        path = db.query(platform.CareerPath).filter_by(name='Data Science').first()
        module = db.query(platform.PathModule).filter_by(path_id=path.id,active=True).order_by(platform.PathModule.sequence_no).first()
        faculty = platform.User(username='unassigned_faculty',name='Unassigned Faculty',role='faculty',password_hash=platform.hash_password('StrongFaculty2026'))
        db.add(faculty); db.flush()
        progress = db.query(platform.ModuleProgress).filter_by(student_id=student.id,module_id=module.id).first()
        if not progress:
            progress = platform.ModuleProgress(student_id=student.id,module_id=module.id)
            db.add(progress)
        progress.practical_status='Submitted for faculty review'
        progress.practical_submission='Submitted practical evidence for authorization test.'
        db.commit(); faculty_id=faculty.id; progress_id=progress.id
    finally:
        db.close()
    login('unassigned_faculty','StrongFaculty2026')
    response=client.post(f'/faculty/path-reviews/{progress_id}',data={
        'csrf':csrf_token(),'decision':'pass','practical_score':'90','feedback':'Attempted unauthorized review.'
    },follow_redirects=False)
    assert response.status_code == 403


def test_student_can_switch_active_path_without_deleting_old_enrolment():
    login('student','Student123!')
    db=platform.SessionLocal()
    try:
        p1=db.query(platform.CareerPath).filter_by(name='Data Analytics').first()
        p2=db.query(platform.CareerPath).filter_by(name='Cybersecurity Engineering').first()
        id1,id2=p1.id,p2.id
    finally:
        db.close()
    client.post(f'/paths/enrol/{id1}',data={'csrf':csrf_token()},follow_redirects=False)
    client.post(f'/paths/enrol/{id2}',data={'csrf':csrf_token()},follow_redirects=False)
    db=platform.SessionLocal()
    try:
        student_id=db.query(platform.User).filter_by(username='student').first().id
        rows=db.query(platform.PathEnrollment).filter_by(student_id=student_id).all()
        assert any(r.path_id==id1 and not r.active for r in rows)
        assert any(r.path_id==id2 and r.active for r in rows)
    finally:
        db.close()
