import pytest
from fastapi.testclient import TestClient

import app.db.store as store
from main import app
from app.db.store import get_inmemory_db

# Patch the module-level variable so lifespan always takes the in-memory branch.
store.MONGODB_URI = None


@pytest.fixture
def client():
    get_inmemory_db().clear()
    with TestClient(app) as c:
        yield c
    get_inmemory_db().clear()
