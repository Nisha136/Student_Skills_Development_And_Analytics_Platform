# Student Skills Development and Analytics Platform

A research-oriented academic prototype for the **Computer Engineering Department**. Students directly choose one active career path without an entry assessment, follow its ordered 10-module roadmap, complete assessments after studying each module, receive faculty verification, and build path-specific learning analytics. The department community supports private messages, group discussions, and peer Q&A.

> **Research integrity note:** This is a tested academic prototype, not a production-certified or PhD-validated system. Its readiness score is an interpretable arithmetic indicator, not a validated prediction of employability or job performance. Curriculum and assessment content must be reviewed by the department before high-stakes use.

## 1. Run on Windows

1. Extract the ZIP.
2. Open the extracted `skills_platform_submission` folder in VS Code.
3. Open Terminal → New Terminal and confirm the terminal is in that folder.
4. Run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:SKILLS_SESSION_SECRET = (python -c "import secrets; print(secrets.token_urlsafe(48))")
uvicorn app:app --reload
```

5. Open `http://127.0.0.1:8000`.

If PowerShell blocks virtual-environment activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

**Keep the project working directory unchanged while the server runs.** The local SQLite database is `skills_platform.db` in the project root. Back it up before replacing or upgrading the project. Do not delete it if you want to preserve student records.

## 2. Demo accounts

| Role | Username | Password |
|---|---|---|
| Student | `student` | `Student123!` |
| Faculty | `faculty` | `Faculty123!` |
| Admin | `admin` | `Admin123!` |

These accounts are for a local demonstration only. Change or remove them before any real deployment. The default demo faculty account is assigned to the initial career paths so the sample review workflow can be demonstrated; the admin can alter assignments.

## 3. Implemented workflows

### Student
- Browse 32 initial Computer Science career paths and select one active path directly; no general assessment is used to select a path. Selecting a different path deactivates the previous enrolment while preserving its progress.
- Follow an ordered 10-module roadmap per initial path.
- Each module has learning objectives, resource pointers, guided practice, a practical task and a five-question topic-family MCQ starter bank.
- MCQ pass threshold is 70%; attempts are stored and the best score is retained.
- Submit practical artefacts for faculty review. Where a coding challenge has been published, submit code to the separate judge queue.
- View module feedback, assessment history, provisional readiness and final verified readiness. The path analytics dashboard reports module-wise scores, completion, strongest/weakest verified modules and status; incomplete/unverified modules are excluded from the average.
- Access private department messages, discussion groups, peer-help Q&A and path leaderboards.

### Faculty
- Review practical submissions for career paths assigned by the administrator.
- Record a practical score and feedback. A practical score of at least 70 is required for approval.
- A successful automated code-judge result is **not** enough to complete a module; faculty verification is still required.

### Administrator
- Provision student, faculty and admin accounts.
- Create career paths and add ordered modules with validated JSON MCQ banks.
- Assign faculty members to career paths and remove assignments.
- View path-wise leaderboard and analytics pages.

The legacy `/assessment` entry point redirects students to career-path selection or their active roadmap, and its submission endpoint rejects generic student assessments. Students are assessed only within the module they are studying.

## 4. Readiness model

For a module, the verified score is the equal-weight average of the best MCQ percentage and the faculty-approved practical percentage:

`Module verified score = (best MCQ score + approved practical score) / 2`

A module is completed only if the MCQ score is at least 70%, the practical score is at least 70%, and faculty approves the practical. The next module remains locked until the previous module is completed.

The provisional path average is calculated over completed modules only. The **final path readiness** is displayed only when every required module is completed and faculty verified:

`Final path readiness = sum of verified module scores / number of modules`

Students with incomplete paths are excluded from the completed-path leaderboard. This avoids comparing a partial average with a fully completed path score.

## 5. Coding judge setup (optional, separate service)

The web server never executes student code. Code submissions are queued. On a dedicated judge host with Docker installed and secured:

```bash
docker pull python:3.12-alpine
python judge/worker.py --once
```

Student solutions must define `solve(input_value)` and return JSON-serializable values. Challenge inputs and expected outputs are JSON. The worker uses a network-disabled, resource-limited container with a read-only root filesystem and non-root execution. A production service should use a dedicated isolated host and queue broker. Do not expose Docker daemon access to students.

**The Docker execution path has not been run in this build environment.** Queue-to-faculty-review behaviour is unit-tested with a mocked evaluator. Verify Docker execution on the intended deployment host before claiming live automatic coding evaluation.

## 6. Tests and verification

From the project root:

```powershell
python -m compileall -q .
python -m pytest -q
python tests/smoke_test.py
```

The build's recorded verification is in `TEST_RESULTS_2026-12-08.md`. An upgrade check was also performed against the earlier 8 December database schema: the migration retained the 32 paths, archived excess modules without deleting their history, and left ten active modules per path. Tests cover path selection, 32-path/10-module catalogue constraints, topic-family MCQ banks, access control, module unlocking, assessment attempt recording, faculty verification, score averaging, leaderboard data, messaging, group posts, admin assignment, and coding-judge queue/faculty-gate behaviour. Tests do not replace manual browser acceptance testing, an independent security audit, or a real student study.

## 7. Initial curriculum and assessment content limitations

The initial 32 paths are a starting Computer Science catalogue, not every possible specialization. Each initial path is constrained to 10 modules. Question banks are generated from topic-family authored items and are **starter assessment content**, not a psychometrically validated instrument. Faculty must inspect every question for accuracy, ambiguity, difficulty, curriculum alignment and answer-key correctness before use. Learning resources are pointers, not a complete course pack. Faculty should author practical rubrics and publish path/module-specific coding challenges where automatic evaluation is suitable; non-coding practicals remain faculty-evaluated.

## 8. Deployment and privacy limitations

This project is for a controlled local academic demonstration. Before using real student data, complete: database migrations, production-grade session secrets, HTTPS, account lifecycle and password reset, audit logging, database backups/restore tests, privacy notices and consent, retention policy, accessibility checks, rate limiting at the reverse proxy, dependency scanning, threat modelling, and independent penetration testing. Browser focus/clipboard event logging is advisory and bypassable; it is not secure proctoring.

## 9. IEEE paper integrity

Only report the tests and observations actually reproduced on the delivered code. Do not invent student outcomes, model accuracy, learning gains, employability prediction, or Docker execution results. The current readiness score is descriptive and deterministic; it is not a machine-learning prediction. A claim of PhD-level novelty requires a distinct research contribution, related-work positioning, validated method, appropriate comparison baselines, ethics approval where applicable, and empirical evaluation beyond software functional tests.

## Coding assessment execution (updated 11 Dec 2026)

The coding lab supports Python 3, Java, C and C++. Student submissions are queued by FastAPI and executed by the separate `judge/worker.py` process through Judge0 CE. The web application does not execute student source code. Visible sample cases can be run separately; hidden cases are used only by the grading worker and are never rendered in student pages.

Configure `SKILLS_JUDGE0_URL` and optional `SKILLS_JUDGE0_TOKEN` from `.env.example`, then start the worker with `python judge/worker.py --loop`. Full setup, resource-limit configuration, stdin/stdout contract and deployment security notes are in `judge/README.md`. A Judge0 server is an external runtime dependency and must be deployed/configured before live code execution can be verified.
