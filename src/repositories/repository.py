import logging

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from src.repositories.schemas.schema import User

logger = logging.getLogger(__name__)


class UserRepository:
    """ORM queries only. No validation, hashing, or business rules."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalars(select(User).where(User.username == username)).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalars(select(User).where(User.email == email)).first()

    def get_by_username_or_email(self, username: str, email: str) -> User | None:
        stmt = select(User).where(or_(User.username == username, User.email == email))
        return self.db.scalars(stmt).first()

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def create_user(self, username: str, email: str, hashed_password: str) -> User:
        # The "password" column only ever holds the bcrypt hash.
        user = User(username=username, email=email, password=hashed_password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def rollback(self) -> None:
        self.db.rollback()