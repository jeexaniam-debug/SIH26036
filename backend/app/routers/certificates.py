import datetime
import uuid
import random
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models import Certificate, Application, ApplicationStatus, CertificateStatus, User
from app.schemas import CertificateResponse
from app.services.qr_service import QRService
from app.services.pdf_service import PDFService
from app.services.audit_service import AuditService
from app.routers.applications import validate_status_transition

router = APIRouter(prefix="/certificates", tags=["Certificates"])

@router.post("/generate", response_model=CertificateResponse)
def generate_certificate(application_id: int, current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == application_id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    if app_record.status not in [ApplicationStatus.VALIDATED.value, ApplicationStatus.APPROVED.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certificate can only be issued for VALIDATED applications"
        )

    # Check if certificate already exists
    existing = db.query(Certificate).filter(Certificate.application_id == application_id).first()
    if existing:
        return existing

    cert_num = f"CERT-2026-{random.randint(10000, 99999)}"
    token = str(uuid.uuid4()).replace("-", "")[:16].upper()
    
    now = datetime.datetime.utcnow()
    expiry = now + datetime.timedelta(days=365)  # 1 year validity

    inst = app_record.instrument
    org_name = inst.organization.name if inst.organization else "Metrology Enterprise"

    # Generate QR Code
    qr_path, qr_data = QRService.generate_qr_code(token)

    # Generate Certificate PDF
    pdf_path = PDFService.generate_certificate_pdf(
        certificate_number=cert_num,
        verification_token=token,
        instrument_number=inst.instrument_number,
        manufacturer=inst.manufacturer,
        model=inst.model,
        capacity=inst.capacity,
        verification_scale_interval=inst.verification_scale_interval,
        accuracy_class=inst.accuracy_class,
        organization_name=org_name,
        issue_date=now,
        expiry_date=expiry,
        qr_image_path=qr_path
    )

    certificate = Certificate(
        application_id=app_record.id,
        certificate_number=cert_num,
        issue_date=now,
        expiry_date=expiry,
        status=CertificateStatus.ACTIVE.value,
        verification_token=token,
        pdf_path=pdf_path,
        qr_data=qr_data
    )
    db.add(certificate)
    
    validate_status_transition(app_record.status, ApplicationStatus.CERTIFIED.value)
    app_record.status = ApplicationStatus.CERTIFIED.value
    db.commit()
    db.refresh(certificate)

    AuditService.log_event(db, current_user.id, "CERTIFICATE_GENERATED", "CERTIFICATE", certificate.id, {"cert_num": cert_num})
    return certificate

@router.get("", response_model=List[CertificateResponse])
def list_certificates(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role in ["OFFICER", "ADMIN"]:
        return db.query(Certificate).all()
    # Strict OWNER data isolation
    return db.query(Certificate).join(Application).filter(Application.applicant_id == current_user.id).all()

@router.get("/{id}", response_model=CertificateResponse)
def get_certificate(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cert = db.query(Certificate).filter(Certificate.id == id).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")

    # Strict OWNER RBAC data isolation check
    if current_user.role == "OWNER":
        if cert.application.applicant_id != current_user.id and cert.application.instrument.organization_id != current_user.organization_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to certificate belonging to another owner"
            )

    return cert

@router.post("/{id}/revoke", response_model=CertificateResponse)
def revoke_certificate(id: int, current_user: User = Depends(require_role(["ADMIN"])), db: Session = Depends(get_db)):
    cert = db.query(Certificate).filter(Certificate.id == id).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certificate not found")

    cert.status = CertificateStatus.REVOKED.value
    db.commit()
    db.refresh(cert)

    AuditService.log_event(db, current_user.id, "CERTIFICATE_REVOKED", "CERTIFICATE", cert.id)
    return cert
