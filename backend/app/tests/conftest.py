import os

import pytest
from fastapi.testclient import TestClient

os.environ["TESTING"] = "true"
os.environ["JWT_SECRET"] = "test-secret-key-for-pytest-32chars-minimum"
os.environ["POSTGRES_PASSWORD"] = "test-db-password"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
