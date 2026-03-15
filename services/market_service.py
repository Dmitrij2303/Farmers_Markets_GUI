"""Business logic for listing, searching, and viewing markets."""

from models.market import Market
from repositories.market_repository import MarketRepository


class MarketService:
    """Validate market query inputs before delegating to the repository."""

    ALLOWED_SORTS = {"name", "city", "state"}
    ALLOWED_ORDERS = {"asc", "desc"}

    def __init__(self, market_repository: MarketRepository) -> None:
        """Store the repository used for market queries."""
        self.market_repository = market_repository

    def list_markets(
        self,
        page: int = 1,
        size: int = 10,
        sort: str = "name",
        order: str = "asc",
    ) -> list[Market]:
        """Return a validated, paginated list of markets."""
        page = self._validate_page(page)
        size = self._validate_size(size)
        sort = self._validate_sort(sort)
        order = self._validate_order(order)

        return self.market_repository.list_markets(
            page=page,
            size=size,
            sort=sort,
            order=order,
        )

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
        """Return markets filtered by the supported search parameters."""
        page = self._validate_page(page)
        size = self._validate_size(size)
        sort = self._validate_sort(sort)
        order = self._validate_order(order)

        city = self._clean_optional_str(city)
        state = self._clean_optional_str(state)
        zip_code = self._clean_optional_str(zip_code)
        name = self._clean_optional_str(name)

        return self.market_repository.search_markets(
            city=city,
            state=state,
            zip_code=zip_code,
            name=name,
            page=page,
            size=size,
            sort=sort,
            order=order,
        )

    def show_market(self, market_id: int) -> Market:
        """Return a single market after validating its identifier."""
        if market_id <= 0:
            raise ValueError("Market id must be greater than 0.")

        market = self.market_repository.get_by_id(market_id)
        if market is None:
            raise ValueError(f"Market with id={market_id} not found.")

        return market

    def _validate_page(self, page: int) -> int:
        """Ensure the page number starts from one."""
        if page < 1:
            raise ValueError("Page must be greater than or equal to 1.")
        return page

    def _validate_size(self, size: int) -> int:
        """Ensure the page size is a positive integer."""
        if size < 1:
            raise ValueError("Size must be greater than or equal to 1.")
        return size

    def _validate_sort(self, sort: str) -> str:
        """Normalize and validate the requested sort field."""
        sort = sort.strip().lower()
        if sort not in self.ALLOWED_SORTS:
            raise ValueError(
                f"Invalid sort field: {sort}. "
                f"Allowed values: {', '.join(sorted(self.ALLOWED_SORTS))}."
            )
        return sort

    def _validate_order(self, order: str) -> str:
        """Normalize and validate the requested sort direction."""
        order = order.strip().lower()
        if order not in self.ALLOWED_ORDERS:
            raise ValueError(
                f"Invalid order: {order}. "
                f"Allowed values: {', '.join(sorted(self.ALLOWED_ORDERS))}."
            )
        return order

    def _clean_optional_str(self, value: str | None) -> str | None:
        """Trim optional text input and convert empty strings to ``None``."""
        if value is None:
            return None

        value = value.strip()
        return value or None
