"""Repository access for user lookups and persistence."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.user import User


class UserRepository:
    """Encapsulate database operations for user accounts."""

    def __init__(self, session: Session) -> None:
        """Store the active SQLAlchemy session."""
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        """Return a user by primary key or ``None`` when missing."""
        return self.session.get(User, user_id)

    def get_by_login(self, login: str) -> User | None:
        """Return a user by case-insensitive login."""
        stmt = select(User).where(func.lower(User.login) == login.strip().lower())
        return self.session.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        """Return a user by case-insensitive email."""
        stmt = select(User).where(func.lower(User.email) == email.strip().lower())
        return self.session.scalar(stmt)

    def add(self, user: User) -> None:
        """Add a new user entity to the current session."""
        self.session.add(user)

    def delete(self, user: User) -> None:
        """Mark a user entity for deletion in the current session."""
        self.session.delete(user)

    def exists_by_login(self, login: str) -> bool:
        """Return whether a login is already taken."""
        return self.get_by_login(login) is not None

    def exists_by_email(self, email: str) -> bool:
        """Return whether an email is already taken."""
        return self.get_by_email(email) is not None
