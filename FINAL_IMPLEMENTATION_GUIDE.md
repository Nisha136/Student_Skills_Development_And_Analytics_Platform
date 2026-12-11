# Run and demonstrate the platform

Use `START_HERE.txt` for the fastest Windows setup. This guide gives the demonstration sequence.

## 1. Student workflow
1. Sign in with the demo student account.
2. Open Career Paths and select one path.
3. Open the first unlocked module.
4. Review its objective, learning resource, guided practice and practical task.
5. Complete the five-question MCQ assessment. A score of 70% or higher is required; attempts are stored and the best score is retained.
6. Submit the practical artefact. If a coding challenge is published, code is queued for the isolated judge; otherwise, the practical artefact is sent to faculty.
7. Wait for faculty review. A practical score of at least 70 and faculty approval are required.
8. Return to the roadmap; the next module unlocks after both assessment requirements and verification are satisfied.
9. Complete all modules to receive final path readiness and appear in the path leaderboard.

## 2. Faculty workflow
1. Sign in as faculty.
2. Open Path Practical Reviews.
3. Review submissions only for assigned career paths.
4. Inspect the student's submitted artefact and task instructions.
5. Enter a practical score (minimum 70 to pass), provide feedback, and approve or request changes.

## 3. Admin workflow
1. Sign in as admin.
2. Open Manage Users to provision accounts.
3. Open Faculty Assignments to assign faculty to career paths.
4. Open Manage Curriculum to create career paths and add/edit/archive modules and MCQ banks.
5. A new career path is visible to students only after at least eight modules have been configured.

## 4. Department communication
- Department Community: private one-to-one messages and discussion groups.
- Peer Help / Q&A: create a question and receive replies.
- Leaderboards: path-specific rankings for students who have completed all modules; use Contact topper to open a private conversation.

## 5. Coding judge
The web application does not execute student code. Configure Docker on a dedicated judge host and follow `judge/README.md`. The automated evaluator was not executed in the build environment. A successful evaluation still enters the faculty review queue.

## 6. Verify the release
Run `python -m compileall -q .`, `python -m pytest -q`, and `python tests/smoke_test.py`. The recorded results are in `TEST_RESULTS_2026-12-08.md`.

## 7. Important
Do not present demo accounts, starter assessment banks, unconfigured Docker evaluation, or functional test results as production validation or real student learning outcomes. The implementation limitations are in `IMPLEMENTATION_GAP_REGISTER.md`.
