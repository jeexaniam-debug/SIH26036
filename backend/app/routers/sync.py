from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models import Inspection, TestResult, Application, User
from app.services.audit_service import AuditService

router = APIRouter(prefix="/sync", tags=["Offline Mobile Sync Engine"])

@router.post("/offline-inspections")
def sync_offline_inspections(records: List[Dict[str, Any]], current_user: User = Depends(require_role(["OFFICER", "ADMIN"])), db: Session = Depends(get_db)):
    """
    Sync inspection data captured offline by field officer mobile app.
    """
    synced_count = 0
    synced_ids = []

    for item in records:
        application_id = item.get("application_id")
        location = item.get("location", "Offline Field Site")
        remarks = item.get("remarks", "Captured via offline mobile app")
        observations = item.get("observations", [])

        app_record = db.query(Application).filter(Application.id == application_id).first()
        if not app_record:
            continue

        insp = Inspection(
            application_id=app_record.id,
            officer_id=current_user.id,
            location=location,
            status="COMPLETED",
            remarks=remarks
        )
        db.add(insp)
        db.commit()
        db.refresh(insp)

        inst = app_record.instrument
        e_kg = inst.verification_scale_interval

        for obs in observations:
            ref = float(obs.get("reference_load", 10.0))
            observed = float(obs.get("observed_value", 10.0))
            err = round(observed - ref, 6)
            mpe = round(1.0 * e_kg, 6)
            
            tr = TestResult(
                inspection_id=insp.id,
                test_name=obs.get("test_name", "Accuracy Test"),
                test_type="OFFLINE_ACCURACY",
                reference_load=ref,
                observed_value=observed,
                error_value=err,
                mpe_allowed=mpe,
                unit="kg",
                result="PASS" if abs(err) <= mpe else "FAIL"
            )
            db.add(tr)

        db.commit()
        synced_count += 1
        synced_ids.append(insp.id)

    AuditService.log_event(db, current_user.id, "OFFLINE_SYNC_COMPLETED", "SYNC", None, {"count": synced_count})

    return {
        "status": "SUCCESS",
        "synced_count": synced_count,
        "synced_inspection_ids": synced_ids,
        "message": f"Successfully synchronized {synced_count} offline field inspections"
    }
