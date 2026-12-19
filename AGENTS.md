# AGENTS.md — FastAPI Modular Architecture & Coding Conventions

## Project Overview
This codebase follows a NestJS-style modular layered architecture (**Module -> Controller -> Service -> Repository -> Database**) built with **FastAPI**, **SQLAlchemy 2.0**, and **Pydantic v2**. All generated, refactored, or reviewed code must adhere to these architectural boundaries, naming conventions, and dependency rules.

---

## Directory Structure
Place all application modules under `src/modules/`, shared infrastructure under `src/common/`, and all tests under `test/`:

```text
src/
├── main.py                                    # FastAPI app factory, lifespan, router registration
├── common/                                    # Globally reusable infrastructure only (no domain logic)
│   ├── config.py                              # ApplicationSettings(BaseSettings) via pydantic-settings
│   ├── constant/                              # Shared constants
│   ├── database/                              # DatabaseBase, DatabaseManager, get_db_session()
│   ├── dependencies/                          # Shared FastAPI dependencies (e.g., JWT auth)
│   ├── dto/                                   # Shared DTOs (ErrorResponseDto, Pagination*Dto, BulkDelete*Dto)
│   ├── exceptions/                            # Domain exceptions & global FastAPI exception handlers
│   └── utils/                                 # Pure reusable utilities (datetime, bcrypt/JWT security)
└── modules/
    ├── resources/                             # HTTP endpoint modules
    │   └── <domain>/
    │       ├── __init__.py
    │       ├── <domain>_module.py             # DI providers (repository, service) & router export
    │       ├── <domain>_controller.py         # FastAPI APIRouter HTTP transport handlers
    │       ├── <domain>_service.py            # Business logic & transaction orchestration
    │       ├── <domain>_repository.py         # SQLAlchemy persistence queries
    │       ├── <domain>_swagger.py            # OpenAPI/Swagger metadata dictionaries
    │       ├── dto/                           # Pydantic v2 request/response DTOs
    │       └── entities/                      # SQLAlchemy ORM entity models
    └── external/                              # Third-party/external integration modules (when needed)
test/
├── conftest.py                                # Isolated SQLite test fixtures & TestClient
├── test_app_e2e.py                            # End-to-end API tests
└── modules/resources/<domain>/                # Unit/controller tests mirroring src/
```

---

## Strict Architectural & Dependency Rules
1. **Unidirectional Dependency Flow:** Dependencies flow strictly downward: `Module -> Controller -> Service -> Repository -> Database`.
2. **No Layer Skipping:** Controllers must **never** access repositories or database sessions directly. Always call an injected Service.
3. **Cross-Domain Boundaries:** A service may access only its **own domain repository**. Cross-domain access must always go through the target domain's exported service provider (e.g., `AuthService` via `get_auth_service`), never its repository.
4. **No Raw Entity Leakage:** HTTP endpoints must accept and return Pydantic v2 DTOs from `dto/`. Never expose raw SQLAlchemy ORM entities or unvalidated `dict` payloads at API boundaries.
5. **No Aliases (Mandatory):** Never use variable, import/export (`import x as y`, `from a import b as c`), unpacking, or type-synonym aliases. Every identifier must use one canonical, self-explanatory name.

---

## Layer-Specific Coding Conventions

### 1. Modules (`<domain>_module.py`)
- Wire dependencies explicitly via FastAPI `Depends(...)` provider functions (`get_<domain>_repository`, `get_<domain>_service`).
- Assemble and expose the resource `APIRouter` via `get_<domain>_router()` for registration in `src/main.py`.
- Export services and routers in `__all__`; never export repositories.

### 2. Controllers (`<domain>_controller.py`)
- Handle HTTP transport only: parse path/query/header/body inputs into Pydantic DTOs, invoke the injected service, and return response DTOs.
- **Forbidden:** Business logic, domain validation rules, direct repository/database calls, or large inline OpenAPI dictionaries.

### 3. Swagger / OpenAPI (`<domain>_swagger.py`)
- Keep all endpoint OpenAPI metadata (`summary`, `description`, `operation_id`, `response_model`, `responses`) in `<domain>_swagger.py` as named dictionaries (e.g., `GET_TODOLISTS_OPENAPI`) and unpack them into route decorators (`@router.get("", **GET_TODOLISTS_OPENAPI)`).
- Document all expected success and error status codes with response DTO models and clear descriptions.
- Use `StrEnum` / `Enum` for any constrained string fields or query/path parameters.

### 4. Services (`<domain>_service.py`)
- Encapsulate business rules, ownership checks, validation, DTO mapping, and multi-step orchestration.
- Raise domain exceptions from `src/common/exceptions/domain_exceptions.py` (`EntityNotFoundError`, `ConflictError`, `DomainValidationError`, `AuthenticationError`, `UnauthorizedError`), translated globally into standardized `{"error": "..."}` responses.
- Standard CRUD resource services should implement: `create`, `create_bulk`, `find_by_id`, `find_all_paginated`, `update`, `update_bulk`, `delete`, and `delete_bulk`.

### 5. Repositories (`<domain>_repository.py`)
- Encapsulate SQLAlchemy queries and persistence operations only.
- Operate on the injected request-scoped `Session` from `get_db_session()`. Use `session.flush()` and `session.refresh(...)` instead of calling `session.commit()` directly, so multi-step service operations remain atomic within the request transaction.
- **Forbidden:** Business rules or HTTP concerns.

### 6. Health Check Standard
- Expose `GET /healthz` as the sole unauthenticated health check endpoint (excluded from `/api/v1` prefixes, with no aliases).

### 7. Package Management & Testing (`uv` & `test/`)
- Use **`uv`** exclusively for package management and running commands (`uv sync`, `uv add`, `uv run uvicorn src.main:app --reload`, `uv run pytest -v`). Do not use `pip` or `requirements.txt`; manage dependencies in `pyproject.toml`.
- Never co-locate test files inside `src/`. All tests live under `test/` and run via `uv run pytest -v` (configured in `pyproject.toml`).
- Use `test/conftest.py` with isolated temporary SQLite databases and `DatabaseManager` overrides.

---

## Agent Workflow & Verification Checklist
Before finalizing any code changes, verify the following:
- [ ] Do all modules live under `src/modules/` and follow `<domain>_{module,controller,service,repository,swagger}.py`?
- [ ] Is all OpenAPI metadata isolated in `<domain>_swagger.py`?
- [ ] Are all database queries isolated in `<domain>_repository.py` using `flush()` within the request-scoped session?
- [ ] Do controllers avoid direct repository/database access and business logic?
- [ ] Are Pydantic v2 DTOs used at all API boundaries instead of raw ORM entities?
- [ ] Are there zero import/variable/type aliases (`as`) in the codebase?
- [ ] Do all tests under `test/` pass via `uv run pytest -v`?
