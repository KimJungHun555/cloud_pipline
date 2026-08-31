import time
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from redis.exceptions import ConnectionError
from app.auth import COOKIE, passwords
from app.config import settings
from app.models.user import User

HEADERS = {"X-CSRF-Protection": "1", "Origin": "http://localhost:5173"}
ACCOUNT = {"email": "tester@example.com", "password": "correct-horse-battery", "name": "테스터"}


def register(client):
    response = client.post("/api/auth/register", json=ACCOUNT, headers=HEADERS)
    assert response.status_code == 201, response.text
    return response


def bearer(response):
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_registration_persists_only_password_hash(system):
    client, engine, redis = system
    response = register(client)
    with Session(engine) as db:
        user = db.scalar(select(User))
        assert user.password_hash.startswith("$argon2id$")
        assert passwords.verify(ACCOUNT['password'], user.password_hash)
    assert "password" not in response.text
    assert "httponly" in response.headers['set-cookie'].lower()
    assert "samesite=strict" in response.headers['set-cookie'].lower()
    assert response.headers['cache-control'] == 'no-store'
    keys = list(redis.scan_iter("auth:session:*"))
    assert len(keys) == 1 and redis.ttl(keys[0]) > 0
    assert client.cookies.get(COOKIE) not in redis.get(keys[0])
    assert client.get('/api/auth/me', headers=bearer(response)).json()['email'] == ACCOUNT['email']


def test_duplicate_email_case_and_invalid_password(system):
    client, _, _ = system
    register(client)
    duplicate = client.post('/api/auth/register', json={**ACCOUNT, 'email': 'TESTER@example.com'}, headers=HEADERS)
    assert duplicate.status_code == 409
    wrong = client.post('/api/auth/login', json={**ACCOUNT, 'password': 'wrong-password'}, headers=HEADERS)
    assert wrong.status_code == 401
    assert client.post('/api/auth/login', json=ACCOUNT, headers=HEADERS).status_code == 200


def test_refresh_rotation_replay_and_logout_revocation(system):
    client, _, _ = system
    original = register(client)
    old_cookie = client.cookies.get(COOKIE)
    rotated = client.post('/api/auth/refresh', headers=HEADERS)
    assert rotated.status_code == 200
    new_cookie = client.cookies.get(COOKIE)
    assert old_cookie != new_cookie
    replay = client.post('/api/auth/refresh', headers={**HEADERS, 'Cookie': f'{COOKIE}={old_cookie}'})
    assert replay.status_code == 401
    assert client.get('/api/auth/me', headers=bearer(rotated)).status_code == 200
    assert client.post('/api/auth/logout', headers=HEADERS).status_code == 204
    assert client.get('/api/auth/me', headers=bearer(original)).status_code == 401
    assert client.get('/api/auth/me', headers=bearer(rotated)).status_code == 401
    assert client.post('/api/auth/refresh', headers=HEADERS).status_code == 401
    assert client.post('/api/auth/logout', headers=HEADERS).status_code == 204


def test_csrf_and_origin(system):
    client, _, _ = system
    assert client.post('/api/auth/register', json=ACCOUNT).status_code == 403
    assert client.post('/api/auth/register', json=ACCOUNT, headers={**HEADERS, 'Origin': 'https://evil.example'}).status_code == 403
    assert client.post('/api/auth/logout').status_code == 403
    assert client.post('/api/auth/register', json=ACCOUNT, headers={**HEADERS, 'X-CSRF-Protection': '0'}).status_code == 403


def test_swagger_exposes_csrf_header_and_allows_configured_docs_origin(system, monkeypatch):
    client, _, _ = system
    monkeypatch.setattr(settings, 'ALLOWED_ORIGINS', 'http://localhost:5173,http://localhost:8000')
    schema = client.get('/openapi.json').json()
    for route in ('register', 'login', 'refresh', 'logout'):
        parameters = schema['paths'][f'/api/auth/{route}']['post']['parameters']
        assert any(p['in'] == 'header' and p['name'] == 'X-CSRF-Protection' for p in parameters)
    response = client.post('/api/auth/register', json=ACCOUNT,
                           headers={**HEADERS, 'Origin': 'http://localhost:8000'})
    assert response.status_code == 201


def test_missing_expired_tampered_wrong_type_tokens(system):
    client, _, _ = system
    response = register(client)
    token = response.json()['access_token']
    assert client.get('/api/auth/me').status_code == 401
    assert client.get('/api/auth/me', headers={'Authorization': 'Bearer garbage'}).status_code == 401
    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=['HS256'], audience=settings.JWT_AUDIENCE)
    for delta in [{'exp': int(time.time())-1}, {'type': 'refresh'}, {'aud': 'other'}, {'iss': 'other'}]:
        invalid = jwt.encode({**payload, **delta}, settings.JWT_SECRET, algorithm='HS256')
        assert client.get('/api/auth/me', headers={'Authorization': f'Bearer {invalid}'}).status_code == 401


def test_image_route_requires_login_and_keeps_local_auth_independent(system):
    client, _, _ = system
    files = {'file': ('food.png', b'picture', 'image/png')}
    assert client.post('/api/image-rag/search', files=files).status_code == 401
    token = bearer(register(client))
    assert client.post('/api/image-rag/search', files=files, headers=token).status_code == 503
    assert client.post('/api/image-rag/search', files={'file': ('a.txt', b'a', 'text/plain')}, headers=token).status_code == 400
    assert client.post('/api/image-rag/search', files={'file': ('a.png', b'x'*(10*1024*1024+1), 'image/png')}, headers=token).status_code == 413


def test_login_rate_limit(system):
    client, _, _ = system
    for _ in range(10):
        assert client.post('/api/auth/login', json=ACCOUNT, headers=HEADERS).status_code == 401
    response = client.post('/api/auth/login', json=ACCOUNT, headers=HEADERS)
    assert response.status_code == 429 and response.headers['retry-after'] == '60'


def test_redis_outage_fails_closed(system, monkeypatch):
    client, _, redis = system
    token = bearer(register(client))
    def unavailable(*args, **kwargs):
        raise ConnectionError('offline')
    monkeypatch.setattr(redis, 'get', unavailable)
    assert client.get('/api/auth/me', headers=token).status_code == 503


def test_redis_session_expiry_revokes_access(system):
    client, _, redis = system
    token = bearer(register(client))
    for key in redis.scan_iter('auth:session:*'):
        redis.delete(key)
    assert client.get('/api/auth/me', headers=token).status_code == 401


def test_concurrent_rotation_is_atomic(system):
    from concurrent.futures import ThreadPoolExecutor
    from app.auth import ROTATE_SCRIPT
    _, _, redis = system
    redis.set('auth:session:race', 'old', ex=60)
    def rotate(index):
        return redis.eval(ROTATE_SCRIPT, 1, 'auth:session:race', 'old', f'new{index}', 60)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(rotate, range(8)))
    assert sum(results) == 1
