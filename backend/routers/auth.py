"""Password authentication and revocable bearer sessions for the local workspace."""
from datetime import datetime, timedelta
from hashlib import sha256
import secrets
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import AuthSession, ChatMessage, Paper, ResearchGap, User
from schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer = HTTPBearer(auto_error=False)
SESSION_DAYS = 30

def _token_digest(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()

def _issue_session(user: User, db: Session):
    token = secrets.token_urlsafe(40)
    db.add(AuthSession(token_hash=_token_digest(token), user_id=user.id,
                       expires_at=datetime.utcnow() + timedelta(days=SESSION_DAYS)))
    return {"access_token": token, "token_type": "bearer", "expires_in": SESSION_DAYS * 86400,
            "user": {"id": user.id, "name": user.name, "email": user.email}}

def _claim_legacy_workspace(user: User, db: Session):
    has_owned_data = any((db.query(model.id).filter(model.owner_id.is_not(None)).first() is not None)
                         for model in (Paper, ChatMessage, ResearchGap))
    if not has_owned_data:
        for model in (Paper, ChatMessage, ResearchGap):
            db.query(model).filter(model.owner_id.is_(None)).update({model.owner_id: user.id}, synchronize_session=False)

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)):
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Sign in to continue.", headers={"WWW-Authenticate": "Bearer"})
    session = db.get(AuthSession, _token_digest(credentials.credentials))
    if not session or session.expires_at <= datetime.utcnow():
        if session:
            db.delete(session); db.commit()
        raise HTTPException(401, "Your session expired. Sign in again.", headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, session.user_id)
    if not user:
        raise HTTPException(401, "Account not found. Sign in again.", headers={"WWW-Authenticate": "Bearer"})
    return user

@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409, "An account with this email already exists.")
    user = User(name=payload.name.strip(), email=email, password_hash=pwd.hash(payload.password))
    db.add(user); db.flush()
    # Preserve a workspace created before accounts were enabled.
    _claim_legacy_workspace(user, db)
    db.commit(); db.refresh(user)
    result = _issue_session(user, db)
    db.commit()
    return result

@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=str(payload.email).lower()).first()
    if not user or not pwd.verify(payload.password, user.password_hash):
        raise HTTPException(401, "Email or password is incorrect.")
    _claim_legacy_workspace(user, db)
    result = _issue_session(user, db)
    db.commit()
    return result

@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email}

@router.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.get(AuthSession, _token_digest(credentials.credentials))
    if session:
        db.delete(session); db.commit()
    return {"logged_out": True}
