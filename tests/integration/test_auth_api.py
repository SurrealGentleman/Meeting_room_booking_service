from fastapi.testclient import TestClient


def test_user_can_get_token_and_read_profile(client: TestClient) -> None:
    token_response = client.post(
        "/api/v1/auth/token",
        data={"username": "employee1", "password": "employee123"},
    )
    token_data = token_response.json()

    assert token_response.status_code == 200
    assert token_data["token_type"] == "bearer"

    profile_response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["login"] == "employee1"


def test_invalid_password_returns_401(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "employee1", "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_employee_cannot_create_user(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/v1/users",
        headers=employee_headers,
        json={"login": "employee3", "password": "employee123", "role": "employee"},
    )

    assert response.status_code == 403


def test_admin_can_create_user(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={"login": "employee3", "password": "employee123", "role": "employee"},
    )

    assert response.status_code == 201
    assert response.json()["login"] == "employee3"
