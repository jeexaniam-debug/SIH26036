import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import get_password_hash, create_access_token
from app.models import User, Organization, Instrument, Application, Certificate
from tests.conftest import TestingSessionLocal

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_rbac_db(db_session):
    # Organizations
    org_a = Organization(name="Organization A")
    org_b = Organization(name="Organization B")
    db_session.add_all([org_a, org_b])
    db_session.commit()
    db_session.refresh(org_a)
    db_session.refresh(org_b)

    # Users
    pw = get_password_hash("pass123")
    owner_a = User(name="Owner A", email="ownera@test.com", password_hash=pw, role="OWNER", organization_id=org_a.id)
    owner_b = User(name="Owner B", email="ownerb@test.com", password_hash=pw, role="OWNER", organization_id=org_b.id)
    officer = User(name="Officer", email="officer@test.com", password_hash=pw, role="OFFICER")
    admin = User(name="Admin", email="admin@test.com", password_hash=pw, role="ADMIN")
    db_session.add_all([owner_a, owner_b, officer, admin])
    db_session.commit()

    # Instruments
    inst_a = Instrument(organization_id=org_a.id, instrument_number="SCALE-A", manufacturer="MakeA", model="ModA", capacity=30.0, verification_scale_interval=0.01)
    inst_b = Instrument(organization_id=org_b.id, instrument_number="SCALE-B", manufacturer="MakeB", model="ModB", capacity=30.0, verification_scale_interval=0.01)
    db_session.add_all([inst_a, inst_b])
    db_session.commit()

    # Application for Owner A
    app_a = Application(instrument_id=inst_a.id, applicant_id=owner_a.id, application_number="APP-A-101", status="DRAFT")
    db_session.add(app_a)
    db_session.commit()

    # Certificate for Owner A
    cert_a = Certificate(application_id=app_a.id, certificate_number="CERT-A-101", expiry_date=app_a.submitted_at, status="ACTIVE", verification_token="TOKEN-A-101")
    db_session.add(cert_a)
    db_session.commit()

def get_tokens():
    db = TestingSessionLocal()
    oa = db.query(User).filter(User.email == "ownera@test.com").first()
    ob = db.query(User).filter(User.email == "ownerb@test.com").first()
    off = db.query(User).filter(User.email == "officer@test.com").first()
    adm = db.query(User).filter(User.email == "admin@test.com").first()

    inst_a = db.query(Instrument).filter(Instrument.instrument_number == "SCALE-A").first()
    inst_b = db.query(Instrument).filter(Instrument.instrument_number == "SCALE-B").first()
    app_a = db.query(Application).filter(Application.application_number == "APP-A-101").first()
    cert_a = db.query(Certificate).filter(Certificate.certificate_number == "CERT-A-101").first()

    tokens = {
        "owner_a": create_access_token(oa.id, oa.role),
        "owner_b": create_access_token(ob.id, ob.role),
        "officer": create_access_token(off.id, off.role),
        "admin": create_access_token(adm.id, adm.role),
        "inst_a_id": inst_a.id,
        "inst_b_id": inst_b.id,
        "app_a_id": app_a.id,
        "cert_a_id": cert_a.id
    }
    db.close()
    return tokens

def test_unauthenticated_requests_are_rejected():
    res1 = client.get("/api/v1/instruments")
    assert res1.status_code == 401
    res2 = client.get("/api/v1/applications")
    assert res2.status_code == 401

def test_owner_a_cannot_access_owner_b_instrument():
    ctx = get_tokens()
    res = client.get(f"/api/v1/instruments/{ctx['inst_b_id']}", headers={"Authorization": f"Bearer {ctx['owner_a']}"})
    assert res.status_code == 403
    assert "Access denied" in res.json()["detail"]

def test_owner_b_list_instruments_only_returns_own_org():
    ctx = get_tokens()
    res = client.get("/api/v1/instruments", headers={"Authorization": f"Bearer {ctx['owner_b']}"})
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 1
    assert items[0]["instrument_number"] == "SCALE-B"

def test_owner_b_cannot_access_owner_a_application():
    ctx = get_tokens()
    res = client.get(f"/api/v1/applications/{ctx['app_a_id']}", headers={"Authorization": f"Bearer {ctx['owner_b']}"})
    assert res.status_code == 403
    assert "Access denied" in res.json()["detail"]

def test_owner_b_cannot_create_application_for_owner_a_instrument():
    ctx = get_tokens()
    res = client.post("/api/v1/applications", json={"instrument_id": ctx['inst_a_id']}, headers={"Authorization": f"Bearer {ctx['owner_b']}"})
    assert res.status_code == 403
    assert "Cannot create verification application for an instrument belonging to another organization" in res.json()["detail"]

def test_owner_cannot_access_officer_only_endpoints():
    ctx = get_tokens()
    res1 = client.post(f"/api/v1/applications/{ctx['app_a_id']}/accept", headers={"Authorization": f"Bearer {ctx['owner_a']}"})
    assert res1.status_code == 403

    res2 = client.post("/api/v1/inspections", json={"application_id": ctx['app_a_id']}, headers={"Authorization": f"Bearer {ctx['owner_a']}"})
    assert res2.status_code == 403

def test_owner_cannot_access_admin_endpoints():
    ctx = get_tokens()
    res = client.post(f"/api/v1/certificates/{ctx['cert_a_id']}/revoke", headers={"Authorization": f"Bearer {ctx['owner_a']}"})
    assert res.status_code == 403

def test_officer_cannot_access_admin_endpoints():
    ctx = get_tokens()
    res = client.post(f"/api/v1/certificates/{ctx['cert_a_id']}/revoke", headers={"Authorization": f"Bearer {ctx['officer']}"})
    assert res.status_code == 403

def test_admin_can_revoke_certificate():
    ctx = get_tokens()
    res = client.post(f"/api/v1/certificates/{ctx['cert_a_id']}/revoke", headers={"Authorization": f"Bearer {ctx['admin']}"})
    assert res.status_code == 200
    assert res.json()["status"] == "REVOKED"
