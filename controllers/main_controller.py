"""Controller layer for reacting to UI actions in the main window."""

from typing import TYPE_CHECKING

from views.main_view import MainView

if TYPE_CHECKING:
    from app import App


class MainController:
    """Handle user actions and transform data for presentation."""

    def __init__(self, app: "App", view: MainView) -> None:
        """Store dependencies, bind handlers, and populate initial output."""
        self.app = app
        self.view = view
        self._bind_actions()
        self.view.set_auth_status(self.app.get_current_user_login())
        self.view.set_output("Use the forms above to register, log in, browse markets and manage reviews.")

    def _bind_actions(self) -> None:
        """Connect view buttons to controller handlers."""
        self.view.register_button.config(command=self.register)
        self.view.login_button.config(command=self.login)
        self.view.logout_button.config(command=self.logout)
        self.view.list_button.config(command=self.list_markets)
        self.view.search_button.config(command=self.search_markets)
        self.view.show_button.config(command=self.show_market)
        self.view.review_list_button.config(command=self.show_reviews)
        self.view.review_add_button.config(command=self.add_review)
        self.view.review_delete_button.config(command=self.delete_review)
        self.view.open_output_button.config(command=self.view.show_output_window)

    def register(self) -> None:
        """Register a new user from the form inputs."""
        try:
            user = self.app.register_user(
                email=self.view.auth_vars["email"].get().strip(),
                login=self.view.auth_vars["register_login"].get().strip(),
                password=self.view.auth_vars["register_password"].get(),
                first_name=self.view.auth_vars["first_name"].get().strip(),
                last_name=self.view.auth_vars["last_name"].get().strip(),
            )
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_auth_status(user.login)
        self.view.set_feedback(f"User {user.login} registered and logged in.")
        self.view.set_output(
            "\n".join(
                [
                    "Registration successful.",
                    f"User id: {user.id}",
                    f"Email: {user.email}",
                    f"Login: {user.login}",
                ]
            )
        )

    def login(self) -> None:
        """Authenticate a user from the login form."""
        try:
            user = self.app.login_user(
                login=self.view.auth_vars["login_login"].get().strip(),
                password=self.view.auth_vars["login_password"].get(),
            )
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_auth_status(user.login)
        self.view.set_feedback(f"Logged in as {user.login}.")
        self.view.set_output(f"Login successful.\nUser id: {user.id}\nLogin: {user.login}")

    def logout(self) -> None:
        """Log out the current user and reset feedback."""
        self.app.logout_user()
        self.view.set_auth_status(None)
        self.view.set_feedback("You have logged out.")
        self.view.set_output("Current session was cleared.")

    def list_markets(self) -> None:
        """Load and display a paginated table of markets."""
        try:
            page = self._parse_int(self.view.market_vars["page"].get(), "Page", default=1)
            size = self._parse_int(self.view.market_vars["size"].get(), "Size", default=10)
            sort = self.view.market_vars["sort"].get().strip() or "name"
            order = self.view.market_vars["order"].get().strip() or "asc"
            markets = self.app.list_markets(
                page=page,
                size=size,
                sort=sort,
                order=order,
            )
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Loaded {len(markets)} market(s).")
        self.view.set_output(
            self._format_markets(
                markets,
                heading=f"Loaded {len(markets)} market(s). Page {page}, size {size}.",
            )
        )

    def search_markets(self) -> None:
        """Search markets by form filters and display the results."""
        try:
            page = self._parse_int(self.view.market_vars["page"].get(), "Page", default=1)
            size = self._parse_int(self.view.market_vars["size"].get(), "Size", default=10)
            sort = self.view.market_vars["sort"].get().strip() or "name"
            order = self.view.market_vars["order"].get().strip() or "asc"
            markets = self.app.search_markets(
                city=self._optional_text(self.view.market_vars["city"].get()),
                state=self._optional_text(self.view.market_vars["state"].get()),
                zip_code=self._optional_text(self.view.market_vars["zip_code"].get()),
                name=self._optional_text(self.view.market_vars["name"].get()),
                page=page,
                size=size,
                sort=sort,
                order=order,
            )
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Found {len(markets)} market(s).")
        self.view.set_output(
            self._format_markets(
                markets,
                heading=f"Found {len(markets)} market(s). Page {page}, size {size}.",
            )
        )

    def show_market(self) -> None:
        """Display detailed information about a single market."""
        try:
            market_id = self._parse_int(
                self.view.market_vars["market_id"].get(),
                "Market id",
            )
            market = self.app.show_market(market_id)
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Showing market {market.id}.")
        self.view.set_output(self._format_market(market))

    def show_reviews(self) -> None:
        """Display reviews for the selected market."""
        try:
            market_id = self._parse_int(
                self.view.review_vars["market_id"].get(),
                "Market id",
            )
            reviews = self.app.list_market_reviews(market_id)
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Loaded {len(reviews)} review(s).")
        self.view.set_output(self._format_reviews(reviews, market_id))

    def add_review(self) -> None:
        """Create a review from the review form fields."""
        try:
            market_id = self._parse_int(
                self.view.review_vars["market_id"].get(),
                "Market id",
            )
            rating = self._parse_int(self.view.review_vars["rating"].get(), "Rating")
            review = self.app.add_review(
                market_id=market_id,
                rating=rating,
                text=self.view.review_vars["text"].get().strip(),
            )
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Review {review.id} added.")
        self.view.set_output(
            "\n".join(
                [
                    "Review added successfully.",
                    f"Review id: {review.id}",
                    f"Market id: {review.market_id}",
                    f"Rating: {review.rating}",
                    f"Text: {review.text or '(empty)'}",
                ]
            )
        )

    def delete_review(self) -> None:
        """Delete a review specified by its identifier."""
        try:
            review_id = self._parse_int(
                self.view.review_vars["review_id"].get(),
                "Review id",
            )
            self.app.delete_review(review_id)
        except ValueError as error:
            self._show_error(str(error))
            return

        self.view.set_feedback(f"Review {review_id} deleted.")
        self.view.set_output(f"Review {review_id} was deleted.")

    def _show_error(self, message: str) -> None:
        """Display an error message in the feedback area."""
        self.view.set_feedback(message, is_error=True)

    def _optional_text(self, value: str) -> str | None:
        """Normalize optional text input from the UI."""
        value = value.strip()
        return value or None

    def _parse_int(self, value: str, field_name: str, default: int | None = None) -> int:
        """Parse an integer form field and raise a user-friendly error on failure."""
        value = value.strip()
        if not value:
            if default is None:
                raise ValueError(f"{field_name} is required.")
            return default

        try:
            return int(value)
        except ValueError as error:
            raise ValueError(f"{field_name} must be an integer.") from error

    def _format_markets(self, markets: list, *, heading: str | None = None) -> str:
        """Render markets as a fixed-width table for the output window."""
        lines = []
        if heading:
            lines.append(heading)

        if not markets:
            lines.append("No markets found.")
            return "\n\n".join(lines)

        rating_stats = self.app.get_market_rating_stats([market.id for market in markets])

        headers = {
            "id": "ID",
            "name": "NAME",
            "city": "CITY",
            "state": "STATE",
            "zip": "ZIP",
            "rating": "RATING",
            "dist": "DIST",
        }
        widths = {
            "id": 8,
            "name": 38,
            "city": 18,
            "state": 14,
            "zip": 8,
            "rating": 12,
            "dist": 6,
        }

        header_line = " | ".join(
            [
                self._format_cell(headers["id"], widths["id"]),
                self._format_cell(headers["name"], widths["name"]),
                self._format_cell(headers["city"], widths["city"]),
                self._format_cell(headers["state"], widths["state"]),
                self._format_cell(headers["zip"], widths["zip"]),
                self._format_cell(headers["rating"], widths["rating"]),
                self._format_cell(headers["dist"], widths["dist"]),
            ]
        )
        lines.append(header_line)
        lines.append("-" * len(header_line))

        for market in markets:
            stats = rating_stats.get(market.id)
            if stats is None or stats["avg"] is None:
                rating_text = "none"
            else:
                rating_text = f"{stats['avg']:.1f} ({stats['count']})"

            row = " | ".join(
                [
                    self._format_cell(market.id, widths["id"]),
                    self._format_cell(market.market_name, widths["name"]),
                    self._format_cell(market.city, widths["city"]),
                    self._format_cell(market.state, widths["state"]),
                    self._format_cell(market.zip_code, widths["zip"]),
                    self._format_cell(rating_text, widths["rating"]),
                    self._format_cell("-", widths["dist"]),
                ]
            )
            lines.append(row)

        return "\n".join(lines)

    def _format_market(self, market) -> str:
        """Render detailed information for a single market."""
        stats = self.app.get_market_rating_stats([market.id]).get(market.id)
        if stats is None or stats["avg"] is None:
            rating_text = "No reviews yet"
        else:
            rating_text = f"{stats['avg']:.1f} ({stats['count']} reviews)"

        return "\n".join(
            [
                f"ID: {market.id}",
                f"Name: {market.market_name}",
                f"Street: {market.street or '-'}",
                f"City: {market.city}",
                f"State: {market.state}",
                f"ZIP: {market.zip_code}",
                f"County: {market.county or '-'}",
                f"Latitude: {market.latitude if market.latitude is not None else '-'}",
                f"Longitude: {market.longitude if market.longitude is not None else '-'}",
                f"Website: {market.website or '-'}",
                f"Location: {market.location or '-'}",
                f"Rating: {rating_text}",
                f"Update time: {market.update_time or '-'}",
            ]
        )

    def _format_reviews(self, reviews: list, market_id: int) -> str:
        """Render market reviews in a readable multi-block format."""
        if not reviews:
            return f"No reviews found for market {market_id}."

        chunks = []
        for review in reviews:
            author = review.user.login if review.user is not None else f"user {review.user_id}"
            chunks.append(
                "\n".join(
                    [
                        f"Review id: {review.id}",
                        f"Author: {author}",
                        f"Rating: {review.rating}",
                        f"Text: {review.text or '(empty)'}",
                        f"Created at: {review.created_at}",
                    ]
                )
            )
        return "\n\n".join(chunks)

    def _format_cell(self, value, width: int) -> str:
        """Pad or truncate a cell value for fixed-width table output."""
        text = str(value)
        if len(text) <= width:
            return text.ljust(width)
        if width <= 3:
            return text[:width]
        return text[: width - 3] + "..."
