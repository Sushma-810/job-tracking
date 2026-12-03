import logging

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.security import DUMMY_HASH, hash_password, verify_password
from app.models import User
from app.schemas.user import UserCreate

logger = logging.getLogger(__name__)
_DUPLICATE = "An account with this email already exists."


def create_user(db: Session, data: UserCreate) -> User:
    if db.scalar(select(User.id).where(User.email == data.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, _DUPLICATE)
    user = User(full_name=data.full_name, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two requests raced past the check above
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, _DUPLICATE)
    db.refresh(user)
    logger.info("User registered id=%s", user.id)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email))
    # Always run one hash verification so timing does not reveal whether the email exists.
    ok = verify_password(password, user.password_hash if user else DUMMY_HASH)
    return user if (user and ok) else None
