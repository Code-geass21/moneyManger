from datetime import UTC, datetime, timedelta
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.core import User
from app.services.log_service import record_activity

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(raw: str) -> str:
    return pwd_context.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    return pwd_context.verify(raw, hashed)


def create_access_token(user_id: UUID, username: str) -> str:
    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": str(user_id), "username": username, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict | None:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None


def needs_initial_setup(db: Session) -> bool:
    count = db.scalar(select(func.count()).select_from(User))
    return (count or 0) == 0


def create_initial_admin(
    db: Session,
    *,
    username: str,
    display_name: str,
    password: str,
    request_id: str | None = None,
) -> User:
    if not needs_initial_setup(db):
        raise ValueError("Initial setup has already been completed.")
    user = User(
        username=username.strip().lower(),
        display_name=display_name.strip(),
        password_hash=hash_password(password),
        role="admin",
    )
    db.add(user)
    db.flush()
    record_activity(
        db,
        user_id=user.id,
        entity_type="user",
        entity_id=str(user.id),
        action="created",
        summary_text=f"Created primary administrator account '{user.display_name}'.",
        request_id=request_id,
    )
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, *, username: str, password: str) -> User | None:
    user = db.scalar(
        select(User).where(User.username == username.strip().lower(), User.is_active.is_(True))
    )
    if not user or not verify_password(password, user.password_hash):
        return None
    return user
