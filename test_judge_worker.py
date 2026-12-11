import json
import pytest
from judge import worker

def test_language_ids_cover_requested_languages():
    assert worker.LANGUAGE_IDS == {'python': 71, 'java': 62, 'c': 50, 'cpp': 54}

def test_output_normalization_ignores_trailing_whitespace():
    assert worker.normalize_output('  42  \n') == worker.normalize_output('42')

def test_evaluate_rejects_empty_hidden_cases():
    with pytest.raises(worker.JudgeError):
        worker.evaluate('print(1)', [], language='python')

def test_evaluate_rejects_unsupported_language():
    with pytest.raises(worker.JudgeError):
        worker.evaluate('code', [{'input':'','expected':''}], language='ruby')

def test_evaluate_calls_judge_and_compares_each_case(monkeypatch):
    class FakeResponse:
        def raise_for_status(self): pass
        def json(self): return {'status':{'description':'Accepted'},'stdout':'6\n'}
    class FakeClient:
        def __init__(self, *a, **kw): pass
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def post(self, *a, **kw): return FakeResponse()
    monkeypatch.setattr(worker, 'BASE_URL', 'https://judge.example')
    monkeypatch.setattr(worker.httpx, 'Client', FakeClient)
    passed,total,feedback=worker.evaluate('print(6)', [{'input':'1 2 3','expected':'6'}], language='python')
    assert (passed,total)==(1,1)
    assert 'PASS' in feedback
