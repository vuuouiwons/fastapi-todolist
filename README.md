# FastAPI Todolist Backend

RESTful API for managing users, todolists, and todo items built with **FastAPI**, **SQLAlchemy 2.0**, and **Pydantic v2**, organized in a NestJS-style modular architecture (**Module -> Controller -> Service -> Repository -> Database**).

## Architecture

```text
src/
├── main.py                                    # FastAPI app factory, lifespan, router registration
├── common/                                    # Shared infrastructure
│   ├── config.py                              # Environment settings (pydantic-settings)
│   ├── constant/                              # Shared constants
│   ├── database/                              # SQLAlchemy base, engine, request-scoped sessions
│   ├── dependencies/                          # JWT Bearer authentication dependency
│   ├── dto/                                   # Shared error & pagination DTOs
│   ├── exceptions/                            # Domain exceptions & global HTTP handlers
│   └── utils/                                 # DateTime & bcrypt/JWT security utilities
└── modules/
    └── resources/                             # Feature modules
        ├── health/                            # GET /healthz
        ├── auth/                              # User registration & JWT login
        ├── todolist/                          # Todolist CRUD (single & bulk)
        └── todo/                              # Todo CRUD (single & bulk)
test/
├── conftest.py                                # Isolated SQLite test fixtures
├── test_app_e2e.py                            # End-to-end API tests
└── modules/resources/health/                  # Health controller tests
```

Each resource module follows the same layout:
- `<domain>_module.py` — FastAPI dependency providers (`repository`, `service`) and router export.
- `<domain>_controller.py` — HTTP transport routes only (no business logic or direct DB access).
- `<domain>_service.py` — Business logic, validation, and transaction orchestration.
- `<domain>_repository.py` — SQLAlchemy persistence queries.
- `<domain>_swagger.py` — OpenAPI/Swagger endpoint metadata.
- `dto/` — Pydantic v2 request/response DTOs.
- `entities/` — SQLAlchemy ORM models.

## Getting Started

### 1. Install Dependencies

```bash
uv sync
```

### 2. Environment Variables (Optional)

Configuration is loaded from environment variables or a `.env` file in the project root:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite:///./todolist.db` | SQLAlchemy database connection URL |
| `JWT_SECRET_KEY` | `super-secret-key-fastapi-todolist-2026` | Secret key for signing JWT tokens (use a 32+ byte secret in production) |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | JWT token expiration time in minutes |

### 3. Run the Server

```bash
uv run uvicorn src.main:app --host 0.0.0.0 --port 8080 --reload
```

Or run the entrypoint script directly:

```bash
uv run python main.py
```

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`

## API Endpoints

### Health
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/healthz` | Public | Service liveness check |

### Auth
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/register` | Public | Register a new user |
| `POST` | `/api/v1/login` | Public | Authenticate and obtain a JWT Bearer token |

### Todolist
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/todolist` | Bearer JWT | List todolists with `page`, `limit`, and `search` |
| `POST` | `/api/v1/todolist` | Bearer JWT | Create single or bulk todolists |
| `PATCH` | `/api/v1/todolist` | Bearer JWT | Update single or bulk todolists by ID |
| `DELETE` | `/api/v1/todolist` | Bearer JWT | Bulk delete todolists by IDs |
| `GET` | `/api/v1/todolist/{id}` | Bearer JWT | Get a todolist by ID |
| `PATCH` | `/api/v1/todolist/{id}` | Bearer JWT | Update a todolist title by ID |
| `DELETE` | `/api/v1/todolist/{id}` | Bearer JWT | Delete a todolist by ID |

### Todo
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/todo` | Bearer JWT | List todos with `page`, `limit`, `search`, and `check` |
| `POST` | `/api/v1/todo` | Bearer JWT | Create single or bulk todos |
| `PATCH` | `/api/v1/todo` | Bearer JWT | Update single or bulk todos by ID |
| `DELETE` | `/api/v1/todo` | Bearer JWT | Bulk delete todos by IDs |
| `GET` | `/api/v1/todo/{id}` | Bearer JWT | Get a todo by ID |
| `PATCH` | `/api/v1/todo/{id}` | Bearer JWT | Update a todo by ID |
| `DELETE` | `/api/v1/todo/{id}` | Bearer JWT | Delete a todo by ID |

## Running Tests

```bash
uv run pytest -v
```
