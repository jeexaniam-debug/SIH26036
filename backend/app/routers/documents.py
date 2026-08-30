import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.models import Document, User
from app.schemas import DocumentExtractResponse
from app.services.ocr_service import OCRService
from app.services.audit_service import AuditService

router = APIRouter(prefix="/documents", tags=["Documents & AI OCR"])

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(settings.STORAGE_DIR, "documents", filename)
    
    contents = await file.read()
    with open(filepath, "wb") as f:
        f.write(contents)

    doc = Document(
        file_name=file.filename,
        file_path=filepath,
        document_type="SPECIFICATION",
        ocr_status="PROCESSED"
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Perform OCR Extraction
    extracted = OCRService.extract_metadata_from_document(file.filename, contents)
    doc.extracted_data = extracted.model_dump()
    db.commit()

    AuditService.log_event(db, current_user.id, "DOCUMENT_UPLOADED", "DOCUMENT", doc.id)

    return {
        "document_id": doc.id,
        "file_name": doc.file_name,
        "extracted_data": doc.extracted_data
    }

@router.post("/{id}/extract", response_model=DocumentExtractResponse)
def extract_document_metadata(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if doc.extracted_data:
        return DocumentExtractResponse(**doc.extracted_data)

    extracted = OCRService.extract_metadata_from_document(doc.file_name)
    return extracted
