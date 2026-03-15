"""SQLAlchemy model for a farmers market."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.review import Review


class Market(Base):
    """Persist a farmers market imported from the CSV dataset."""

    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    market_name: Mapped[str] = mapped_column(String(255), nullable=False)

    street: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    county: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str] = mapped_column(String(50), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(20), nullable=False)

    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(Text, nullable=True)
    update_time: Mapped[str | None] = mapped_column(String(50), nullable=True)

    reviews: Mapped[list["Review"]] = relationship(
        back_populates="market", cascade="all, delete-orphan"
    )
