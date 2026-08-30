from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models import Inspection, Application, ApplicationStatus, User
from app.schemas import ValidationResultResponse
from app.engines.oiml_r76.engine import OIMLR76Engine
from app.services.audit_service import AuditService

router = APIRouter(prefix="/inspections", tags=["OIML R-76 Engine Validation"])

from app.routers.applications import validate_status_transition

@router.post("/{id}/validate", response_model=ValidationResultResponse)
def validate_inspection(id: int, current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    insp = db.query(Inspection).filter(Inspection.id == id).first()
    if not insp:
        raise HTTPException(status_code=404, detail="Inspection record not found")

    test_results = insp.test_results
    if not test_results:
        raise HTTPException(status_code=400, detail="No test observations recorded for this inspection yet.")

    inst = insp.application.instrument

    # Instantiate OIML R-76 Engine
    engine = OIMLR76Engine(
        verification_scale_interval_e=inst.verification_scale_interval,
        capacity_kg=inst.capacity,
        accuracy_class=inst.accuracy_class or "III"
    )

    validation_result = engine.validate_inspection_data(insp.id, test_results)

    # Update inspection & application status based on validation
    insp.status = "COMPLETED"
    app_record = insp.application
    
    target_status = ApplicationStatus.VALIDATED.value if validation_result.overall_result == "PASS" else ApplicationStatus.REJECTED.value
    validate_status_transition(app_record.status, target_status)
    app_record.status = target_status

    db.commit()

    AuditService.log_event(
        db,
        current_user.id,
        "OIML_R76_VALIDATION_EXECUTED",
        "INSPECTION",
        insp.id,
        {"overall_result": validation_result.overall_result}
    )

    return validation_result
