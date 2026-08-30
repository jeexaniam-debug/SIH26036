import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum as SQLEnum, JSON, Boolean
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base

class UserRole(str, enum.Enum):
    OWNER = "OWNER"
    OFFICER = "OFFICER"
    ADMIN = "ADMIN"

class ApplicationStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    ASSIGNED = "ASSIGNED"
    INSPECTION_PENDING = "INSPECTION_PENDING"
    INSPECTION_COMPLETED = "INSPECTION_COMPLETED"
    VALIDATED = "VALIDATED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CERTIFIED = "CERTIFIED"

class CertificateStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.OWNER.value)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    organization = relationship("Organization", back_populates="users")
    applications = relationship("Application", back_populates="applicant", foreign_keys="Application.applicant_id")

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    address = Column(String(255), nullable=True)
    contact = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    users = relationship("User", back_populates="organization")
    instruments = relationship("Instrument", back_populates="organization")

class Instrument(Base):
    __tablename__ = "instruments"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    instrument_number = Column(String(50), unique=True, index=True, nullable=False)
    manufacturer = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    instrument_type = Column(String(100), default="NON_AUTOMATIC_WEIGHING")
    capacity = Column(Float, nullable=False)  # in kg
    verification_scale_interval = Column(Float, nullable=False)  # e in kg, e.g. 0.01 kg = 10g
    accuracy_class = Column(String(20), default="III")  # Class III, II, etc.
    location = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    organization = relationship("Organization", back_populates="instruments")
    applications = relationship("Application", back_populates="instrument")

class Application(Base):
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    instrument_id = Column(Integer, ForeignKey("instruments.id"), nullable=False)
    applicant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    application_number = Column(String(50), unique=True, index=True, nullable=False)
    status = Column(String(30), default=ApplicationStatus.DRAFT.value)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    instrument = relationship("Instrument", back_populates="applications")
    applicant = relationship("User", foreign_keys=[applicant_id], back_populates="applications")
    assigned_officer = relationship("User", foreign_keys=[assigned_officer_id])
    inspections = relationship("Inspection", back_populates="application")
    documents = relationship("Document", back_populates="application")
    certificates = relationship("Certificate", back_populates="application")

class Inspection(Base):
    __tablename__ = "inspections"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    officer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    inspection_date = Column(DateTime, default=datetime.datetime.utcnow)
    location = Column(String(255), nullable=True)
    status = Column(String(30), default="PENDING")
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    application = relationship("Application", back_populates="inspections")
    officer = relationship("User")
    test_results = relationship("TestResult", back_populates="inspection")

class TestResult(Base):
    __tablename__ = "test_results"
    
    id = Column(Integer, primary_key=True, index=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id"), nullable=False)
    test_name = Column(String(100), nullable=False)  # Accuracy, Repeatability, Eccentricity, ZeroSetting
    test_type = Column(String(50), nullable=True)
    reference_load = Column(Float, nullable=False)
    observed_value = Column(Float, nullable=False)
    error_value = Column(Float, nullable=False)
    mpe_allowed = Column(Float, nullable=False)
    unit = Column(String(20), default="kg")
    result = Column(String(20), nullable=False)  # PASS / FAIL
    details = Column(JSON, nullable=True)
    
    inspection = relationship("Inspection", back_populates="test_results")

class Certificate(Base):
    __tablename__ = "certificates"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    certificate_number = Column(String(50), unique=True, index=True, nullable=False)
    issue_date = Column(DateTime, default=datetime.datetime.utcnow)
    expiry_date = Column(DateTime, nullable=False)
    status = Column(String(20), default=CertificateStatus.ACTIVE.value)
    verification_token = Column(String(100), unique=True, index=True, nullable=False)
    pdf_path = Column(String(255), nullable=True)
    qr_data = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    application = relationship("Application", back_populates="certificates")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(255), nullable=False)
    document_type = Column(String(50), default="SPECIFICATION")
    ocr_status = Column(String(20), default="PROCESSED")
    extracted_data = Column(JSON, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    application = relationship("Application", back_populates="documents")

class AuditEvent(Base):
    __tablename__ = "audit_events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    metadata_json = Column(JSON, nullable=True)
