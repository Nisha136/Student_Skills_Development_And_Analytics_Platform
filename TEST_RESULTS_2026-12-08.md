# Automated verification results — 8 December 2026

## Reproduced clean-extraction checks

Environment: Python 3.13 runtime in the build container; extracted release ZIP; SQLite database removed before test execution so the app initialized a fresh database.

| Check | Observed result |
|---|---:|
| Python compile (`python -m compileall -q .`) | Passed |
| Automated tests (`pytest -q`) | **27 passed, 0 failed** |
| Route smoke test (`python tests/smoke_test.py`) | `SMOKE_TESTS_PASSED` |
| Fresh-install seed before tests | 32 career paths; 320 active modules; exactly 10 active modules per path |
| ZIP extraction | Passed; tests run from extracted project folder |

Test coverage includes login and role restrictions, CSRF checks, career-path catalogue, path enrolment and switching, module access gates, MCQ scoring and history, practical submission, faculty assignment and approval, readiness arithmetic, leaderboard eligibility, messaging, groups, Q&A, admin curriculum and assignment screens, coding-judge queue transitions using a mocked evaluator, and the path-selection regression.

## Important limits

- The test suite does not establish absence of all defects.
- The Docker worker was **not executed** in this environment. Queue processing and faculty-gated completion were tested with a mocked evaluator only.
- No browser matrix, production load test, penetration test, accessibility audit, or real-user study was performed.
- No real student data or measured learning outcomes were available.
- The readiness score is a descriptive arithmetic index, not a validated employability prediction.
- The MCQ banks and practical tasks require subject-expert review before academic deployment.

Reproduce from the project root with:

```powershell
python -m compileall -q .
python -m pytest -q
python tests/smoke_test.py
```
