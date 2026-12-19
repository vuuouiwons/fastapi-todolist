from fastapi.testclient import TestClient


def _register_and_login(
    client: TestClient,
    email: str,
    password: str,
) -> dict[str, str]:
    register_response = client.post(
        "/api/v1/register",
        json={"email": email, "password": password},
    )
    assert register_response.status_code == 201
    login_response = client.post(
        "/api/v1/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_registration_and_login_flow(test_client: TestClient) -> None:
    # Invalid email and short password -> 400
    response = test_client.post(
        "/api/v1/register",
        json={"email": "bad", "password": "123"},
    )
    assert response.status_code == 400
    assert "error" in response.json()

    # Short password -> 400
    response = test_client.post(
        "/api/v1/register",
        json={"email": "user1@example.com", "password": "123"},
    )
    assert response.status_code == 400
    assert "error" in response.json()

    # Valid registration -> 201
    response = test_client.post(
        "/api/v1/register",
        json={"email": "user1@example.com", "password": "password123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["message"] == "User registered successfully"
    assert body["data"]["email"] == "user1@example.com"
    assert "createdAt" in body["data"]

    # Duplicate registration -> 409
    response = test_client.post(
        "/api/v1/register",
        json={"email": "user1@example.com", "password": "password123"},
    )
    assert response.status_code == 409
    assert response.json()["error"] == "Email already exists"

    # Invalid login password -> 401
    response = test_client.post(
        "/api/v1/login",
        json={"email": "user1@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert response.json()["error"] == "Invalid credentials"

    # Valid login -> 200 with JWT token
    response = test_client.post(
        "/api/v1/login",
        json={"email": "user1@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    assert "token" in response.json()


def test_authentication_guards(test_client: TestClient) -> None:
    assert test_client.get("/api/v1/todolist").status_code == 401
    assert (
        test_client.get(
            "/api/v1/todolist",
            headers={"Authorization": "Token 12345"},
        ).status_code
        == 401
    )
    assert (
        test_client.get(
            "/api/v1/todolist",
            headers={"Authorization": "Bearer not-a-valid-jwt"},
        ).status_code
        == 401
    )


def test_todolist_crud_pagination_and_user_isolation(test_client: TestClient) -> None:
    headers_user1 = _register_and_login(test_client, "user1@example.com", "password123")
    headers_user2 = _register_and_login(test_client, "user2@example.com", "password456")

    # User 1 creates a single todolist
    response = test_client.post(
        "/api/v1/todolist",
        headers=headers_user1,
        json={"title": "User 1 List"},
    )
    assert response.status_code == 201
    user1_list_id = response.json()["data"]["id"]

    # User 2 creates a todolist
    response = test_client.post(
        "/api/v1/todolist",
        headers=headers_user2,
        json={"title": "User 2 List"},
    )
    assert response.status_code == 201

    # User 2 cannot read, update, or delete User 1's todolist
    assert (
        test_client.get(
            f"/api/v1/todolist/{user1_list_id}",
            headers=headers_user2,
        ).status_code
        == 404
    )
    assert (
        test_client.patch(
            f"/api/v1/todolist/{user1_list_id}",
            headers=headers_user2,
            json={"title": "Hacked Title"},
        ).status_code
        == 404
    )
    assert (
        test_client.delete(
            f"/api/v1/todolist/{user1_list_id}",
            headers=headers_user2,
        ).status_code
        == 404
    )

    # Bulk create via array
    response = test_client.post(
        "/api/v1/todolist",
        headers=headers_user1,
        json=[{"title": "U1 List B"}, {"title": "U1 List C"}],
    )
    assert response.status_code == 201
    assert len(response.json()["data"]) == 2
    list_b_id = response.json()["data"][0]["id"]
    list_c_id = response.json()["data"][1]["id"]

    # Bulk create via wrapped {items: [...]}
    response = test_client.post(
        "/api/v1/todolist",
        headers=headers_user1,
        json={"items": [{"title": "U1 List D"}]},
    )
    assert response.status_code == 201
    list_d_id = response.json()["data"][0]["id"]

    # Paginated list (4 total for User 1)
    response = test_client.get(
        "/api/v1/todolist?page=1&limit=2",
        headers=headers_user1,
    )
    assert response.status_code == 200
    pagination = response.json()["pagination"]
    assert pagination == {
        "page": 1,
        "limit": 2,
        "totalItems": 4,
        "totalPages": 2,
        "hasNext": True,
        "hasPrev": False,
    }

    # Search filter
    response = test_client.get(
        "/api/v1/todolist?search=List B",
        headers=headers_user1,
    )
    assert response.status_code == 200
    assert response.json()["pagination"]["totalItems"] == 1
    assert response.json()["data"][0]["id"] == list_b_id

    # Bulk update with missing ID -> 404
    response = test_client.patch(
        "/api/v1/todolist",
        headers=headers_user1,
        json=[
            {"id": list_b_id, "title": "New B"},
            {"id": 999999, "title": "Non-existent"},
        ],
    )
    assert response.status_code == 404

    # Successful bulk update
    response = test_client.patch(
        "/api/v1/todolist",
        headers=headers_user1,
        json=[
            {"id": list_b_id, "title": "Updated B"},
            {"id": list_c_id, "title": "Updated C"},
        ],
    )
    assert response.status_code == 200
    assert len(response.json()["data"]) == 2

    # Single update by ID
    response = test_client.patch(
        f"/api/v1/todolist/{list_b_id}",
        headers=headers_user1,
        json={"title": "Super B"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["title"] == "Super B"

    # Bulk delete
    response = test_client.request(
        "DELETE",
        "/api/v1/todolist",
        headers=headers_user1,
        json={"ids": [list_b_id, list_c_id]},
    )
    assert response.status_code == 200
    assert response.json()["deletedCount"] == 2

    # Single delete by ID
    response = test_client.delete(
        f"/api/v1/todolist/{list_d_id}",
        headers=headers_user1,
    )
    assert response.status_code == 200
    assert response.json()["id"] == list_d_id
    assert (
        test_client.delete(
            f"/api/v1/todolist/{list_d_id}",
            headers=headers_user1,
        ).status_code
        == 404
    )


def test_todo_crud_filtering_and_user_isolation(test_client: TestClient) -> None:
    headers_user1 = _register_and_login(test_client, "todo1@example.com", "password123")
    headers_user2 = _register_and_login(test_client, "todo2@example.com", "password456")

    # Single create
    response = test_client.post(
        "/api/v1/todo",
        headers=headers_user1,
        json={"message": "U1 Todo 1", "check": False},
    )
    assert response.status_code == 201
    user1_todo_id = response.json()["data"]["id"]

    # User 2 cannot access User 1's todo
    assert (
        test_client.get(
            f"/api/v1/todo/{user1_todo_id}",
            headers=headers_user2,
        ).status_code
        == 404
    )
    assert (
        test_client.patch(
            f"/api/v1/todo/{user1_todo_id}",
            headers=headers_user2,
            json={"message": "Hacked", "check": True},
        ).status_code
        == 404
    )
    assert (
        test_client.delete(
            f"/api/v1/todo/{user1_todo_id}",
            headers=headers_user2,
        ).status_code
        == 404
    )

    # Bulk create
    response = test_client.post(
        "/api/v1/todo",
        headers=headers_user1,
        json=[
            {"message": "Walk dog", "check": False},
            {"message": "Feed cat", "check": True},
            {"message": "Buy groceries", "check": False},
        ],
    )
    assert response.status_code == 201
    todo_ids = [item["id"] for item in response.json()["data"]]

    # Filter by check=true
    response = test_client.get("/api/v1/todo?check=true", headers=headers_user1)
    assert response.status_code == 200
    assert response.json()["pagination"]["totalItems"] == 1
    assert response.json()["data"][0]["message"] == "Feed cat"

    # Filter by search
    response = test_client.get("/api/v1/todo?search=dog", headers=headers_user1)
    assert response.status_code == 200
    assert response.json()["pagination"]["totalItems"] == 1
    assert response.json()["data"][0]["message"] == "Walk dog"

    # Single patch by ID
    response = test_client.patch(
        f"/api/v1/todo/{todo_ids[0]}",
        headers=headers_user1,
        json={"check": True},
    )
    assert response.status_code == 200
    assert response.json()["data"]["check"] is True

    # Bulk patch
    response = test_client.patch(
        "/api/v1/todo",
        headers=headers_user1,
        json=[
            {"id": todo_ids[0], "message": "Walk dog in morning", "check": False},
            {"id": todo_ids[1], "check": False},
        ],
    )
    assert response.status_code == 200
    assert len(response.json()["data"]) == 2

    # Bulk patch with non-existent ID -> 404
    response = test_client.patch(
        "/api/v1/todo",
        headers=headers_user1,
        json=[{"id": 999999, "message": "Ghost"}],
    )
    assert response.status_code == 404

    # Single delete
    response = test_client.delete(
        f"/api/v1/todo/{todo_ids[0]}",
        headers=headers_user1,
    )
    assert response.status_code == 200
    assert response.json()["id"] == todo_ids[0]

    # Bulk delete
    response = test_client.request(
        "DELETE",
        "/api/v1/todo",
        headers=headers_user1,
        json={"ids": [todo_ids[1], todo_ids[2]]},
    )
    assert response.status_code == 200
    assert response.json()["deletedCount"] == 2

    # Path param id <= 0 -> 400
    response = test_client.get("/api/v1/todo/0", headers=headers_user1)
    assert response.status_code == 400
    assert "error" in response.json()
