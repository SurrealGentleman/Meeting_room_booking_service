from fastapi.testclient import TestClient


def create_booking(
    client: TestClient,
    headers: dict[str, str],
    *,
    room_id: int = 1,
    time_slot_id: int = 1,
    booking_date: str = "2026-06-20",
) -> dict:
    response = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "room_id": room_id,
            "time_slot_id": time_slot_id,
            "booking_date": booking_date,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_employee_can_create_and_list_own_booking(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    booking = create_booking(client, employee_headers)

    response = client.get("/api/v1/bookings/me", headers=employee_headers)

    assert response.status_code == 200
    assert response.json()[0]["id"] == booking["id"]


def test_double_booking_same_slot_is_rejected(
    client: TestClient,
    employee_headers: dict[str, str],
    second_employee_headers: dict[str, str],
) -> None:
    create_booking(client, employee_headers)

    response = client.post(
        "/api/v1/bookings",
        headers=second_employee_headers,
        json={"room_id": 1, "time_slot_id": 1, "booking_date": "2026-06-20"},
    )

    assert response.status_code == 409


def test_slot_must_belong_to_room(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    response = client.post(
        "/api/v1/bookings",
        headers=employee_headers,
        json={"room_id": 1, "time_slot_id": 3, "booking_date": "2026-06-20"},
    )

    assert response.status_code == 400


def test_employee_cannot_read_or_cancel_other_users_booking(
    client: TestClient,
    employee_headers: dict[str, str],
    second_employee_headers: dict[str, str],
) -> None:
    booking = create_booking(client, employee_headers)

    read_response = client.get(
        f"/api/v1/bookings/{booking['id']}",
        headers=second_employee_headers,
    )
    cancel_response = client.delete(
        f"/api/v1/bookings/{booking['id']}",
        headers=second_employee_headers,
    )

    assert read_response.status_code == 403
    assert cancel_response.status_code == 403


def test_admin_can_cancel_any_booking(
    client: TestClient,
    employee_headers: dict[str, str],
    admin_headers: dict[str, str],
) -> None:
    booking = create_booking(client, employee_headers)

    response = client.delete(
        f"/api/v1/bookings/{booking['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["cancelled_by_user_id"] == 1


def test_cancelled_booking_releases_slot(
    client: TestClient,
    employee_headers: dict[str, str],
    admin_headers: dict[str, str],
    second_employee_headers: dict[str, str],
) -> None:
    booking = create_booking(client, employee_headers)
    client.delete(f"/api/v1/bookings/{booking['id']}", headers=admin_headers)

    response = client.post(
        "/api/v1/bookings",
        headers=second_employee_headers,
        json={"room_id": 1, "time_slot_id": 1, "booking_date": "2026-06-20"},
    )

    assert response.status_code == 201


def test_admin_can_list_bookings(
    client: TestClient,
    employee_headers: dict[str, str],
    admin_headers: dict[str, str],
) -> None:
    create_booking(client, employee_headers)

    response = client.get(
        "/api/v1/bookings?date=2026-06-20&status=active",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
