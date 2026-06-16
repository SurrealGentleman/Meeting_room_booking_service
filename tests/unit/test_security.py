from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_can_be_verified() -> None:
    hashed_password = get_password_hash("employee123")

    assert verify_password("employee123", hashed_password)
    assert not verify_password("wrong-password", hashed_password)


def test_access_token_contains_subject() -> None:
    token = create_access_token(subject="42")
    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert "exp" in payload
