from sqlalchemy.orm import Session
from . import models
from .security import hash_password, verify_password, create_access_token

def register_user(db: Session, username: str, email: str, password: str):
    user = models.User(
        username=username,
        email=email,
        hashed_password=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def login_for_access_token(db: Session, username: str, password: str):
    user = authenticate_user(db, username, password)
    if not user:
        return None
    return create_access_token({"sub": user.username, "user_id": user.id})
