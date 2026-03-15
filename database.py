"""Database engine and session factory for the application."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models.base import Base
from core.config import DATABASE_URL, SQL_ECHO
import models  # noqa: F401


engine = create_engine(
    url=DATABASE_URL, echo=SQL_ECHO
)  # Если echo=True будет печатать в консоль SQL-запросы

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def init_db() -> None:
    """Create all database tables that are registered in SQLAlchemy metadata."""
    Base.metadata.create_all(bind=engine)
