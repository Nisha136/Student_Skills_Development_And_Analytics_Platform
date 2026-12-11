"""Small local smoke test. Run from project directory: python tests/smoke_test.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import app

client = TestClient(app.app)

def token():
    import re
    response = client.get('/login')
    match = re.search(r'name="csrf" value="([^"]+)"', response.text)
    assert match
    return match.group(1)

def login(username, password):
    response = client.post('/login', data={'username': username, 'password': password, 'csrf': token()}, follow_redirects=True)
    assert response.status_code == 200

assert client.get('/login').status_code == 200
login('student', 'Student123!')
for route in ['/dashboard', '/paths', '/analytics', '/recommendations', '/help', '/coding', '/profile']:
    response = client.get(route)
    assert response.status_code == 200, (route, response.status_code)
assert client.get('/assessment', follow_redirects=False).headers['location'] in ('/paths', '/paths/current')
assert client.get('/paths/analytics').status_code == 200

# Submit one coding solution; this verifies storage, not execution.
challenge = app.SessionLocal().query(app.CodingChallenge).first()
response = client.post(f'/coding/submit/{challenge.id}', data={'source_code': 'def solve(nums): return sum(nums)', 'csrf': token()}, follow_redirects=True)
assert response.status_code == 200
assert app.SessionLocal().query(app.CodeSubmission).count() >= 1

client.get('/logout')
login('faculty', 'Faculty123!')
for route in ['/faculty/evidence', '/coding', '/analytics', '/export']:
    response = client.get(route)
    assert response.status_code == 200, (route, response.status_code)
print('SMOKE_TESTS_PASSED')
