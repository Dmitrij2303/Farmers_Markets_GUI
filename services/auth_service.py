"""Business logic for user registration and authentication."""

from models.user import User
from repositories.user_repository import UserRepository
from core.security import (
    hash_password,
    is_valid_email,
    validate_login,
    validate_password,
    verify_password,
)


class AuthService:
    """Handle registration, login, and current-user state."""

    def __init__(self, user_repository: UserRepository) -> None:
        """Store the user repository and initialize session state."""
        self.user_repository = user_repository
        self.current_user: User | None = None

    def register(
        self,
        *,
        email: str,
        login: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
    ) -> User:
        """Register a new user after validating all credentials."""
        email = email.strip()
        login = login.strip()
        first_name = first_name.strip()
        last_name = last_name.strip()

        if not email:
            raise ValueError("Email is required.")

        if not is_valid_email(email):
            raise ValueError("Invalid email format.")

        login_error = validate_login(login)
        if login_error is not None:
            raise ValueError(login_error)

        password_result = validate_password(
            password,
            user_inputs=[login, email, first_name, last_name],
        )
        if not password_result.ok:
            raise ValueError("\n".join(password_result.errors))

        if self.user_repository.exists_by_email(email):
            raise ValueError("User with this email already exists.")

        if self.user_repository.exists_by_login(login):
            raise ValueError("User with this login already exists.")

        user = User(
            email=email,
            login=login,
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
        )

        self.user_repository.add(user)
        self.user_repository.session.commit()

        self.current_user = user
        return user

    def login(self, *, login: str, password: str) -> User:
        """Authenticate an existing user and store them as current."""
        login = login.strip()

        if not login:
            raise ValueError("Login is required.")

        if not password:
            raise ValueError("Password is required.")

        user = self.user_repository.get_by_login(login)
        if user is None:
            raise ValueError("Invalid login or password.")

        if not verify_password(password, user.password_hash):
            raise ValueError("Invalid login or password.")

        self.current_user = user
        return user

    def logout(self) -> None:
        """Clear the current in-memory authenticated user."""
        self.current_user = None

    def get_current_user(self) -> User | None:
        """Return the currently authenticated user, if any."""
        return self.current_user
