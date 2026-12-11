# Implementation status — 8 December 2026

## Release identity
Computer Engineering Department edition of the Student Skills Development and Analytics Platform. This build starts from the 8 December path-selection hotfix and retains the correction to the `/paths/current` dictionary access that previously caused HTTP 500 after selecting a path.

## Implemented in this release
- 32 initial career paths, each reconciled to 10 active modules on startup. Historical modules outside the selected 10 are archived (`active = false`) rather than hard-deleted; their assessment history remains in the database.
- Each active module contains objectives, resource pointers, guided practice, a practical task, and a five-question topic-family starter MCQ bank.
- Students can maintain one active path; switching paths deactivates the prior enrolment without deleting progress.
- MCQ attempts are persisted. A 70% best-score threshold is used.
- Practical submissions are reviewed by faculty assigned to the relevant career path. A passing practical requires at least 70/100.
- The next module unlocks only after MCQ pass, practical pass, and faculty approval.
- Module verified score is the equal-weight average of best MCQ percentage and faculty-approved practical percentage.
- Provisional path average is calculated over completed modules; final path readiness is shown only after all active modules are completed and verified.
- Path-specific leaderboards rank only students who have completed all active modules; leaderboard entries link to private messaging.
- Department directory, private messages, discussion groups, group posts, and peer-help Q&A.
- Admin can provision accounts, create career paths, add/edit/archive modules, manage MCQ banks, and assign faculty to career paths. New paths remain unpublished until at least eight modules have been configured.
- Faculty review queues are restricted to assigned paths (admin retains global access); unassigned faculty review attempts are rejected.
- Coding submissions are queued to an isolated Docker worker. Successful automated evaluation moves the practical to faculty review; code success alone cannot complete a module.
- Corrected path-selection route and database migration for the `active` module flag.

## Verification performed in this environment
- Upgrade migration was tested from the earlier 8 December database schema: 32 paths were retained and reconciled to ten active modules each; archived modules were not hard-deleted.
- `python -m compileall -q .`: passed.
- `python -m pytest -q`: **27 passed**.
- `python tests/smoke_test.py`: `SMOKE_TESTS_PASSED`.
- The test suite includes a mocked judge evaluator to verify queue processing and faculty-gated completion. It does not execute Docker.

## Not verified / remaining limitations
- Docker-based student-code execution was not run in this environment. Configure and validate it on a dedicated judge host.
- MCQ banks are topic-family starter banks, not psychometrically validated question instruments. Some modules in less-mapped domains use a structured fallback bank. Faculty must review all questions and answer keys.
- Learning resource pointers and practical tasks are starter curriculum content. They require subject-expert review and local syllabus mapping.
- No real student cohort experiment, employability prediction validation, inter-rater reliability study, or learning-gain study has been performed.
- Readiness is a transparent descriptive arithmetic index, not a predictive model.
- No independent security audit, institutional privacy review, production deployment, backup/restore drill, or accessibility audit has been completed.
- Messaging is a basic department-only prototype; it does not yet include attachments, message moderation, reporting/blocking, email notifications, or real-time WebSockets.
- No complete institutional SSO, password reset, or account lifecycle workflow.

## Safe description
Describe this as a functional academic prototype with tested core workflows. Do not claim production certification, PhD-level research validation, secure proctoring, or measured educational effectiveness.


## Student journey and dashboard update — 10 December 2026
- Removed the generic entry assessment from the student dashboard and navigation.
- Student `/assessment` GET now redirects to career-path selection or the active path; generic student assessment submission is rejected.
- Student dashboard presents direct path selection when no path is active, and active-path progress/continue actions after selection.
- Added `/paths/analytics` with path-only module scores, verified average, completion, strongest/weakest verified modules and status table. Pending/unverified modules are excluded from the average.
- Updated regression tests for the no-entry-assessment flow and path analytics.


## Learning analytics enhancement — 10 December 2026 (updated)
- Path analytics now classifies each module using transparent descriptive bands: Strong (85–100), Developing (70–84.9), Needs improvement (<70), and Not yet verified.
- Each module receives an explicit next-step recommendation based on its verified score/status.
- Dashboard displays the distribution across these bands, strongest and lowest verified module, and a recommended next action.
- The equal-weight verified-module average remains unchanged; incomplete and unverified modules are excluded.
- These are explainable descriptive rules, not a validated predictive or causal learning model.
