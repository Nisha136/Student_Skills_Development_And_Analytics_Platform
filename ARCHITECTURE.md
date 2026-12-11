# Architecture and data-flow specification

## Logical components

```mermaid
flowchart TB
    Student[Student browser] --> Web[FastAPI web application]
    Faculty[Faculty browser] --> Web
    Admin[Administrator browser] --> Web
    Web --> Auth[Session authentication and CSRF]
    Web --> Curriculum[Career paths and module catalogue]
    Web --> Assess[MCQ and practical assessment services]
    Web --> Readiness[Verified readiness and leaderboard]
    Web --> Community[Messages, groups and peer Q&A]
    Web --> DB[(SQLite demonstration database)]
    Assess --> Queue[(Coding submission queue in database)]
    Queue --> Worker[Separate judge worker]
    Worker --> Docker[Restricted Docker execution container]
    Docker --> Worker
    Worker --> DB
    Faculty --> Review[Assigned-path verification]
    Review --> DB
```

## Core entities

- `User`: department member and role (`student`, `faculty`, `admin`).
- `CareerPath`: path title, description and publication state.
- `PathModule`: ordered module, learning material, practical task, MCQ bank and active/archive state.
- `PathEnrollment`: student's active path enrolment; historical enrolments are retained.
- `ModuleProgress`: best MCQ score, MCQ pass state, practical status, faculty score, verified module score and completion state.
- `ModuleMCQAttempt`: immutable record of each module quiz attempt.
- `CodingChallenge` and `CodeSubmission`: faculty-authored challenge and queued code submission.
- `FacultyPathAssignment`: maps a faculty member to a career path.
- `DirectMessage`, `DiscussionGroup`, `GroupMembership`, `GroupPost`: department communication.
- `HelpRequest`, `HelpReply`: peer Q&A.
- `Evidence` and `AssessmentAttempt`: competency evidence and general assessment history.

## Progression state machine

```mermaid
stateDiagram-v2
    [*] --> Locked
    Locked --> Available: Previous module verified
    Available --> MCQPassed: MCQ score >= 70%
    Available --> Available: MCQ score < 70% / retake
    MCQPassed --> PracticalSubmitted: Practical artefact submitted
    PracticalSubmitted --> FacultyApproved: Faculty score >= 70 and approval
    PracticalSubmitted --> ChangesRequested: Faculty requests revision
    ChangesRequested --> PracticalSubmitted: Student resubmits
    FacultyApproved --> Completed: MCQ passed and practical approved
    Completed --> [*]
```

A coding challenge follows an additional queue/evaluation stage. A passing judge result is routed to `PracticalSubmitted`; it does not skip `FacultyApproved`.

## Readiness calculation

For module `i`, the verified module score is the arithmetic mean of the student's best MCQ percentage and the faculty-approved practical percentage. Final path readiness is the mean of all active module scores, but is published only after all active modules are complete. Provisional progress is shown separately and must not be interpreted as a final score.

## Authorization boundaries

- Students can access only their own progress and messages they participate in.
- Faculty review is limited to assigned career paths; administrators can review globally.
- Curriculum authoring and faculty assignment are administrator-only.
- Code execution is outside the web process. The worker uses a separate Docker process with no network access, constrained resources, read-only root, non-root UID and timeout.

## Operational assumptions

SQLite and a database-backed queue are acceptable for local demonstration only. A multi-user deployment should migrate to PostgreSQL, use a durable external queue, isolate the judge host, configure HTTPS and secrets, add audit logging and backups, and undergo a security/privacy review.
