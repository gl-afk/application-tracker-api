import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_tracker.db"
    monkeypatch.setenv("TRACKER_DB_PATH", str(test_db))

    import main
    main.init_db()

    with TestClient(main.app) as c:
        yield c

@pytest.fixture
def company_id(client):
    company = client.post("/companies", json={"name": "test_company_1"}).json()["id"]
    return company

@pytest.fixture
def app_id(client, company_id):
    app_id = client.post("/applications", json={"company": company_id, "role": "test_role_1", "sent_in": "2026-10-10", "state": "sent"}).json()["id"]
    return app_id