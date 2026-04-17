from __future__ import annotations

import os

# Përpara çdo importi të app.*: testet e Celery chord pa Redis lokal përdorin broker/backend në memorie.
# Në CI mund të mbivendosen me shërbim Redis të vërtetë.
if "CELERY_BROKER_URL" not in os.environ:
    os.environ["CELERY_BROKER_URL"] = "memory://"
if "CELERY_RESULT_BACKEND" not in os.environ:
    os.environ["CELERY_RESULT_BACKEND"] = "cache+memory://"

import uuid
from collections.abc import Generator
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.celery_app import celery_app
from app.db import Base, get_db
import app.models  # noqa: F401 — regjistron tabelat në Base.metadata (para importit të FastAPI `app`)
from app.main import app as fastapi_app


@pytest.fixture(scope="session", autouse=True)
def _celery_eager() -> None:
    """Ekzekuton detyrat në proces (pa worker të veçantë); e nevojshme për testet e rrjedhës chord."""
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True


@pytest.fixture(scope="session")
def database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://mini_app:mini_app@127.0.0.1:5432/mini_app",
    )


@pytest.fixture(scope="session")
def engine(database_url: str):
    eng = create_engine(database_url, pool_pre_ping=True)
    # Heq skemën e vjetër që create_all të mos e lërë kolonën INTEGER kur modeli përditësohet (p.sh. output BIGINT).
    Base.metadata.drop_all(eng)
    Base.metadata.create_all(eng)
    yield eng


@pytest.fixture
def db_session(engine) -> Generator[Session, None, None]:
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(autouse=True)
def _clean_tables(db_session: Session) -> Generator[None, None, None]:
    db_session.execute(text("TRUNCATE TABLE job_tasks CASCADE"))
    db_session.execute(text("TRUNCATE TABLE jobs CASCADE"))
    db_session.commit()
    yield


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def mock_dispatch(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    import app.tasks.dispatch as dispatch_module

    mock_delay = MagicMock()
    monkeypatch.setattr(dispatch_module.dispatch_job, "delay", mock_delay)
    return mock_delay


@pytest.fixture
def seeded_job(db_session: Session) -> uuid.UUID:
    from app.repositories.job_repository import JobRepository

    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1, 2, 3], operation="square")
    db_session.commit()
    return job.job_id
