from competency_engine import EvidencePoint, estimate_competency, development_priority

def test_no_evidence_returns_prior_and_zero_confidence():
    result = estimate_competency([])
    assert result['estimate'] == 50.0
    assert result['confidence'] == 0.0

def test_evidence_moves_estimate_toward_observed_score():
    result = estimate_competency([EvidencePoint(80,100,'Faculty assessment')])
    assert 50 < result['estimate'] < 80
    assert 0 < result['confidence'] < 1

def test_invalid_evidence_is_ignored():
    result = estimate_competency([EvidencePoint(120,100,'Faculty assessment')])
    assert result['evidence_count'] == 0

def test_priority_is_bounded_and_explained():
    estimate = estimate_competency([EvidencePoint(30,100,'Faculty assessment')])
    result = development_priority(estimate)
    assert 0 <= result['priority'] <= 100
    assert result['gap'] > 0
    assert result['reason']
