from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
import datetime

# Auth Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: Optional[str] = "OWNER"

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    organization_id: Optional[int] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Instrument Schemas
class InstrumentCreate(BaseModel):
    instrument_number: str
    manufacturer: str
    model: str
    instrument_type: Optional[str] = "NON_AUTOMATIC_WEIGHING"
    capacity: float  # kg
    verification_scale_interval: float  # e in kg, e.g. 0.01 = 10g
    accuracy_class: Optional[str] = "III"
    location: Optional[str] = "Main Store"

class InstrumentResponse(InstrumentCreate):
    id: int
    organization_id: int
    created_at: datetime.datetime
    class Config:
        from_attributes = True

# Application Schemas
class ApplicationCreate(BaseModel):
    instrument_id: int

class ApplicationAssign(BaseModel):
    officer_id: int

class ApplicationResponse(BaseModel):
    id: int
    instrument_id: int
    applicant_id: int
    application_number: str
    status: str
    submitted_at: datetime.datetime
    assigned_officer_id: Optional[int] = None
    instrument: Optional[InstrumentResponse] = None
    applicant: Optional[UserResponse] = None
    assigned_officer: Optional[UserResponse] = None
    class Config:
        from_attributes = True

# Inspection & Test Result Schemas
class TestObservation(BaseModel):
    test_name: str  # ACCURACY, REPEATABILITY, ECCENTRICITY, ZERO_SETTING
    reference_load: float
    observed_value: float
    unit: Optional[str] = "kg"
    corner_position: Optional[str] = None  # For Eccentricity

class InspectionCreate(BaseModel):
    application_id: int
    location: Optional[str] = "Facility Inspection Area"
    remarks: Optional[str] = None

class TestResultResponse(BaseModel):
    id: int
    test_name: str
    reference_load: float
    observed_value: float
    error_value: float
    mpe_allowed: float
    unit: str
    result: str
    details: Optional[Any] = None
    class Config:
        from_attributes = True

class InspectionResponse(BaseModel):
    id: int
    application_id: int
    officer_id: int
    inspection_date: datetime.datetime
    location: Optional[str]
    status: str
    remarks: Optional[str]
    test_results: List[TestResultResponse] = []
    class Config:
        from_attributes = True

# OIML R-76 Validation Response Schema
class TestValidationDetail(BaseModel):
    name: str
    reference_load: float
    observed_value: float
    error: float
    mpe_allowed: float
    result: str
    remarks: str

class ValidationResultResponse(BaseModel):
    inspection_id: int
    standard: str = "OIML R 76-1:2006"
    instrument_class: str
    verification_scale_interval_e: float
    capacity_kg: float
    overall_result: str  # PASS / FAIL
    tests: List[TestValidationDetail]
    report_ready: bool = True

# Certificate Schemas
class CertificateResponse(BaseModel):
    id: int
    application_id: int
    certificate_number: str
    issue_date: datetime.datetime
    expiry_date: datetime.datetime
    status: str
    verification_token: str
    pdf_path: Optional[str] = None
    qr_data: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class PublicVerificationResponse(BaseModel):
    valid: bool
    status: str
    certificate_number: str
    instrument_number: str
    instrument_type: str
    manufacturer: str
    model: str
    capacity: str
    accuracy_class: str
    verification_scale_interval: str
    issue_date: str
    expiry_date: str
    organization_name: str
    message: str

# Document Schemas
class DocumentExtractResponse(BaseModel):
    manufacturer: str
    model: str
    serial_number: str
    capacity: str
    verification_scale_interval: str
    accuracy_class: str
    confidence_score: float = 0.95
