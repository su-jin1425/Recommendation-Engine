from datetime import timedelta

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_verification() -> None:
    password_hash = hash_password("ChangeMe123")

    assert verify_password("ChangeMe123", password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_token_round_trip() -> None:
    token = create_access_token(
        subject="u1",
        secret_key="unit-test-secret-key",
        expires_delta=timedelta(minutes=5),
        roles=("user",),
    )

    payload = decode_access_token(token, secret_key="unit-test-secret-key")

    assert payload["sub"] == "u1"
    assert payload["roles"] == ["user"]

