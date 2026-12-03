"""Tests for the password and token helpers."""

import jwt
import pytest

from app.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_is_salted_and_verifies():
    first = hash_password("Test@1234")
    second = hash_password("Test@1234")
    assert first != second  # a random salt makes every hash different
    assert verify_password("Test@1234", first)
    assert not verify_password("wrong", first)


def test_hash_rejects_password_over_72_bytes():
    with pytest.raises(ValueError):
        hash_password("a" * 73)


def test_verify_password_with_malformed_hash_is_false():
    assert verify_password("anything", "not-a-hash") is False


def test_token_round_trip():
    payload = decode_access_token(create_access_token(7, "admin"))
    assert payload["sub"] == "7"
    assert payload["role"] == "admin"


def test_token_signed_with_another_key_is_rejected():
    forged = jwt.encode(
        {"sub": "1", "role": "admin"},
        "a-different-secret-key-0123456789-abcdefghij",
        algorithm="HS256",
    )
    assert decode_access_token(forged) is None


def test_unsigned_token_is_rejected():
    # The classic 'alg: none' attack: a token with no signature at all.
    unsigned = jwt.encode({"sub": "1", "role": "admin"}, None, algorithm="none")
    assert decode_access_token(unsigned) is None