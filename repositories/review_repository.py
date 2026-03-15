"""Repository access for creating, reading, and aggregating reviews."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from models.review import Review


class ReviewRepository:
    """Encapsulate persistence operations for review entities."""

    def __init__(self, session: Session) -> None:
        """Store the active SQLAlchemy session."""
        self.session = session

    def get_by_id(self, review_id: int) -> Review | None:
        """Return a review by primary key or ``None`` when missing."""
        return self.session.get(Review, review_id)

    def get_by_market_id(self, market_id: int) -> list[Review]:
        """Return reviews for a market with author data preloaded."""
        stmt = (
            select(Review)
            .where(Review.market_id == market_id)
            .options(selectinload(Review.user))
            .order_by(Review.created_at.desc(), Review.id.desc())
        )
        return self.session.scalars(stmt).all()

    def get_by_user_id(self, user_id: int) -> list[Review]:
        """Return reviews created by a user with market data preloaded."""
        stmt = (
            select(Review)
            .where(Review.user_id == user_id)
            .options(selectinload(Review.market))
            .order_by(Review.created_at.desc(), Review.id.desc())
        )
        return self.session.scalars(stmt).all()

    def get_rating_stats_by_market_ids(
        self,
        market_ids: list[int],
    ) -> dict[int, dict[str, int | float | None]]:
        """Aggregate average rating and review count for the given markets."""
        if not market_ids:
            return {}

        stmt = (
            select(
                Review.market_id,
                func.count(Review.id),
                func.avg(Review.rating),
            )
            .where(Review.market_id.in_(market_ids))
            .group_by(Review.market_id)
        )

        stats: dict[int, dict[str, int | float | None]] = {}
        for market_id, review_count, rating_avg in self.session.execute(stmt):
            avg_value = None if rating_avg is None else round(float(rating_avg), 1)
            stats[int(market_id)] = {
                "count": int(review_count),
                "avg": avg_value,
            }

        return stats

    def add(self, review: Review) -> None:
        """Add a new review entity to the current session."""
        self.session.add(review)

    def delete(self, review: Review) -> None:
        """Mark a review entity for deletion in the current session."""
        self.session.delete(review)
