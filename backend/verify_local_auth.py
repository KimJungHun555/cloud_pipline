"""Integration check against REAL PostgreSQL + Redis + the running API.

Creates a unique temporary user and removes only that account and its own session.
No flushdb, schema reset, or destructive table operations.
"""
from uuid import uuid4
import httpx
from sqlalchemy import delete, select
from app.config import settings
from app.database.postgres import SessionLocal
from app.models.user import User
from app.storage.redis import redis_client
from app.auth.service import COOKIE


def main():
    email = f'verify-{uuid4().hex}@example.com'
    session_key = None
    with httpx.Client(base_url='http://127.0.0.1:8000', headers={'X-CSRF-Protection': '1'}, timeout=15) as client:
        try:
            response = client.post('/api/auth/register', json={'email': email, 'password': uuid4().hex, 'name': 'Local verification'})
            assert response.status_code == 201, f'register: HTTP {response.status_code}'
            original = response.json()['access_token']
            raw = client.cookies.get(COOKIE)
            session_key = f'auth:session:{raw.split(".", 1)[0]}'
            with SessionLocal() as db:
                user = db.scalar(select(User).where(User.email == email))
                assert user and user.password_hash.startswith('$argon2id$')
                assert db.bind.dialect.name == 'postgresql'
            assert redis_client.exists(session_key)
            assert redis_client.ttl(session_key) <= settings.REFRESH_TOKEN_DAYS * 86400
            assert client.get('/api/auth/me', headers={'Authorization': f'Bearer {original}'}).status_code == 200
            assert client.post('/api/auth/refresh').status_code == 200
            assert raw != client.cookies.get(COOKIE)
            assert client.post('/api/auth/logout').status_code == 204
            assert not redis_client.exists(session_key)
            assert client.get('/api/auth/me', headers={'Authorization': f'Bearer {original}'}).status_code == 401
            print('PASS: PostgreSQL row/hash, Redis TTL, JWT, refresh rotation and logout revocation.')
        finally:
            if session_key:
                redis_client.delete(session_key)
            with SessionLocal() as db:
                db.execute(delete(User).where(User.email == email))
                db.commit()


if __name__ == '__main__':
    main()
