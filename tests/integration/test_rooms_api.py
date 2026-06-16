from fastapi.testclient import TestClient


def test_employee_can_list_rooms(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    response = client.get("/api/v1/rooms", headers=employee_headers)

    assert response.status_code == 200
    assert {room["name"] for room in response.json()} == {"Alpha", "Beta"}


def test_employee_can_get_room_with_slots(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    response = client.get("/api/v1/rooms/1", headers=employee_headers)

    assert response.status_code == 200
    assert response.json()["name"] == "Alpha"
    assert len(response.json()["time_slots"]) == 2


def test_availability_marks_booked_slot_unavailable(
    client: TestClient,
    employee_headers: dict[str, str],
) -> None:
    booking_response = client.post(
        "/api/v1/bookings",
        headers=employee_headers,
        json={"room_id": 1, "time_slot_id": 1, "booking_date": "2026-06-20"},
    )

    response = client.get(
        "/api/v1/rooms/availability?date=2026-06-20",
        headers=employee_headers,
    )

    assert booking_response.status_code == 201
    alpha = next(room for room in response.json() if room["name"] == "Alpha")
    booked_slot = next(slot for slot in alpha["slots"] if slot["id"] == 1)
    assert booked_slot["is_available"] is False
    assert booked_slot["booking_id"] == booking_response.json()["id"]
