from src.common.exceptions.domain_exceptions import AuthenticationError
from src.common.exceptions.domain_exceptions import ConflictError
from src.common.exceptions.domain_exceptions import EntityNotFoundError
from src.common.utils.security_utils import create_access_token
from src.common.utils.security_utils import hash_password
from src.common.utils.security_utils import verify_password
from src.modules.resources.auth.auth_repository import AuthRepository
from src.modules.resources.auth.dto.auth_dto import AuthRequestDto
from src.modules.resources.auth.dto.auth_dto import LoginResponseDto
from src.modules.resources.auth.dto.auth_dto import RegisterResponseDto
from src.modules.resources.auth.dto.auth_dto import UserResponseDto


class AuthService:
    """Domain service for user registration, login, and identity lookup."""

    def __init__(self, auth_repository: AuthRepository) -> None:
        self.auth_repository = auth_repository

    def register(self, auth_request: AuthRequestDto) -> RegisterResponseDto:
        """Register a new user after verifying email uniqueness."""
        normalized_email = auth_request.email.strip().lower()
        existing_user = self.auth_repository.find_by_email(normalized_email)
        if existing_user is not None:
            raise ConflictError("Email already exists")

        password_hash = hash_password(auth_request.password)
        saved_user = self.auth_repository.create(
            email=normalized_email,
            password_hash=password_hash,
        )
        return RegisterResponseDto(
            message="User registered successfully",
            data=UserResponseDto.from_entity(saved_user),
        )

    def login(self, auth_request: AuthRequestDto) -> LoginResponseDto:
        """Authenticate a user and issue a signed JWT access token."""
        normalized_email = auth_request.email.strip().lower()
        user = self.auth_repository.find_by_email(normalized_email)
        if user is None or not verify_password(auth_request.password, user.password_hash):
            raise AuthenticationError("Invalid credentials")

        token = create_access_token({"sub": str(user.id), "email": user.email})
        return LoginResponseDto(
            message="Login successful",
            token=token,
            data=UserResponseDto.from_entity(user),
        )

    def find_by_id(self, user_id: int) -> UserResponseDto:
        """Retrieve a user profile by database identifier."""
        user = self.auth_repository.find_by_id(user_id)
        if user is None:
            raise EntityNotFoundError("User not found")
        return UserResponseDto.from_entity(user)
