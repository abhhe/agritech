from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.core.security import (
    create_session_token,
    hash_password,
    is_token_revoked,
    revoke_token,
    verify_password,
    verify_session_token,
)
from app.database.session import get_db
from app.models.entities import FarmerProfile, User
from app.schemas.farmer import AuthResponse, LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["auth"])


def get_optional_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    if is_token_revoked(token, db):
        raise HTTPException(status_code=401, detail="Session expired or logged out.")
    payload = verify_session_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid authentication token.")
    return db.query(User).filter(User.id == int(payload["user_id"])).first()


def get_current_user(user: User | None = Depends(get_optional_user)) -> User:
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return user


def require_role(*allowed_roles: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied for role '{user.role}'. Required: {', '.join(allowed_roles)}.",
            )
        return user

    return _checker


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == payload.username).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username is already registered.")

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.flush()

    client_id = f"user-{user.id}-{payload.username}"
    profile = FarmerProfile(
        client_id=client_id,
        user_id=user.id,
        name=payload.name,
        state=payload.state,
        district=payload.district,
        village=payload.village,
        preferred_language=payload.preferred_language,
    )
    db.add(profile)
    db.commit()

    token = create_session_token(user.id, user.username, user.role)
    return AuthResponse(
        token=token,
        username=user.username,
        role=user.role,
        client_id=client_id,
        name=profile.name,
        district=profile.district,
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
    client_id = profile.client_id if profile else f"user-{user.id}-{user.username}"
    token = create_session_token(user.id, user.username, user.role)
    return AuthResponse(
        token=token,
        username=user.username,
        role=user.role,
        client_id=client_id,
        name=profile.name if profile else user.username,
        district=profile.district if profile else "Patna",
    )


@router.post("/logout")
def logout(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if authorization and authorization.startswith("Bearer "):
        revoke_token(authorization.split(" ", 1)[1].strip(), db)
    return {"logged_out": True}
