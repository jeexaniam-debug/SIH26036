from sqlalchemy.orm import Session
from app.models import AuditEvent

class AuditService:
    @staticmethod
    def log_event(db: Session, user_id: int | None, action: str, entity_type: str, entity_id: int | None = None, metadata: dict = None):
        """
        Record immutable audit trail log event.
        """
        audit = AuditEvent(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata_json=metadata or {}
        )
        db.add(audit)
        db.commit()
        return audit
