from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.dependencies import get_current_user
from app.models import User, Organization
from app.schemas import UserCreate, UserResponse, LoginRequest, Token
from app.services.audit_service import AuditService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=Token)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email is already registered")
    
    # Auto create organization for owner
    org = Organization(name=f"{user_in.name}'s Enterprise", contact=user_in.email)
    db.add(org)
    db.commit()
    db.refresh(org)

    hashed_pw = get_password_hash(user_in.password)
    new_user = User(
        name=user_in.name,
        email=user_in.email,
        password_hash=hashed_pw,
        role=user_in.role or "OWNER",
        organization_id=org.id
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    AuditService.log_event(db, new_user.id, "USER_REGISTERED", "USER", new_user.id)
    
    access_token = create_access_token(subject=new_user.id, role=new_user.role)
    return Token(access_token=access_token, token_type="bearer", user=UserResponse.model_validate(new_user))

@router.post("/login", response_model=Token)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    AuditService.log_event(db, user.id, "USER_LOGIN", "USER", user.id)
    access_token = create_access_token(subject=user.id, role=user.role)
    return Token(access_token=access_token, token_type="bearer", user=UserResponse.model_validate(user))

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
