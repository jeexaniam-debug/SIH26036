import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models import Inspection, Application, TestResult, User, ApplicationStatus
from app.schemas import InspectionCreate, InspectionResponse, TestObservation, TestResultResponse
from app.services.audit_service import AuditService
from app.routers.applications import validate_status_transition

router = APIRouter(prefix="/inspections", tags=["Inspections"])

@router.post("", response_model=InspectionResponse)
def create_inspection(insp_in: InspectionCreate, current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    app_record = db.query(Application).filter(Application.id == insp_in.application_id).first()
    if not app_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    # Strict OFFICER RBAC check: Officer can only inspect applications assigned to them or unassigned
    if current_user.role == "OFFICER" and app_record.assigned_officer_id and app_record.assigned_officer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inspection is reserved for the assigned officer"
        )

    validate_status_transition(app_record.status, ApplicationStatus.INSPECTION_PENDING.value)

    inspection = Inspection(
        application_id=app_record.id,
        officer_id=current_user.id,
        location=insp_in.location or "Site Verification Facility",
        status="IN_PROGRESS",
        remarks=insp_in.remarks
    )
    db.add(inspection)
    
    app_record.status = ApplicationStatus.INSPECTION_PENDING.value
    db.commit()
    db.refresh(inspection)

    AuditService.log_event(db, current_user.id, "INSPECTION_STARTED", "INSPECTION", inspection.id)
    return inspection

@router.get("/{id}", response_model=InspectionResponse)
def get_inspection(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    insp = db.query(Inspection).filter(Inspection.id == id).first()
    if not insp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inspection record not found")

    # Strict OWNER RBAC data isolation check
    if current_user.role == "OWNER":
        if insp.application.applicant_id != current_user.id and insp.application.instrument.organization_id != current_user.organization_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to inspection record belonging to another owner"
            )

    return insp

@router.post("/{id}/results", response_model=List[TestResultResponse])
def submit_test_results(id: int, observations: List[TestObservation], current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    insp = db.query(Inspection).filter(Inspection.id == id).first()
    if not insp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inspection record not found")

    if current_user.role == "OFFICER" and insp.officer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the conducting officer can submit test results for this inspection"
        )

    inst = insp.application.instrument
    e_kg = inst.verification_scale_interval
    
    saved_results = []
    for obs in observations:
        err = round(obs.observed_value - obs.reference_load, 6)
        # Compute preliminary MPE
        mpe = round(1.5 * e_kg if (obs.reference_load / e_kg) > 2000 else 1.0 * e_kg, 6)
        is_pass = abs(err) <= mpe

        tr = TestResult(
            inspection_id=insp.id,
            test_name=obs.test_name,
            test_type=obs.test_name,
            reference_load=obs.reference_load,
            observed_value=obs.observed_value,
            error_value=err,
            mpe_allowed=mpe,
            unit=obs.unit or "kg",
            result="PASS" if is_pass else "FAIL",
            details={"corner_position": obs.corner_position} if obs.corner_position else None
        )
        db.add(tr)
        saved_results.append(tr)

    db.commit()
    for tr in saved_results:
        db.refresh(tr)

    AuditService.log_event(db, current_user.id, "TEST_RESULTS_SUBMITTED", "INSPECTION", insp.id, {"count": len(saved_results)})
    return saved_results
