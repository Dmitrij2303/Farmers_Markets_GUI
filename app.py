"""Application entry point and facade for the Tkinter GUI."""

from collections.abc import Iterator
from contextlib import contextmanager

import tkinter as tk
from sqlalchemy.orm import Session, sessionmaker

from controllers.main_controller import MainController
from database import SessionLocal, init_db
from repositories.market_repository import MarketRepository
from repositories.review_repository import ReviewRepository
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from services.market_service import MarketService
from services.review_service import ReviewService
from views.main_view import MainView


class App:
    """Compose the GUI, services, and session lifecycle."""

    def __init__(self, session_factory: sessionmaker[Session] = SessionLocal) -> None:
        """Initialize the root window and wire the main view/controller."""
        init_db()

        self.session_factory = session_factory
        self.current_user_id: int | None = None

        self.root = tk.Tk()
        self.root.title("Farmers Markets")
        self.root.geometry("1100x720")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.view = MainView(self.root)
        self.controller = MainController(app=self, view=self.view)

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """Provide a transactional SQLAlchemy session scope."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def _build_services(
        self,
        session: Session,
    ) -> tuple[AuthService, MarketService, ReviewService]:
        """Create repositories and services bound to the given session."""
        user_repository = UserRepository(session)
        market_repository = MarketRepository(session)
        review_repository = ReviewRepository(session)

        auth_service = AuthService(user_repository)

        if self.current_user_id is not None:
            auth_service.current_user = user_repository.get_by_id(self.current_user_id)

        market_service = MarketService(market_repository)
        review_service = ReviewService(
            review_repository=review_repository,
            market_repository=market_repository,
            auth_service=auth_service,
        )

        return auth_service, market_service, review_service

    def get_current_user_login(self) -> str | None:
        """Return the login of the authenticated user, if available."""
        if self.current_user_id is None:
            return None

        with self.session_scope() as session:
            user = UserRepository(session).get_by_id(self.current_user_id)
            return None if user is None else user.login

    def register_user(
        self,
        *,
        email: str,
        login: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
    ):
        """Register a user and persist their identifier as current."""
        with self.session_scope() as session:
            auth_service, _, _ = self._build_services(session)
            user = auth_service.register(
                email=email,
                login=login,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )

            self.current_user_id = user.id
            return user

    def login_user(self, *, login: str, password: str):
        """Authenticate a user and store them as the current session user."""
        with self.session_scope() as session:
            auth_service, _, _ = self._build_services(session)
            user = auth_service.login(login=login, password=password)

            self.current_user_id = user.id
            return user

    def logout_user(self) -> None:
        """Clear the current authenticated user reference."""
        self.current_user_id = None

    def list_markets(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort: str = "name",
        order: str = "asc",
    ):
        """Return a page of markets using the market service."""
        with self.session_scope() as session:
            _, market_service, _ = self._build_services(session)
            return market_service.list_markets(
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
    ):
        """Search markets using the supported filters."""
        with self.session_scope() as session:
            _, market_service, _ = self._build_services(session)
            return market_service.search_markets(
                city=city,
                state=state,
                zip_code=zip_code,
                name=name,
                page=page,
                size=size,
                sort=sort,
                order=order,
            )

    def show_market(self, market_id: int):
        """Return a single market by identifier."""
        with self.session_scope() as session:
            _, market_service, _ = self._build_services(session)
            return market_service.show_market(market_id)

    def list_market_reviews(self, market_id: int):
        """Return reviews for a market."""
        with self.session_scope() as session:
            _, _, review_service = self._build_services(session)
            return review_service.list_market_reviews(market_id)

    def get_market_rating_stats(
        self,
        market_ids: list[int],
    ) -> dict[int, dict[str, int | float | None]]:
        """Return rating aggregates for the requested market identifiers."""
        with self.session_scope() as session:
            review_repository = ReviewRepository(session)
            return review_repository.get_rating_stats_by_market_ids(market_ids)

    def add_review(
        self,
        *,
        market_id: int,
        rating: int,
        text: str = "",
    ):
        """Create a new review for the current user."""
        with self.session_scope() as session:
            _, _, review_service = self._build_services(session)
            return review_service.add_review(
                market_id=market_id,
                rating=rating,
                text=text,
            )

    def delete_review(self, review_id: int) -> None:
        """Delete a review owned by the current user."""
        with self.session_scope() as session:
            _, _, review_service = self._build_services(session)
            review_service.delete_review(review_id)

    def run(self) -> None:
        """Start the Tkinter main loop."""
        self.root.mainloop()

    def on_close(self) -> None:
        """Destroy the root window and close the application."""
        self.root.destroy()


if __name__ == "__main__":
    app = App()
    app.run()
