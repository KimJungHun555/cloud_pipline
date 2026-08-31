import os
os.environ["JWT_SECRET"] = "test-only-secret-with-at-least-32-characters"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["APP_ENV"] = "test"
os.environ["COOKIE_SECURE"] = "false"
os.environ["ALLOWED_ORIGINS"] = "http://localhost:5173"
os.environ["OPENAI_API_KEY"] = ""

import pytest
import fakeredis
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database.postgres import Base, get_db
from app.auth import get_redis


@pytest.fixture
def system():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    redis = fakeredis.FakeRedis(decode_responses=True)
    def db():
        with Session(engine, expire_on_commit=False) as session:
            yield session
    app.dependency_overrides[get_db] = db
    app.dependency_overrides[get_redis] = lambda: redis
    with TestClient(app) as client:
        yield client, engine, redis
    app.dependency_overrides.clear()
    redis.close()
    engine.dispose()
