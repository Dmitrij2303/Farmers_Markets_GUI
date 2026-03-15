"""Repository access for reading and querying markets."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.market import Market


class MarketRepository:
    """Encapsulate database queries for market records."""

    SORT_FIELDS = {
        "name": Market.market_name,
        "city": Market.city,
        "state": Market.state,
    }

    def __init__(self, session: Session) -> None:
        """Store the active SQLAlchemy session."""
        self.session = session

    def get_by_id(self, market_id: int) -> Market | None:
        """Return a market by primary key or ``None`` when missing."""
        return self.session.get(Market, market_id)

    def list_markets(
        self,
        page: int = 1,
        size: int = 10,
        sort: str = "name",
        order: str = "asc",
    ) -> list[Market]:
        """Return a paginated list of markets sorted by the requested field."""
        stmt = select(Market)

        stmt = self._apply_sort(stmt, sort=sort, order=order)
        stmt = self._apply_pagination(stmt, page=page, size=size)

        return self.session.scalars(stmt).all()

    def search_markets(
        self,
        *,
        city: str | None = None,
        state: str | None = None,
        zip_code: str | None = None,
        name: str | None = None,
        page: int = 1,
        size: int = 10,
        sort: str = "name",
        order: str = "asc",
    ) -> list[Market]:
        """Return markets filtered by the provided search fields."""
        stmt = select(Market)

        if city:
            stmt = stmt.where(func.lower(Market.city) == city.strip().lower())

        if state:
            stmt = stmt.where(func.lower(Market.state) == state.strip().lower())

        if zip_code:
            stmt = stmt.where(Market.zip_code == zip_code.strip())

        if name:
            stmt = stmt.where(Market.market_name.ilike(f"%{name.strip()}%"))

        stmt = self._apply_sort(stmt, sort=sort, order=order)
        stmt = self._apply_pagination(stmt, page=page, size=size)

        return self.session.scalars(stmt).all()

    def _apply_sort(self, stmt, *, sort: str, order: str):
        """Apply deterministic ordering to a market query."""
        sort_column = self.SORT_FIELDS.get(sort, Market.market_name)

        if order == "desc":
            return stmt.order_by(sort_column.desc(), Market.id.desc())

        return stmt.order_by(sort_column.asc(), Market.id.asc())

    def _apply_pagination(self, stmt, *, page: int, size: int):
        """Apply offset and limit for page-based navigation."""
        offset = (page - 1) * size
        return stmt.offset(offset).limit(size)
