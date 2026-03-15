"""Business logic for listing, creating, and deleting reviews."""

from models.review import Review
from repositories.market_repository import MarketRepository
from repositories.review_repository import ReviewRepository
from services.auth_service import AuthService


class ReviewService:
    """Validate review operations before delegating to persistence."""

    def __init__(
        self,
        review_repository: ReviewRepository,
        market_repository: MarketRepository,
        auth_service: AuthService,
    ) -> None:
        """Store repositories and authentication dependency."""
        self.review_repository = review_repository
        self.market_repository = market_repository
        self.auth_service = auth_service

    def list_market_reviews(self, market_id: int) -> list[Review]:
        """Return all reviews for a valid existing market."""
        self._validate_market_id(market_id)
        self._ensure_market_exists(market_id)
        return self.review_repository.get_by_market_id(market_id)

    def add_review(
        self,
        *,
        market_id: int,
        rating: int,
        text: str = "",
    ) -> Review:
        """Create a review for the current user and the selected market."""
        self._validate_market_id(market_id)
        self._ensure_market_exists(market_id)
        self._validate_rating(rating)

        user = self.auth_service.get_current_user()
        if user is None:
            raise ValueError("You must be logged in to add a review.")

        review = Review(
            user_id=user.id,
            market_id=market_id,
            rating=rating,
            text=text.strip(),
        )

        self.review_repository.add(review)
        self.review_repository.session.commit()

        return review

    def delete_review(self, review_id: int) -> None:
        """Delete a review when it belongs to the current user."""
        if review_id <= 0:
            raise ValueError("Review id must be greater than 0.")

        user = self.auth_service.get_current_user()
        if user is None:
            raise ValueError("You must be logged in to delete a review.")

        review = self.review_repository.get_by_id(review_id)
        if review is None:
            raise ValueError(f"Review with id={review_id} not found.")

        if review.user_id != user.id:
            raise ValueError("You can delete only your own reviews.")

        self.review_repository.delete(review)
        self.review_repository.session.commit()

    def _validate_market_id(self, market_id: int) -> None:
        """Ensure the market identifier is a positive integer."""
        if market_id <= 0:
            raise ValueError("Market id must be greater than 0.")

    def _validate_rating(self, rating: int) -> None:
        """Ensure the rating is within the allowed one-to-five range."""
        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5.")

    def _ensure_market_exists(self, market_id: int) -> None:
        """Raise an error when the target market does not exist."""
        market = self.market_repository.get_by_id(market_id)
        if market is None:
            raise ValueError(f"Market with id={market_id} not found.")
