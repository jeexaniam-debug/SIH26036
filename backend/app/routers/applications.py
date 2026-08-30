import datetime
import random
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models import Application, Instrument, User, ApplicationStatus
from app.schemas import ApplicationCreate, ApplicationAssign, ApplicationResponse
from app.services.audit_service import AuditService

router = APIRouter(prefix="/applications", tags=["Applications"])

# Official State Machine Transition Rules
ALLOWED_TRANSITIONS = {
    ApplicationStatus.DRAFT.value: [ApplicationStatus.SUBMITTED.value],
    ApplicationStatus.SUBMITTED.value: [ApplicationStatus.ASSIGNED.value, ApplicationStatus.INSPECTION_PENDING.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.ASSIGNED.value: [ApplicationStatus.INSPECTION_PENDING.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.INSPECTION_PENDING.value: [ApplicationStatus.INSPECTION_COMPLETED.value, ApplicationStatus.VALIDATED.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.INSPECTION_COMPLETED.value: [ApplicationStatus.VALIDATED.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.VALIDATED.value: [ApplicationStatus.APPROVED.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.APPROVED.value: [ApplicationStatus.CERTIFIED.value, ApplicationStatus.REJECTED.value],
    ApplicationStatus.REJECTED.value: [],
    ApplicationStatus.CERTIFIED.value: []
}

def validate_status_transition(current_status: str, target_status: str):
    allowed = ALLOWED_TRANSITIONS.get(current_status, [])
    if target_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition from '{current_status}' to '{target_status}'"
        )

@router.post("", response_model=ApplicationResponse)
def create_application(app_in: ApplicationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    inst = db.query(Instrument).filter(Instrument.id == app_in.instrument_id).first()
    if not inst:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Instrument not found")

    # Strict OWNER RBAC: Owner can only create applications for their own organization's instruments
    if current_user.role == "OWNER" and inst.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot create verification application for an instrument belonging to another organization"
        )

    app_num = f"APP-2026-{random.randint(10000, 99999)}"

    application = Application(
        instrument_id=inst.id,
        applicant_id=current_user.id,
        application_number=app_num,
        status=ApplicationStatus.DRAFT.value,
        assigned_officer_id=None,
        submitted_at=datetime.datetime.utcnow()
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    AuditService.log_event(db, current_user.id, "APPLICATION_CREATED_DRAFT", "APPLICATION", application.id)
    return application

@router.post("/{id}/submit", response_model=ApplicationResponse)
def submit_application(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    # Only owner applicant can submit
    if app_record.applicant_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner who created the application can submit it"
        )

    # Validate state transition
    validate_status_transition(app_record.status, ApplicationStatus.SUBMITTED.value)

    app_record.status = ApplicationStatus.SUBMITTED.value
    app_record.submitted_at = datetime.datetime.utcnow()
    db.commit()
    db.refresh(app_record)

    AuditService.log_event(db, current_user.id, "APPLICATION_SUBMITTED", "APPLICATION", app_record.id)
    return app_record

@router.post("/{id}/accept", response_model=ApplicationResponse)
def accept_application(id: int, current_user: User = Depends(require_role(["OFFICER"])), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    # Validate state transition
    validate_status_transition(app_record.status, ApplicationStatus.ASSIGNED.value)

    app_record.assigned_officer_id = current_user.id
    app_record.status = ApplicationStatus.ASSIGNED.value
    db.commit()
    db.refresh(app_record)

    AuditService.log_event(db, current_user.id, "APPLICATION_ACCEPTED_BY_OFFICER", "APPLICATION", app_record.id, {"officer_id": current_user.id})
    return app_record

@router.post("/{id}/approve", response_model=ApplicationResponse)
def approve_application(id: int, current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    # Validate state transition (must be VALIDATED)
    validate_status_transition(app_record.status, ApplicationStatus.APPROVED.value)

    app_record.status = ApplicationStatus.APPROVED.value
    db.commit()
    db.refresh(app_record)

    AuditService.log_event(db, current_user.id, "APPLICATION_APPROVED", "APPLICATION", app_record.id)
    return app_record

@router.get("", response_model=List[ApplicationResponse])
def list_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "ADMIN":
        return db.query(Application).all()
    elif current_user.role == "OFFICER":
        return db.query(Application).filter(
            (Application.assigned_officer_id == current_user.id) | (Application.status == ApplicationStatus.SUBMITTED.value)
        ).all()
    else:
        # Strict OWNER data isolation
        return db.query(Application).filter(Application.applicant_id == current_user.id).all()

@router.get("/{id}", response_model=ApplicationResponse)
def get_application(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    # Strict OWNER RBAC data isolation check
    if current_user.role == "OWNER":
        if app_record.applicant_id != current_user.id and app_record.instrument.organization_id != current_user.organization_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to application belonging to another owner"
            )
    return app_record

@router.post("/{id}/assign", response_model=ApplicationResponse)
def assign_officer(id: int, assign_in: ApplicationAssign, current_user: User = Depends(require_role(["ADMIN"])), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    officer = db.query(User).filter(User.id == assign_in.officer_id, User.role == "OFFICER").first()
    if not officer:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target officer user not found")

    validate_status_transition(app_record.status, ApplicationStatus.ASSIGNED.value)

    app_record.assigned_officer_id = officer.id
    app_record.status = ApplicationStatus.ASSIGNED.value
    db.commit()
    db.refresh(app_record)

    AuditService.log_event(db, current_user.id, "OFFICER_ASSIGNED_BY_ADMIN", "APPLICATION", app_record.id, {"officer_id": officer.id})
    return app_record
