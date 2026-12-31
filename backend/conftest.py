
import os
import tempfile

# Create a separate temporary database for tests
temp_db = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_db.close()

os.environ["EVA_DATABASE_URL"] = (
    "sqlite:///" + temp_db.name.replace("\\", "/")
)

# Use a test-only secret if no environment secret exists
os.environ.setdefault(
    "EVA_SECRET_KEY",
    "pytest-only-secret-key"
)

# Import the application only after setting test environment
import main

from database import Base, engine, get_db, SessionLocal

from fastapi.testclient import TestClient
import pytest


Base.metadata.create_all(bind=engine)


def override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


main.app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestClient(main.app) as test_client:
        yield test_client
