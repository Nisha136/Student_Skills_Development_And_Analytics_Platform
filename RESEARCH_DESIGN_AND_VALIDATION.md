# Research design and validation plan

## 1. Current implemented construct

The system records module-level evidence for a student-selected career path. A module is complete only after (i) the MCQ best score reaches 70%, (ii) a practical assessment receives at least 70/100, and (iii) an assigned faculty member approves the practical. The module score is the equal-weight mean of MCQ and practical percentages. Final path readiness is the arithmetic mean of all active module scores and is reported only after every active module is completed.

This is a transparent, rule-based readiness index. It is not a prediction of placement, employability, or future job performance.

## 2. Research questions suitable for a subsequent empirical study

- RQ1: To what extent do the module assessments provide reliable evidence of the competencies defined for each career path?
- RQ2: Does a structured path roadmap with feedback and faculty verification improve students' demonstrated competency compared with the department's existing learning support process?
- RQ3: How do peer-help interactions relate to persistence, module completion and verified readiness, after controlling for prior achievement and exposure?

## 3. Measurement and validation required

### Assessment quality
- Map each item to a stated learning outcome and Bloom level.
- Conduct subject-expert review for content validity and answer-key correctness.
- Pilot items; report difficulty index, point-biserial discrimination and distractor performance.
- Estimate internal consistency only where its assumptions are appropriate; report KR-20 or omega with confidence intervals and avoid treating alpha as proof of validity.
- Train faculty with a common practical rubric. Use double-scoring on a sample and report an appropriate inter-rater statistic (e.g. weighted kappa or ICC, selected for the score scale and design).

### Readiness validity
- Define an external criterion independently of the platform (e.g. blinded capstone rubric or standardized practical challenge).
- Test convergent and predictive validity on a held-out cohort; report uncertainty intervals and subgroup performance.
- Compare the equal-weight mean against alternatives such as MCQ-only, practical-only and rubric-weighted scores. Pre-register weights rather than tuning on the test cohort.
- Do not call the index an employability predictor without longitudinal outcome data and appropriate consent.

### Learning impact
- Use a prospective controlled or carefully justified quasi-experimental design.
- Define inclusion criteria, sample-size/power analysis, intervention duration, primary outcome and analysis plan before data collection.
- Report baseline equivalence, missingness, attrition, effect sizes and confidence intervals, not only p-values.
- Obtain institutional ethics approval and informed consent where required. Minimize personal data and publish only aggregate/anonymized results.

### Peer-learning analysis
- Treat messages and group participation as sensitive educational interaction data.
- Obtain explicit notice/consent and define retention, access and moderation rules.
- Avoid using message content for ranking. Analyze only approved, minimized metadata if justified by the research question.
- Consider confounding: students who are already motivated may participate more and also achieve higher scores.

## 4. Reproducibility

Record the source commit/release, Python and dependency versions, database schema version, seed dataset, assessment-bank version, rubric version, judge image digest, and test commands. Preserve anonymized analysis scripts and preregistered protocols. The present build's reproducible software tests are listed in `TEST_RESULTS_2026-12-08.md`.

## 5. What would be needed for a PhD-level contribution

A PhD-level claim requires an original research question and defensible contribution beyond integrating established learning-management features. Possible directions include a validated evidence-fusion model with uncertainty calibration, a theoretically grounded adaptive learning-path algorithm, or a causal study of faculty-verified peer learning. Each requires a literature gap, formal method, comparison baselines, independent data, statistical validation, ethical oversight and peer-reviewed dissemination. The current implementation alone does not establish those contributions.
