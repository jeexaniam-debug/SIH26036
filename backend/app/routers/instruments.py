from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Instrument, User
from app.schemas import InstrumentCreate, InstrumentResponse
from app.services.audit_service import AuditService

router = APIRouter(prefix="/instruments", tags=["Instruments"])

@router.post("", response_model=InstrumentResponse)
def create_instrument(instrument_in: InstrumentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to an organization to register an instrument"
        )
    
    existing = db.query(Instrument).filter(Instrument.instrument_number == instrument_in.instrument_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Instrument number already registered"
        )

    instrument = Instrument(
        organization_id=current_user.organization_id,
        instrument_number=instrument_in.instrument_number,
        manufacturer=instrument_in.manufacturer,
        model=instrument_in.model,
        instrument_type=instrument_in.instrument_type or "NON_AUTOMATIC_WEIGHING",
        capacity=instrument_in.capacity,
        verification_scale_interval=instrument_in.verification_scale_interval,
        accuracy_class=instrument_in.accuracy_class or "III",
        location=instrument_in.location or "Main Facility"
    )
    db.add(instrument)
    db.commit()
    db.refresh(instrument)

    AuditService.log_event(db, current_user.id, "INSTRUMENT_REGISTERED", "INSTRUMENT", instrument.id)
    return instrument

@router.get("", response_model=List[InstrumentResponse])
def list_instruments(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role in ["OFFICER", "ADMIN"]:
        return db.query(Instrument).all()
    # Strict OWNER data isolation by organization_id
    return db.query(Instrument).filter(Instrument.organization_id == current_user.organization_id).all()

@router.get("/{id}", response_model=InstrumentResponse)
def get_instrument(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    inst = db.query(Instrument).filter(Instrument.id == id).first()
    if not inst:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Instrument not found")
    
    # Strict OWNER RBAC data isolation check
    if current_user.role == "OWNER" and inst.organization_id != current_user.organization_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to instrument belonging to another organization"
        )
    return inst
