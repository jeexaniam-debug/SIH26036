from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Instrument, Application, Certificate, Inspection, User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary")
def get_dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    role = current_user.role

    if role == "OWNER":
        instruments_count = db.query(Instrument).filter(Instrument.organization_id == current_user.organization_id).count()
        applications_count = db.query(Application).filter(Application.applicant_id == current_user.id).count()
        pending_apps = db.query(Application).filter(Application.applicant_id == current_user.id, Application.status.in_(["SUBMITTED", "ASSIGNED", "INSPECTION_PENDING"])).count()
        certificates_count = db.query(Certificate).join(Application).filter(Application.applicant_id == current_user.id, Certificate.status == "ACTIVE").count()

        return {
            "role": "OWNER",
            "kpi": {
                "total_instruments": instruments_count,
                "total_applications": applications_count,
                "pending_applications": pending_apps,
                "active_certificates": certificates_count
            }
        }

    elif role == "OFFICER":
        assigned_apps = db.query(Application).filter(Application.assigned_officer_id == current_user.id).count()
        pending_inspections = db.query(Application).filter(Application.assigned_officer_id == current_user.id, Application.status.in_(["ASSIGNED", "INSPECTION_PENDING"])).count()
        completed_inspections = db.query(Inspection).filter(Inspection.officer_id == current_user.id, Inspection.status == "COMPLETED").count()
        today_work = db.query(Inspection).filter(Inspection.officer_id == current_user.id).count()

        return {
            "role": "OFFICER",
            "kpi": {
                "assigned_applications": assigned_apps,
                "pending_inspections": pending_inspections,
                "completed_inspections": completed_inspections,
                "today_work": today_work
            }
        }

    else:  # ADMIN
        total_users = db.query(User).count()
        total_instruments = db.query(Instrument).count()
        total_applications = db.query(Application).count()
        active_certificates = db.query(Certificate).filter(Certificate.status == "ACTIVE").count()
        revoked_certificates = db.query(Certificate).filter(Certificate.status == "REVOKED").count()

        return {
            "role": "ADMIN",
            "kpi": {
                "total_users": total_users,
                "total_instruments": total_instruments,
                "total_applications": total_applications,
                "active_certificates": active_certificates,
                "revoked_certificates": revoked_certificates
            }
        }
