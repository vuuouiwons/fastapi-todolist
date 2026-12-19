from src.common.dto.error_dto import ErrorResponseDto
from src.modules.resources.auth.dto.auth_dto import LoginResponseDto
from src.modules.resources.auth.dto.auth_dto import RegisterResponseDto

REGISTER_USER_OPENAPI = {
    "summary": "Register a new user",
    "description": (
        "Creates a new user account with a unique email address and bcrypt-hashed password."
    ),
    "operation_id": "registerUser",
    "response_model": RegisterResponseDto,
    "responses": {
        201: {
            "model": RegisterResponseDto,
            "description": "User registered successfully",
        },
        400: {
            "model": ErrorResponseDto,
            "description": "Invalid input format or validation error",
        },
        409: {
            "model": ErrorResponseDto,
            "description": "Email already exists",
        },
    },
}

LOGIN_USER_OPENAPI = {
    "summary": "User login",
    "description": (
        "Authenticates an existing user by email and password and returns a JWT Bearer token."
    ),
    "operation_id": "loginUser",
    "response_model": LoginResponseDto,
    "responses": {
        200: {
            "model": LoginResponseDto,
            "description": "Login successful",
        },
        400: {
            "model": ErrorResponseDto,
            "description": "Invalid input format or validation error",
        },
        401: {
            "model": ErrorResponseDto,
            "description": "Invalid credentials",
        },
    },
}
