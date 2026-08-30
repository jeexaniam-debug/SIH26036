from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Certificate, CertificateStatus
from app.schemas import PublicVerificationResponse

router = APIRouter(prefix="/public", tags=["Public Verification"])

@router.get("/verify/{token}", response_model=PublicVerificationResponse)
def verify_certificate_token(token: str, db: Session = Depends(get_db)):
    """
    Publicly accessible endpoint for QR Code scanner verification.
    Does NOT require authentication.
    """
    cert = db.query(Certificate).filter(Certificate.verification_token == token).first()
    if not cert:
        return PublicVerificationResponse(
            valid=False,
            status="INVALID",
            certificate_number="N/A",
            instrument_number="N/A",
            instrument_type="N/A",
            manufacturer="N/A",
            model="N/A",
            capacity="N/A",
            accuracy_class="N/A",
            verification_scale_interval="N/A",
            issue_date="N/A",
            expiry_date="N/A",
            organization_name="N/A",
            message="INVALID VERIFICATION TOKEN. Certificate not found in government database."
        )

    app_record = cert.application
    inst = app_record.instrument
    org = inst.organization

    is_valid = cert.status == CertificateStatus.ACTIVE.value
    status_msg = "VALID CERTIFICATE. Legal metrology verification is active and authentic." if is_valid else f"CERTIFICATE STATUS: {cert.status}. Instrument verification is not currently valid."

    return PublicVerificationResponse(
        valid=is_valid,
        status=cert.status,
        certificate_number=cert.certificate_number,
        instrument_number=inst.instrument_number,
        instrument_type=inst.instrument_type,
        manufacturer=inst.manufacturer,
        model=inst.model,
        capacity=f"{inst.capacity} kg",
        accuracy_class=f"Class {inst.accuracy_class}",
        verification_scale_interval=f"{inst.verification_scale_interval * 1000:.1f} g ({inst.verification_scale_interval} kg)",
        issue_date=cert.issue_date.strftime("%Y-%m-%d"),
        expiry_date=cert.expiry_date.strftime("%Y-%m-%d"),
        organization_name=org.name if org else "Authorized Owner",
        message=status_msg
    )
