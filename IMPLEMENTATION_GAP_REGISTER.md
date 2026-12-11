# Current implementation gap register — 8 December 2026

This document supersedes earlier gap notes. It distinguishes implemented, tested, and environment-dependent functionality.

| Requirement | Current status | Boundary |
|---|---|---|
| One active student-selected career path | Implemented and tested | Switching preserves previous enrolment/progress |
| 32 initial career paths | Implemented | Not every possible CS specialization |
| 8–10 modules per path | Implemented; 10 active modules per initial path | Historical excess modules are archived, not deleted |
| Module objectives/resources/practice | Implemented as starter content | Subject experts must curate and map to department syllabus |
| Module MCQ assessments | Implemented; five-question topic-family banks | Banks are starter items, not psychometrically validated; some questions are reused across related modules |
| MCQ attempt history and best score | Implemented and tested | No item-response calibration or adaptive testing |
| Practical submission and faculty score | Implemented and tested | Faculty rubric content must be authored and standardized |
| Coding challenge queue | Implemented | Faculty must publish a challenge for a module/competency |
| Isolated Docker judge | Worker source implemented | Docker was not run in this environment; validate on dedicated host before claiming operational execution |
| Faculty verification required after coding pass | Implemented and tested with mocked evaluator | The judge test validates workflow transitions, not Docker sandbox security |
| Faculty-to-path assignment | Implemented and tested | Demo faculty is pre-assigned to initial paths for local walkthrough |
| Sequential module unlocking | Implemented and tested | Requires MCQ >=70, practical >=70 and faculty approval |
| Module and path readiness | Implemented and tested | Transparent equal-weight descriptive average, not a validated employability prediction |
| Path-specific completed-student leaderboard | Implemented | Only fully verified paths are ranked |
| Department private messages | Implemented | No attachments, blocking/reporting, moderation, email alerts or WebSockets |
| Group discussions | Implemented | Basic membership and posts; no advanced moderation |
| Peer Q&A | Implemented | Basic help requests/replies |
| Admin curriculum management | Implemented for create/edit/archive | New paths remain hidden until at least eight modules are configured |
| Production security and privacy | Not complete | No independent audit, SSO, password reset, institutional privacy review or production deployment validation |
| Empirical educational evaluation | Not conducted | No real student cohort, learning-gain or predictive-validity results |
| PhD-level research novelty | Not established | Requires a novel research contribution and empirical validation beyond the application implementation |

## Verified checks
- Python compilation passed.
- 27 automated tests passed on a clean database.
- Route smoke test passed.
- Upgrade migration from the earlier 8 December database schema retained all 32 paths and reconciled each to ten active modules.

See `TEST_RESULTS_2026-12-08.md` and `RESEARCH_DESIGN_AND_VALIDATION.md`.


## Student journey correction — 10 December 2026
- Generic entry assessment removed from student journey; student assessment is module-specific after the student selects and studies a path module.
- Student dashboard and navigation now foreground path selection, roadmap continuation and path analytics.
- Path analytics page reports verified module-level outcomes and excludes incomplete/unverified modules from its average.
- This UX correction does not change the research validation gaps listed above.


## Learning analytics enhancement — 10 December 2026
- Implemented transparent score-band categorization and module-level next-step guidance on the path analytics page.
- The feature is rule-based and explainable. It is not evidence of PhD-level novelty, predictive validity, or improved learning outcomes. Those require a defined research question, validated instruments, real participant data, comparison baselines, and appropriate statistical analysis.
