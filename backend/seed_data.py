import datetime
import uuid
import random
from app.core.database import SessionLocal, Base, engine
from app.core.security import get_password_hash
from app.models import (
    User, Organization, Instrument, Application, Inspection,
    TestResult, Certificate, ApplicationStatus, CertificateStatus, AuditEvent
)
from app.engines.oiml_r76.engine import OIMLR76Engine
from app.services.qr_service import QRService
from app.services.pdf_service import PDFService

def seed():
    print("[+] Seeding SIH26036 Legal Metrology database...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Clear existing data
    db.query(AuditEvent).delete()
    db.query(Certificate).delete()
    db.query(TestResult).delete()
    db.query(Inspection).delete()
    db.query(Application).delete()
    db.query(Instrument).delete()
    db.query(User).delete()
    db.query(Organization).delete()
    db.commit()

    # Create Organization
    org = Organization(
        name="Apex Industrial Logistics Ltd",
        address="Plot 42, Metrology Park, Phase-II, New Delhi",
        contact="+91-9876543210"
    )
    db.add(org)
    db.commit()
    db.refresh(org)

    # Create Users
    hashed_pw = get_password_hash("demo123")
    
    owner = User(
        name="Rajesh Kumar (Business Owner)",
        email="owner@demo.com",
        password_hash=hashed_pw,
        role="OWNER",
        organization_id=org.id
    )
    
    officer = User(
        name="Inspector Inspector V. Sharma",
        email="officer@demo.com",
        password_hash=hashed_pw,
        role="OFFICER",
        organization_id=None
    )
    
    admin = User(
        name="Chief Controller of Legal Metrology",
        email="admin@demo.com",
        password_hash=hashed_pw,
        role="ADMIN",
        organization_id=None
    )

    db.add_all([owner, officer, admin])
    db.commit()
    db.refresh(owner)
    db.refresh(officer)
    db.refresh(admin)

    # Create Demo Weighing Instrument (Class III Scale)
    inst = Instrument(
        organization_id=org.id,
        instrument_number="WB-2026-001",
        manufacturer="DemoScale India Pvt Ltd",
        model="DS-30 Precision",
        instrument_type="NON_AUTOMATIC_WEIGHING",
        capacity=30.0,  # 30 kg
        verification_scale_interval=0.01,  # e = 10 g (0.01 kg)
        accuracy_class="III",
        location="Warehouse Goods Acceptance Dock 1"
    )
    db.add(inst)
    db.commit()
    db.refresh(inst)

    # Create Application
    app_record = Application(
        instrument_id=inst.id,
        applicant_id=owner.id,
        application_number="APP-2026-001",
        status=ApplicationStatus.CERTIFIED.value,
        assigned_officer_id=officer.id,
        submitted_at=datetime.datetime.utcnow() - datetime.timedelta(days=2)
    )
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    # Create Inspection
    insp = Inspection(
        application_id=app_record.id,
        officer_id=officer.id,
        inspection_date=datetime.datetime.utcnow() - datetime.timedelta(days=1),
        location="Apex Dock 1 Verification Bay",
        status="COMPLETED",
        remarks="Physical verification & seal inspection verified compliant under OIML R-76."
    )
    db.add(insp)
    db.commit()
    db.refresh(insp)

    # Create Test Observations
    # 1. Zero load test
    tr1 = TestResult(
        inspection_id=insp.id,
        test_name="Zero Load Setting",
        test_type="ZERO_SETTING",
        reference_load=0.0,
        observed_value=0.000,
        error_value=0.000,
        mpe_allowed=0.0025,
        unit="kg",
        result="PASS"
    )
    # 2. 5kg accuracy test (500e -> MPE 0.5e = 0.005kg)
    tr2 = TestResult(
        inspection_id=insp.id,
        test_name="Accuracy Load Test (5 kg)",
        test_type="ACCURACY",
        reference_load=5.0,
        observed_value=5.002,
        error_value=0.002,
        mpe_allowed=0.005,
        unit="kg",
        result="PASS"
    )
    # 3. 15kg accuracy test (1500e -> MPE 1.0e = 0.010kg)
    tr3 = TestResult(
        inspection_id=insp.id,
        test_name="Accuracy Load Test (15 kg)",
        test_type="ACCURACY",
        reference_load=15.0,
        observed_value=15.005,
        error_value=0.005,
        mpe_allowed=0.010,
        unit="kg",
        result="PASS"
    )
    # 4. 30kg max capacity test (3000e -> MPE 1.5e = 0.015kg)
    tr4 = TestResult(
        inspection_id=insp.id,
        test_name="Max Capacity Test (30 kg)",
        test_type="ACCURACY",
        reference_load=30.0,
        observed_value=30.008,
        error_value=0.008,
        mpe_allowed=0.015,
        unit="kg",
        result="PASS"
    )
    # 5. Eccentricity Corner Test (10 kg at Corner A)
    tr5 = TestResult(
        inspection_id=insp.id,
        test_name="Eccentricity Corner Test",
        test_type="ECCENTRICITY",
        reference_load=10.0,
        observed_value=10.003,
        error_value=0.003,
        mpe_allowed=0.010,
        unit="kg",
        result="PASS"
    )

    db.add_all([tr1, tr2, tr3, tr4, tr5])
    db.commit()

    # Generate Seed Certificate & QR Code
    token = "DEMO-VERIFY-2026"
    cert_num = "CERT-2026-00031"
    now = datetime.datetime.utcnow()
    expiry = now + datetime.timedelta(days=365)

    qr_path, qr_data = QRService.generate_qr_code(token)
    pdf_path = PDFService.generate_certificate_pdf(
        certificate_number=cert_num,
        verification_token=token,
        instrument_number=inst.instrument_number,
        manufacturer=inst.manufacturer,
        model=inst.model,
        capacity=inst.capacity,
        verification_scale_interval=inst.verification_scale_interval,
        accuracy_class=inst.accuracy_class,
        organization_name=org.name,
        issue_date=now,
        expiry_date=expiry,
        qr_image_path=qr_path
    )

    cert = Certificate(
        application_id=app_record.id,
        certificate_number=cert_num,
        issue_date=now,
        expiry_date=expiry,
        status=CertificateStatus.ACTIVE.value,
        verification_token=token,
        pdf_path=pdf_path,
        qr_data=qr_data
    )
    db.add(cert)
    db.commit()

    print("[SUCCESS] Database successfully seeded!")
    print(f"   Owner:    owner@demo.com    (Password: demo123)")
    print(f"   Officer:  officer@demo.com  (Password: demo123)")
    print(f"   Admin:    admin@demo.com    (Password: demo123)")
    print(f"   Sample Scale: WB-2026-001 (30kg, e=10g, Class III)")
    print(f"   Sample Verification Token: {token}")

if __name__ == "__main__":
    seed()
