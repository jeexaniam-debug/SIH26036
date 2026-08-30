import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import get_password_hash, create_access_token
from app.models import User, Organization, Instrument, Application, ApplicationStatus
from tests.conftest import TestingSessionLocal

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_sm_db(db_session):
    # Create org
    org = Organization(name="Test Org")
    db_session.add(org)
    db_session.commit()
    db_session.refresh(org)
    
    # Create users
    pw_hash = get_password_hash("pass123")
    owner = User(name="Owner User", email="owner@test.com", password_hash=pw_hash, role="OWNER", organization_id=org.id)
    officer = User(name="Officer User", email="officer@test.com", password_hash=pw_hash, role="OFFICER")
    admin = User(name="Admin User", email="admin@test.com", password_hash=pw_hash, role="ADMIN")
    db_session.add_all([owner, officer, admin])
    db_session.commit()
    
    # Create instrument
    inst = Instrument(
        organization_id=org.id,
        instrument_number="TEST-SCALE-001",
        manufacturer="TestMake",
        model="TestModel",
        capacity=30.0,
        verification_scale_interval=0.01,
        accuracy_class="III"
    )
    db_session.add(inst)
    db_session.commit()

def get_tokens():
    db = TestingSessionLocal()
    owner = db.query(User).filter(User.email == "owner@test.com").first()
    officer = db.query(User).filter(User.email == "officer@test.com").first()
    admin = db.query(User).filter(User.email == "admin@test.com").first()
    inst = db.query(Instrument).filter(Instrument.instrument_number == "TEST-SCALE-001").first()
    
    tokens = {
        "owner": create_access_token(owner.id, owner.role),
        "officer": create_access_token(officer.id, officer.role),
        "admin": create_access_token(admin.id, admin.role),
        "inst_id": inst.id
    }
    db.close()
    return tokens

def test_create_application_starts_in_draft():
    ctx = get_tokens()
    response = client.post(
        "/api/v1/applications",
        json={"instrument_id": ctx["inst_id"]},
        headers={"Authorization": f"Bearer {ctx['owner']}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "DRAFT"
    assert data["assigned_officer_id"] is None

def test_owner_can_submit_draft_application():
    ctx = get_tokens()
    create_res = client.post(
        "/api/v1/applications",
        json={"instrument_id": ctx["inst_id"]},
        headers={"Authorization": f"Bearer {ctx['owner']}"}
    )
    app_id = create_res.json()["id"]

    submit_res = client.post(
        f"/api/v1/applications/{app_id}/submit",
        headers={"Authorization": f"Bearer {ctx['owner']}"}
    )
    assert submit_res.status_code == 200
    assert submit_res.json()["status"] == "SUBMITTED"

def test_cannot_submit_already_submitted_application():
    ctx = get_tokens()
    create_res = client.post(
        "/api/v1/applications",
        json={"instrument_id": ctx["inst_id"]},
        headers={"Authorization": f"Bearer {ctx['owner']}"}
    )
    app_id = create_res.json()["id"]
    client.post(f"/api/v1/applications/{app_id}/submit", headers={"Authorization": f"Bearer {ctx['owner']}"})

    res2 = client.post(f"/api/v1/applications/{app_id}/submit", headers={"Authorization": f"Bearer {ctx['owner']}"})
    assert res2.status_code == 400
    assert "Invalid status transition" in res2.json()["detail"]

def test_officer_can_accept_submitted_application():
    ctx = get_tokens()
    c = client.post("/api/v1/applications", json={"instrument_id": ctx["inst_id"]}, headers={"Authorization": f"Bearer {ctx['owner']}"})
    app_id = c.json()["id"]
    client.post(f"/api/v1/applications/{app_id}/submit", headers={"Authorization": f"Bearer {ctx['owner']}"})

    accept_res = client.post(f"/api/v1/applications/{app_id}/accept", headers={"Authorization": f"Bearer {ctx['officer']}"})
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "ASSIGNED"
    assert accept_res.json()["assigned_officer_id"] is not None

def test_unauthorized_user_cannot_accept_application():
    ctx = get_tokens()
    c = client.post("/api/v1/applications", json={"instrument_id": ctx["inst_id"]}, headers={"Authorization": f"Bearer {ctx['owner']}"})
    app_id = c.json()["id"]
    client.post(f"/api/v1/applications/{app_id}/submit", headers={"Authorization": f"Bearer {ctx['owner']}"})

    res = client.post(f"/api/v1/applications/{app_id}/accept", headers={"Authorization": f"Bearer {ctx['owner']}"})
    assert res.status_code == 403

def test_invalid_status_transitions_are_rejected():
    ctx = get_tokens()
    c = client.post("/api/v1/applications", json={"instrument_id": ctx["inst_id"]}, headers={"Authorization": f"Bearer {ctx['owner']}"})
    app_id = c.json()["id"]

    res1 = client.post(f"/api/v1/applications/{app_id}/approve", headers={"Authorization": f"Bearer {ctx['officer']}"})
    assert res1.status_code == 400
    assert "Invalid status transition" in res1.json()["detail"]

def test_validated_application_can_be_approved():
    ctx = get_tokens()
    db = TestingSessionLocal()
    app_rec = Application(instrument_id=ctx["inst_id"], applicant_id=1, application_number="APP-VAL-001", status="VALIDATED")
    db.add(app_rec)
    db.commit()
    app_id = app_rec.id
    db.close()

    res = client.post(f"/api/v1/applications/{app_id}/approve", headers={"Authorization": f"Bearer {ctx['officer']}"})
    assert res.status_code == 200
    assert res.json()["status"] == "APPROVED"

def test_non_validated_application_cannot_be_approved():
    ctx = get_tokens()
    c = client.post("/api/v1/applications", json={"instrument_id": ctx["inst_id"]}, headers={"Authorization": f"Bearer {ctx['owner']}"})
    app_id = c.json()["id"]

    res = client.post(f"/api/v1/applications/{app_id}/approve", headers={"Authorization": f"Bearer {ctx['officer']}"})
    assert res.status_code == 400

def test_application_state_persistence_in_db():
    ctx = get_tokens()
    c = client.post("/api/v1/applications", json={"instrument_id": ctx["inst_id"]}, headers={"Authorization": f"Bearer {ctx['owner']}"})
    app_id = c.json()["id"]

    client.post(f"/api/v1/applications/{app_id}/submit", headers={"Authorization": f"Bearer {ctx['owner']}"})

    db = TestingSessionLocal()
    persisted = db.query(Application).filter(Application.id == app_id).first()
    assert persisted.status == "SUBMITTED"
    db.close()
