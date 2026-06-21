import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from app.main import app
from app.db import get_session


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def override():
        yield session

    app.dependency_overrides[get_session] = override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_health(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_list_application(client: TestClient):
    resp = client.post(
        "/applications",
        json={"company": "Acme", "role": "Software Intern", "status": "saved"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["company"] == "Acme"
    assert data["role"] == "Software Intern"
    assert data["id"] is not None

    resp2 = client.get("/applications")
    assert resp2.status_code == 200
    assert len(resp2.json()) == 1


def test_update_application_status(client: TestClient):
    resp = client.post(
        "/applications",
        json={"company": "BigCorp", "role": "Data Intern"},
    )
    app_id = resp.json()["id"]

    resp2 = client.patch(f"/applications/{app_id}", json={"status": "applied"})
    assert resp2.status_code == 200
    assert resp2.json()["status"] == "applied"


def test_delete_application(client: TestClient):
    resp = client.post("/applications", json={"company": "Gone", "role": "Intern"})
    app_id = resp.json()["id"]

    del_resp = client.delete(f"/applications/{app_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/applications/{app_id}")
    assert get_resp.status_code == 404


def test_filter_by_status(client: TestClient):
    client.post("/applications", json={"company": "A", "role": "Intern", "status": "saved"})
    client.post("/applications", json={"company": "B", "role": "Intern", "status": "applied"})

    resp = client.get("/applications", params={"status": "applied"})
    apps = resp.json()
    assert len(apps) == 1
    assert apps[0]["company"] == "B"


def test_profile_get_creates_default(client: TestClient):
    resp = client.get("/profile")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Ethan"


def test_profile_update(client: TestClient):
    resp = client.patch("/profile", json={"email": "ethan@example.com", "skills": "Python, C#"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "ethan@example.com"
    assert data["skills"] == "Python, C#"


def test_filter_by_term(client: TestClient):
    client.post("/applications", json={"company": "OldCo", "role": "Intern", "term": "Summer 2026"})
    client.post("/applications", json={"company": "NewCo", "role": "Intern", "term": "Summer 2027"})

    resp = client.get("/applications", params={"term": "Summer 2027"})
    apps = resp.json()
    assert len(apps) == 1
    assert apps[0]["company"] == "NewCo"
