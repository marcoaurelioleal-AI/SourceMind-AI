from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized_email = email.strip().lower()
        return self.db.scalar(select(User).where(User.email == normalized_email))

    def create(self, user_data: UserCreate, role: UserRole | None = None) -> User:
        user = User(
            name=user_data.name.strip(),
            email=user_data.email.strip().lower(),
            hashed_password=get_password_hash(user_data.password),
            role=role or user_data.role,
            is_active=True,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate(self, email: str, password: str) -> User | None:
        user = self.get_by_email(email)
        if user is None:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
