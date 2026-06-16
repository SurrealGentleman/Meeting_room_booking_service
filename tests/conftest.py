from collections.abc import Generator
from datetime import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.core.security import get_password_hash
from app.db.base import Base
from app.main import app
from app.models import Room, TimeSlot, User


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    db = testing_session_local()
    seed_test_data(db)
    db.commit()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def seed_test_data(db: Session) -> None:
    admin = User(
        login="admin",
        hashed_password=get_password_hash("admin123"),
        role="admin",
    )
    employee1 = User(
        login="employee1",
        hashed_password=get_password_hash("employee123"),
        role="employee",
    )
    employee2 = User(
        login="employee2",
        hashed_password=get_password_hash("employee123"),
        role="employee",
    )
    db.add_all([admin, employee1, employee2])

    alpha = Room(name="Alpha", capacity=4, description="Small meeting room")
    beta = Room(name="Beta", capacity=8, description="Team meeting room")
    db.add_all([alpha, beta])
    db.flush()

    for room in [alpha, beta]:
        db.add_all(
            [
                TimeSlot(room_id=room.id, start_time=time(9, 0), end_time=time(11, 0)),
                TimeSlot(room_id=room.id, start_time=time(13, 0), end_time=time(16, 0)),
            ]
        )


@pytest.fixture()
def employee_headers(client: TestClient) -> dict[str, str]:
    return auth_headers(client, "employee1", "employee123")


@pytest.fixture()
def second_employee_headers(client: TestClient) -> dict[str, str]:
    return auth_headers(client, "employee2", "employee123")


@pytest.fixture()
def admin_headers(client: TestClient) -> dict[str, str]:
    return auth_headers(client, "admin", "admin123")


def auth_headers(client: TestClient, login: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/token",
        data={"username": login, "password": password},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
