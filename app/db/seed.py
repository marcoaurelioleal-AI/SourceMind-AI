import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.database import SessionLocal
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

DEMO_USERS = [
    {
        "name": "SourceMind Admin",
        "email": "admin@sourcemind.ai",
        "password": "admin123",
        "role": UserRole.ADMIN,
    },
    {
        "name": "SourceMind Analyst",
        "email": "analyst@sourcemind.ai",
        "password": "analyst123",
        "role": UserRole.ANALYST,
    },
    {
        "name": "SourceMind Viewer",
        "email": "viewer@sourcemind.ai",
        "password": "viewer123",
        "role": UserRole.VIEWER,
    },
]


def seed_users(db: Session) -> None:
    for user_data in DEMO_USERS:
        existing_user = db.scalar(select(User).where(User.email == user_data["email"]))
        if existing_user:
            continue

        user = User(
            name=user_data["name"],
            email=user_data["email"],
            hashed_password=get_password_hash(user_data["password"]),
            role=user_data["role"],
            is_active=True,
        )
        db.add(user)

    db.commit()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    with SessionLocal() as db:
        seed_users(db)
    logger.info("Demo users are ready. These credentials are for local/demo use only.")


if __name__ == "__main__":
    main()
