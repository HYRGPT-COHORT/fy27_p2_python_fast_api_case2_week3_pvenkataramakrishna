from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create(db: Session, name: str, email: str, hashed_password: str, mobile: str,role:str) -> User:
    user = User(name=name, email=email, password=hashed_password, mobile=mobile,role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user